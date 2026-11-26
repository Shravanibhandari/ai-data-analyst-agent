# Learning Guide: what each thing is and why you need it

## 1. The big idea (read this first)
A normal chatbot only talks. An **agent** can *act*. Here is the loop:

```
You ask a question
      |
      v
[ Profile of data + question ] --> AI (Groq model)
                                      |
                  +-------------------+------------------+
                  |                                       |
        "Please run this code"                    "Here is my answer"
                  |                                       |
                  v                                       v
   Your program runs it (sandbox)                       DONE
                  |
                  v
        Result goes back to the AI  --(repeat)-->
```
The AI **never runs code itself**. It only *asks*; your program runs the code and returns
the output. This is called **tool use / function calling**, and it is the core of every agent.

## 2. Tools you install, and why

| Tool | What it is | Why this project needs it |
|---|---|---|
| **Python** | Programming language | Everything is written in it. |
| **PyCharm** | Code editor (IDE) | You write, run and debug code here. It creates the virtual environment, shows errors, has a terminal, and has Git built in. |
| **Git** | Version control | Saves snapshots (commits) of your work. Lets you upload to GitHub. |
| **Virtual environment (.venv)** | A private folder of libraries for one project | Stops version clashes between projects. PyCharm creates it for you. |
| **Docker** (later, Phase 6) | Runs code in an isolated box | Safer than running AI code on your own machine. |

## 3. Accounts

| Account | Why |
|---|---|
| **Groq** (console.groq.com) | Gives the API key. Groq hosts open models (e.g. Llama) and runs them very fast. Has a free tier with rate limits. |
| **GitHub** | Public home for your code. Recruiters open it. |
| **Kaggle** | Free real-world messy datasets. |
| **Streamlit Community Cloud** (later) | Free hosting for a live demo link. |

**API key** = a password that lets your code use Groq and be billed/limited on your account.
Keep it only in `.env`. `.gitignore` stops Git uploading `.env`.

## 4. Python libraries (requirements.txt)

| Library | What it does here |
|---|---|
| `groq` | Official SDK to call Groq models, including tool calling. The agent's "brain" connection. |
| `pandas` | Load and clean tables (DataFrames). The standard data tool. |
| `numpy` | Fast maths on arrays. pandas uses it underneath. |
| `duckdb` | Runs SQL directly on a DataFrame/CSV. Lets you use SQL skills. |
| `plotly` | Interactive charts. |
| `streamlit` | Turns Python into a web app (upload, chat, dashboard) without HTML/JS. |
| `pydantic` | Validates data shapes so AI cannot pass broken inputs (used from Phase 5). |
| `python-dotenv` | Reads `.env` so the key stays out of your code. |
| `openpyxl` | Lets pandas read `.xlsx` Excel files. |

## 5. Every file explained

| File | Purpose | What you learn |
|---|---|---|
| `.env` | Your secret key + model name | Secrets management |
| `.env.example` | Template showing what `.env` needs (safe to share) | Never commit real keys |
| `.gitignore` | Tells Git what NOT to upload | Security basics |
| `requirements.txt` | List of libraries; `pip install -r` installs all | Reproducible setups |
| `agent/llm.py` | The only place that talks to Groq | Separation of concerns: switch provider by editing one file |
| `agent/profiler.py` | Makes a compact summary: types, missing values, duplicates, outliers | Why AI needs a *compressed view* of data (cost, privacy, context limit) |
| `agent/sandbox.py` | Runs AI code in a separate process with a 30s limit and trimmed output | Why you never `exec()` untrusted code in your own program |
| `agent/agent.py` | The loop, tool definitions, SQL tool | Tool use, message history, stopping conditions |
| `main.py` | Runs the agent in the terminal and prints each step | Reading agent behaviour step by step |
| `app.py` | Streamlit web UI | Building a UI in pure Python |
| `test_setup.py` | Checks key, pandas, DuckDB, Groq | Verify before you build |
| `scripts/make_sample_data.py` | Makes the messy practice dataset | What "dirty data" looks like |
| `data/sample_sales.csv` | The practice dataset: missing values, duplicates, `' north'` vs `'SOUTH'`, negative quantity, a 250000 outlier | Spotting data problems |

## 6. How `agent/agent.py` works, line by line idea
1. `SYSTEM_PROMPT`: rules for the AI ("never guess numbers", "check data quality first").
2. `TOOLS`: a menu the AI reads. Each tool has a name, description and input format (JSON schema). The AI picks from this menu.
3. `run_agent()`:
   - builds `messages` = system prompt + profile + your question
   - calls Groq; if the reply has `tool_calls`, run each, append the result as a `role: "tool"` message, and call Groq again
   - if the reply has plain text and no tool calls, that is the final answer
   - `max_steps` stops infinite loops (cost and safety)
4. `run_sql()`: refuses anything that is not `SELECT` (small safety rule).
5. If code fails, the error text is sent back; the AI reads it and fixes its code. This self-correction is what makes agents powerful.

## 7. Roadmap (do in order)

| Phase | Build | Files to touch | Skill gained |
|---|---|---|---|
| 1 | Profiler | `profiler.py` (done) | Summarising data |
| 2 | First LLM call, cleaning plan | `llm.py` (`ask()`) | System prompts, tokens |
| 3 | Agent loop + sandbox | `agent.py`, `sandbox.py` (done) | Tool use |
| 4 | More analysis: correlation, segmentation, forecasting, A/B test, anomalies | add recipes to the system prompt; `pip install scipy statsmodels scikit-learn` | Multiple tools, statistics |
| 5 | Dashboard + structured outputs | `app.py`, pydantic models for chart specs | UI, validation |
| 6 | Docker sandbox, human approval before destructive cleaning, step logs, export script | `sandbox.py` | Safety |
| 7 | Evaluation: 30-50 questions with known answers, accuracy score | new `tests/` with pytest | Measuring AI quality |
| 8 | Deploy to Streamlit Cloud, README diagram, demo video | repo | Presenting work |

**Weekly plan:** W1 setup + profiler on 2 datasets, W2 agent loop (read every step it prints), W3 SQL + 3 analyses, W4 dashboard, W5 Docker + approval, W6 evaluation, W7 deploy and write-up.

## 8. Exercises to try now
1. Run `python agent/profiler.py` and find the 5 problems planted in the sample data.
2. Run `python main.py` and read each step. Which tool did the AI choose, and why?
3. Ask: *"Which category has the highest average discount, and does discount hurt profit?"*
4. Edit `SYSTEM_PROMPT` (e.g. "answer in Hindi") and see behaviour change.
5. Download Titanic from Kaggle, put it in `data/`, run `python main.py data/train.csv "Who survived more, and why?"`

## 9. Groq-specific notes
- Groq uses an **OpenAI-style** API: `client.chat.completions.create(...)`. Tool calls come back in `message.tool_calls`; you reply with `role: "tool"` messages.
- Not every Groq model supports tool calling well. If tool calls fail, check the model list at console.groq.com/docs/models and change `GROQ_MODEL` in `.env`. No code change needed.
- The free tier has rate limits (requests/minute and tokens/minute). Keep tool outputs short (already capped at 4000 characters).
- Smaller models make more coding mistakes than larger ones. That is a good thing to measure in Phase 7.

## 10. Resume line (fill in after Phase 7)
> Built an autonomous data-analyst agent (Groq LLM tool use, pandas, DuckDB, Streamlit) that cleans raw datasets, runs statistical analysis and generates dashboards; sandboxed code execution and achieved XX% accuracy on a 50-question evaluation set.
