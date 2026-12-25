# Availability and transaction evidence

The T09 thread runs appear in the replay traces. The synthetic trigger runs below exercise a change inside the approval transaction. Shorter validity in the correction round was diagnostic only.

## Original fixture

```text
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
| T03 | AC27 | A01 generates a plan for K02 alone. | Create a unique REVIEW_REQUIRED plan. List K02 and the missing qualification, create a persistent in-app M11 for A01 and disable approval and execution. | Not run | Pending |
| T04 | AC27 | **NASTY INPUT** — E02 holds the inspection qualification but has never confirmed availability. A01 generates a plan for K02 at 08:05, five minutes after requesting confirmation. | Treat E02 as UNKNOWN immediately. Exclude E02, flag K02 for missing confirmation, create a unique REVIEW_REQUIRED plan, notify A01 in-app and disable approval and execution. | Not run | Pending |
| T05 | AC29 | Before approval, A01 edits P01 v1 to give K03 to E03 alongside K04 (4 h, 2 active tasks). | Preserve v1 and create P01 v2. Revalidate the whole plan. Both limits pass. Set v2 to PENDING_APPROVAL and require A01 to select **Approve & Execute** for v2 to authorize execution. | Not run | Pending |
| T06 | AC29, AC17, AC18 | **NASTY INPUT** — E03 already owns UNAFFECTED K05, 14:00–15:00 (1 h, 1 active task). Before approval, A01 edits P01 v1 to give E03 both K03 and K04. | Preserve v1 and create P01 v2. Revalidate the whole plan. The 5 h fit, but 3 projected active tasks exceed the limit of 2. Block the assignment and show M15 “The proposed assignment exceeds the company-defined active task limit.” Set v2 to REVIEW_REQUIRED. Leave assignments unchanged. Block both approval and execution of v2. | Not run | Pending |
| T07 | AC37, AC52 | A01 approves P01 v1. Final checks and commitment succeed. | Commit K03 to E02 and K04 to E03 together. Set EXECUTED, log A01, plan ID, version and approval and execution times, preserve complete previous and resulting assignment, arrangement, schedule and deadline for each action in the execution audit record, then create persistent in-app notices for affected employees. | Not run | Pending |
| T08 | AC26, AC37 | A01 approves partial PENDING_APPROVAL plan P02 v1 with K01 remote for E01 and K02 unresolved as in T02. Final checks and commitment succeed. | Apply K01 remote work. Leave K02 unchanged and flagged. Set EXECUTED, record the same audit fields as T07 and notify affected employees only after commitment. | Not run | Pending |
| T09 | AC38 | **NASTY INPUT** — A01 approves P01 v1. E02 confirms UNAVAILABLE after approval but before the final availability check. | Apply neither transfer. Invalidate approval, set REVIEW_REQUIRED and identify E02's unavailability. | Not run | Pending |
| T10 | AC39, AC52 | A01 approves P01 v1. Final checks pass. A database error interrupts the K04 write after the K03 write but before commitment. | Roll back all changes and successful-execution snapshots. E05 retains K03 and E06 retains K04. Set EXECUTION_FAILED, invalidate approval, notify A01 with M29 and create no employee success notification. | Not run | Pending |
| T11 | AC31 | **NASTY INPUT** — A01 submits rejection of P01 v1 with reason `""` (zero characters). | Block rejection. Show M21 “Enter an operational reason for rejecting this plan.” | Not run | Pending |
| T12 | AC29 (indirect) | **NASTY INPUT** — A01 opens P01 v1, makes the valid T05 edit in a second tab, then submits approval for v1 from the first tab while v2 is pending. | Block approval of v1. Execute neither version. Require fresh approval of v2. Show M24 “This plan version is outdated. Review the latest version before approval.” | Not run | Pending |
| T13 | AC53 | A plan contains tasks from Operations and Finance. L01 leads Operations and views the plan. | Show only the plan impact relevant to Operations. Do not reveal Finance task or employee details. Deny plan generation, modification, approval, rejection and execution by L01. | Not run | Pending |
| T14 | AC6 | E01 has an unanswered availability request issued at 08:05. The configured 30-minute timeout expires during the shift. | Keep E01 UNKNOWN, create exactly one persistent in-app reminder for E01 and an in-app notice for A01, and trigger impact analysis. | Not run | Pending |
| T15 | AC54 | E01 and A01 each have a persisted in-app notification. The application is restarted; A01 was offline when their notice was created. | Both recipients can retrieve their own notification after sign-in. Each starts unread; marking it read persists that state across another restart. | Not run | Pending |
| T16 | AC55 | The scheduler stops before E01's response timeout, then starts again before E01's shift ends. | Process the overdue request and create one employee reminder and one administrator notice. Running another cycle or restarting again creates no duplicates. | Not run | Pending |
| T17 | AC7, AC8, AC55 | A request remains pending when E01's shift ends. The scheduler restarts after shift end and later runs during E01's next shift. | Cancel the old request without a reminder or overdue record. If confirmation is still needed, create a new request with the full timeout during the next shift. E01 remains UNKNOWN until explicit confirmation. | Not run | Pending |
| T18 | AC37, AC49, AC54 | Plan execution commits, then one recipient notification fails transiently. A later scheduler cycle runs. | Keep the plan EXECUTED and do not execute it again. Process other recipients independently, retry the failed notice with the same idempotency key, persist one notice per intended recipient and report the notification failure. | Not run | Pending |
| T19 | AC5, AC6 | An employee confirms AVAILABLE with a UTC timestamp; the confirmation reaches its validity or shift-end boundary. | Persist the UTC confirmation and earliest expiry; derive UNKNOWN at expiry without adding an explicit UNKNOWN response. | Automated coverage added in `tests/test_phase2.py` | Covered |
| T20 | AC7, AC8, AC55 | Scheduler cycles run before shift start, at shift start, at timeout, at shift end, after restart and at the next shift. | Send only in-shift requests/reminders; cancel at shift end without a reminder; create one fresh next-shift request with a full timeout. | Automated coverage added in `tests/test_phase2.py` | Covered |
| T21 | AC54 | A recipient receives a notice, reads it, and the service is reopened on the same isolated SQLite file. Another account attempts access. | Preserve unread/read state across reopen and deny access to another recipient's notice. | Automated coverage added in `tests/test_phase2.py` and `tests/test_web_routes.py` | Covered |
| T22 | AC37, AC49, AC52, AC54 | Execution commits but one post-commit recipient notification fails once. | Keep execution committed, preserve complete snapshots, process other eligible recipients, report M35, later deliver the failed recipient notice once and never execute the plan again. | Automated coverage added in `tests/test_phase2.py` | Covered |
| T23 | AC39, AC52 | A technical failure occurs after the first action write but before plan commitment. | Roll back all operational writes and successful-execution snapshots. | Automated coverage added in `tests/test_phase2.py` | Covered |
| T24 | AC53 | A Team Leader is relevant to an employee in a cross-team plan whose task belongs to another team and attempts to submit a cross-team proposal. | Show a safe own-team impact summary without leaking the other task or employee IDs; deny the submission and preserve Administrator-only cross-team proposals. | Automated coverage added in `tests/test_phase2.py` and `tests/test_web_routes.py` | Covered |
| T25 | AC6, AC7 | A still-needed confirmation expires before shift end after a prior employee response. | Derive UNKNOWN and issue a new in-shift request with a full timeout, using a distinct persistent request ID. | Automated coverage added in `tests/test_phase2.py` | Covered |
| T26 | AC8, AC55 | Reminder persistence fails transiently on the due cycle; the following cycle runs. | Roll back the incomplete cycle, retain the request as due, then persist exactly one reminder and continue processing. | Automated coverage added in `tests/test_phase2.py` | Covered |
| T27 | AC7, AC8 | A request receives its one reminder and remains unanswered until shift end. | Cancel the request and timeout at shift end; send no additional reminders and keep availability UNKNOWN. | Automated coverage added in `tests/test_phase2.py` | Covered |

## Coverage

The documented acceptance subset covers AC5–AC8 (T14, T17, T19–T20, T25–T27), AC10 (T01), AC26 (T02, T08), AC27 (T03–T04), AC29 (T05–T06, T12 indirectly), AC37–AC39 (T07–T10, T18, T22–T23), AC49 (T18, T22), AC52 (T07, T10, T19, T22–T23), AC53 (T13, T24), AC54 (T15, T18, T21–T22), and AC55 (T16–T17, T20, T26). T06 also checks AC17 and AC18, and T11 checks AC31. Other ACs remain outside this documented test subset. “Covered” means focused automated assertions exist; it does not claim that each scenario row was replayed exactly as written.

- T05 and T06 intentionally cover edits to P01 v1 while it is PENDING_APPROVAL, before A01 selects **Approve & Execute**.
- T12 relates indirectly to AC29 through the edit that creates v2. Direct support comes from [R33](../docs/requirements/001-continuity-planning.md#r33), [R37](../docs/requirements/001-continuity-planning.md#r37), [M24](../docs/requirements/001-continuity-planning.md#6-exact-system-messages) and [ADR-002](../docs/decisions/ADR-002-human-approval.md).
```

