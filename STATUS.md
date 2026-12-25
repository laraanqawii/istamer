# Istamer — Project status (2026-12-25)

## Done

- The Flask demo supports deterministic proposals, explicit whole-version approval, final validation, atomic execution and scoped before/after history.
- The separate scheduler shares simulated business time with Flask. SQLite stores recipient-scoped notices, request state and retry work.
- [Verified results](EVIDENCE.md#software-verification) include all 27 documented scenarios, 67 pytest checks and the separate Chrome inbox test. T25 uses the approved test-only validity exception.
- [Independent review fixes](evidence/acceptance/independent-review.md) bound work by persisted expiry, align supported messages and correct scenario mappings. The executable replay is in tests/replay_acceptance.py.
- On `main` at `954a7aa`, 67 post-merge regression tests passed in 80.27 seconds.

## In progress

- Manual verification remains pending. Codex Brain results remain valid within their documented scope and do not establish Claude `/memory` verification.

## Next

1. Run the pending manual tests and record observed results.
2. Walk through every role, form and session on a fresh fictional database, including accessibility and mobile layouts.
3. Once authentication is available, run Claude `/memory` and record the outcome.

## Blocked / waiting
- [Claude `/memory` verification](EVIDENCE.md#claude-code-verification) is **blocked**. Claude Code CLI 2.1.356 installed and launched successfully. Authentication stopped because no eligible Claude subscription or API access was available. The command was never run.
- [Implementation limits](docs/WEB_IMPLEMENTATION.md#open-decisions-and-limitations) include single-day planning, incomplete event-driven recovery and limited handling of permanent notification failures.
- Approval and execution audit times remain local minutes without full UTC timestamps.
- Production authentication, deployment controls and concurrency stress testing remain outstanding. The replay does not establish complete requirements coverage or validate the 90% North Star.

## Open questions
- [Open decisions](docs/requirements/001-continuity-planning.md) awaiting owner input before scope expansion include OD1–OD7, OD9, OD11 and the remaining OD12 permissions, security and post-MVP retention details. OD10 and OD13 are resolved for the MVP.
