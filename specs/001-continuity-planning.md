# 001 — Continuity Plan Generation and Approval

**Approved · Version 1 MVP** · The [detailed requirements](../docs/requirements/001-continuity-planning.md) are authoritative. IDs below refer to that document.

**North Star.** Help organizations complete at least 90% of affected critical tasks by their **original deadlines** without compromising employee safety. This [initial target](../docs/PRODUCT.md) is unvalidated. [R40](../docs/requirements/001-continuity-planning.md#r40) measures extended deadlines separately.

**User stories**

- **US4** — As an employee, I can report unavailability without giving private reasons.
- **US9, US10** — As an authorized administrator, I can generate safe alternatives and see why each action and employee was recommended.
- **US11–US13** — As an authorized administrator, I can edit or remove proposals, approve a complete or partial plan as a unit, or reject it with an operational reason and leave arrangements unchanged.

## Core business rules

- [R10–R13](../docs/requirements/001-continuity-planning.md#r10) — Analyze impact first. Plan for AFFECTED and AT_RISK tasks only.
- [R14–R15](../docs/requirements/001-continuity-planning.md#r14) — Prioritize critical tasks. Prefer remote work, rescheduling, reassignment, a [permitted extension](../docs/requirements/001-continuity-planning.md#r27), then manual review.
- [R18–R25](../docs/requirements/001-continuity-planning.md#r18) — Require confirmed AVAILABLE status, qualifications and capacity within both workload limits. Future work requires renewed confirmation.
- [R29](../docs/requirements/001-continuity-planning.md#r29) — Preventive action needs evidence and a recorded operational reason. Missing information alone cannot justify reassignment or rescheduling.
- [R30–R31](../docs/requirements/001-continuity-planning.md#r30) — Propose safe actions and flag unresolved tasks with reasons. Disable approval if none are executable.
- [R32–R36](../docs/requirements/001-continuity-planning.md#r32) — Keep each task in one active plan at most. Changes to actions or scope require a new version and fresh approval.
- [R37–R39](../docs/requirements/001-continuity-planning.md#r37) — Explicit whole-plan approval triggers immediate revalidation. Commit all approved changes and complete before-and-after execution state together or none.
- [R42–R47](../docs/requirements/001-continuity-planning.md#r42) — Protect privacy and prevent concurrent overload. Use persistent SQLite-backed in-app notifications. Notification failure after commitment never triggers repeat execution.
- [R43](../docs/requirements/001-continuity-planning.md#r43) — Team Leaders see necessary own-team information and only own-team impact in cross-team plans; cross-team proposals and plan mutations remain Administrator-only.

## Exact system messages

| [ID](../docs/requirements/001-continuity-planning.md#6-exact-system-messages) | Message |
|---|---|
| M9 | Continuity plan {plan_id} is ready for review and approval. |
| M10 | A partial continuity plan has been generated. {unresolved_count} tasks require manual review. |
| M11 | No safe and valid operational actions could be proposed. Manual review is required. |
| M19 | Approving this plan authorizes immediate execution if final validation succeeds. |
| M20 | Approve & Execute |
| M28 | Continuity plan {plan_id} has been executed successfully. |
| M29 | Execution failed. All operational changes were rolled back. Review and approve the plan again before retrying. |

## Acceptance criteria

| ID | Given | When | Then |
|---|---|---|---|
| [AC3](../docs/requirements/001-continuity-planning.md#ac3--confirmed-impact) | An employee confirms UNAVAILABLE during required work | Impact analysis runs | Classify the task AFFECTED; see linked authoritative criterion. |
| [AC10](../docs/requirements/001-continuity-planning.md#ac10--remote-work-first) | An eligible AVAILABLE employee cannot reach work | All remote requirements are met | Propose remote work with that employee before reassignment. |
| [AC26](../docs/requirements/001-continuity-planning.md#ac26--partial-plan) | Only some relevant tasks have solutions | Planning ends | Create a partial PENDING_APPROVAL plan, show M10 and list unresolved tasks with reasons. |
| [AC27](../docs/requirements/001-continuity-planning.md#ac27--no-valid-actions) | Relevant tasks have no valid actions | Planning ends | Create a unique REVIEW_REQUIRED plan, list tasks and reasons, alert the administrator and block approval and execution. |
| [AC29](../docs/requirements/001-continuity-planning.md#ac29--modification) | A proposed action | An administrator edits it | Version and revalidate the whole plan. Invalidate prior approval and require fresh approval. |
| [AC37](../docs/requirements/001-continuity-planning.md#ac37--successful-execution) | A valid pending plan | An authorized administrator selects Approve & Execute and final checks pass | Commit all actions together, set EXECUTED, record audit data and notify affected employees after commitment. |
| [AC38](../docs/requirements/001-continuity-planning.md#ac38--failed-validation) | A recommended employee becomes unavailable | Final checks detect this after approval | Block all changes, invalidate approval and set REVIEW_REQUIRED. |
| [AC39](../docs/requirements/001-continuity-planning.md#ac39--atomic-failure) | Approved actions pass validation | A technical error prevents commitment | Roll back all changes, set EXECUTION_FAILED, invalidate approval and send no success notice. |
| [AC52](../docs/requirements/001-continuity-planning.md#ac52--execution-snapshots) | A valid plan has actions with current operational state | The whole plan commits | Preserve previous and resulting assignment, arrangement, schedule and deadline in the execution audit record; rollback leaves no partial success snapshot. |
| [AC53](../docs/requirements/001-continuity-planning.md#ac53--team-leader-view-of-a-cross-team-plan) | A plan affects more than one team | A Team Leader views it or attempts a cross-team submission | Show only own-team tasks, employees and relevant impact; do not expose another team's employee identities or unauthorized details; deny cross-team proposal submission. |
| [AC54](../docs/requirements/001-continuity-planning.md#ac54--persistent-notification-states) | A notification is persisted for a recipient | The recipient signs in after restart and marks it read | Keep it available and retained through the MVP; change it from unread to read. |
| [AC55](../docs/requirements/001-continuity-planning.md#ac55--scheduler-recovery-and-idempotency) | Due work is pending while the scheduler is stopped | The scheduler starts or repeats a cycle | Resume eligible work using Asia/Hebron shift boundaries and do not duplicate reminders or notifications. |

**Out of scope.** [Version 1 excludes](../docs/requirements/001-continuity-planning.md#8-out-of-scope) AI planning, individual action execution, unapproved or scheduled execution, automatic execution retries and automatic reversal. [R47](../docs/requirements/001-continuity-planning.md#r47--notification-delivery-after-commitment) permits the scheduler to retry transient notification failures on later cycles without executing the plan again.

**Related decisions.** [ADR-001 · Rule-based planning](../docs/decisions/ADR-001-rule-based-system.md) · [ADR-002 · Human approval](../docs/decisions/ADR-002-human-approval.md) · [ADR-003 · Employee privacy](../docs/decisions/ADR-003-employee-privacy.md)
