import pandas as pd


def auto_clean(df: pd.DataFrame):
    """Returns (cleaned_df, actions, flags). actions/flags are lists of strings."""
    actions = []
    flags = []
    df = df.copy()

    # Column names normalize
    old_cols = list(df.columns)
    df.columns = [str(c).strip().replace(" ", "_").lower() for c in df.columns]
    if old_cols != list(df.columns):
        actions.append("Normalized column names")

    # Khali rows/columns hatao
    before = df.shape
    df = df.dropna(how="all").dropna(axis=1, how="all")
    if df.shape != before:
        actions.append(f"Dropped empty rows/columns: {before} -> {df.shape}")

    # Duplicate rows hatao
    dupes = int(df.duplicated().sum())
    if dupes:
        df = df.drop_duplicates()
        actions.append(f"Removed {dupes} duplicate rows")

    # Text columns ki extra spaces hatao
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)

    # Flags: review ke liye (data change nahi hota)
    for col in df.columns:
        miss = df[col].isna().mean()
        if miss > 0.3:
            flags.append(f"Column '{col}' has {miss:.0%} missing values")
        if df[col].nunique(dropna=True) <= 1:
            flags.append(f"Column '{col}' has a constant value")

    return df, actions, flags