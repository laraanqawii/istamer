# Independent review follow-up

2026-12-25 on lara/final-acceptance-fixes at 82dc9ea with local changes. The independent review returned NOT READY FOR MERGE after the previous 27/27 replay and 50/50 automated run. Earlier reports and traces remain unchanged. This record covers the corrected candidate and does not supersede manual review.

## B01 and the reproduced failure

On isolated fictional SQLite data, set validity to 60 minutes, confirm E02 AVAILABLE at 08:05 Asia/Hebron on 2027-01-14, then raise validity to 480. The stored UTC record ran from 06:05Z to 07:05Z (09:05 local end). Submit P01 v1 including K03 from 09:00 to 11:00 and K04 from 12:00 to 14:00.

- Before correction the result was EXECUTED with no errors. The policy calculation ignored the persisted end while evaluating future work.
- After correction the result was REVIEW_REQUIRED with the issue "K03: schedule, duration or confirmation coverage invalid." The regression checks unchanged tasks, invalidated approval and no employee notices.
- R5, R6, ADR-002 and ADR-003 govern this check. The earlier stored end, shift end and current policy limit all constrain work. Tests cover 10:59, 11:00 and 11:01 expiry for K03, reduced validity after generation, scheduler restart through a separate service, expiry without waiting for a tick, capacity ranking, task creation and fresh confirmation. A timeout does not extend coverage.

## B02 and acceptance traceability

The [catalog](../../docs/requirements/001-continuity-planning.md#6-exact-system-messages) was unchanged. M2 confirms receipt, M8 reports no impact, M22 includes the rejected ID, M23 reports an actual version change and M30 rejects a duplicate without re-executing. The review also aligned expiry and readiness (M3, M5), manual review (M12), capacity and extension errors (M14, M15, M17), stale or disabled decisions and authorization (M24 to M26), execution feedback (M27, M29) and administrator cancellation or consolidation notices (M31 and M32). The replay and targeted checks compare supported wording and substituted values. No multi-period continuation (M6), conditional scheduling (M13), missing-duration workflow (M16) or preventive approval (M18) was added.

The [scenario table](../../tests/tests-001.md) separates T19 and T25 expiry (AC5, R6) from unanswered requests (AC6). T25 retains the approved 60-minute validity and 30-minute timeout. T26 checks reminder persistence and retry (AC6, R8, AC55). T27 checks R7 and R8 with only the shift-end portion of AC7. T17 and T20 demonstrate AC8. T18 and T22 exercise R47 delivery retry. T15 and T21 demonstrate AC54. T19 has no AC52 execution snapshot.

## B03 and verification

The candidate includes the historical archive, [replay](../../tests/replay_acceptance.py), [prior regressions](../../tests/test_acceptance_fixes.py) and [new regressions](../../tests/test_independent_review.py). The replay combines the prior runner, synthetic T09 probe and assertion script. It uses temporary traces and SQLite files and the archived baseline. The second result printed for each case is the current result. See [run commands](../../README.md).

| Check | Observed result |
|---|---|
| Targeted pytest | 17 passed in 38.23 s |
| Full pytest including targeted tests | 67 passed in 123.38 s, including all previous 50 |
| Documented replay | 27 passed, 0 failed, 0 partial |
| Separate Playwright Chrome inbox | 1 passed in 8.38 s at 360, 768 and 1440 px |
| Streamlit temporary local session | Generation, unresolved reason and rejection passed |
| Node syntax for app.js | Passed |
| Working, cached and combined Git whitespace checks | Passed |

The initial browser attempt lacked access to the existing Playwright installation. The successful run used that installation and an isolated pytest directory. Initial new-test assumptions about past slots and scoped reads were corrected before the final run. The original suite was unchanged.

## Replay observations

| Case | Result | Case | Result | Case | Result |
|---|---|---|---|---|---|
| T01 | PASS | T10 | PASS | T19 | PASS |
| T02 | PASS | T11 | PASS | T20 | PASS |
| T03 | PASS | T12 | PASS | T21 | PASS |
| T04 | PASS | T13 | PASS | T22 | PASS |
| T05 | PASS | T14 | PASS | T23 | PASS |
| T06 | PASS | T15 | PASS | T24 | PASS |
| T07 | PASS | T16 | PASS | T25 | PASS |
| T08 | PASS | T17 | PASS | T26 | PASS |
| T09 | PASS | T18 | PASS | T27 | PASS |

T09 uses both a competing writer and an in-transaction mutation. T10 and T23 exercise rollback. T25 checks the new request at 09:05 and timeout at 09:35. The old reports retain their original mappings and results.

Approval and execution audit times still use local minutes without complete UTC timestamps. A complete role-based manual walkthrough remained pending at the time of this independent review; subsequent focused browser results are recorded below. These software checks establish neither production readiness nor attainment of the unvalidated 90% target measured against original deadlines.


## Subsequent manual browser acceptance

**2026-12-25, after PR #17 merged into main at `851f280`.** These are browser observations and are separate from the automated replay, pytest and Chrome inbox results reported above.

### Persistence — PASS

Flask was stopped and restarted. E02 signed in; K05 execution history and complete before/after snapshots remained available. Assignment remained E02, arrangement Remote, schedule 14:00–15:00 and deadline 16:00. The existing notification remained Read and unread count was zero. Traceability: R38, AC52 and AC54.

### Automatic plan cancellation — PASS

Plan `dfa40be67f1c` V1 initially required manual review for K05. After E02 confirmed availability and remote readiness, K05 became unaffected and the plan was automatically cancelled. No operational changes were applied. Traceability: R36 and AC34.

### Final Validation — PASS

Plan `77077673f4bc` V1 initially had zero executable actions. E02 confirmed Available, remote readiness and safe workplace access using fictional demo data. Reassessment created V2 with PENDING_APPROVAL, one executable action and zero manual-review tasks, proposing K04 reassignment from E03 to E02. E02 then confirmed Unavailable before approval. A01 attempted Approve & Execute; final validation blocked execution, retained V2 and returned the plan to REVIEW_REQUIRED. Validation issues named E02's unavailability and missing workplace-access confirmation for K04. The Tasks page showed K04 unchanged: E03, Onsite, 12:00–14:00, deadline 14:00. Traceability: R37 and AC38; related automated scenario T09.
