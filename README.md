# AI Data Analyst Agent (PyCharm + Groq edition)

An agent that takes a CSV/Excel file, finds data problems, runs analysis, and explains the
insights in plain English. The AI never sees your whole file. It reads a short **profile**,
writes Python/SQL, **your program runs it**, and the AI reads the result and decides what to do next.

> Read `docs/LEARNING_GUIDE.md` to understand what every tool and file is for.

## Quick start (about 30 minutes)

### 1. Install
| Tool | Link | Note |
|---|---|---|
| Python 3.11+ | python.org/downloads | Windows: tick **Add python.exe to PATH** |
| PyCharm Community (free) | jetbrains.com/pycharm/download | Choose "Community Edition" |
| Git | git-scm.com/downloads | Default options |

### 2. Get your Groq key
1. Go to **console.groq.com** and sign up.
2. Open **API Keys** -> **Create API Key** -> copy it immediately (shown once).
3. Never paste it in code or on GitHub.

### 3. Open the project in PyCharm
1. Unzip this folder.
2. PyCharm -> **File -> Open** -> select the `ai-data-analyst` folder.
3. PyCharm shows "Create a virtual environment?" -> choose **Virtualenv**, Base interpreter = Python 3.11+, tick *Install requirements from requirements.txt*, click **OK**.
   (If it did not ask: **File -> Settings -> Project -> Python Interpreter -> Add Interpreter -> Add Local Interpreter -> Virtualenv -> OK**.)
4. Open PyCharm's **Terminal** tab (bottom). You should see `(.venv)` at the start of the line. Run:
   ```
   pip install -r requirements.txt
   ```

### 4. Add your key
1. In the project root, copy `.env.example` to a new file named exactly `.env`
   (right-click `.env.example` -> Copy, then Paste and rename).
2. Open `.env` and replace `paste_your_groq_key_here` with your key. No quotes, no spaces.

### 5. Test
```
python test_setup.py
```
Four lines print = setup complete. Then try the agent:
```
python main.py
```
And the web app:
```
streamlit run app.py
```

### 6. Put it on GitHub (optional but good for your resume)
PyCharm: **Git -> Create Git Repository**, then commit. Or in the terminal:
```
git init
git add .
git commit -m "Initial project setup"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-data-analyst-agent.git
git push -u origin main
```
`.gitignore` already keeps `.env` (your key) off GitHub. Double-check before pushing.

## Project structure
```
ai-data-analyst/
  agent/
    llm.py         talks to Groq (only file that knows about Groq)
    profiler.py    Phase 1: summarises the data for the AI
    sandbox.py     Phase 3: runs AI-written code safely in a separate process
    agent.py       Phases 2-4: the agent loop + tools (run_python, run_sql)
  data/            datasets (sample_sales.csv included, intentionally messy)
  docs/LEARNING_GUIDE.md
  scripts/make_sample_data.py
  app.py           Streamlit web app (Phase 5 starter)
  main.py          run the agent from the terminal
  test_setup.py    checks everything works
  .env             YOUR secret key (you create this; never share)
```

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Packages are not in the PyCharm interpreter. Run `pip install -r requirements.txt` in PyCharm's Terminal and check `(.venv)` is showing. |
| `GROQ_API_KEY not found` | `.env` is missing, misnamed (`.env.txt`?), or not in the project root. |
| `401 / invalid api key` | Key copied wrongly (extra space/quotes). Create a new key. |
| `model_decommissioned` / `model not found` | Open console.groq.com/docs/models, pick a current model that supports tool use, put it in `.env` as `GROQ_MODEL=...` |
| `429 rate limit` | Groq's free tier has limits. Wait a minute, or reduce `max_steps`. |
| `FileNotFoundError` for CSV | Run commands from the project root (PyCharm Terminal opens there by default). |
| `streamlit` not recognised | Use `python -m streamlit run app.py`. |
| PowerShell blocks activation | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
