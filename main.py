"""main.py - run the agent from the terminal.

Usage:
    python main.py
    python main.py data/sample_sales.csv "Which region has the highest profit?"
"""
import sys

from agent.agent import run_agent

csv = sys.argv[1] if len(sys.argv) > 1 else "data/sample_sales.csv"
question = sys.argv[2] if len(sys.argv) > 2 else (
    "Clean this data, then tell me which region and category make the most profit, "
    "and list any data quality problems you found."
)

answer, steps = run_agent(question, csv)
print("\n================ FINAL ANSWER ================\n")
print(answer)
