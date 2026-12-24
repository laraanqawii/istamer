# Istamer | استمرّ

Istamer is a business continuity platform for Palestinian organizations. This repository contains the completed Project Brain and a **local fictional prototype**, not a production-ready implementation of all requirements.

## Quick start (Windows PowerShell)

Use Python 3.10 or newer. Open a terminal in the project root (the folder containing `app.py` and `pyproject.toml`).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open the local URL printed by Streamlit. Leave that terminal running. In a second terminal, run:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

On macOS/Linux use `.venv/bin/python` instead. The application creates `data/demo.sqlite3` automatically. It is local and Git-ignored. To reset the fictional demonstration, stop the application and delete **only** that generated database file; restart the app to recreate it. Do not delete other project files. Never import real employee data or deploy this prototype publicly.

## Fictional demo accounts

All use the deliberately public **demo-only** password. Passwords are hashed in SQLite. These are not production credentials.

| Account | Role |
|---|---|
| A01 | Administrator |
| L01 | Team leader |
| E01–E06 | Employees |

## Demo walkthrough

The fictional clock is fixed at 08:05 on 14 January 2027, matching the documented acceptance-test fixture. Demo shift 08:00–16:00, two active tasks per employee, 480-minute confirmation validity. These are fixture values, not production defaults or approved resolutions of open decisions.

1. Sign in as A01. The overview, Employees and Tasks tabs show fictional records and disruptions already reflected in the fixture.
2. Under Continuity plans, select **K01 and K02** only; generate a plan. K01 should propose remote work with E01, while K02 requires manual review because no available qualified replacement exists.
3. Review the reasons and check the explicit whole-version approval box. Select Approve & Execute. The approved remote arrangement should be committed; K02 remains unresolved. No actual notification is sent.
4. Under Tasks, verify the changed arrangement. Sign out and sign in as E01 to view that employee's tasks or confirm their own availability. The new confirmation does not authorize a new assignment automatically.
5. For a reassignment demo, reset the database, choose K03 and K04, generate a plan, and review the recommendations. Before executing, sign in as the recommended replacement employee, confirm UNAVAILABLE, then return as A01 and approve the previously proposed version. Final validation must block the invalid plan.

## Code ownership and handoff

- **Lara:** `src/istamer/domain/`, `application/`, `infrastructure/`, and `tests/test_prototype.py` — strengthen the domain rules and service contracts, review transaction handling, expand the tests.
- **Sewar:** `app.py`, `src/istamer/ui/` — run the UI, improve accessibility and visual polish, exercise the real service calls.
- **Together:** keep the API stable or coordinate changes, review unresolved decisions, run integration checks, update STATUS and actual acceptance results.

The UI calls `Services` in `src/istamer/application/services.py`. Domain code has no Streamlit or SQLite dependency. SQLite storage and fixture setup live in infrastructure. This is a starting implementation, not a final database or service contract.

## Actual verification and limitations

The 13 tests in `tests/test_prototype.py` were executed successfully in the build environment (13 passed). They check selected **prototype** behaviors inspired by T01–T12 and an additional permission/login scenario. This does NOT mean every original acceptance test passes: notification delivery is not implemented; the exact timing of T09 between approval and revalidation is not reproduced (a changed confirmation is tested before approval); the injected rollback test covers a simulated write failure; manual UI checks have not been run. The original `tests/tests-001.md` remains unchanged, with official cases Pending until the team verifies every expected outcome.

Streamlit was not installed in the build environment, so browser/UI execution was not verified. Installation on the team's machines requires access to Python package downloads. Python syntax and backend tests were checked locally.

### Implemented in the prototype

- Fictional local SQLite persistence and hashed demo-account login; basic admin, employee and team-leader access checks.
- Employee-owned confirmation, simple shift/validity checks and impact classification.
- Deterministic planning for the constrained single-shift fixture: remote work first, limited rescheduling and reassignment, unresolved tasks and partial plans.
- Skill and capacity checks, basic deterministic ranking, plan versioning, explicit administrator approval, current-state revalidation, transactional execution and simulated rollback.
- Basic Streamlit screens using actual application services, not a separate mock backend.

### Not complete / deferred

- OD10 delivery and recovery, outbox and all actual notifications; UI status messages and execution audit records are not notifications. No notification success is claimed.
- Scheduler, automatic confirmation requests/reminders/reassessment, automatic cancellation and consolidation of overlapping plans (overlap is blocked conservatively), and automatic event-driven regeneration.
- Multi-day/conditional scheduling, permitted extensions and complete deadline history, preventive action justification, full task management, verified disruption/qualification workflows, metric history and reporting. Unsupported actions are not executed.
- Full company settings management, employee/department/qualification administration, team plan views, retention/deletion/backup policy, production authentication/session management and full audit of sensitive reads. All records are fictional; the account IDs passed to internal service methods are trusted local UI session context, not independently authenticated API credentials.
- Complete domain validation, real-world safety verification, concurrency stress tests, final service interfaces and database design. The demo uses pre-established fictional safety flags and an assignee-specific obstacle; it must never be used to make real travel or employment decisions.

All implementation choices (including the demo database shape, single-day time representation and local account handling) are prototype proposals, not approval of OD1–OD7 or OD9–OD12. Authoritative documents are unchanged. The Project Brain 12/12 result predates this implementation and does not certify runtime behavior. Read `CLAUDE.md` and its references before extending the prototype.
