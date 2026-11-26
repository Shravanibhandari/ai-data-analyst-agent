"""test_setup.py - run this FIRST. Four checks: key, pandas, DuckDB, Groq reply."""
import os

import duckdb
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
print("1) Key found:", bool(os.getenv("GROQ_API_KEY")))

df = pd.read_csv("data/sample_sales.csv")
print("2) pandas read the file. Rows, columns:", df.shape)

print("3) DuckDB SQL works:", duckdb.sql("SELECT COUNT(*) AS n FROM df").fetchall())

from agent.llm import MODEL, ask  # noqa: E402

print(f"4) Groq ({MODEL}) says:", ask("Say hello in one sentence."))
print("\nAll four lines printed? Your setup is complete.")
