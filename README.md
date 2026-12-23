# AI Ops Assistant — 2-Month Internship Program

> A hands-on, 8-week internship for undergraduate students.
> Start from an existing LangChain Ops Agent, then extend it to diagnose
> and remediate **real services running in Docker on your own laptop**.

---

## Table of Contents

1. [Program Overview](#1-program-overview)
2. [Starting Point: The Existing Project](#2-starting-point-the-existing-project)
3. [Tech Stack Primer](#3-tech-stack-primer)
4. [8-Week Schedule](#4-8-week-schedule)
5. [Docker Extension Design](#5-docker-extension-design)
6. [Assessment & Grading](#6-assessment--grading)
7. [Mentor Notes](#7-mentor-notes)

---

## 1. Program Overview

### 1.1 What this program is

You will work on a real, small but complete operations project: an **AI Operations Assistant**.
A user types a problem in a chat window (for example, "payment-api is down, please find the root cause").
An LLM agent then decides which diagnostic tools to call, calls them, collects evidence, and writes
a structured root-cause report.

In the first half of the program you will understand and improve the existing code base, which works on
**mock data** (JSON files and log files). In the second half you will **containerize the mock services
with Docker**, replace the mock tools with **real Docker-based tools**, and finally add a
**safe, human-confirmed remediation action** (restarting a service).

### 1.2 Quick facts

| Item | Value |
|------|-------|
| Duration | 8 weeks (2 months) |
| Format | Part-time, self-paced tasks + weekly mentor check-in |
| Audience | Undergraduate students with basic Python knowledge |
| Runtime | Everything runs locally on your own laptop — no cloud accounts required |
| Tools | Git, Python, Ollama (local LLM), Streamlit, LangChain, Docker Desktop |
| Deliverables | Code via pull requests; non-code files (notes, demos, screenshots, slides) in `evaluation/` |

### 1.3 Prerequisites

Before week 1 you should be able to:

- Write basic Python (variables, functions, lists/dicts, `if`/`for`, installing packages with `pip`)
- Use a terminal (run commands, change directories)
- Read and write simple JSON

You do **not** need prior experience with Git, Docker, LLMs, LangChain, or Streamlit.
Every one of those is taught in this program (see [Section 3](#3-tech-stack-primer)).

### 1.4 Learning outcomes

By the end of the program you will be able to:

1. Set up and run a Python project with a virtual environment, and work with Git branches and pull requests.
2. Explain how an LLM agent works: prompt → tool call → observation → final answer.
3. Write your own LangChain tools, with error handling and unit tests.
4. Build and run a small multi-service stack with Docker Compose.
5. Give an LLM agent **read-only** access to live containers (ps / logs / stats / inspect) for diagnosis.
6. Add **controlled write operations** with allowlists, human confirmation, and audit logging.
7. Produce a structured investigation report and present your work.

### 1.5 The final product

A local web application where a student can:

```
1. Ask a question like "payment-api is down — why?"
2. Watch the agent inspect Docker containers, read logs, check metrics and connectivity
3. Read a structured root-cause analysis
4. Ask the agent to restart a failing service → a confirmation button appears →
   the restart is executed → the action is recorded in an audit log
5. Generate a Markdown failure report
```

---

## 2. Starting Point: The Existing Project

### 2.1 Repository tour

| Path | What it does |
|------|--------------|
| `app.py` | Streamlit chat page. Sends your question to the agent, shows the answer, the tool-call trace, and a "Generate failure report" button that writes `output/report.md`. |
| `agent/llm.py` | Loads `config/llm.yaml` and builds a `ChatOpenAI` client pointed at the local Ollama server. |
| `agent/prompt.py` | The system prompt: tells the agent *how* to answer (6-part structure, must use real tool data, must call `check_connectivity` on network errors). |
| `agent/ops_agent.py` | Assembles the 5 tools and the LLM into a LangChain `AgentExecutor`. |
| `agent/report_chain.py` | Renders the Q&A + tool call steps into a Markdown failure report. |
| `tools/*.py` | Five LangChain tools (`@tool`), all reading mock data from `data/`. |
| `data/*.json` | Mock data: services, metrics, alarms, network connectivity. |
| `data/logs/*.log` | Mock application logs (payment-api, nginx, mysql, network, system). |
| `config/llm.yaml` | LLM configuration (provider, base URL, model name, temperature). |
| `requirements.txt` | Python dependencies. |
| `output/report.md` | An example of a generated report. |
| `evaluation/` | **Your non-code deliverables go here** — notes, demo transcripts, screenshots, report copies, slides (see [Section 2.4](#24-where-to-put-your-deliverables-the-evaluation-folder)). |
| `docs/internship-weekly-plan.xlsx` | Weekly plan and grading rubric spreadsheet (derived from this README). |

The five existing tools:

| Tool | File | Input | Reads |
|------|------|-------|-------|
| `check_service` | `tools/check_service.py` | service name | `data/services.json` |
| `search_log` | `tools/search_log.py` | keyword | `data/logs/*.log` |
| `query_metrics` | `tools/query_metrics.py` | service name | `data/metrics.json` |
| `query_alarm` | `tools/query_alarm.py` | service name | `data/alarms.json` |
| `check_connectivity` | `tools/check_connectivity.py` | IP or IP:port | `data/connectivity.json` |

### 2.2 The built-in failure scenario

The mock data describes one incident. The main facts:

- **`payment-api`** (host `10.10.1.21`, port `18080`) is **down**
- Its last error is **`database connection timeout`**
- `mysql` (host `10.10.1.30`, port `3306`) is running, but its **connection pool is exhausted (200/200)**
- There is a P1 alarm `payment-api unavailable` affecting `order-api` and `nginx`
- Connectivity check to `10.10.1.21:18080` reports **port closed** (ping succeeds, port 18080 closed)
- `nginx` shows a high 5xx rate and upstream failures

A good agent investigation should chain these clues together:
`check_service` → `query_alarm` → `query_metrics` → `search_log` → `check_connectivity`
and conclude that `payment-api` is down with its port closed while the database connection is failing.

You will rebuild this same scenario with **real Docker containers** in week 5–6.

### 2.3 How to run it

**Prerequisites:** Python 3.10+ (3.12 recommended), Git, [Ollama](https://ollama.com).

```bash
# 1. Clone the repository
git clone <repository-url>
cd <repository-name>

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows (PowerShell)

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download the LLM model configured in config/llm.yaml
ollama pull qwen3.5:0.8b

# 5. Start the app
streamlit run app.py
```

Then open the URL Streamlit prints (usually `http://localhost:8501`) and ask:

> **"payment-api is down, please analyze the cause."**

In the app you will see:

- the agent's answer (structured as Failure Summary / Tools Used / Key Evidence / Likely Root Cause / Recommended Actions / Follow-up Checks)
- an expandable "View Agent Tool-Call Trace" panel showing every tool call and its output
- a "Generate Failure Report" button that writes the report to `output/report.md`

> **Tip:** if the answer looks poor, check whether the model actually called tools. Small models
> sometimes ignore tool calls. See [Section 7](#7-mentor-notes) for model recommendations.

### 2.4 Where to put your deliverables: the `evaluation/` folder

All **code** (app, tools, Docker files, tests) goes into the repository as usual and is delivered
through pull requests. **All non-code deliverables — notes, transcripts, screenshots, report copies,
slides — must be committed in the `evaluation/` folder** at the repository root, in the same PR as
that week's code. Use exactly the file names below; the mentor and the grading rubric refer to them.

```
evaluation/
├── week1-setup-notes.md         # Week 1: OS, versions, commands, problems & fixes
├── week1-app-screenshot.png     # Week 1: screenshot of the app answering the sample question
├── week2-architecture-notes.md  # Week 2: request flow in your own words
├── week3-prompt-experiments.md  # Week 3: the 3 prompt experiments and conclusions
├── week5-running-the-stack.md   # Week 5: how to start/stop the Docker stack
├── week6-diagnosis.md           # Week 6: live diagnosis demo transcript
├── week7-remediation.md         # Week 7: fault → confirmation → restart demo transcript
├── week8-project-readme.md      # Week 8: final project documentation
├── week8-report.md              # Week 8: copy of the report generated in the final demo
└── week8-presentation.pdf       # Week 8: slides
```

- Runtime outputs produced by the app itself (the generated `output/report.md` and the write-action
  log `output/audit.log`) stay in `output/`. For submission, copy the demo report to
  `evaluation/week8-report.md`.
- A weekly PR includes both this week's code changes and this week's `evaluation/` files.

---

## 3. Tech Stack Primer

Each subsection follows the same pattern:
**What it is → Why we use it → Key concepts → Minimal example → Learn more.**

### 3.1 Python (and the project basics)

**What it is.** A general-purpose programming language. This whole project is written in Python.

**Why we use it.** It is the most common language for AI/LLM work, and it is easy to read.

**Key concepts.**

- **Virtual environment (`venv`)** — an isolated folder of installed packages for this project only,
  so different projects don't break each other.
  Create it once with `python3 -m venv .venv`, then activate it before running anything.
- **`pip`** — Python's package installer. `pip install -r requirements.txt` installs everything on the list.
- **Modules and packages** — a `.py` file is a module; a folder of modules is a package
  (here: `agent/`, `tools/`). `from agent.llm import build_llm` imports one function.
- **Decorators** — a function that wraps another function. `@tool` above a function is a decorator:
  it turns a normal Python function into a LangChain **tool** the LLM can call.
- **Type hints** — `def search_log(keyword: str) -> str:` says the input is a string and the output is a string.
  LangChain reads these to build the tool schema the LLM sees.
- **JSON** — the data format used by everything in `data/`. `json.load(f)` reads a JSON file into Python dicts.
- **Exceptions** — `try: ... except FileNotFoundError: ...`. Notice every tool in `tools/` catches errors
  and returns an **error string** instead of crashing — because tools return text to the LLM.
- **`subprocess`** (used from week 6) — runs a shell command like `docker ps` from inside Python.

**Minimal example.**

```python
def greet(name: str) -> str:
    """Return a greeting for the given name."""
    return f"Hello, {name}!"

if __name__ == "__main__":
    print(greet("intern"))
```

**Learn more.** [Official Python tutorial](https://docs.python.org/3/tutorial/)

---

### 3.2 Git & GitHub

**What it is.** Git is a version control system: it records snapshots ("commits") of your files,
and lets many people work on the same project without stepping on each other.
GitHub is a website that hosts Git repositories.

**Why we use it.** You will submit weekly work as pull requests, and the mentor reviews your code.
You also get a full history of what you changed and why.

**Key concepts.**

- **Repository (repo)** — the project folder plus its entire history.
- **Commit** — a named snapshot of your changes, with a message.
- **Branch** — a separate line of work. You create a branch for each week's task and never commit
  directly to `main`.
- **Remote / `origin`** — the copy of the repo on GitHub.
- **Pull request (PR)** — a request to merge your branch into `main`. The mentor reviews and comments on it.

**Typical weekly workflow.**

```bash
# Start every week from an up-to-date main
git checkout main
git pull origin main

# Create a branch for this week
git checkout -b week3-prompt-experiments

# ... make changes ...

git status                          # see what changed
git add agent/prompt.py notes.md    # stage files you want to commit
git commit -m "Improve system prompt and add experiment notes"
git push -u origin week3-prompt-experiments
# Then open a Pull Request on GitHub
```

**Good commit messages** are short and describe *why*, not just *what*:
`Add inventory-api to mock services` is better than `update`.

**Learn more.** [Pro Git book (free)](https://git-scm.com/book/en/v2) — chapters 1–3 are enough to start.

---

### 3.3 LLMs, Ollama, and tool calling

**What it is.** A **Large Language Model (LLM)** is a model that predicts text. You send it a
conversation (a **prompt**) and it returns the next part of the text.
**Ollama** runs LLMs locally on your laptop and exposes an HTTP API.

**Why we use it.** It powers the "brain" of the agent: it reads your question, decides which tools
to call, and writes the analysis. Running it locally means no API key, no cost, and it works offline.

**Key concepts.**

- **Model** — the trained network, e.g. `qwen3.5:0.8b` (in `config/llm.yaml`). Bigger models follow
  instructions better but need more RAM and are slower.
- **Prompt** — the text you send to the model. The project's prompt has 3 parts:
  - **system message** — permanent instructions (`agent/prompt.py`)
  - **user message** — the human's question
  - **agent scratchpad** — a placeholder where the tool-call history is inserted
- **Tokens** — the small chunks of text the model reads and writes. Input + output length is limited.
- **Temperature** — randomness of the output (0 = very deterministic, 1 = creative). Currently `0.6`.
- **Tool calling (function calling)** — the model doesn't just reply with text; it can say
  *"please run `check_service` with `{"service_name": "payment-api"}`"*.
  It does not run the tool itself — the framework runs it and sends the result back.
- **Agent loop** — repeat until the model gives a final answer:

  ```
  question → LLM decides a tool → tool runs → observation
           → LLM decides next tool (or answers) → ... → final answer
  ```

- **Ollama** — `ollama pull <model>` downloads a model; `ollama list` shows installed models.
  The Ollama server provides an **OpenAI-compatible API** at `http://localhost:11434/v1`,
  which is why the code can use `ChatOpenAI` with a custom `base_url`.

**Minimal example (calling a local model from Python).**

```python
import requests

resp = requests.post(
    "http://localhost:11434/api/generate",
    json={"model": "qwen3.5:0.8b", "prompt": "What is Docker?", "stream": False},
)
print(resp.json()["response"])
```

**Learn more.**
[Ollama docs](https://github.com/ollama/ollama/tree/main/docs) ·
[OpenAI-compatible API in Ollama](https://ollama.com/blog/openai-compatibility) ·
[Tool calling concept](https://python.langchain.com/docs/concepts/tool_calling/)

---

### 3.4 LangChain

**What it is.** A Python framework for building applications with LLMs. It provides building blocks:
prompt templates, chat model wrappers, tools, and agent executors.

**Why we use it.** It handles the tedious parts of the agent loop — calling the LLM, parsing tool calls,
executing tools, feeding observations back — so we can focus on our tools and prompt.

**Key concepts (all used in this repo).**

| Concept | Where in the repo | What it does |
|---------|-------------------|--------------|
| `ChatOpenAI` | `agent/llm.py` | Wraps the Ollama OpenAI-compatible endpoint as a chat model |
| `ChatPromptTemplate` | `agent/ops_agent.py` | Defines the system / human / scratchpad message structure |
| `@tool` | `tools/*.py` | Turns a Python function into a tool. **The docstring becomes the tool description the LLM reads.** |
| `create_tool_calling_agent` | `agent/ops_agent.py` | Combines LLM + prompt + tools into an agent |
| `AgentExecutor` | `agent/ops_agent.py` | Runs the agent loop. `return_intermediate_steps=True` gives us the list of `(action, observation)` pairs shown in the UI |
| `invoke({"input": ...})` | `app.py` | Runs one full agent loop; returns `{"output": ..., "intermediate_steps": [...]}` |

**Important: the docstring is the API.** When you write a new tool, the LLM only sees the function name,
its parameter types, and its **docstring**. Clear descriptions of *what* it does, *what* the input looks like,
and *when* to use it directly improve the agent's behavior.

**Minimal example.**

```python
from langchain_core.tools import tool

@tool
def add(a: int, b: int) -> str:
    """Add two numbers. Input: two integers."""
    return str(a + b)
```

**Learn more.**
[LangChain Python docs](https://python.langchain.com/docs/) ·
[Custom tools](https://python.langchain.com/docs/how_to/custom_tools/)

---

### 3.5 Streamlit

**What it is.** A Python library that turns a script into a web app. You never write HTML or JavaScript.

**Why we use it.** It gives us a chat UI (`st.chat_input`, `st.chat_message`), an expandable
tool-call panel (`st.expander`), and a JSON viewer (`st.json`) with very little code.

**Key concepts.**

- **Script rerun model** — every time the user interacts (sends a message, clicks a button),
  Streamlit **re-runs the whole script top to bottom**.
- **`st.session_state`** — a dict that survives reruns. The app stores `messages`, `last_answer`,
  `last_steps` there, otherwise the chat history would disappear on every rerun.
- **`st.chat_input`** — the text box at the bottom. It returns the text **only once**, on the rerun
  where it was submitted; afterwards its value is `None`. That is why `app.py` saves `last_prompt`
  into `session_state` (see the comment at `app.py:85-89`).
- **Layout** — `st.markdown`, `st.spinner`, `st.error`, `st.expander`, `st.columns`.

**Learn more.** [Streamlit docs](https://docs.streamlit.io/)

---

### 3.6 Docker

**What it is.** Docker runs applications in **containers** — isolated, lightweight processes that
carry their own filesystem and dependencies. Inside a container, a program thinks it is on its own computer.

**Why we use it.** In the existing project, all services are fake JSON files. With Docker we can run
*real* services (web APIs, a database) on the laptop, stop them, break them, and let the agent
diagnose the real thing — with no virtual machines or cloud.

**Key concepts.**

- **Image** — a read-only template (like a program installer). Built from a `Dockerfile`.
- **Container** — a running instance of an image. `docker ps` lists running containers, `docker ps -a`
  includes stopped ones.
- **Dockerfile** — a small text file describing how to build an image: base image, copy files, run command.
- **Docker Compose** — a `docker-compose.yml` file that defines multiple containers ("services") on a
  shared private network and starts them together with `docker compose up -d`.
- **Port mapping** — `"18080:18080"` means *host port 18080 → container port 18080*, so you can reach
  the service from your browser.
- **Container name** — each compose service gets a name we can refer to (`docker logs ops-payment-api`).
- **Docker CLI (read-only)** — the commands the agent will use in week 6:

  | Command | Shows |
  |---------|-------|
  | `docker ps -a` | all containers: status, ports, names |
  | `docker logs --tail 100 <name>` | recent log lines |
  | `docker stats --no-stream <name>` | live CPU / memory usage (one snapshot) |
  | `docker inspect <name>` | full container configuration and state |

- **Docker Desktop** — the app you install on macOS / Windows to get the `docker` command.

**Minimal example.**

```bash
# Run a one-off container and remove it afterwards
docker run --rm hello-world

# Show running containers
docker ps

# Stop a container
docker stop ops-payment-api
```

**Learn more.**
[Docker Get Started](https://docs.docker.com/get-started/) ·
[Docker Compose](https://docs.docker.com/compose/)

---

### 3.7 How everything fits together

```
  +-----------------------------+
  |  Browser (Student)          |
  +-------------+---------------+
                | question
                v
  +-----------------------------+
  |  app.py  (Streamlit)        |
  |  chat UI + session_state    |
  +-------------+---------------+
                | agent.invoke({"input": ...})
                v
  +-----------------------------+        HTTP (OpenAI-compatible)
  |  AgentExecutor              | <---------------------------------+
  |  agent/ops_agent.py         |                                   |
  |  loop: LLM -> tool -> LLM   |                                   |
  +------+---------------+------+                                   |
         |               |                                          |
         | tool call     | observation (the tool's text result)        |
         v               |                                          |
  +------+---------------+------+                                   |
  |  tools/*.py  (@tool)        |                                   |
  |  check_service, search_log, |                                   |
  |  query_metrics, query_alarm,|                                   |
  |  check_connectivity         |                                   |
  +------+---------------+------+                                   |
         |               |                                          |
         v               v                                          |
  Week 1-4: data/*.json, log     Week 5-7: Docker containers        |
  files (mock)                                      |               |
                                                    | docker CLI     |
                                                    v               |
                                            +-------+-------+       |
                                            |  Ollama       | ------+
                                            |  local LLM    |
                                            +---------------+
         |
         v
  final {"output", "intermediate_steps"}
         |
         v
  app.py displays answer + tool trace
         |
         v  "Generate failure report" button
  agent/report_chain.py -> output/report.md
```

---

## 4. 8-Week Schedule

Every week follows the same structure: **Learning Goals → Topics → Tasks → Deliverable → Rubric**.
Each weekly rubric is scored out of **10 points** (see [Section 6](#6-assessment--grading) for how they add up).

---

### Week 1 — Environment Setup & First Run

**Learning goals**
- Get the existing application running on your own laptop.
- Learn the basic Git commands and the fork → clone workflow.

**Topics**
- Installing Git, Python, Ollama, and Ollama models
- Python virtual environments and `pip install -r requirements.txt`
- `git clone`, `git status`, `git add`, `git commit`, `git push`

**Tasks**
1. Create a GitHub account if needed and **fork** the project repository.
2. Clone your fork, create the venv, install dependencies, pull the model from `config/llm.yaml`.
3. Start the app with `streamlit run app.py`.
4. Ask: **"payment-api is down, please analyze the cause."**
   - Note: what did the agent answer? Which tools did it call, and in which order?
   - Click "Generate Failure Report" and open `output/report.md`.
5. Write `evaluation/week1-setup-notes.md`: OS, Python version, the commands you ran,
   every problem you hit and how you solved it.

**Deliverable**
- A pushed commit adding `evaluation/week1-setup-notes.md` to your fork.
- Screenshot of the app answering the payment-api question, saved as `evaluation/week1-app-screenshot.png`.

**Rubric (10 points)**
- [ ] App runs locally and answers the sample question — **4 pts**
- [ ] `evaluation/week1-setup-notes.md` covers exact commands, versions, and troubleshooting — **3 pts**
- [ ] At least one clean commit pushed to the fork — **2 pts**
- [ ] You can explain in one sentence what happened in the app (agent + tools) — **1 pt**

---

### Week 2 — Reading the Codebase & Your First Contribution

**Learning goals**
- Trace one request end-to-end through the code.
- Make a small change using the branch → commit → pull request workflow.

**Topics**
- The call chain: `app.py` → `agent/ops_agent.py` → `agent/llm.py` / `agent/prompt.py` → `tools/*.py` → `data/*.json`
- How `AgentExecutor` returns `output` and `intermediate_steps`
- Git branches and pull requests

**Tasks**
1. Read `app.py`, `agent/ops_agent.py`, `agent/llm.py`, and two tools (`tools/check_service.py`,
   `tools/search_log.py`). Write `evaluation/week2-architecture-notes.md` explaining the flow in your own words
   (a diagram is welcome, text is fine).
2. Create branch `week2-add-service`.
3. Add a new service **`inventory-api`** to `data/services.json`
   (e.g. status `running`, port `18083`, host `10.10.1.24`).
4. Run the app and ask about `inventory-api` — confirm the agent can query it.
5. Commit, push, open a Pull Request to `main` on your fork.

**Deliverable**
- Pull request with `evaluation/week2-architecture-notes.md` + the `services.json` change.

**Rubric (10 points)**
- [ ] `evaluation/week2-architecture-notes.md` correctly describes the full request flow — **4 pts**
- [ ] `inventory-api` added with a valid JSON structure (app does not crash) — **3 pts**
- [ ] Agent correctly reports the new service's status in the app — **2 pts**
- [ ] Work submitted via a PR from a branch (not committed directly to `main`) — **1 pt**

---

### Week 3 — LLMs & Prompt Engineering

**Learning goals**
- Understand what the system prompt does and how it changes agent behavior.
- Run simple experiments on the local model.

**Topics**
- System prompt design; message roles (system / human / scratchpad)
- Temperature in `config/llm.yaml`
- Tool-calling behavior of small models (when they follow instructions vs. ignore them)

**Tasks**
1. Read `agent/prompt.py` and `agent/llm.py`.
2. Run **at least 3 experiments** on a branch `week3-prompt`:
   - Remove the "must use real tool data" rule → what changes?
   - Set `temperature: 0` in `config/llm.yaml` → ask the same question twice: is the answer stable?
   - Add a rule that forces the agent to call `check_service` first → does it comply?
3. Write `evaluation/week3-prompt-experiments.md`: for each experiment — what you changed, the question you asked,
   what you observed, and your conclusion.
4. Keep the prompt version you think works best.

**Deliverable**
- PR with the improved `agent/prompt.py` and `evaluation/week3-prompt-experiments.md`.

**Rubric (10 points)**
- [ ] Three experiments executed and documented with real observations — **4 pts**
- [ ] At least one improvement to the system prompt is justified by evidence — **3 pts**
- [ ] `evaluation/week3-prompt-experiments.md` explains *why* the change caused the effect — **2 pts**
- [ ] Changes submitted as a PR — **1 pt**

---

### Week 4 — Building Your Own Tool + Unit Tests

**Learning goals**
- Write a LangChain tool from scratch.
- Write unit tests for it with `pytest`.

**Topics**
- `@tool` decorator, type hints, docstring as the tool description
- Registering a tool in `agent/ops_agent.py` (the `tools` list)
- Error handling style used by the existing tools (return an error **string**, never raise)
- `pytest`: `assert`, test functions named `test_*`

**Tasks**
1. Choose **one** enhancement and implement it on branch `week4-tool`:
   - **Option A** — upgrade `search_log`: add an optional `level` parameter (e.g. `ERROR`, `WARN`)
     that filters log lines by severity. Keep `search_log(keyword="timeout")` still working.
   - **Option B** — new tool `query_metrics_threshold(service_name, metric, threshold)` that returns
     whether a metric exceeds a threshold (e.g. `error_rate` > 10%).
2. Write `tests/test_tools.py` with at least **3 tests** (normal case, missing service/keyword,
   bad input) and run `pytest` until all pass. Add `pytest` to `requirements.txt` if it's missing.

**Deliverable**
- PR with the new/extended tool, its registration in `ops_agent.py`, and passing tests.

**Rubric (10 points)**
- [ ] Tool works and is callable by the agent in the app — **3 pts**
- [ ] Docstring clearly describes input, output, and when to use the tool — **2 pts**
- [ ] At least 3 meaningful tests, all passing — **3 pts**
- [ ] Error handling matches the existing tools (returns a message, never crashes) — **2 pts**

---

### Week 5 — Docker Fundamentals & Containerizing the Mock Services

**Learning goals**
- Explain images, containers, Dockerfiles, and Docker Compose.
- Turn the mock services into a real, local, multi-container stack.

**Topics**
- Docker Desktop installation
- Writing a `Dockerfile`
- `docker-compose.yml`: services, ports, `depends_on`, `healthcheck`, `restart`
- `docker compose up -d`, `down`, `logs`, `ps`

**Tasks**
1. Install Docker Desktop and verify with `docker run --rm hello-world`.
2. Create the `docker/` folder (see [Section 5.1](#51-service-stack) for the target layout):
   - `services/payment-api/` — a tiny Python HTTP service that:
     - exposes `/health` (returns `{"status": "ok"}`) and `/api/v1/payment/status`
     - on startup **tries to connect to `mysql:3306`**; if it cannot connect, logs
       `database connection timeout` and returns HTTP 500
   - `services/order-api/` — same tiny service, no database dependency
   - optional: `services/user-api/`
   - `nginx/nginx.conf` — reverse proxy sending `/payment/` to payment-api and `/order/` to order-api
   - `docker-compose.yml` — services `nginx`, `payment-api`, `order-api`, `mysql`, `redis`
3. `docker compose up -d` and verify:
   - `curl localhost:18080/health` → ok
   - `curl localhost:8080/payment/health` → ok through nginx
   - `docker compose down` stops everything cleanly

**Deliverable**
- PR with the `Dockerfile`s, `docker-compose.yml`, and `evaluation/week5-running-the-stack.md` with the "Running the stack" instructions.

**Rubric (10 points)**
- [ ] `docker compose up -d` starts the whole stack with no errors — **3 pts**
- [ ] `payment-api` `/health` responds directly and through nginx — **2 pts**
- [ ] Stopping the database container makes payment-api log a database connection error — **3 pts**
- [ ] `evaluation/week5-running-the-stack.md` explains how to start/stop the stack in a few commands — **2 pts**

---

### Week 6 — Read-Only Docker Tools: Live Diagnosis

**Learning goals**
- Give the agent read-only visibility into real containers.
- Reproduce the payment-api incident with Docker and let the agent diagnose it.

**Topics**
- Running `docker` from Python with `subprocess.run` (list arguments, no `shell=True`, always a timeout)
- Replacing mock tools with container-backed tools (see the mapping table in [Section 5.2](#52-data-source-mapping))
- Why read-only comes first: an agent cannot break anything, so we can let it explore freely

**Tasks**
1. Create `tools/docker_tools.py` with these **read-only** tools (details in [Section 5.3](#53-new-tools)):
   - `list_containers()` → `docker ps -a --format ...`
   - `check_service(service_name)` → container state + `curl`-like HTTP health probe
   - `search_log(service_name, keyword, tail=100)` → `docker logs --tail <n> <container>` + keyword filter
   - `query_metrics(service_name)` → `docker stats --no-stream`
   - `check_connectivity(host, port)` → TCP `socket.create_connection` probe to `localhost:<port>`
2. Register the Docker versions in `agent/ops_agent.py`. Keep the mock tools available
   (e.g. a flag `USE_DOCKER=true` in config, or simply keep the old files but stop registering them).
3. Inject a fault: `docker compose stop mysql` (or `docker compose stop payment-api`).
4. Ask the agent "payment-api is down, please analyze the cause." It must produce an evidence-based
   diagnosis using at least 3 tools.
5. Reset the fault with `docker compose up -d`.

**Deliverable**
- PR with `tools/docker_tools.py`, updated `agent/ops_agent.py`, and `evaluation/week6-diagnosis.md`
  containing the question, the tool calls, and the agent's answer.

**Rubric (10 points)**
- [ ] All four read-only capabilities work as tools (`list_containers`, service status, logs, metrics) — **4 pts**
- [ ] Agent diagnoses the injected fault using ≥ 3 different tools — **2 pts**
- [ ] `subprocess` calls use list arguments, `shell=False` behavior, and a timeout — **2 pts**
- [ ] Tool docstrings are clear enough for the LLM to choose tools correctly — **2 pts**

---

### Week 7 — Guardrails & Controlled Write Operations

**Learning goals**
- Allow the agent to perform **one** write action safely.
- Understand the risk of giving an LLM power to change systems, and how guardrails reduce it.

**Topics**
- **Allowlist**: the agent may only restart containers in a fixed dictionary of known services
- **Human-in-the-loop confirmation**: the agent proposes, the human confirms, then we execute
- **Audit log**: every write action is recorded
- Prompt rules: the agent must not claim to have fixed something without a successful tool result

**Tasks**
1. Add ONE write tool in `tools/docker_tools.py`:
   - `restart_service(service_name)` → `docker restart <container>` for allowlisted services only.
   - If `service_name` is not in the allowlist, return a clear refusal message (no shell call).
2. **Do not register** the write tool directly for autonomous use. Instead implement the confirmation flow:
   - The agent proposes a remediation action (e.g. returns a marker in its answer, or a separate
     "suggested action" tool that only records the proposal)
   - `app.py` shows a **"Confirm restart: payment-api"** button
   - Only when the button is clicked, call `restart_service("payment-api")`
   - After execution, show the result and write an entry to `output/audit.log`
3. The audit entry must contain: timestamp, user question, action, target, whether it was confirmed,
   and the result.
4. Add rules to `agent/prompt.py`: the agent must request the confirmation flow for write actions,
   and must only report success if the tool returned success.
5. Demo: fault inject (`docker compose stop payment-api`) → ask → agent explains and proposes restart
   → click confirm → container restarts → agent/UI confirms the service is healthy again.

**Deliverable**
- PR with the restart tool, the confirmation UI, the audit log entry, and `evaluation/week7-remediation.md`
  containing the full interaction transcript.

**Rubric (10 points)**
- [ ] Non-allowlisted service names are rejected without running any command — **3 pts**
- [ ] Write action only executes after explicit human confirmation in the UI — **3 pts**
- [ ] Audit log written with all required fields — **2 pts**
- [ ] Demo transcript shows fault → proposal → confirmation → restart → healthy — **2 pts**

---

### Week 8 — Final Demo, Report & Presentation

**Learning goals**
- Integrate everything into one clean, repeatable demonstration.
- Communicate your work.

**Topics**
- Project documentation as a user manual (`evaluation/week8-project-readme.md`); reproducible demos
- Extending the failure report with Docker evidence
- Presentation skills: problem → solution → demo → lessons learned

**Tasks**
1. Integrate the report: "Generate failure report" should include the tool-call evidence
   (container states, log excerpts, metrics) and the remediation result if one happened.
2. Write the final project documentation in `evaluation/week8-project-readme.md`: what the project does, how to set up, how to run, the demo scenario, the safety rules, and a short architecture diagram.
3. Prepare and run the **final demo**:
   - `docker compose up -d`
   - select a fault scenario from `scripts/inject_fault.sh` (see [Section 5.5](#55-fault-injection))
   - run the agent investigation → diagnosis → confirmed restart → report
   - copy the generated `output/report.md` to `evaluation/week8-report.md`
4. Deliver a **10-minute presentation**; save the slides as `evaluation/week8-presentation.pdf`.

**Stretch goals (optional, for bonus points)**
- `docker compose` service restart via compose instead of docker CLI
- A `query_alarm` tool that derives alarms from container state + thresholds
- Persist conversation history to a file
- More fault types: `docker pause`, CPU stress via `docker run stress`, a crash-looping container

**Deliverable**
- Final PR with the integrated report, `evaluation/week8-project-readme.md`, `evaluation/week8-report.md` (copy of the demo report), and `evaluation/week8-presentation.pdf` (slides).

**Rubric (10 points + up to 3 bonus)**
- [ ] End-to-end demo works in one pass without manual fixes — **4 pts**
- [ ] Report contains evidence from Docker tools — **2 pts**
- [ ] `evaluation/week8-project-readme.md` lets another person run the project from scratch — **2 pts**
- [ ] Presentation explains the architecture, safety design, and lessons learned — **2 pts**
- [ ] Stretch goal(s) implemented and working — **up to 3 bonus pts**

---

## 5. Docker Extension Design

This section is the technical reference for weeks 5–8.

### 5.1 Service stack

Target layout for the new files:

```
docker/
├── docker-compose.yml
├── nginx/
│   └── nginx.conf
└── services/
    ├── payment-api/
    │   ├── Dockerfile
    │   └── app.py
    ├── order-api/
    │   ├── Dockerfile
    │   └── app.py
    └── user-api/          # optional
        ├── Dockerfile
        └── app.py
```

Compose services (run from the `docker/` directory):

| Compose service | Container name | Image / build | Host port → container port | Role | Simulated fault |
|-----------------|----------------|---------------|----------------------------|------|-----------------|
| `nginx` | `ops-nginx` | `nginx:alpine` | `8080 → 80` | Reverse proxy (front door) | stopped → 502 from browser |
| `payment-api` | `ops-payment-api` | build `./services/payment-api` | `18080 → 18080` | Critical payment service | cannot reach mysql → `database connection timeout`, HTTP 500 |
| `order-api` | `ops-order-api` | build `./services/order-api` | `18081 → 18081` | Healthy reference service | — |
| `mysql` | `ops-mysql` | `mysql:8.4` (or `mariadb`) | `3306 → 3306` | Database dependency | stopped → payment-api fails |
| `redis` | `ops-redis` | `redis:7-alpine` | `6379 → 6379` | Cache | optional |

Keep the service code minimal: a ~40-line Python file using the standard library `http.server` is
enough — no extra frameworks needed. The important part is **observable behavior**:
startup logs, request logs, a `/health` endpoint, and clear error messages in logs.

> **Note:** container names are deterministic because compose sets `container_name:` explicitly.
> All tools address containers by these names from a fixed mapping:

```python
CONTAINERS = {
    "payment-api": "ops-payment-api",
    "order-api":   "ops-order-api",
    "user-api":    "ops-user-api",   # optional
    "mysql":       "ops-mysql",
    "redis":       "ops-redis",
    "nginx":       "ops-nginx",
}
```

### 5.2 Data source mapping

Old mock tools vs. new Docker-backed tools:

| Old mock source | Docker-backed source | New tool |
|-----------------|----------------------|----------|
| `data/services.json` | `docker ps -a` + HTTP `/health` | `check_service` / `list_containers` |
| `data/logs/*.log` | `docker logs --tail N <container>` | `search_log` |
| `data/metrics.json` | `docker stats --no-stream` | `query_metrics` |
| `data/alarms.json` | keep as a small JSON rule file (optional: derive from container state) | `query_alarm` (unchanged or rule-based) |
| `data/connectivity.json` | real TCP socket probe (`socket.create_connection`) to `localhost:<port>` | `check_connectivity` |

The two environments (mock JSON vs. Docker) map to the same incident story:
`payment-api` down + `database connection timeout` + port `18080` closed.

### 5.3 New tools

**Read-only (Week 6)**

| Tool | Signature | Implementation | Access |
|------|-----------|----------------|--------|
| `list_containers` | `list_containers() -> str` | `docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"` | read |
| `check_service` | `check_service(service_name: str) -> str` | lookup name in `CONTAINERS`; `docker inspect --format ...` + HTTP GET `localhost:<port>/health` | read |
| `search_log` | `search_log(service_name: str, keyword: str, tail: int = 100) -> str` | `docker logs --tail <tail> <container>` then filter lines containing keyword | read |
| `query_metrics` | `query_metrics(service_name: str) -> str` | `docker stats --no-stream --format ... <container>` | read |
| `check_connectivity` | `check_connectivity(host: str, port: int) -> str` | `socket.create_connection((host, port), timeout=2)`; report open/closed | read |

**Write (Week 7)**

| Tool | Signature | Implementation | Access |
|------|-----------|----------------|--------|
| `restart_service` | `restart_service(service_name: str) -> str` | allowlist check → `docker restart <container>`; not registered as an autonomous tool — called by `app.py` after human confirmation | write (gated) |

Implementation rules for every tool:

```python
import subprocess

result = subprocess.run(
    ["docker", "ps", "-a", "--format", "{{.Names}}\t{{.Status}}"],
    capture_output=True,
    text=True,
    timeout=10,        # never let a tool hang the agent
)
```

- Use **list arguments** — never build a command string and never use `shell=True`.
- Validate/translate `service_name` through the `CONTAINERS` dict **before** calling docker;
  unknown names return a plain error string.
- Always set a `timeout`.
- Return readable text to the LLM; catch exceptions and return an error string
  (same style as the existing tools in `tools/`).
- Cap output length (e.g. first 20 log lines, like the existing `search_log` does) so the LLM
  context stays small.

### 5.4 Safety boundaries

These rules are part of the graded requirements (Week 7 rubric):

1. **Read-only by default.** Every diagnostic tool is read-only. The agent cannot stop, delete, or exec.
2. **No arbitrary commands.** The agent never passes raw command strings to docker; tool arguments are
   only service names from the allowlist. `docker exec`, `docker rm`, `docker stop`, `docker compose`
   are **not** exposed as agent tools.
3. **One write action, allowlisted.** Only `restart` is allowed, and only for the services in
   `CONTAINERS` (or a smaller `WRITABLE_SERVICES` subset).
4. **Human confirmation.** No write action runs without the user clicking a confirm button in the UI.
   The agent only *proposes*; the UI *executes*.
5. **Audit trail.** Every write attempt (confirmed or refused) is appended to `output/audit.log`:
   timestamp, user question, action, target, confirmed (true/false), result.
6. **Honest reporting.** Prompt rules require the agent to report success only when the tool
   actually returned success.
7. **Local only.** The Docker stack is only for the student's laptop; no real servers, no real data.

### 5.5 Fault injection

Add a small helper script `scripts/inject_fault.sh` with a few scenarios so demos are repeatable:

| Scenario | Command | Expected symptom |
|----------|---------|------------------|
| `stop-payment` | `docker compose stop payment-api` | `payment-api` container exited, port 18080 closed, nginx returns 502 |
| `stop-mysql` | `docker compose stop mysql` | `payment-api` logs `database connection timeout`, HTTP 500 on `/health` |
| `stop-nginx` | `docker compose stop nginx` | front door unreachable |
| `slow-redis` (optional) | `docker pause redis` | redis container "paused" in `docker ps` |

Reset everything with `docker compose up -d` (compose restarts stopped containers).

The fault-injection script is a **mentor/demo tool**, not an agent tool — students run it before
testing the agent.

---

## 6. Assessment & Grading

### 6.1 Per-week rubrics

- Every week has a 10-point rubric listed in its section above.
- A rubric box is checked **only if** the student's PR and demo demonstrate it.
- Weekly scores are averaged to a percentage (8 weeks × 10 points = 80 points total; bonus points
  from Week 8 stretch goals are added on top).

### 6.2 Final grade weights

| Component | Weight |
|-----------|--------|
| Weekly deliverables (rubrics, weeks 1–8) | 50% |
| Final demo, report, and presentation | 30% |
| Code quality, tests, and safety practices | 10% |
| Documentation and learning notes | 10% |

### 6.3 How evidence is collected

- **Pull requests**: every week's work lands as a PR; the mentor reviews before grading.
- **The `evaluation/` folder**: all non-code deliverables (notes, demo transcripts, screenshots,
  report copies, slides) are committed there using the fixed names listed in
  [Section 2.4](#24-where-to-put-your-deliverables-the-evaluation-folder).
- **Demo transcripts** (`evaluation/week6-diagnosis.md`, `evaluation/week7-remediation.md`,
  Week 8 demo): what was actually run — questions, tool calls, answers.
- **Git history**: commit per meaningful change, on a branch, with a clear message.
- Screenshots or short screen recordings are acceptable for the final demo.

---

## 7. Mentor Notes

Practical things mentors should know before and during the program:

### 7.1 Model choice

- The repo's `config/llm.yaml` currently uses **`qwen3.5:0.8b`** — a very small model.
  It can produce answers, but its **tool-calling reliability is limited**: it may skip tools,
  invent tool names, or loop.
- For the internship, strongly consider switching to a larger tool-calling-capable model, e.g.
  `qwen3:4b` (needs ~4 GB RAM) or `qwen3:8b` / `llama3.1:8b` on 16 GB+ laptops.
  The switch is just two edits: `ollama pull <model>` and `model:` in `config/llm.yaml`.
- If week 3 experiments fail because the 0.8b model ignores the prompt, that is a *learning point*,
  not a bug — but the later weeks (tool calling) become much more pleasant with a 4B+ model.

### 7.2 Code-level gotchas in the existing repo

- `agent/llm.py` passes `reasoning_effort="none"` to `ChatOpenAI`. If the installed
  `langchain-openai` version rejects this keyword, ask the student to remove the argument
  (it is not needed for Ollama).
- Streaming/reruns: `st.chat_input` returns the prompt once; `app.py` deliberately keeps the
  "generate report" button outside the `if prompt:` block and stores results in `st.session_state`.
  Week 2 students should be able to explain this after reading the comments at `app.py:85-89`.
- The agent can loop calling tools. Consider adding `max_iterations=5` to the `AgentExecutor`
  in `agent/ops_agent.py` when using small models.
- Tools return error **strings** rather than raising — keep that convention for docker tools too.

### 7.3 Environment & logistics

- **Pre-pull the model** before or at the start of week 1 — downloads can be slow on campus Wi-Fi.
- **Docker Desktop** is required on macOS/Windows (Windows needs WSL2). Check RAM first:
  8 GB is tight for a 4B model + 5 containers; 16 GB is comfortable.
- **Windows users**: use Git Bash or PowerShell; the compose and docker commands are identical,
  but `source .venv/bin/activate` becomes `.venv\Scripts\activate`.
- **subprocess safety review**: when reviewing week 6–7 PRs, check for `shell=True`, missing
  `timeout`, and unvalidated container names — these are the most common review comments.
- **Week cadence**: expect a PR from the student before each check-in; keep review turnaround
  under a day so the student is never blocked.
- **Selective auto-grading**: `tools/check_connectivity.py` already exposes
  `check_connectivity_json()` returning a structured dict (JSON with `conclusion` field), which can
  be reused if you want machine-checkable results for a "root cause conclusion" in demos.

### 7.4 Common student pitfalls

| Symptom | Likely cause | Hint to give |
|---------|--------------|--------------|
| Agent answers without calling tools | Small model, or tool docstring unclear | Strengthen prompt rule; check tool docstring wording |
| `docker: command not found` | Docker Desktop not installed/running | Install Docker Desktop, restart terminal |
| `port is already allocated` | An old container is still running | `docker compose down` then `up -d` |
| Agent can't reach `localhost:18080` | Service not started or wrong port mapping | `docker ps`, `curl localhost:18080/health` |
| Restart tool refuses valid service | Name not in allowlist / wrong container name | Check `CONTAINERS` mapping and `container_name:` in compose |
| JSON errors after editing `data/*.json` | Trailing comma / invalid JSON | Validate with `python -m json.tool data/services.json` |

---

## Appendix: Quick command reference

```bash
# App
streamlit run app.py

# Model
ollama list
ollama pull qwen3.5:0.8b

# Docker stack (from the docker/ directory)
docker compose up -d
docker compose ps
docker compose logs -f payment-api
docker compose stop mysql          # inject a fault
docker compose down                # stop everything

# Tests (from week 4 on)
pytest
```
