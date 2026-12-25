# Week 1 — Environment Setup & First Run

**Intern:** Mouad Nassif
**Branch:** `intern/nassif-mouad`
**Project:** `intnship2026`
**Date:** 2026-12-25

## 1. Environment

| Item             | Version / details            |
| ---------------- | ---------------------------- |
| Operating system | Windows 11                   |
| Terminal         | Git Bash (MINGW64)           |
| Git              | git version 2.52.0.windows.1 |
| Python           | Python 3.12.10               |
| pip              | pip 25.0.1                   |
| Ollama           | ollama version is 0.40.25    |
| Ollama model     | `qwen3.5:0.8b`             |

## 2. Repository workflow

I initially cloned the supervisor's original repository before creating my fork. After creating the fork, I corrected the workflow by cloning my fork into a separate local directory. In that fork-based working copy, `origin` points to my fork and `upstream` points to the supervisor's original repository.

Commands used:

```bash
git clone https://github.com/Hitsuj/intnship2026.git intnship2026-fork
cd intnship2026-fork
git switch intern/nassif-mouad
git remote add upstream https://github.com/rollinrock/intnship2026.git
git remote -v
```

Expected remote arrangement:

- `origin` → my GitHub fork (push my branch here).
- `upstream` → `https://github.com/rollinrock/intnship2026.git` (fetch updates from the original repository).

## 3. Setup commands

.

```bash
python --version
git --version
ollama --version
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The model configured by the project is `qwen3.5:0.8b`. I downloaded it with:

```bash
ollama pull qwen3.5:0.8b
ollama list
```

To start the application:

```bash
streamlit run app.py
```

## 4. First-run test

I opened the Streamlit application locally and submitted the required prompt:

> payment-api is down, please analyze the cause.

### Agent response

The agent identified a database connection timeout as the most likely cause of the `payment-api` outage. The service was reported as down, with an availability drop to 0% and a 95.3% error rate.

The investigation revealed that the database connection pool was exhausted, with all 50 available connections in use, and the circuit breaker was OPEN. Connectivity checks confirmed that the service port (`18080`) was closed, while the logs showed repeated database connection timeouts after 30 seconds.

The agent concluded that an upstream database connectivity or performance problem was likely responsible for the outage. It recommended investigating database performance, connection pool utilization, slow queries, and upstream database availability.

### Tools called and order

The execution trace showed the following six tool calls in this exact order:

1. `check_service` — Checked the status of `payment-api`. Returned that the service was down on host `10.10.1.21`, port `18080`, with a database connection timeout as the last error.
2. `query_metrics` — Retrieved performance metrics. Reported 91.2% CPU usage, 83.5% memory usage, 95.3% error rate, 3,200 ms latency, 50/50 active database connections, and an OPEN circuit breaker.
3. `check_connectivity` — Tested connectivity to `10.10.1.21:18080`. Ping succeeded, but the port status was `closed`.
4. `query_alarm` — Retrieved the active alarm for `payment-api`. Identified a firing P1 alarm reporting that service availability had dropped to 0%.
5. `search_log` — Searched logs using the keyword `timeout`. Found repeated database connection timeouts after 30 seconds, failed retries, upstream timeout errors, and a health-check failure after five consecutive timeouts.
6. `query_metrics` — Retrieved the performance metrics again. Confirmed the same critical metrics, including a 95.3% error rate, 50/50 active connections, and an OPEN circuit breaker.

### One-sentence explanation

The agent investigated the `payment-api` outage by calling `check_service`, `query_metrics`, `check_connectivity`, `query_alarm`, `search_log`, and `query_metrics` again, used the returned diagnostic information to identify persistent upstream database connection timeouts and an exhausted connection pool as the most likely cause, and summarized its findings with recommended investigation and monitoring actions.

## 5. Failure report

After the agent answered the prompt, I clicked **Generate Failure Report** in the application and opened `output/report.md`.

The generated report contained the following findings:

- **Main finding:** The `payment-api` service was unavailable due to persistent upstream database connection timeouts. The report identified database connectivity or performance issues as the most likely root cause, with the connection pool fully exhausted.
- **Supporting evidence:**
  - **Service status:** `payment-api` was down on host `10.10.1.21`, port `18080`, with a database connection timeout as the last error.
  - **Performance metrics:** CPU usage was 91.2%, memory usage was 83.5%, and the error rate was 95.3%.
  - **Connection pool:** All 50 available database connections were active (50/50), and the circuit breaker was OPEN.
  - **Connectivity:** Ping to `10.10.1.21` succeeded, but port `18080` was closed.
  - **Alarm:** A P1 alarm was firing, indicating that service availability had dropped to 0%.
  - **Application logs:** Multiple database connection timeouts occurred after 30 seconds, followed by failed retries and upstream timeout errors.
  - **Health check:** Five consecutive timeouts caused the health check to fail.
  - **Requests:** The application log recorded that 85 requests were abandoned due to timeouts.
- **Recommended actions:** Investigate upstream database availability and performance, review slow query logs and possible database locks, monitor connection pool utilization, and continue monitoring error rates and system resource usage.
- **Report file checked:** `output/report.md`

The generated report also documented all six tool calls, including the second `query_metrics` call, and provided a root cause analysis, recommended actions, and follow-up monitoring checks.

## 6. Problems encountered and resolutions

1. **Ollama was not installed at the beginning of setup.** I installed Ollama for Windows, confirmed that the CLI was available, and downloaded the model configured by the project (`qwen3.5:0.8b`).
2. **Git fork workflow was initially performed in the wrong order.** I first cloned the supervisor's original repository before creating my fork. I then created my fork, cloned that fork into a separate working directory, and configured the remotes so that `origin` points to my fork and `upstream` points to the supervisor's original repository.

## 7. Evidence

- Required screenshot: `evaluation/week1-app-screenshot.png`
- Second screenshot: `evaluation/week1-app-screenshot-extra.png`

The screenshot(s) show the application running and the response to the required `payment-api` prompt.

## 8. Submission

The Week 1 changes are committed and pushed to my fork on branch `intern/nassif-mouad`. The pull request targets the supervisor's `internship` branch.

Before submission, I verified the working tree and staged changes with:

```bash
git status
git diff --cached --stat
```

Commit message:

```text
Add Week 1 setup evaluation screenshots
```
