# Istamer | استمرّ

Business continuity for Palestinian organizations: identify operational disruptions, review safe rule-based alternatives, and keep human approval in control. This is a **fictional local demonstration**, not a production-ready system or a completed implementation of every acceptance criterion.

## Run the web application (Windows PowerShell)

Open the root folder containing `web_app.py` and `pyproject.toml`. If `.venv` already exists, reuse it. Otherwise create it with `python -m venv .venv`.

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe web_app.py
```

Open http://127.0.0.1:5000. Keep the terminal running; stop it with Ctrl+C. On macOS/Linux use `.venv/bin/python` instead. The interface uses Flask and Jinja, plain HTML, locally stored CSS, SVG icons and JavaScript (no CDN required at runtime). No API keys are needed. Flask must be installed before running; route tests must not remain skipped for final web verification.

The previous Streamlit entry point remains available:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

The Flask app uses its own `data/web-demo.sqlite3`; Streamlit uses `data/demo.sqlite3`. These files are created locally and Git-ignored. To reset a fictional scenario, stop the corresponding application, then delete **only its generated database** and restart. Never delete the source or `.git` directory. Never enter real employee information or deploy this demo publicly.

## Fictional sign-in accounts

| Account | Role |
|---|---|
| A01 | Administrator |
| L01 | Operations team leader |
| E01–E06 | Employees |

All fictional accounts use password `demo-only`. A newly created demo employee receives the same demo password. This is deliberately public, local-only demonstration data, never a production authentication design. Account passwords are hashed in SQLite. Web sessions use a process-local random signing secret by default, POST CSRF checks, server-side role checks and HTTP-only, SameSite cookies. Production identity, TLS, rate limiting and retention remain open.

## Demonstration workflow

The initial fictional date is 14 January 2027 at 08:05. Shift, capacity and validity values are fixture inputs, not approved production defaults.

1. Sign in as A01; review the overview, Employees, Tasks and Disruptions pages. The initial fixture contains a verified assignee-specific disruption affecting K01–K04.
2. Open Continuity plans. Select K01 and K02, then Generate plan. K01 should suggest remote work for E01; K02 remains unresolved because no suitable confirmed replacement exists. Review the explanations.
3. Check the whole-version approval box and select Approve & execute. The system revalidates and commits valid operational changes together. K02 is unchanged. The task itself is not marked completed by execution.
4. Inspect Tasks and Activity log. Sign out and sign in as E01. Review Approved changes and confirm your own availability. This change history is not notification delivery.
5. To exercise a new disruption, record an assignee-specific verified fictional obstacle from Disruptions, sign in as the affected employee to reconfirm, then return to A01 and generate/reassess a plan. Do not enter real circumstances or private information.
6. For a revalidation demonstration, select K03/K04 and generate a plan. Sign in as the recommended replacement, confirm UNAVAILABLE, return as A01 and approve the old version. Final validation should prevent invalid execution.
7. For reporting, advance the simulated clock in Settings, record actual fictional task completion in Tasks, and review Reports. The original deadline is never replaced in the primary metric. N/A means no eligible due tasks.
8. Sign in as L01 to see only team-scoped employees, tasks and proposal summaries; L01 cannot approve plans or manage organization settings.

## Code ownership and next steps

- Lara (frontend): `src/istamer/web/templates/`, `src/istamer/web/static/` — review usability, accessibility and mobile layout; test every route and form.
- Sewar (backend): `domain/`, `application/`, `infrastructure/`, `tests/` — review mandatory rules, schema and unresolved behavior; run and extend tests.
- Together: review `web_app.py` and Flask routes in `src/istamer/web/__init__.py`, keep service interfaces aligned, run integration checks and update the actual results before submission.

Read [architecture](docs/ARCHITECTURE.md) and [web implementation notes](docs/WEB_IMPLEMENTATION.md). The detailed requirements, product definition and accepted ADRs are authoritative; implementation notes do not change the requirements. Historical Brain evidence and original acceptance-test specification are preserved.

## Actual verification

- Previous Streamlit runtime: team reported successful login, generation and execution; 13 tests passed on Windows in 14.88 seconds.
- New build: **22 passed, 1 skipped** in 18.22 seconds. These are 13 original prototype tests plus 9 additional service tests. Flask route-test module skipped because the environment lacks Flask and the package could not be downloaded. Jinja rendered 20 page/role combinations using actual fixture contexts; Python compilation and JavaScript syntax checks passed. This is not verification of a running Flask server or every browser workflow.
- The 12 documented original acceptance cases remain pending full verification. No actual delivery, scheduler recovery or multi-day support is claimed. See the implementation notes for gaps and proposed fixture conventions.
