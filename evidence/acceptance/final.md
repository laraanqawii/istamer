# Istamer acceptance after the approved T25 clarification

Branch `lara/final-acceptance-fixes` at 82dc9ea with existing uncommitted fixes. Only tests/tests-001.md changed in this round. The previous replay recorded 26 passes and one partial. The independent [formal T25 run](diagnostics.md#formal-t25) and [full replay](final-traces.md#t25) both passed on isolated temporary SQLite databases.

## Results

- [27 specification scenarios](#scenario-comparison) passed with zero failures and zero partials. The baseline column refers to 82dc9ea. See [assertions](checks.md#final) and the [T09 trigger trace](diagnostics.md#final-trigger).
- [Pytest](checks.md#final) passed 50 of 50 in 76.75 seconds. The separate [Chrome inbox test](checks.md#final) passed in 6.59 seconds.
- [git diff --check](checks.md#final) exited 0 with Windows line-ending warnings only.

## T25 observations on 14 January 2027

R3 authorizes configurable validity and response time. The owner approved the 60-minute validity exception only for T25. R4 preserves the employee's explicit response. R5, R6 and AC5 require UNKNOWN on expiry. Under R7 the entire new timeout is within the 08:00–16:00 shift. R8 and AC6 govern the unanswered request at its deadline. AC7 governs shift-end cancellation, independently verified by [T17](final-traces.md#t17). T25's deadline occurs before shift end.

| Asia/Hebron | UTC | Observed |
|---|---|---|
| 08:04 | 06:04Z | Scheduler created the prior request for E01 with K01 active. |
| 08:05 | 06:05Z | E01 first confirmed AVAILABLE. Prior request became CONFIRMED. |
| 09:04 | 07:04Z | Still AVAILABLE with only the original request. |
| 09:05 | 07:05Z | Confirmation EXPIRED. Availability became UNKNOWN. A distinct request was PENDING with a 09:35 deadline. Repeating the cycle in another process preserved both records. |
| 09:34 | 07:34Z | No premature reminder. |
| 09:35 | 07:35Z | Exactly one M4 for E01 and one M7 for A01. Impact analysis recorded K01 as AFFECTED. Availability stayed UNKNOWN. |
| 09:36 | 07:36Z | Another process restart preserved both IDs and produced no duplicates. K01 was unchanged. |

- Original ID `shift:E01:2027-01-14`
- New ID `reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z`
- Deadline minus creation time was exactly 30 minutes.

The formal checker sorts by creation time because the database listed the newer ID first. The formal harness checks IDs, states and persisted times during execution. The full harness and checker repeat these checks in the full suite.

The [original fixture](diagnostics.md#original-fixture) and [previous PARTIAL report](corrected.md) remain available. [Historical file hashes](diagnostics.md#source-hashes) matched after the replay. Production defaults, business rules and acceptance criteria are unchanged. Results cover the documented scenarios only.

## Scenario comparison

| Case | Criteria | Baseline | Replay |
|---|---|---|---|
| [T01](final-traces.md#t01) | AC10 | PASS | PASS |
| [T02](final-traces.md#t02) | AC26 | FAIL | PASS |
| [T03](final-traces.md#t03) | AC27 | PASS | PASS |
| [T04](final-traces.md#t04) | AC27 | PASS | PASS |
| [T05](final-traces.md#t05) | AC29 | FAIL | PASS |
| [T06](final-traces.md#t06) | AC29, AC17, AC18 | PASS | PASS |
| [T07](final-traces.md#t07) | AC37, AC52 | PASS | PASS |
| [T08](final-traces.md#t08) | AC26, AC37 | PASS | PASS |
| [T09](final-traces.md#t09) | AC38 | FAIL | PASS |
| [T10](final-traces.md#t10) | AC39, AC52 | PASS | PASS |
| [T11](final-traces.md#t11) | AC31 | FAIL | PASS |
| [T12](final-traces.md#t12) | AC29 (indirect) | PASS | PASS |
| [T13](final-traces.md#t13) | AC53 | FAIL | PASS |
| [T14](final-traces.md#t14) | AC6 | PASS | PASS |
| [T15](final-traces.md#t15) | AC54 | PASS | PASS |
| [T16](final-traces.md#t16) | AC55 | PASS | PASS |
| [T17](final-traces.md#t17) | AC7, AC8, AC55 | PASS | PASS |
| [T18](final-traces.md#t18) | AC37, AC49, AC54 | PASS | PASS |
| [T19](final-traces.md#t19) | AC5, AC6 | PASS | PASS |
| [T20](final-traces.md#t20) | AC7, AC8, AC55 | PASS | PASS |
| [T21](final-traces.md#t21) | AC54 | PASS | PASS |
| [T22](final-traces.md#t22) | AC37, AC49, AC52, AC54 | PASS | PASS |
| [T23](final-traces.md#t23) | AC39, AC52 | PASS | PASS |
| [T24](final-traces.md#t24) | AC53 | PASS | PASS |
| [T25](final-traces.md#t25) | AC6, AC7 | PARTIAL | PASS |
| [T26](final-traces.md#t26) | AC8, AC55 | PASS | PASS |
| [T27](final-traces.md#t27) | AC7, AC8 | PASS | PASS |
