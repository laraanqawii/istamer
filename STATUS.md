# Istamer — Project status (2026-12-25)

## Done
- Phase 1 and the approved Phase 2 backend scope are implemented. Flask supports availability, authorization, deterministic proposals, whole-version approval, final validation, atomic execution and scoped history.
- The scheduler shares simulated time with Flask. SQLite stores recipient-scoped notices, requests and retries. Automated tests verified persistence across reopen and atomic execution after final validation.
- The [acceptance replay](tests/tests-001.md) passed all 27 documented scenarios. T25 uses the approved test-only validity exception.
- On December 25, 2026, the final post-merge run of `python -m pytest -q` on `main` at `8ef5be2` finished with **69 passed, 0 failed** in 85.69 seconds (0:01:25), up from 67 passes at `954a7aa`.
- [Independent review fixes](evidence/acceptance/independent-review.md) enforce persisted expiry, align supported messages and correct scenario mappings.
- The [Chrome inbox check](EVIDENCE.md#software-verification) passed at 360, 768 and 1440 px. The [BUG-01 regression and browser retest](tests/BUG-01.md) passed.
- V1 returned to `PENDING_APPROVAL` without executing changes. A01 approved and executed it at simulated 11:05. K05 switched to Remote for E02 with schedule and deadline unchanged. Both roles saw before/after snapshots. E02 marked the notice read and the unread count fell from 1 to 0.

## In progress
- Manual verification beyond the inbox and BUG-01 checks remains pending. Codex Brain results cover only their documented scope and do not verify Claude `/memory`.

## Next
1. Review inbox and execution history with each role and record remaining manual test results.
2. Walk through every role, form and session on a fresh fictional database, including accessibility and mobile layouts.
3. Once authenticated, run Claude `/memory` and record the outcome.

## Blocked / waiting
- [Claude Code CLI 2.1.356](EVIDENCE.md#claude-code-verification) installed and launched successfully. Authentication was blocked because no eligible Claude subscription or API access was available. Claude `/memory` was never run.
- [Implementation limits](docs/WEB_IMPLEMENTATION.md#open-decisions-and-limitations) include single-day planning, incomplete event-driven recovery and limited handling of permanent notification failures.
- Unread counts refresh on page load, inbox open and successful read. Approval and execution audit times use local minutes without full UTC timestamps.
- Production authentication, deployment controls and concurrency stress testing remain outstanding. The replay does not establish full requirements coverage, production readiness or the 90% North Star.

## Open questions
- [Owner decisions](docs/requirements/001-continuity-planning.md) remain open for OD1–OD7, OD9, OD11 and the remaining OD12 permissions, security and post-MVP retention details. OD10 and OD13 are resolved for the MVP.
