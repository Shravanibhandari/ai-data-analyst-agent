"""Creates data/sample_sales.csv: a small, deliberately MESSY dataset to practise on.

Mess included on purpose: missing values, duplicate rows, inconsistent text
(' north', 'SOUTH'), impossible negative quantities and one huge outlier.
Run from the project root:  python scripts/make_sample_data.py
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 300

regions = rng.choice(["North", "South", "East", "West"], n).astype(object)
categories = rng.choice(["Furniture", "Technology", "Office Supplies"], n, p=[0.3, 0.3, 0.4])
qty = rng.integers(1, 10, n)
price = rng.normal(120, 40, n).round(2).clip(5)
discount = rng.choice([0, 0.1, 0.2, 0.3], n)
sales = (qty * price * (1 - discount)).round(2)
profit = (sales * rng.normal(0.18, 0.12, n)).round(2)
dates = pd.date_range("2025-01-01", periods=n, freq="D").strftime("%Y-%m-%d")

df = pd.DataFrame({
    "order_id": [f"ORD-{1000 + i}" for i in range(n)],
    "order_date": dates,
    "region": regions,
    "category": categories,
    "quantity": qty,
    "unit_price": price,
    "discount": discount,
    "sales": sales,
    "profit": profit,
})

# ---- add the mess ----
df.loc[rng.choice(n, 20, replace=False), "region"] = None        # missing text
df.loc[rng.choice(n, 15, replace=False), "profit"] = np.nan      # missing numbers
df.loc[rng.choice(n, 10, replace=False), "region"] = " north"    # dirty text
df.loc[rng.choice(n, 8, replace=False), "region"] = "SOUTH"      # inconsistent case
df.loc[rng.choice(n, 4, replace=False), "quantity"] = -1         # impossible value
df.loc[7, "sales"] = 250000.0                                    # outlier
df = pd.concat([df, df.sample(12, random_state=1)], ignore_index=True)  # duplicates

df.to_csv("data/sample_sales.csv", index=False)
print("Saved data/sample_sales.csv", df.shape)
