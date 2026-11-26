"""sandbox.py - PHASE 3: run AI-written Python code in a SEPARATE process.

Why? The AI writes code and we run it. Never run unknown code inside your own
program. Here the code runs in a child process with a time limit, and only its
printed output comes back. (Phase 6 upgrades this to a Docker container for real isolation.)
"""
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

MAX_OUTPUT_CHARS = 4000  # keep tool results short so the AI is not flooded


def run_python(code: str, csv_path: str, timeout: int = 30) -> str:
    """Run `code` with a DataFrame called `df` already loaded from csv_path."""
    csv_path = str(Path(csv_path).resolve())  # child process runs in a temp folder, so use an absolute path
    preamble = textwrap.dedent(f"""
        import warnings; warnings.filterwarnings("ignore")
        import pandas as pd, numpy as np, duckdb
        pd.set_option("display.width", 200)
        pd.set_option("display.max_columns", 50)
        df = pd.read_csv(r"{csv_path}")
    """)
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "snippet.py"
        script.write_text(preamble + "\n" + code, encoding="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, str(script)],
                capture_output=True, text=True, timeout=timeout, cwd=tmp,
            )
        except subprocess.TimeoutExpired:
            return f"ERROR: code took longer than {timeout}s and was stopped."

    out = result.stdout
    if result.returncode != 0:
        out += "\nERROR:\n" + result.stderr[-1500:]
    if not out.strip():
        out = "(code ran but printed nothing - use print() to see results)"
    return out[:MAX_OUTPUT_CHARS]
