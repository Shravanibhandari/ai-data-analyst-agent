"""profiler.py - PHASE 1: turn a big table into a SHORT summary the AI can read.

The AI never sees your whole file (too big, too expensive, maybe private).
It sees this profile: column types, missing values, duplicates, outliers, samples.
"""
import pandas as pd


def profile_dataframe(df: pd.DataFrame) -> dict:
    """Return a dictionary describing the data."""
    columns = []
    for col in df.columns:
        s = df[col]
        info = {
            "name": col,
            "dtype": str(s.dtype),
            "missing": int(s.isna().sum()),
            "missing_pct": round(float(s.isna().mean() * 100), 1),
            "unique": int(s.nunique(dropna=True)),
            "examples": [str(v) for v in s.dropna().unique()[:5]],
        }
        if pd.api.types.is_numeric_dtype(s):
            info.update(
                min=_num(s.min()), max=_num(s.max()),
                mean=_num(s.mean()), median=_num(s.median()),
                outliers_iqr=_count_outliers(s),
            )
        columns.append(info)

    return {
        "rows": int(len(df)),
        "columns_count": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": columns,
    }


def _num(x):
    return None if pd.isna(x) else round(float(x), 3)


def _count_outliers(s: pd.Series) -> int:
    """IQR rule: a value is an outlier if it is far outside the middle 50% of data."""
    s = s.dropna()
    if s.empty:
        return 0
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return 0
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


def profile_to_text(profile: dict) -> str:
    """Make the profile readable as plain text (this is what goes to the AI)."""
    lines = [
        f"Rows: {profile['rows']}, Columns: {profile['columns_count']}, "
        f"Duplicate rows: {profile['duplicate_rows']}",
        "Columns:",
    ]
    for c in profile["columns"]:
        line = (f"- {c['name']} ({c['dtype']}): missing={c['missing']} "
                f"({c['missing_pct']}%), unique={c['unique']}, examples={c['examples']}")
        if "min" in c:
            line += (f", min={c['min']}, max={c['max']}, mean={c['mean']}, "
                     f"median={c['median']}, outliers={c['outliers_iqr']}")
        lines.append(line)
    return "\n".join(lines)


if __name__ == "__main__":
    data = pd.read_csv("data/sample_sales.csv")
    print(profile_to_text(profile_dataframe(data)))