## Clock

```text
Flask after independent scheduler 2027-01-14 485 {'E01': 'AVAILABLE', 'E02': 'AVAILABLE', 'E03': 'AVAILABLE', 'E04': 'UNAVAILABLE', 'E05': 'UNAVAILABLE', 'E06': 'UNAVAILABLE'}
{'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'CURRENT', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T14:00:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'} {'prior': {'id': 'prior', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'CONFIRMED', 'reminder_created': False, 'source_key': 'prior'}}
Flask after independent scheduler 2027-01-14 959 {'E01': 'AVAILABLE', 'E02': 'AVAILABLE', 'E03': 'AVAILABLE', 'E04': 'UNAVAILABLE', 'E05': 'UNAVAILABLE', 'E06': 'UNAVAILABLE'}
{'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'CURRENT', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T14:00:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'} {'prior': {'id': 'prior', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'CONFIRMED', 'reminder_created': False, 'source_key': 'prior'}}
Flask after independent scheduler 2027-01-14 960 {'E01': 'UNKNOWN', 'E02': 'UNKNOWN', 'E03': 'UNKNOWN', 'E04': 'UNKNOWN', 'E05': 'UNKNOWN', 'E06': 'UNKNOWN'}
{'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'EXPIRED', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T14:00:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'} {'prior': {'id': 'prior', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'CONFIRMED', 'reminder_created': False, 'source_key': 'prior'}}
T25 PARTIAL - expiry coincides with shift end
Next day {'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'CURRENT', 'confirmed_at_utc': '2027-01-15T06:00:00Z', 'valid_until_utc': '2027-01-15T14:00:00Z', 'shift_end_at_utc': '2027-01-15T14:00:00Z'}
Shared demo clock and scheduler CLI PASS
```

