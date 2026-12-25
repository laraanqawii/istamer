# Istamer — Project status (2026-12-25)

## Done
- The [final Project Brain review](EVIDENCE.md#final-project-brain-review--2026-12-25) passed all ten documentation checks.
- Phase 1 and approved Phase 2 are implemented: availability, authorization, deterministic planning, explicit approval, final validation, atomic execution and scoped history.
- Flask and the scheduler share simulated time; SQLite stores notifications, requests and retry work. Automated tests cover persistence across reopen and atomic execution.
- The final automated replay passed all 27 scenarios. T25 retains its approved test-only validity exception.
- On December 25, 2026, Lara ran `python -m pytest -q` on `main` at `1e0dfcc` and recorded **70 passed, 0 failed in 117.39 seconds**. The [independent run](EVIDENCE.md#test-scope) passed all 70 in 47.40 seconds.
- [Independent review fixes](evidence/acceptance/independent-review.md) enforce persisted expiry, align messages and correct scenario mappings. The automated Chrome inbox check passed at 360, 768 and 1440 px.
- [BUG-01](tests/BUG-01.md) passed automated regression checks and the T28 manual browser retest.
- AC3 traceability is verified by focused T30: confirmed UNAVAILABLE during required work makes the task AFFECTED; see [acceptance tests](tests/tests-001.md).
- Three focused browser tests passed on December 25 after PR #17 merged at `851f280`; detailed observations and traceability are in the [canonical manual evidence](evidence/acceptance/independent-review.md#subsequent-manual-browser-acceptance).

## In progress
- Additional application verification includes a pending full role-based browser walkthrough. Project Brain submission does not require it.

## Next
1. Run Claude `/memory` once authenticated and record the result.
2. For additional application coverage, check forms, sessions, inbox and history across roles, including accessibility and mobile layouts.
3. Resolve open owner decisions before expanding scope.

## Blocked / waiting
- Claude Code CLI 2.1.356 authentication is blocked: no eligible subscription/API access; Claude `/memory` was never run. Codex checks are not equivalent. See [Claude verification](EVIDENCE.md#claude-code-verification).
- MVP limits include single-day planning, incomplete event-driven recovery and limited handling of permanent notification failures. Approval and execution audit times use local minutes without full UTC timestamps.
- Production authentication, deployment controls and concurrency stress testing remain outstanding.
- Inbox unread counts refresh on page load, inbox open and successful read. Automated acceptance covers documented scenarios only, not full requirements or the 90% North Star.

## Open questions
- [Owner decisions](docs/requirements/001-continuity-planning.md) remain open for OD1–OD7, OD9, OD11 and remaining OD12 permissions, security and post-MVP retention details. OD10 and OD13 are resolved for MVP.
