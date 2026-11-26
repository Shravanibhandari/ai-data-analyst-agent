"""app.py - PHASE 5: web app with cleaning report, AI-designed dashboard, and the agent chat.
Run:  streamlit run app.py
"""
import html
import io
import tempfile

import pandas as pd
import streamlit as st

from agent.agent import run_agent
from agent.cleaning import auto_clean
from agent.dashboard import build_figure, compute_kpi, generate_spec
from agent.profiler import profile_dataframe, profile_to_text

st.set_page_config(page_title="AI Data Analyst", layout="wide")


def stretch(fn, obj, **kw):
    """Make a widget full-width on both old and new Streamlit versions."""
    try:
        return fn(obj, width="stretch", **kw)
    except TypeError:
        return fn(obj, use_container_width=True, **kw)


@st.cache_data
def read_upload(name: str, content: bytes) -> pd.DataFrame:
    buf = io.BytesIO(content)
    return pd.read_csv(buf) if name.lower().endswith(".csv") else pd.read_excel(buf)


@st.cache_data
def run_cleaning(df: pd.DataFrame):
    return auto_clean(df)


# ---------------- sidebar: data in ----------------
st.title("AI Data Analyst Agent")
with st.sidebar:
    st.header("1. Data")
    file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])
    use_sample = st.checkbox("Use the sample dataset instead", value=False)
    apply_clean = st.checkbox("Apply automatic cleaning", value=True,
                              help="Removes duplicates, trims spaces, unifies capitals, converts dates.")

if file is not None:
    source, raw = file.name, read_upload(file.name, file.getvalue())
elif use_sample:
    source, raw = "sample_sales.csv", pd.read_csv("data/sample_sales.csv")
else:
    st.info("Upload a file in the sidebar, or tick 'Use the sample dataset' to try it.")
    st.stop()

clean_df, actions, flags = run_cleaning(raw)
df = clean_df if apply_clean else raw

# ---------------- sidebar: filters ----------------
with st.sidebar:
    st.header("2. Filters")
    view = df
    text_cols = [c for c in df.columns
                 if (pd.api.types.is_string_dtype(df[c]) or df[c].dtype == object) and 2 <= df[c].nunique() <= 20]
    for col in text_cols[:3]:
        options = sorted(df[col].dropna().astype(str).unique())
        picked = st.multiselect(col, options, default=options)
        view = view[view[col].isna() | view[col].astype(str).isin(picked)]
    st.caption(f"Showing {len(view):,} of {len(df):,} rows")

tab_data, tab_dash, tab_agent = st.tabs(["Data & cleaning", "Dashboard", "Ask the agent"])

# ---------------- tab 1: data & cleaning ----------------
with tab_data:
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows (original)", f"{len(raw):,}")
    c2.metric("Rows (used)", f"{len(df):,}")
    c3.metric("Columns", df.shape[1])

    st.subheader("What cleaning did")
    if actions:
        for a in actions:
            st.markdown(f"- {a}")
    else:
        st.write("Nothing needed fixing.")
    st.subheader("Things to review yourself (not changed)")
    if flags:
        for f in flags:
            st.markdown(f"- {f}")
    else:
        st.write("No warnings.")

    st.subheader("Preview")
    stretch(st.dataframe, df.head(30))
    with st.expander("Data profile (this is what the AI sees instead of your file)"):
        st.text(profile_to_text(profile_dataframe(df)))
    st.download_button("Download cleaned CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name="cleaned_data.csv", mime="text/csv")

# ---------------- tab 2: dashboard ----------------
with tab_dash:
    focus = st.text_input("Optional: what should the dashboard focus on?", placeholder="e.g. profit by region")
    spec_key = f"{source}|{apply_clean}|{df.shape}"

    if st.button("Generate dashboard", type="primary"):
        with st.spinner("The AI is designing the dashboard..."):
            try:
                st.session_state["spec"] = generate_spec(df, focus)
                st.session_state["spec_key"] = spec_key
            except Exception as e:
                st.session_state.pop("spec", None)
                st.error(f"Could not build the dashboard: {e}")

    spec = st.session_state.get("spec") if st.session_state.get("spec_key") == spec_key else None
    if spec is None:
        st.caption("Click 'Generate dashboard'. The AI chooses KPIs and charts; your code computes every number.")
    elif view.empty:
        st.warning("No rows match the current filters.")
    else:
        st.header(spec.title)
        st.write(spec.summary)

        cols = st.columns(len(spec.kpis))
        for col, k in zip(cols, spec.kpis):
            col.metric(k.label, compute_kpi(view, k), help=f"{k.agg} of {k.column}. {k.note}".strip())

        figs = []
        grid = st.columns(2)
        for i, c in enumerate(spec.charts):
            fig = build_figure(view, c)
            if fig is None:
                continue
            figs.append((c, fig))
            with grid[i % 2]:
                stretch(st.plotly_chart, fig, key=f"chart_{i}")
                if c.insight:
                    st.caption(c.insight)

        page = [f"<html><head><meta charset='utf-8'><title>{html.escape(spec.title)}</title></head><body>",
                f"<h1>{html.escape(spec.title)}</h1><p>{html.escape(spec.summary)}</p><ul>"]
        page += [f"<li><b>{html.escape(k.label)}</b>: {html.escape(compute_kpi(view, k))}</li>" for k in spec.kpis]
        page.append("</ul>")
        page += [fig.to_html(full_html=False, include_plotlyjs="cdn" if i == 0 else False)
                 for i, (_, fig) in enumerate(figs)]
        page.append("</body></html>")
        st.download_button("Download dashboard (HTML)", "".join(page).encode("utf-8"),
                           file_name="dashboard.html", mime="text/html")

        with st.expander("See the dashboard spec (what the AI decided)"):
            st.json(spec.model_dump())

# ---------------- tab 3: agent chat ----------------
with tab_agent:
    question = st.text_input("Ask a question about your data",
                             "What are the main insights in this data?")
    if st.button("Analyse") and question:
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w", newline="") as tmp:
            df.to_csv(tmp.name, index=False)
        with st.spinner("Agent is working..."):
            try:
                answer, steps = run_agent(question, tmp.name, verbose=False)
            except Exception as e:
                st.error(f"Agent error: {e}")
                st.stop()
        st.markdown(answer)
        with st.expander(f"See the {len(steps)} steps the agent took"):
            for s in steps:
                st.markdown(f"**Step {s['step']} - {s['tool']}**")
                st.code(s["input"].get("code") or s["input"].get("query"), language="python")
                st.text(s["output"])
