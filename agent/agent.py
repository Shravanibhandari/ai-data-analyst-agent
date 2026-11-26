"""agent.py - PHASES 2-3 (+ SQL tool from Phase 4): the AGENT LOOP.

The loop:
  1. Send the AI the question + the data PROFILE (not the data) + a list of tools.
  2. If the AI replies with a tool call  -> we run it -> send the result back -> repeat.
  3. If the AI replies with plain text   -> that is the final answer. Stop.
That repeat-until-done loop is what makes this an "agent" and not just a chatbot.
"""
import json

import duckdb
import pandas as pd

from agent.llm import MODEL, get_client
from agent.profiler import profile_dataframe, profile_to_text
from agent.sandbox import run_python
from groq import BadRequestError
SYSTEM_PROMPT = """You are an expert data analyst agent.
You are given a PROFILE of a dataset (not the full data). The data is available to your tools:
- run_python: pandas DataFrame named `df` is already loaded. Always print() what you want to see.
- run_sql: SQL on a table named `data` (DuckDB syntax). Read-only SELECT queries.

Rules:
1. Never guess numbers. Every number in your answer must come from a tool result.
2. Look for data problems first (missing values, duplicates, wrong types, outliers) and mention them.
3. Keep tool calls small and focused. If code errors, read the error and fix it.
4. Finish with a clear plain-English answer: key findings, numbers, and any caveats.
"""

# Tool descriptions the AI reads to decide what to call (JSON-schema format).
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": "Run Python code. A pandas DataFrame `df` holds the dataset. Use print() for output.",
            "parameters": {
                "type": "object",
                "properties": {"code": {"type": "string", "description": "Python code to run"}},
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_sql",
            "description": "Run a read-only SQL SELECT query on the dataset, which is a table called `data`.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "A SQL SELECT query"}},
                "required": ["query"],
            },
        },
    },
]


def run_sql(query: str, csv_path: str, max_rows: int = 50) -> str:
    """Run a SELECT on the CSV using DuckDB. Anything that is not SELECT/WITH is refused."""
    q = query.strip().rstrip(";")
    if not q.lower().startswith(("select", "with")):
        return "ERROR: only SELECT queries are allowed."
    try:
        data = pd.read_csv(csv_path)  # noqa: F841  (DuckDB finds `data` by name)
        con = duckdb.connect()
        con.register("data", data)
        out = con.execute(q).df().head(max_rows)
        return out.to_string(index=False)[:4000] or "(no rows)"
    except Exception as e:  # send the error BACK to the AI so it can fix its query
        return f"ERROR: {e}"


def execute_tool(name: str, args: dict, csv_path: str) -> str:
    if name == "run_python":
        return run_python(args.get("code", ""), csv_path)
    if name == "run_sql":
        return run_sql(args.get("query", ""), csv_path)
    return f"ERROR: unknown tool {name}"


def run_agent(question: str, csv_path: str, max_steps: int = 8, verbose: bool = True):
    """Run the loop. Returns (final_answer, steps) where steps is a log of every tool call."""
    client = get_client()
    profile_text = profile_to_text(profile_dataframe(pd.read_csv(csv_path)))

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"DATA PROFILE:\n{profile_text}\n\nQUESTION: {question}"},
    ]
    steps = []

    for step in range(1, max_steps + 1):
        try:
            reply = client.chat.completions.create(
                model=MODEL, messages=messages, tools=TOOLS,
                tool_choice="auto", temperature=0.1, max_tokens=4000,
            )
        except BadRequestError as e:
            # Model produced a broken tool call (invalid JSON): ask it to retry.
            if "tool_use_failed" in str(e):
                messages.append({
                    "role": "user",
                    "content": (
                        "Your last tool call was invalid JSON. Call the tool again with "
                        "SHORT, simple code (max 10 lines), one task per call, and avoid "
                        "special characters in strings."
                    ),
                })
                continue
            raise
        msg = reply.choices[0].message
        # No tool call -> the AI is done.
        if not msg.tool_calls:
            return msg.content, steps

        # Keep the AI's tool request in the conversation history.
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {"id": tc.id, "type": "function",
                 "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                for tc in msg.tool_calls
            ],
        })

        # Run every tool the AI asked for and feed the results back.
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            result = execute_tool(tc.function.name, args, csv_path)
            steps.append({"step": step, "tool": tc.function.name, "input": args, "output": result})
            if verbose:
                print(f"\n--- Step {step}: {tc.function.name} ---")
                print(args.get("code") or args.get("query"))
                print(">>> result:\n" + result)
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "Stopped: reached the maximum number of steps without a final answer.", steps
