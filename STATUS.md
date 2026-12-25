# Istamer — Project status

Last updated 2026-12-25

## Completed

- The Flask demo supports deterministic proposals, explicit whole-version approval, final validation, atomic execution and scoped before/after history.
- The separate scheduler shares simulated business time with Flask. SQLite stores recipient-scoped notices, request state and retry work.
- [Verified results](EVIDENCE.md#software-verification) include all 27 documented scenarios, 67 pytest checks and the separate Chrome inbox test. T25 uses the approved test-only validity exception.
- [Independent review fixes](evidence/acceptance/independent-review.md) bound work by persisted expiry, align supported messages and correct scenario mappings. The executable replay is in tests/replay_acceptance.py.

## Remaining limits

- [Open decisions](docs/requirements/001-continuity-planning.md) include OD1–OD7, OD9, OD11 and the remaining OD12 permissions, security and post-MVP retention details. OD10 and OD13 are resolved for the MVP.
- [Implementation limits](docs/WEB_IMPLEMENTATION.md#open-decisions-and-limitations) include single-day planning, incomplete event-driven recovery and permanent notification failure handling.
- Approval and execution audit times remain local minutes without full UTC timestamps.
- Production authentication, deployment controls and concurrency stress testing remain outstanding. The replay does not establish complete requirements coverage or validate the 90% North Star.

## Next

1. Record Sewar's pending manual tests with observed results.
2. Walk through every role, form and session on a fresh fictional database, including accessibility and mobile layouts.
3. Resolve outstanding policy decisions with the owners before expanding scope.
