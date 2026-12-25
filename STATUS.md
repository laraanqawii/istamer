# Istamer — Project status (2026-12-25)

## Completed
- Phase 1 and approved Phase 2 are implemented: availability, authorization, deterministic planning, explicit approval, final validation, atomic execution and scoped history.
- Flask and the scheduler share simulated time; SQLite stores notifications, requests and retry work. Automated tests cover persistence across reopen and atomic execution.
- The final automated replay passed all 27 scenarios; T25 retains its approved test-only validity exception.
- Historical pytest runs (2026-12-25): `main` at `954a7aa` passed 67 regression tests in 80.27 seconds; `main` at `8ef5be2` passed 69 in 85.69 seconds.
- Historical full pytest (2026-12-25, `badcae4`): 70 passed in 47.53 seconds on `sewar/brain-traceability`, in a dirty working tree containing AC3/T30 and final-review documentation changes.
- Post-merge pytest (2026-12-25, `1e0dfcc`): independently reported 70 passed in 47.40 seconds on final `main`.
- The Chrome inbox check passed at 360, 768 and 1440 px. BUG-01 regression and browser retest passed; see [BUG-01 evidence](tests/BUG-01.md).
- AC3 traceability is verified by focused T30: confirmed UNAVAILABLE during required work makes the task AFFECTED; see [acceptance tests](tests/tests-001.md).
- Three focused browser tests passed on December 25 after PR #17 merged at `851f280`; detailed observations and traceability are in the [canonical manual evidence](evidence/acceptance/independent-review.md#subsequent-manual-browser-acceptance).

## Outstanding
- A complete role-based browser walkthrough remains pending; the focused browser results do not constitute one.
- Claude Code CLI 2.1.356 authentication is blocked: no eligible subscription/API access; Claude `/memory` was never run. Codex checks are not equivalent. See [Claude verification](EVIDENCE.md#claude-code-verification).
- Limits include single-day planning, incomplete event-driven recovery, permanent notification failure handling, local-minute audit times, production authentication/deployment controls and concurrency stress testing.
- Inbox unread counts refresh on page load, inbox open and successful read. Automated acceptance covers documented scenarios only, not full requirements or the 90% North Star.
- OD1–OD7, OD9, OD11 and remaining OD12 details are open; OD10 and OD13 are resolved for MVP.

## Next
- Complete the role-based browser walkthrough, including accessibility and mobile layouts; resolve open owner decisions before expanding scope.