## Corrected trigger

```text
T09 synthetic Plan(id='P01', version=1, actions=[Action(task_id='K03', employee_id='E02', kind='REASSIGN', start=540, end=660, arrangement='ONSITE', reason='fixture', new_deadline=None), Action(task_id='K04', employee_id='E03', kind='REASSIGN', start=720, end=840, arrangement='ONSITE', reason='fixture', new_deadline=None)], unresolved={}, status='REVIEW_REQUIRED', errors=['E02: confirmed UNAVAILABLE.', 'K03: workplace access not confirmed.'])
{'id': 'E02', 'name': 'Omar', 'skills': ['report', 'support'], 'team': 'Operations', 'shift_start': 480, 'shift_end': 960, 'availability': 'UNAVAILABLE', 'confirmed_at': 485, 'remote_ready': 0, 'remote_supported': True, 'workplace_access': 0, 'safe_for_demo': True} {'4c4474583dc34f16a27fd7433a514055': {'event': 'APPROVAL_ATTEMPT', 'actor': 'A01', 'minute': 485, 'plan_id': 'P01', 'version': 1}, '74c23ee8d190464e981e159e81e9cff8': {'event': 'APPROVAL_INVALIDATED', 'actor': 'A01', 'minute': 485, 'plan_id': 'P01', 'version': 1}}
T25 {'prior': {'id': 'prior', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'CONFIRMED', 'reminder_created': False, 'source_key': 'prior'}, 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z': {'id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T07:05:00Z', 'due_at_utc': '2027-01-14T07:35:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'PENDING', 'reminder_created': False, 'source_key': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z'}}
clock 960 UNKNOWN {'expired': 1, 'cancelled': 0, 'requests': 0, 'reminders': 0, 'notifications': 0}
{'E01': {'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'EXPIRED', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T14:00:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'}} {}
next day 480
```

