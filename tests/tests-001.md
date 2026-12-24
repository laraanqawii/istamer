# 001 — Continuity plan generation and approval tests

[Concise specification](../specs/001-continuity-planning.md#acceptance-criteria) · [Detailed requirements and messages](../docs/requirements/001-continuity-planning.md)

## Fictional setup

Reset before each case. Start at 08:05 on 14 January 2027, local time. Use only the tasks and plan named in the case. A01 (Salma) is the authorized administrator. Approval means selecting **Approve & Execute** for the whole version.

- Working hours are 08:00–16:00. The company allows 2 active tasks per employee, a 30-minute response timeout, 8-hour confirmation validity and 1 hour of cumulative extension. All listed deadlines are fixed. K01–K04 are AFFECTED, critical and high priority. All tasks are unstarted and due at the end of their listed slots. No other commitments exist.
- At 08:00 E01 (Lina), E02 (Omar) and E03 (Noor) confirmed AVAILABLE. E04, E05 and E06 confirmed UNAVAILABLE for the shift. Each original assignee has one active task when included. E02 and E03 start with zero. All other mandatory checks pass unless stated.
- K01 is E01's report, 09:00–11:00 (2 h). A road closure prevents attendance. E01 confirmed remote readiness. Job, task, equipment, connectivity and safety permit remote work. E02 is also qualified.
- K02 is E04's on-site inspection, 09:00–10:00 (1 h). The slot cannot move and no replacement holds the inspection qualification.
- P01 v1 is PENDING_APPROVAL. It proposes transferring K03 from E05 to E02, 09:00–11:00 (2 h), and K04 from E06 to E03, 12:00–14:00 (2 h). Both replacements qualify for both tasks.

## Test cases

| ID | AC | Exact Input | Expected Result | Actual | Pass/Fail |
|---|---|---|---|---|---|
| T01 | AC10 | A01 generates a plan for K01 with E02 available as backup. | Propose remote work for E01 before reassignment. | Not run | Pending |
| T02 | AC26 | A01 generates a plan for K01 and K02. | Create a partial PENDING_APPROVAL plan. Propose remote work for E01 on K01. Flag K02 for lack of a qualified replacement. Show M10 with `unresolved_count = 1`. | Not run | Pending |
| T03 | AC27 | A01 generates a plan for K02 alone. | Create a unique REVIEW_REQUIRED plan. List K02 and the missing qualification, notify A01 with M11 and disable approval and execution. | Not run | Pending |
| T04 | AC27 | **NASTY INPUT** — E02 holds the inspection qualification but has never confirmed availability. A01 generates a plan for K02 at 08:05, five minutes after requesting confirmation. | Treat E02 as UNKNOWN immediately. Exclude E02, flag K02 for missing confirmation, create a unique REVIEW_REQUIRED plan, notify A01 and disable approval and execution. | Not run | Pending |
| T05 | AC29 | Before approval, A01 edits P01 v1 to give K03 to E03 alongside K04 (4 h, 2 active tasks). | Preserve v1 and create P01 v2. Revalidate the whole plan. Both limits pass. Set v2 to PENDING_APPROVAL and require A01 to select **Approve & Execute** for v2 to authorize execution. | Not run | Pending |
| T06 | AC29, AC17, AC18 | **NASTY INPUT** — E03 already owns UNAFFECTED K05, 14:00–15:00 (1 h, 1 active task). Before approval, A01 edits P01 v1 to give E03 both K03 and K04. | Preserve v1 and create P01 v2. Revalidate the whole plan. The 5 h fit, but 3 projected active tasks exceed the limit of 2. Block the assignment and show M15 “The proposed assignment exceeds the company-defined active task limit.” Set v2 to REVIEW_REQUIRED. Leave assignments unchanged. Block both approval and execution of v2. | Not run | Pending |
| T07 | AC37 | A01 approves P01 v1. Final checks and commitment succeed. | Commit K03 to E02 and K04 to E03 together. Set EXECUTED, log A01, plan ID, version and approval and execution times, then notify affected employees. | Not run | Pending |
| T08 | AC26, AC37 | A01 approves partial PENDING_APPROVAL plan P02 v1 with K01 remote for E01 and K02 unresolved as in T02. Final checks and commitment succeed. | Apply K01 remote work. Leave K02 unchanged and flagged. Set EXECUTED, record the same audit fields as T07 and notify affected employees only after commitment. | Not run | Pending |
| T09 | AC38 | **NASTY INPUT** — A01 approves P01 v1. E02 confirms UNAVAILABLE after approval but before the final availability check. | Apply neither transfer. Invalidate approval, set REVIEW_REQUIRED and identify E02's unavailability. | Not run | Pending |
| T10 | AC39 | A01 approves P01 v1. Final checks pass. A database error interrupts the K04 write after the K03 write but before commitment. | Roll back all changes. E05 retains K03 and E06 retains K04. Set EXECUTION_FAILED, invalidate approval, notify A01 with M29 and send no employee success notice. | Not run | Pending |
| T11 | AC31 | **NASTY INPUT** — A01 submits rejection of P01 v1 with reason `""` (zero characters). | Block rejection. Show M21 “Enter an operational reason for rejecting this plan.” | Not run | Pending |
| T12 | AC29 (indirect) | **NASTY INPUT** — A01 opens P01 v1, makes the valid T05 edit in a second tab, then submits approval for v1 from the first tab while v2 is pending. | Block approval of v1. Execute neither version. Require fresh approval of v2. Show M24 “This plan version is outdated. Review the latest version before approval.” | Not run | Pending |

## Coverage

All seven specification criteria have linked tests. AC10 (T01), AC26 (T02, T08), AC27 (T03–T04), AC29 (T05–T06, T12 indirectly), AC37 (T07–T08), AC38 (T09) and AC39 (T10). T06 also checks AC17 and AC18, and T11 checks AC31.

- T05 and T06 intentionally cover edits to P01 v1 while it is PENDING_APPROVAL, before A01 selects **Approve & Execute**.
- T12 relates indirectly to AC29 through the edit that creates v2. Direct support comes from [R33](../docs/requirements/001-continuity-planning.md#r33), [R37](../docs/requirements/001-continuity-planning.md#r37), [M24](../docs/requirements/001-continuity-planning.md#6-exact-system-messages) and [ADR-002](../docs/decisions/ADR-002-human-approval.md).
