# Local web implementation — 24 December 2026

## Migration and design

The team requested a light HTML interface while preserving a working Streamlit fallback. Flask/Jinja is used for routing and server-rendering; custom local CSS and SVG line icons follow familiar enterprise dashboard patterns. No external UI assets, Bootstrap CDN, emojis or runtime model are required. The separate Flask database preserves the old Streamlit fixture. These are implementation choices, not new business requirements.

## Implemented local workflows

| Area | Scope |
|---|---|
| Web UI | Login; role-scoped overview, employees, tasks, disruptions, plans and detail, reports, audit, settings, employee availability and approved changes |
| Management | Add/update fictional employee records and verified skill assignments; add skill and department catalog entries; add eligible task assignments, edit metadata and record verified completion |
| Disruption | Explicitly verified assignee-specific obstacle, affected-task selection, confirmation invalidation, recorded resolution and conservative plan reassessment |
| Planning | Shared deterministic single-day engine; remote, flexible rescheduling, eligible reassignment, bounded changeable-deadline extensions, partial plans, unresolved reasons |
| Approval | Version-specific approval, final checks inside transaction, atomic execution, rollback, rejection, explicit regeneration and retained-ID consolidation |
| Recovery | On supported web operational updates, cancel an active unexecuted plan only when all associated arrangements are verified unaffected and feasible; partially recovered scope gets a new version |
| Reporting | Simulated forward-only clock, original deadline and executed extension history, verified completion, organization-level due-task metrics (N/A if empty) |
| Scoped changes and notices | Existing employee approved-change history remains available. Persistent recipient-scoped in-app notices have unread/read state and endpoints at `GET /notifications` and `POST /notifications/<id>/read`. |
| Scheduling | Separate lightweight process (`PYTHONPATH=src python -m istamer.scheduler`) runs an immediate cycle and checks every 60 seconds; `--once` supports a single cycle. Flask startup and test app creation do not start the scheduler. |
| Execution history | Existing execution audit records include complete before/after assignment, arrangement, schedule and deadline snapshots committed atomically with execution. |
| Security | Hashed demo accounts, signed local session, server-side role checks and CSRF tokens, local-only server, scoped reads and operational audit; not production authentication |

## Verification evidence

Historical build-environment result: `PYTHONPATH=src python -m pytest -q` → **22 passed, 1 skipped in 18.22s**. Original 13 prototype cases passed. Nine new service checks passed: catalog/employee scope; confirmation before creating a task; verified disruption and invalidation; reliable recovery cancellation; explicit consolidation and version history; scoped post-commit changes; original-deadline reporting; bounded single-day extension and history; stale access does not imply current impact. At that time the Flask route module was skipped because Flask was unavailable in that environment.

Prior verification after frontend updates: **30 automated tests passed on macOS**, as reported by the project owners. After Phase 2 backend implementation, the `.venv` suite passed **41 tests**. The Phase 2 additions cover UTC confirmation persistence and expiry, missing confirmations, assignment exclusion for UNKNOWN employees, reminder idempotency and transient retry, shift-end cancellation and next-shift requests, offline administrator notices, notification restart/read state, post-commit retry without repeat execution, atomic snapshots and rollback, Team Leader scope, and recipient-scoped notice routes.

Jinja templates were rendered with strict undefined checks in 20 page/role combinations: 9 admin, 4 employee, 5 team leader, login and error. These were rendered outside Flask using test URL and CSRF helpers, not live HTTP requests. `compileall` and `node --check` passed. T01–T18 remain acceptance scenarios, not a claim that all scenario outcomes were run verbatim. Earlier Brain verification was a separate documentation review.

## Open decisions and limitations

- OD1–OD7, OD9, OD11, and remaining OD12 details remain open in the authoritative requirements. OD10 and OD13 are resolved for MVP implementation. The priority scale (1–5), minute-of-day representation, assumed verified demo qualifications and assignee-specific obstacles, explicit retained plan selection and single-day reporting are demo conventions only. They are not validated production policies.
- Multi-day/conditional periods, divisible work progress/reconfirmation, reliable real-world disruption verification and preventive actions for AT_RISK tasks remain incomplete. Unsupported proposals are kept for manual review. Full candidate ranking and schedule/availability history need wider verification.
- The implementation supports same-day flexible extensions with original deadline history and cumulative limit, not general calendar-based extension or multi-period behavior. Current extension proposals are conservatively rechecked against the latest deterministic recommendation.
- Notifications use persistent SQLite rows, recipient-scoped retrieval and read state. Confirmation requests, reminders, administrator notices, execution notices and M35 delivery-failure notices are persisted in-app. Execution notifications are processed independently, so one failed notification does not block other recipients; retries use the existing scheduler without repeating execution. Advanced permanent-failure handling and retry limits are Future Work. Approved-changes history remains a separate compatibility view. Initial fixture and settings may be used only for demonstration.
- Active overlap is blocked during initial generation; explicit reassessment/consolidation retains a chosen plan ID. Full automated event-driven consolidation/recovery is not complete. Reassessment and cancellation are limited to supported web mutations and the fictional clock.
- Management is intentionally bounded: no deletion/retention policy, production password reset, multi-tenant administration or unrestricted editing of assignments/deadlines outside a validated plan. Team Leaders receive own-team task and employee details and a safe team-impact summary for cross-team plans; they cannot submit cross-team proposals or generate, modify, approve, reject or execute plans. Cross-team proposals remain Administrator-only. Full permission matrix, sensitive-access auditing/retention, security stress testing, concurrent execution stress testing and deployment controls remain incomplete.
- Metrics use the fictional day and preserve original deadlines. General reporting periods and multiple-extension reporting conventions remain unresolved (OD11). No North Star result is guaranteed or measured against real employees.
- A full browser walkthrough of every form, page and session remains outstanding. Keep the Streamlit fallback until the web version has passed end-to-end checks.

## Approved next implementation scope — 25 December 2026

The project owners approved complete previous and resulting assignment, work arrangement, schedule and deadline values in the existing execution audit record, committed atomically with successful execution. They reaffirmed the existing derived `UNKNOWN` contract. They approved persistent SQLite-backed in-app notifications and a 60-second scheduler using Asia/Hebron business time and UTC persistence, with eligible restart recovery and idempotent processing. They approved own-team-only impact visibility for Team Leaders viewing cross-team plans. The header counts recipient-scoped UNREAD rows. Opening the dialog refreshes the list. Individual read requests submit the session form token and update the display after a confirmed READ response. Creation times use the browser locale.

Executed plans match audit entries by plan ID, version and task ID. Employee history shows only snapshot sides assigned to the employee. Team Leaders see only visible actions and snapshot sides assigned to current team members. Missing or restricted details are marked unavailable.

The integration suite passed 45 cases on Windows. Run the separate browser check with Playwright and installed Chrome using `python -m pytest tests/browser_inbox.py`. It passed at 360, 768 and 1440 px with a local temporary database and simulated GET and POST failures.

## Before submission

Perform a clean-database browser walkthrough for all roles, review the full documented acceptance outcomes and fix observed defects. Record actual results and limitations. Do not claim all remaining functionality is complete. Keep EVIDENCE.md's historical reviews intact and update STATUS.md with the real final status.