## Final trigger

```text
T09 synthetic Plan(id='P01', version=1, actions=[Action(task_id='K03', employee_id='E02', kind='REASSIGN', start=540, end=660, arrangement='ONSITE', reason='fixture', new_deadline=None), Action(task_id='K04', employee_id='E03', kind='REASSIGN', start=720, end=840, arrangement='ONSITE', reason='fixture', new_deadline=None)], unresolved={}, status='REVIEW_REQUIRED', errors=['E02: confirmed UNAVAILABLE.', 'K03: workplace access not confirmed.'])
{'id': 'E02', 'name': 'Omar', 'skills': ['report', 'support'], 'team': 'Operations', 'shift_start': 480, 'shift_end': 960, 'availability': 'UNAVAILABLE', 'confirmed_at': 485, 'remote_ready': 0, 'remote_supported': True, 'workplace_access': 0, 'safe_for_demo': True} {'10922d3c62cf4051bb5d0aa53a1eff79': {'event': 'APPROVAL_INVALIDATED', 'actor': 'A01', 'minute': 485, 'plan_id': 'P01', 'version': 1}, '1a274c0d9d244c3ebf8de40c3f6a921f': {'event': 'APPROVAL_ATTEMPT', 'actor': 'A01', 'minute': 485, 'plan_id': 'P01', 'version': 1}}
T25 {'prior': {'id': 'prior', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'CONFIRMED', 'reminder_created': False, 'source_key': 'prior'}, 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z': {'id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T07:05:00Z', 'due_at_utc': '2027-01-14T07:35:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'PENDING', 'reminder_created': False, 'source_key': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z'}}
clock 960 UNKNOWN {'expired': 1, 'cancelled': 0, 'requests': 0, 'reminders': 0, 'notifications': 0}
{'E01': {'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'EXPIRED', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T14:00:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'}} {}
next day 480
```

## Formal T25

