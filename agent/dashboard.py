import json
import re

import pandas as pd
import plotly.express as px
from pydantic import ValidationError

from agent.llm import chat
from agent.schemas import ChartSpec, DashboardSpec, KPISpec

SYSTEM = (
    "You are a BI dashboard designer. Reply with ONLY one JSON object, no prose, "
    "no markdown fences. Use ONLY column names that exist in the dataset profile. "
    "Never write any numeric result yourself: only choose columns and aggregations. "
    "The JSON must match this schema:\n{schema}"
)


def _extract_json(text: str) -> str:
    text = re.sub(r"```(?:json)?", "", text).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in reply")
    return text[start : end + 1]


def generate_spec(profile_text: str, request: str = "", retries: int = 2) -> DashboardSpec:
    """Ask the AI for a DashboardSpec, validate with pydantic, retry on errors."""
    schema = json.dumps(DashboardSpec.model_json_schema(), indent=1)
    user = f"Dataset profile:\n{profile_text}\n\n"
    user += f"User focus: {request}\n" if request else "Design a useful overview dashboard.\n"
    messages = [
        {"role": "system", "content": SYSTEM.format(schema=schema)},
        {"role": "user", "content": user},
    ]
    last_err = None
    for _ in range(retries + 1):
        reply = chat(messages, temperature=0.1, max_tokens=2500)
        try:
            return DashboardSpec.model_validate_json(_extract_json(reply))
        except (ValidationError, ValueError) as e:
            last_err = e
            messages.append({"role": "assistant", "content": reply})
            messages.append(
                {"role": "user", "content": f"That JSON was invalid: {e}\nFix it and return ONLY the corrected JSON."}
            )
    raise RuntimeError(f"Could not get a valid dashboard spec: {last_err}")


def compute_kpi(df: pd.DataFrame, kpi: KPISpec) -> str:
    """Returns a display-ready string."""
    if kpi.column not in df.columns:
        return "n/a"
    s = df[kpi.column]
    if kpi.agg == "count":
        val = s.count()
    elif kpi.agg == "nunique":
        val = s.nunique()
    else:
        val = getattr(pd.to_numeric(s, errors="coerce"), kpi.agg)()
    if pd.isna(val):
        return "n/a"
    if float(val).is_integer():
        return f"{int(val):,}"
    return f"{val:,.2f}"

def build_figure(df: pd.DataFrame, chart: ChartSpec):
    d = df.copy()
    x, y = chart.x, chart.y
    if x not in d.columns or (y and y not in d.columns):
        return None

    if chart.time_grain:
        d[x] = pd.to_datetime(d[x], errors="coerce")
        freq = {"day": "D", "week": "W", "month": "M"}[chart.time_grain]
        d[x] = d[x].dt.to_period(freq).dt.to_timestamp()

    color = chart.color if chart.color in d.columns else None

    if chart.kind in ("bar", "line", "pie") and y:
        keys = [x] + ([color] if color else [])
        d = d.groupby(keys, as_index=False)[y].agg(chart.agg)
        if chart.kind == "line":
            d = d.sort_values(x)
        elif chart.top_n:
            d = d.nlargest(chart.top_n, y)

    if chart.kind == "bar":
        return px.bar(d, x=x, y=y, color=color, title=chart.title)
    if chart.kind == "line":
        return px.line(d, x=x, y=y, color=color, title=chart.title)
    if chart.kind == "pie":
        return px.pie(d, names=x, values=y, title=chart.title)
    if chart.kind == "scatter":
        return px.scatter(d, x=x, y=y, color=color, title=chart.title)
    if chart.kind == "histogram":
        return px.histogram(d, x=x, color=color, title=chart.title)
    return px.box(d, x=x, y=y, color=color, title=chart.title)