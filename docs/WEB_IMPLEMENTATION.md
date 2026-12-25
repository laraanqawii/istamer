# Local web implementation — 25 December 2026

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
| Scheduling | Separate lightweight process runs an immediate cycle and checks every 60 seconds; `--once` supports a single cycle. Flask startup and test app creation do not start the scheduler. |
| Execution history | Existing execution audit records include complete before/after assignment, arrangement, schedule and deadline snapshots committed atomically with execution. |
| Security | Hashed demo accounts, signed local session, server-side role checks and CSRF tokens, local-only server, scoped reads and operational audit; not production authentication |

## Operational behavior

Follow the [startup instructions](../README.md#start-flask-and-the-scheduler) to run both processes. The Settings clock advances within the current simulated day. Dashboard status, confirmation, planning, approval and scheduler processing use the same database clock. A test can inject an aware time or drive the next shift explicitly. The scheduler's real polling interval never advances the simulated day.

The planner, task editor, recovery checks and final validation limit work to the earliest of the stored confirmation expiry, current policy window from confirmation and shift end. A period may end exactly at that boundary. Status becomes UNKNOWN there, even before a scheduler tick. The scheduler applies the same limits and keeps the response timeout separate. Fresh employee confirmation replaces the previous record.

The approval form requires a whole-version acknowledgement. **Approve & Execute** rechecks the version, administrator and current operational data after logging the attempt, while retaining the SQLite write lock. Validation failure leaves tasks unchanged and requires review. A write failure rolls back task changes and successful snapshots. See [transaction flow](ARCHITECTURE.md#6-data-flow-and-plan-lifecycle).

The header counts unread rows for the signed-in recipient. Opening the dialog refreshes the list. The browser renders creation times in its locale. Read requests send the session form token. The UI updates only after a confirmed READ response. The inbox needs JavaScript and refreshes on page load, open and successful read updates.

Approval and execution audit values still contain only local minutes. They lack the full UTC date and time needed to distinguish events across days. Confirmation and notification records have UTC timestamps.

Plan detail matches execution audit entries by plan ID, version and task ID. Employees see only their own sides of a before/after change. Former assignees receive an end-of-assignment notice without the replacement's details. Team Leaders see local tasks and a separate count of incoming assignments even on mixed plans. Outgoing transfers use local task information without the other team's details. Only visible actions and authorized snapshot sides appear. The UI marks missing or restricted history unavailable.

## Verification evidence

[Application evidence](../EVIDENCE.md#software-verification) separates regression tests, scenario replay, browser checks and historical documentation review. The earlier migration recorded 22 passes and one Flask module skip when Flask was unavailable. The owners later reported 30 macOS passes. Subsequent runs reached 41 and then 45 tests before the acceptance fixes. The original offline Jinja check rendered 20 contexts. Those historical counts and offline renders do not establish browser coverage.

## Open decisions and limitations

- OD1–OD7, OD9, OD11, and remaining OD12 details remain open in the authoritative requirements. OD10 and OD13 are resolved for MVP implementation. The priority scale (1–5), minute-of-day representation, assumed verified demo qualifications and assignee-specific obstacles, explicit retained plan selection and single-day reporting are demo conventions only. They are not validated production policies.
- Multi-day/conditional periods, divisible work progress/reconfirmation, reliable real-world disruption verification and preventive actions for AT_RISK tasks remain incomplete. Unsupported proposals are kept for manual review. Full candidate ranking and schedule/availability history need wider verification.
- The implementation supports same-day flexible extensions with original deadline history and cumulative limit, not general calendar-based extension or multi-period behavior. Current extension proposals are conservatively rechecked against the latest deterministic recommendation.
- Notifications use persistent SQLite rows, recipient-scoped retrieval and read state. Confirmation requests, reminders, administrator notices, execution notices and M35 delivery-failure notices are persisted in-app. Execution notifications are processed independently, so one failed notification does not block other recipients; retries use the existing scheduler without repeating execution. Advanced permanent-failure handling and retry limits are Future Work. Approved-changes history remains a separate compatibility view. Initial fixture and settings may be used only for demonstration.
- Active overlap is blocked during initial generation; explicit reassessment/consolidation retains a chosen plan ID. Full automated event-driven consolidation/recovery is not complete. Reassessment and cancellation are limited to supported web mutations and the fictional clock.
- Management is intentionally bounded: no deletion/retention policy, production password reset, multi-tenant administration or unrestricted editing of assignments/deadlines outside a validated plan. Team Leaders receive own-team task and employee details and a safe team-impact summary for cross-team plans; they cannot submit cross-team proposals or generate, modify, approve, reject or execute plans. Cross-team proposals remain Administrator-only. Full permission matrix, sensitive-access auditing/retention, security stress testing, concurrent execution stress testing and deployment controls remain incomplete.
- Metrics use the fictional day and preserve original deadlines. General reporting periods and multiple-extension reporting conventions remain unresolved (OD11). No North Star result is guaranteed or measured against real employees.
- A full browser walkthrough of every form, page and session remains outstanding. Keep the Streamlit fallback until the web version has passed end-to-end checks.


See [current status](../STATUS.md) for pending manual verification.
