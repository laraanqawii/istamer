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
| Scoped changes | Employee reads only their own committed changes from audit history; no real notification delivery |
| Security | Hashed demo accounts, signed local session, server-side role checks and CSRF tokens, local-only server, scoped reads and operational audit; not production authentication |

## Verification evidence

Executed in the build environment: `PYTHONPATH=src python -m pytest -q` → **22 passed, 1 skipped in 18.22s**. Original 13 prototype cases passed. Nine new service checks passed: catalog/employee scope; confirmation before creating a task; verified disruption and invalidation; reliable recovery cancellation; explicit consolidation and version history; scoped post-commit changes; original-deadline reporting; bounded single-day extension and history; stale access does not imply current impact. The Flask route module is skipped because Flask is unavailable in the build environment and dependency installation failed. It contains two tests for actual route rendering, CSRF, approval and roles; execute locally after installing the declared dependencies.

Jinja templates were rendered with strict undefined checks in 20 page/role combinations: 9 admin, 4 employee, 5 team leader, login and error. These were rendered outside Flask using test URL and CSRF helpers, not live HTTP requests. `compileall` and `node --check` passed. The original T01–T12 acceptance document is unchanged. Do not report 12/12 software acceptance passes without executing every required outcome. Earlier Brain verification was a separate documentation review.

## Open decisions and limitations

- OD1–OD7 and OD9–OD12 remain open in the authoritative requirements. The priority scale (1–5), minute-of-day representation, assumed verified demo qualifications and assignee-specific obstacles, explicit retained plan selection and single-day reporting are demo conventions only. They are not validated production policies.
- Multi-day/conditional periods, divisible work progress/reconfirmation, reliable real-world disruption verification and preventive actions for AT_RISK tasks remain incomplete. Unsupported proposals are kept for manual review. Full candidate ranking and schedule/availability history need wider verification.
- The implementation supports same-day flexible extensions with original deadline history and cumulative limit, not general calendar-based extension or multi-period behavior. Current extension proposals are conservatively rechecked against the latest deterministic recommendation.
- OD10 remains unresolved. No actual notification delivery, outbox, scheduler, reminder/timeout recovery, administrator-working-hours delivery, or background automatic generation is implemented. Approved-changes history is not a notice or delivery guarantee. Initial fixture and settings may be used only for demonstration.
- Active overlap is blocked during initial generation; explicit reassessment/consolidation retains a chosen plan ID. Full automated event-driven consolidation/recovery is not complete. Reassessment and cancellation are limited to supported web mutations and the fictional clock.
- Management is intentionally bounded: no deletion/retention policy, production password reset, multi-tenant administration or unrestricted editing of assignments/deadlines outside a validated plan. Team leaders see safe current-team summaries, not all possible incoming cross-team proposals. Full permission matrix, sensitive-access auditing/retention, security stress testing, concurrent execution stress testing and deployment controls remain incomplete.
- Metrics use the fictional day and preserve original deadlines. General reporting periods and multiple-extension reporting conventions remain unresolved (OD11). No North Star result is guaranteed or measured against real employees.
- The web server has not been run in this build environment. Verify every form, page and session locally. Keep the Streamlit fallback until the web version has passed end-to-end checks.

## Before submission

Install the dependencies, execute the route tests without skips, perform a clean-database browser walkthrough for all roles, review the full documented acceptance outcomes and fix observed defects. Record actual results and limitations. Do not claim all remaining functionality is complete. Keep EVIDENCE.md's historical reviews intact and update STATUS.md with the real final status.
