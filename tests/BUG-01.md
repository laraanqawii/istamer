# BUG-01 — Reassessment retained stale validation state

## Reported behavior

After an employee corrected availability and remote readiness, an administrator reassessed a `REVIEW_REQUIRED` plan with no additional task selection. The same proposed remote action remained, but the plan stayed `REVIEW_REQUIRED`, retained the old validation errors, and kept approval disabled.

## Root cause

`WebServices.regenerate()` returned early when generated actions and unresolved scope equaled the stored values. This comparison ignored current validation errors and status, so the later whole-plan validation and persistence path did not run. The unchanged-proposal shortcut violated the in-place reassessment behavior required by R31, R32 and AC50.

## Fix

Run whole-plan validation before the unchanged-proposal return. When actions and scope are unchanged, persist refreshed validation errors and status at the current version. Do not create a new version for unchanged inputs and recommendations, as required by R33. Changed proposal or scope and consolidation versioning retain their existing behavior. Reassessment never executes task changes.

## Regression evidence

- `test_reassess_review_required_refreshes_same_version_and_enables_approval` constructs the stale V1 state, posts reassessment with no extra tasks, reloads the persisted plan/version, and verifies V1 is `PENDING_APPROVAL` with no errors and the rendered approval control enabled.
- `test_reassess_invalid_plan_stays_blocked` keeps availability/readiness invalid and verifies reassessment remains `REVIEW_REQUIRED` and execution is rejected.
- Acceptance cases T28–T29 in [`tests-001.md`](tests-001.md) trace these checks to AC50 and R31–R33.

## Manual browser retest

**Passed 2026-12-25.** Plan `4c29b3d0d53c` changed from `REVIEW_REQUIRED` to `PENDING_APPROVAL` after E02 confirmed AVAILABLE and remote readiness. Stale errors cleared; the plan remained V1; reassessment did not execute operational changes. At simulated 11:05, A01 approved and executed the plan. K05 changed from Onsite to Remote; assignment remained E02, schedule remained 14:00–15:00, and deadline remained 16:00. Complete before/after snapshots appeared in administrator and employee views. E02 received the K05 Approved task change notification; marking it read reduced unread count from 1 to 0.

Automated regression tests and manual browser retesting both passed.