```text
initial {'K01': {'id': 'K01', 'title': 'Prepare report', 'employee_id': 'E01', 'skill': 'report', 'start': 540, 'end': 660, 'deadline': 660, 'critical': True, 'priority': 5, 'remote_supported': True, 'arrangement': 'ONSITE', 'obstacle': True, 'active': True, 'optional_skills': [], 'flexible_slot': False, 'safe_for_demo': True, 'deadline_changeable': False, 'original_deadline': 660, 'extension_history': [], 'affected_critical': True, 'completed_at': None}} {} {'K01': 'AFFECTED'}
cycle 2027-01-14 06:04:00+00:00 {'expired': 0, 'cancelled': 0, 'requests': 1, 'reminders': 0, 'notifications': 0} [('shift:E01:2027-01-14', 'PENDING')] ['confirmation-request:shift:E01:2027-01-14:E01'] UNKNOWN
prior {'id': 'shift:E01:2027-01-14', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'PENDING', 'reminder_created': False, 'source_key': 'shift:E01:2027-01-14'}
current {'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'CURRENT', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T07:05:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'} {'demo': {'max_tasks': 2, 'validity_minutes': 60, 'timeout_minutes': 30, 'max_extension_minutes': 60}}
cycle 2027-01-14 07:04:00+00:00 {'expired': 0, 'cancelled': 0, 'requests': 0, 'reminders': 0, 'notifications': 0} [('shift:E01:2027-01-14', 'CONFIRMED')] ['confirmation-request:shift:E01:2027-01-14:E01'] AVAILABLE
cycle 2027-01-14 07:05:00+00:00 {'expired': 1, 'cancelled': 0, 'requests': 1, 'reminders': 0, 'notifications': 0} [('reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'PENDING'), ('shift:E01:2027-01-14', 'CONFIRMED')] ['confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01', 'confirmation-request:shift:E01:2027-01-14:E01'] UNKNOWN
at_expiry {'id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T07:05:00Z', 'due_at_utc': '2027-01-14T07:35:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'PENDING', 'reminder_created': False, 'source_key': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z'}
restart 2027-01-14 07:05:00+00:00 {'expired': 0, 'cancelled': 0, 'requests': 0, 'reminders': 0, 'notifications': 0}
 [('reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'PENDING'), ('shift:E01:2027-01-14', 'CONFIRMED')] ['confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01', 'confirmation-request:shift:E01:2027-01-14:E01'] UNKNOWN
cycle 2027-01-14 07:34:00+00:00 {'expired': 0, 'cancelled': 0, 'requests': 0, 'reminders': 0, 'notifications': 0} [('reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'PENDING'), ('shift:E01:2027-01-14', 'CONFIRMED')] ['confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01', 'confirmation-request:shift:E01:2027-01-14:E01'] UNKNOWN
cycle 2027-01-14 07:35:00+00:00 {'expired': 0, 'cancelled': 0, 'requests': 0, 'reminders': 1, 'notifications': 0} [('reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'REMINDER_SENT'), ('shift:E01:2027-01-14', 'CONFIRMED')] ['availability-missing:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:A01', 'availability-reminder:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01', 'confirmation-request:shift:E01:2027-01-14:E01'] UNKNOWN
restart 2027-01-14 07:36:00+00:00 {'expired': 0, 'cancelled': 0, 'requests': 0, 'reminders': 0, 'notifications': 0}
 [('reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'REMINDER_SENT'), ('shift:E01:2027-01-14', 'CONFIRMED')] ['availability-missing:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:A01', 'availability-reminder:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01', 'confirmation-request:shift:E01:2027-01-14:E01'] UNKNOWN
audit 04bcc6d25e074877ac569bf04d72bec3 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 574, 'scope': 'ADMIN'}
audit 05f0a08a54d2487dbf68534c1ea5b6a2 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 484, 'scope': 'ADMIN'}
audit 07856f082ae14f41b56d9203aac1ac6d {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 574, 'scope': 'ADMIN'}
audit 193beef5ea124461b94c4d640d97a697 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 544, 'scope': 'ADMIN'}
audit 54bb6e6c6d5048119bd37211cba8037c {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 545, 'scope': 'ADMIN'}
audit 638d9a2a263c4a11b3bd48b9a91609dc {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 576, 'scope': 'ADMIN'}
audit 791d34061f66474695233eef8042bca4 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 576, 'scope': 'ADMIN'}
audit 8b640ea90581460d9db455d95435b664 {'event': 'POLICY_UPDATED', 'actor': 'A01', 'minute': 484}
audit 8c702acacfe2404e9afe64c2741c1915 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 575, 'scope': 'ADMIN'}
audit 8ca18a6ec6cc49a794978f4318c27c7e {'event': 'IMPACT_ANALYZED', 'actor': 'scheduler', 'minute': 575, 'employee_id': 'E01', 'request_id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'impacts': {'K01': 'AFFECTED'}}
audit a440e1e04dda47b58884151b9fb443f6 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 545, 'scope': 'ADMIN'}
audit b10dab04efe94cb684cbdeb8dd892975 {'event': 'CONFIRMATION', 'actor': 'E01', 'minute': 485, 'employee_id': 'E01'}
audit bc7ef4754c484fd187a2366482a6e697 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 544, 'scope': 'ADMIN'}
audit cb7d5fd507a74a5ba2e0dcaf05d9de8d {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 545, 'scope': 'ADMIN'}
audit eacfaec185e348638e79ed4c83126255 {'event': 'SCOPED_READ', 'actor': 'A01', 'minute': 484, 'scope': 'ADMIN'}
notifications availability-missing:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:A01 {'id': 'availability-missing:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:A01', 'recipient': 'A01', 'kind': 'AVAILABILITY_MISSING', 'title': 'Availability confirmation is missing', 'body': 'Availability confirmation is missing for Lina. Their availability remains UNKNOWN.', 'payload': {'request_id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01'}, 'created_at_utc': '2027-01-14T07:35:00Z', 'read_at_utc': None, 'state': 'UNREAD'}
notifications availability-reminder:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z {'id': 'availability-reminder:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'recipient': 'E01', 'kind': 'AVAILABILITY_REMINDER', 'title': 'Availability confirmation reminder', 'body': 'Reminder: Please confirm your current availability for work.', 'payload': {'request_id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01'}, 'created_at_utc': '2027-01-14T07:35:00Z', 'read_at_utc': None, 'state': 'UNREAD'}
notifications confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01 {'id': 'confirmation-request:reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z:E01', 'recipient': 'E01', 'kind': 'AVAILABILITY_REQUEST', 'title': 'Availability confirmation requested', 'body': 'Please confirm your current availability for work. You do not need to provide private reasons.', 'payload': {'request_id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01'}, 'created_at_utc': '2027-01-14T07:05:00Z', 'read_at_utc': None, 'state': 'UNREAD'}
notifications confirmation-request:shift:E01:2027-01-14:E01 {'id': 'confirmation-request:shift:E01:2027-01-14:E01', 'recipient': 'E01', 'kind': 'AVAILABILITY_REQUEST', 'title': 'Availability confirmation requested', 'body': 'Please confirm your current availability for work. You do not need to provide private reasons.', 'payload': {'request_id': 'shift:E01:2027-01-14', 'employee_id': 'E01'}, 'created_at_utc': '2027-01-14T06:04:00Z', 'read_at_utc': None, 'state': 'UNREAD'}
confirmation_requests reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z {'id': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T07:05:00Z', 'due_at_utc': '2027-01-14T07:35:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'REMINDER_SENT', 'reminder_created': True, 'source_key': 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z'}
confirmation_requests shift:E01:2027-01-14 {'id': 'shift:E01:2027-01-14', 'employee_id': 'E01', 'business_date': '2027-01-14', 'created_at_utc': '2027-01-14T06:04:00Z', 'due_at_utc': '2027-01-14T06:34:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z', 'state': 'CONFIRMED', 'reminder_created': False, 'source_key': 'shift:E01:2027-01-14'}
availability_confirmations E01 {'employee_id': 'E01', 'status': 'AVAILABLE', 'state': 'EXPIRED', 'confirmed_at_utc': '2027-01-14T06:05:00Z', 'valid_until_utc': '2027-01-14T07:05:00Z', 'shift_end_at_utc': '2027-01-14T14:00:00Z'}
tasks [('K01', 'E01', 'ONSITE', 540, 660, 660)] identical True
clock {'clock': {'date': '2027-01-14', 'minute': 576, 'advanced': True}} statuses {'E01': 'UNKNOWN', 'E02': 'UNKNOWN', 'E03': 'UNKNOWN', 'E04': 'UNKNOWN', 'E05': 'UNKNOWN', 'E06': 'UNKNOWN'}
```

## Source hashes

These identify original local inputs before archival normalization. The source archive and virtual environment are excluded.

```text
71b5bf7970f3d113f259912e936cd715833ea9cfd2c3367115ce8aded12aa00a  .venv/accept82/Report.html
ea283b1d686f9c04ab1589fbe61413c384e5bc08f6ee967bcf0e15d923da5251  .venv/accept82/Review.zip
562ab2651eda3079b0179e833b6b61aa738edb5aa3f383f5ed65370485e86b02  .venv/accept-fixes/replay/Report.md
662f99a107328784e835c9ba1ffc294183aa8d307b6afd3962ee67f3f9fca1d9  .venv/accept-fixes/replay/clock.log
1d5b69170dcffcf25d4af6c271cfbf9a887f4ad916d4020df4932009670a28b7  .venv/accept-fixes/replay/T25.txt
f102fdf5983d2e1a80fbf6100778d34750d47a94ff7fe8956edbb451aee725f3  .venv/accept-fixes/replay/cases.md
```
