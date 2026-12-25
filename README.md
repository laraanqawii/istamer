# Istamer | استمرّ

Istamer helps Palestinian organizations assess disruptions and review rule-based alternatives. An authorized administrator decides whether to execute a plan. Use fictional data only and keep this demonstration on localhost.

## Set up the local demo

Run these PowerShell commands from the repository root with Python 3.10 or later. Skip the first command if you already have a virtual environment. On macOS or Linux use `.venv/bin/python` in place of the Windows interpreter path.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]" tzdata
```

The editable install provides Flask, Streamlit and the test dependencies. The timezone data package supplies Asia/Hebron rules on systems without an IANA timezone database.

## Start Flask and the scheduler

In the first terminal run the Flask server.

```powershell
.\.venv\Scripts\python.exe web_app.py
```

Open `http://127.0.0.1:5000`. In a second terminal at the same repository root, start one scheduler.

```powershell
.\.venv\Scripts\python.exe -m istamer.scheduler
```

Flask does not launch the scheduler. The separate scheduler runs an immediate cycle and polls every 60 real seconds. Add `--once` for a single cycle. Use Ctrl+C to stop each process.

Both processes default to `data/web-demo.sqlite3`. For a fresh scenario, set `$env:ISTAMER_DATABASE` to the same unused SQLite path under `data/` in both terminals before starting them. The scheduler's `--database` option overrides its path. Keep both processes on the same file.

**Time is simulated.** A01 can advance the clock within the demo day in Settings. Waiting for a scheduler tick does not advance business time. To observe a timeout, let the scheduler create a pending request during a shift, advance the simulated clock to its deadline and allow another cycle. The inbox needs JavaScript.

## Fictional sign-in accounts

| Account | Role | Access |
|---|---|---|
| A01 | Administrator | Review, approve and manage demo settings |
| L01 | Operations Team Leader | View own-team tasks and relevant plan impact |
| E01–E06 | Employees | Confirm personal availability and review assignments |

Use the shared local fixture password defined by the calls to `hash_password` in [the seed file](src/istamer/infrastructure/seed.py). Never use real credentials or employee information. The demo uses hashed passwords, signed sessions, POST CSRF checks and server-side authorization.

## Demonstration workflow

The initial fictional date is 14 January 2027 at 08:05. Shift, capacity and validity values are fixture inputs, not approved production defaults.

1. Sign in as A01; review the overview, Employees, Tasks and Disruptions pages. The initial fixture contains a verified assignee-specific disruption affecting K01–K04.
2. Open Continuity plans. Select K01 and K02, then Generate plan. K01 should suggest remote work for E01; K02 remains unresolved because no suitable confirmed replacement exists. Review the explanations.
3. Check the whole-version approval box and select Approve & Execute. The system revalidates and commits valid operational changes together. K02 is unchanged. The task itself is not marked completed by execution.
4. Inspect Tasks and Activity log. Sign out and sign in as E01. Review Approved changes and confirm your own availability. Open the header inbox separately to see the persisted notice and mark it read.
5. To exercise a new disruption, record an assignee-specific verified fictional obstacle from Disruptions, sign in as the affected employee to reconfirm, then return to A01 and generate/reassess a plan. Do not enter real circumstances or private information.
6. For a revalidation demonstration, select K03/K04 and generate a plan. Sign in as the recommended replacement, confirm UNAVAILABLE, return as A01 and approve the old version. Final validation should prevent invalid execution.
7. For reporting, advance the simulated clock in Settings, record actual fictional task completion in Tasks, and review Reports. The original deadline is never replaced in the primary metric. N/A means no eligible due tasks.
8. Sign in as L01 to see only team-scoped employees, tasks and proposal summaries; L01 cannot approve plans or manage organization settings.

## Run the checks

Run the regression suite from the repository root. The separate inbox test requires installed Google Chrome and the Playwright Python package. A skipped browser test provides no browser verification. The JavaScript syntax check requires Node.js.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tests/replay_acceptance.py
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m pytest -q tests/browser_inbox.py
node --check src/istamer/web/static/app.js
git diff --check
git diff --cached --check
git diff HEAD --check
```

The replay prints the scenario ID, archived baseline result and current result in that order. Its temporary SQLite files and traces are discarded. The automated suite and [scenario replay](tests/tests-001.md) are separate checks. See [saved verification evidence](EVIDENCE.md#software-verification) and [current status](STATUS.md) for results and pending manual review.

## Scope and fallback

Planning and reporting use a fictional single day. Production identity, deployment hardening, broader scheduling and stress testing remain outstanding. Notifications stay in SQLite. The separate Streamlit fallback uses `data/demo.sqlite3`, a fixed clock and no Flask inbox.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Lara reviews the frontend and Sewar reviews backend behavior. Both review Flask integration. See [architecture](docs/ARCHITECTURE.md), [implementation limits](docs/WEB_IMPLEMENTATION.md) and [project routing](CLAUDE.md).
