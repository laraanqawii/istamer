# 001 — Continuity Plan Generation and Approval

| Project | Version | Status |
|---|---|---|
| Istamer | 1 MVP | Approved |

## 1. Overview

Istamer analyzes operational disruptions and proposes alternative arrangements for affected and at-risk tasks. An authorized administrator reviews the whole plan before any changes take effect. The [product definition](../PRODUCT.md) and [accepted decisions](#10-related-decisions) govern this feature.

## 2. North Star

> Enable organizations to complete at least 90% of affected critical tasks by their deadlines during disruptions, without compromising employee safety.

This [product target](../PRODUCT.md) is initial, unvalidated and not guaranteed. For this feature, “their deadlines” means original deadlines. An extension never changes the primary measure.

| Metric | Eligible tasks (denominator) | Successful tasks (numerator) |
|---|---|---|
| North Star Rate | Affected critical tasks whose original deadlines are due | Eligible tasks completed on or before their original deadlines |
| Extended Deadline Success Rate | Affected critical tasks with approved and executed extensions whose revised deadlines are due | Eligible tasks completed on or before their revised deadlines |

Calculate each rate as 100 × successful tasks / eligible tasks. See [R40](#r40) and [R41](#r41) for counting and history.

## 3. User Stories

- **US1** — As an employee, I want to confirm or update my availability so that recommendations reflect my circumstances.
- **US2** — As an employee, I want to report that I cannot reach the workplace so that alternatives can be considered.
- **US3** — As an employee, I want to confirm current remote-work readiness so that unsuitable arrangements are avoided.
- **US4** — As an employee, I want to report unavailability without sharing private reasons so that my privacy is protected.
- **US5** — As an employee, I want to receive notice of executed task, schedule, deadline or work arrangement changes so that I know what changed.
- **US6** — As a team leader, I want to identify affected and at-risk tasks in my team so that I can coordinate work.
- **US7** — As a team leader, I want to review proposed redistribution within my team so that I understand its impact.
- **US8** — As an authorized administrator, I want to request impact analysis before a confirmation timeout expires so that I can investigate a risk early.
- **US9** — As an authorized administrator, I want to generate safe, rule-based alternatives so that I can respond to disruptions.
- **US10** — As an authorized administrator, I want to understand each action and employee recommendation so that I can make an informed decision.
- **US11** — As an authorized administrator, I want to modify or remove unsuitable actions before approval so that the plan reflects operational needs.
- **US12** — As an authorized administrator, I want to approve and execute a complete or partial plan after final checks so that safe changes take effect together.
- **US13** — As an authorized administrator, I want to reject a plan with an operational reason so that existing arrangements remain unchanged.
- **US14** — As an authorized administrator, I want to see unresolved tasks and reasons so that I can review them manually.
- **US15** — As an authorized administrator, I want to configure availability, workload and extension settings so that planning follows company policies.
- **US16** — As an authorized administrator, I want to compare original and extended deadline results so that I can evaluate continuity outcomes.

## 4. Definitions and Statuses

Use the [product glossary](../PRODUCT.md) and [ADR-003 availability definitions](../decisions/ADR-003-employee-privacy.md). R5–R9 distinguish confirmation validity from response time. R12 defines task impact, R22–R23 define actual and projected task counts, and R30 defines complete and partial plans.

| Plan status | Meaning |
|---|---|
| `PENDING_APPROVAL` | The plan awaits an authorized administrator's decision. |
| `REVIEW_REQUIRED` | Operational issues or failed validation require review. |
| `EXECUTION_FAILED` | Validation passed but a technical error prevented commitment. |
| `REJECTED` | An authorized administrator declined the plan. |
| `CANCELLED` | The plan is no longer needed or was consolidated into another plan. |
| `EXECUTED` | All approved changes were committed together. |

The first three statuses are active and unexecuted. The last three are historical. Approval is recorded against a specific version immediately before final validation.

## 5. Business Rules

<a id="r1"></a>

### R1 — Rule-based planning

Follow [ADR-001](../decisions/ADR-001-rule-based-system.md). Use predefined rules and verified operational inputs. Identical inputs and conditions must produce the same task order and recommendations. Explain each recommendation.

<a id="r2"></a>

### R2 — Mandatory protections

Apply the [product boundaries](../PRODUCT.md) and all accepted decisions throughout planning, execution and recovery. Urgency, targets, company policy and human approval cannot override safety, privacy, confirmed availability, eligibility, approved hours, workload or mandatory business rules. Never require unsafe travel, unsafe work or overtime. Never penalize employees for disruptions beyond their control.

<a id="r3"></a>

### R3 — Company-defined settings

Each company must define its confirmation timeout, confirmation validity period, maximum active tasks per employee and maximum cumulative deadline extension. Authorized administrators must be able to configure each according to working hours, operational needs and policies. None may be hard-coded.

<a id="r4"></a>

### R4 — Employee confirmation

Employees voluntarily confirm their own availability and remote-work readiness and may update them whenever circumstances change. Record each confirmation timestamp. Allow employees to report unavailability without private reasons and to report inability to reach the workplace separately. Neither administrators nor automation may declare availability on their behalf.

<a id="r5"></a>

### R5 — Missing or outdated confirmation

Under [ADR-003](../decisions/ADR-003-employee-privacy.md), missing or outdated confirmation immediately means UNKNOWN, even before timeout. Only currently confirmed AVAILABLE employees may receive new assignments. UNKNOWN and UNAVAILABLE both block new assignments. Silence or delay proves nothing about absence, work, travel or remote readiness. Preserve assignments and progress pending successful approved changes. Never penalize a delayed or missing response.

<a id="r6"></a>

### R6 — Confirmation expiration

Expire confirmation at the earliest of the company validity period ending, shift end, a new verified disruption that may affect the employee, or authorized administrator reconfirmation requested for a legitimate operational concern. Waiting never extends validity. Apply R5, reassess existing tasks, request reconfirmation when operationally necessary within approved hours, apply the company timeout and revalidate dependent plans before execution.

<a id="r7"></a>

### R7 — Working hours and requests

Use `Asia/Hebron` for local business dates, working-hour checks, shift boundaries, and scheduler decisions. Persist timestamps as UTC. Send requests and reminders only during scheduled working hours. At shift end cancel pending requests and their timeouts, set availability to UNKNOWN and send no further reminders. Do not count cancellation as a missed or overdue response. At the next shift start reassess need. If still necessary issue a new request with the full timeout. Keep UNKNOWN until explicit confirmation. Continue planning with other eligible employees.

<a id="r8"></a>

### R8 — Timeout

If the company response timeout expires during working hours without a response, persist exactly one automatic in-app reminder per expired request, persist an in-app notice for each authorized administrator, keep UNKNOWN, trigger impact analysis and continue safe planning. Retry transient notification processing failures in later scheduler cycles using persistent identifiers and idempotent operations. Leave further follow-up to authorized administrators under R2, R4 and R7.

<a id="r9"></a>

### R9 — Late confirmation

Accept late confirmations, record the new status and timestamp, reevaluate relevant tasks and revalidate dependent proposed or approved plans. Changes require fresh approval under R33.

<a id="r10"></a>

### R10 — Impact analysis triggers

Maintain normal operations when no disruption requires intervention. Analyze impact before generation whenever an employee reports inability to reach work, confirms unavailability, misses a confirmation timeout or changes availability or remote readiness in a way that may affect existing tasks. Also analyze when a verified disruption is recorded or an authorized administrator requests analysis or planning for a potential delay or availability concern, even before timeout.

<a id="r11"></a>

### R11 — Operational warnings

Employee-reported changes, missing expected progress updates, administrator-reported communication difficulties, verified disruptions and expired confirmations trigger verification or analysis. Missing progress does not prove work stopped. Do not use surveillance. Immediate detection of connectivity loss is not guaranteed.

<a id="r12"></a>

### R12 — Task impact

Evaluate availability, remote readiness, requirements, priority, deadlines and verified disruptions.

- **AFFECTED** — A confirmed obstacle prevents work under current arrangements. This includes UNAVAILABLE during required work, inability to reach a required workplace, inability to work remotely when necessary or a verified disruption preventing completion even for an AVAILABLE employee.
- **AT_RISK** — Impact is uncertain because availability is UNKNOWN, required readiness or task information is missing, a verified disruption threatens completion or the deadline, or an administrator identifies a potential delay needing investigation.
- **UNAFFECTED** — Current confirmed information supports completion under existing arrangements and no known disruption threatens it.

<a id="r13"></a>

### R13 — Impact outcomes

Consider AFFECTED and AT_RISK tasks for planning or manual review. Request confirmation or clarification for missing information. Preserve UNAFFECTED assignments and exclude them from alternative planning unless conditions change. Apply R30 for generation and R36 for active, unexecuted plans.

<a id="r14"></a>

### R14 — Task processing order

Sort sequentially by critical tasks first, AFFECTED before AT_RISK within equal criticality, higher company-defined priority, earliest deadline and lowest task ID. Never invent missing priority, deadline or criticality. Protect existing commitments and recalculate capacity after each proposed assignment.

<a id="r15"></a>

### R15 — Planning action order

Prefer the least disruptive safe and valid option in this order. Keep the original employee and switch to remote work, reschedule within the current deadline, reassign, propose a permitted extension, then flag for manual review. Consider task requirements, urgency, priority, deadlines and workload. Manual review is never executable.

<a id="r16"></a>

### R16 — Remote work

Keep the original employee only when currently AVAILABLE for the proposed remote work, both job and task support it, and the employee confirms current remote readiness. Check relevant equipment, connectivity, safety and business requirements.

<a id="r17"></a>

### R17 — Rescheduling

Propose a different permitted working time within the current approved deadline. Respect availability and reconfirmation, working hours, existing schedules, workload, priorities and task requirements.

<a id="r18"></a>

### R18 — Eligibility

Before ranking, exclude anyone without current confirmed AVAILABLE status, all required skills and qualifications, task-specific working arrangements, required remote readiness, sufficient time and active task capacity, or a feasible schedule meeting the deadline within approved hours under R24. All safety, privacy and business checks must pass.

<a id="r19"></a>

### R19 — Employee ranking

Break ties sequentially by greatest remaining workload capacity, fewest active tasks, highest additional skills score, earliest feasible completion, same team or department, then lowest employee ID. Include existing and proposed commitments under R21–R24. Explain the result using operational facts only. Never rank by location or sensitive information.

<a id="r20"></a>

### R20 — Additional skills

Give one point per unique verified employee skill matching the task's optional additional skills. Exclude required, duplicate, unrelated, missing and unverified skills. No optional list means zero for all. Lack of optional skills never excludes a candidate. Explain contributing skills when this criterion matters. Use the score only for task suitability.

<a id="r21"></a>

### R21 — Time-based capacity

For each relevant period before the applicable deadline, calculate capacity separately.

- **Confirmed available capacity** = remaining approved working time covered by current valid availability minus existing and proposed remaining workload in that period.
- **Conditional future capacity** = future scheduled working time minus existing and proposed workload in those future periods.

Use estimated remaining durations and the additional work required. Do not count overlapping time or work twice. Check priorities, schedules, deadlines and limits. Protect existing commitments. Conditional capacity may support R24 planning only. It cannot confirm future availability or authorize work. If capacity or duration cannot be verified, consider another eligible employee or safe alternative, otherwise flag for review. Never invent estimates.

<a id="r22"></a>

### R22 — Active tasks

Count each unique task ID once while the employee retains responsibility. Include assigned tasks not started, in progress, paused, blocked or scheduled for future periods, including conditional periods. Exclude completed, canceled, unassigned and successfully transferred tasks from the former employee's count. Multiple days, actions, schedule changes, extensions and work arrangement changes do not multiply the count.

<a id="r23"></a>

### R23 — Projected workload

Recalculate after each proposed assignment and for the complete plan. Include incoming and outgoing reassignments within this plan. Both time capacity and the maximum active task count must pass for each employee. Other unexecuted proposals are not actual assignments. Proposals change actual counts only after successful commitment. Revalidate actual and projected workloads under R37 and R46.

<a id="r24"></a>

### R24 — Multi-period scheduling

A currently AVAILABLE eligible employee may begin a task exceeding current confirmed capacity if it can be safely divided, fits the deadline and respects all commitments and policies. Each period needs sufficient scheduled capacity within approved hours. Distinguish confirmed periods from conditional future periods in recommendations. Mark dependent completion estimates conditional. Approval can establish a future schedule but cannot authorize future work without renewed confirmation. If division, timing or information is insufficient, evaluate other valid actions.

<a id="r25"></a>

### R25 — Continuation

Preserve one task ID, assigned employee, progress, remaining duration, current approved deadline and proposed periods across shifts. Recalculate remaining duration and capacity when operational information changes. Require renewed availability before continuing beyond confirmation coverage. On expiration mark remaining work as requiring reconfirmation, preserve assignment and progress, reevaluate impact and apply R5–R9 and contingency planning.

<a id="r26"></a>

### R26 — Extension eligibility

When earlier safe actions cannot meet the current approved deadline, consider only changeable deadlines. Calculate the earliest feasible completion using remaining duration, skills, availability, remote readiness, capacity, commitments, deadlines, hours, schedules, priorities, requirements and policies. Apply R24 to conditional estimates. For AT_RISK tasks require supported deadline risk.

<a id="r27"></a>

### R27 — Cumulative extension limit

Additional extensions require a prior approved and executed extension, a legitimate operational reason and fresh evaluation under R26. Total extension = proposed new deadline − original deadline. Never reset the maximum after an extension. If timing is unreliable, the deadline is fixed or the cumulative limit would be exceeded, preserve the current deadline, explain why and flag for manual review.

<a id="r28"></a>

### R28 — Deadline history

Display original, current approved and proposed deadlines, requested extension duration and operational reason. Each extension requires fresh whole-plan approval, revalidation and successful atomic execution before changing the current deadline. Preserve every approved deadline, cumulative duration, reasons and approval and execution history under R41.

<a id="r29"></a>

### R29 — Preventive action

Keep AT_RISK arrangements unless preventive action is justified. Explain the risk, uncertainty or missing information, possible impact, proposal and expected benefit. Execution requires an authorized administrator to confirm and record a legitimate operational need, supporting operational evidence, all mandatory checks, no conflicts or unnecessary duplicate work, whole-plan approval and final revalidation. Missing information alone cannot justify reassignment or rescheduling. Flag actions that cannot be safely validated for review.

<a id="r30"></a>

### R30 — Planning outcomes

Give each new plan a unique ID. If all relevant tasks have solutions, create a complete PENDING_APPROVAL plan. If only some do, create a partial PENDING_APPROVAL plan and identify unresolved tasks separately. With relevant tasks but no safe executable action, create a REVIEW_REQUIRED plan under R31. With no affected or at-risk tasks, create no plan. Never wait indefinitely for employee responses.

<a id="r31"></a>

### R31 — Manual review

Flag each unresolved task with its actual validation reasons, such as missing availability, readiness, qualifications or information, insufficient capacity, conflicts, deadline restrictions or safety rules. Never invent reasons or actions. For zero executable actions include all unresolved tasks, notify the authorized administrator, preserve arrangements and disable approval and execution. Administrators may review explanations, correct permitted operational information, request confirmation, introduce valid actions or request regeneration. Return to PENDING_APPROVAL only after at least one valid executable action exists, the whole plan passes validation and remaining unresolved tasks are identified. Apply R33 to changes.

<a id="r32"></a>

### R32 — Overlapping plans

A task may belong to only one active, unexecuted plan at a time. Use current confirmed information to reevaluate all relevant tasks and actions, include newly relevant tasks, and recalculate eligibility and capacity. Prevent duplicates, schedule conflicts and inconsistent deadlines.

- Update an overlapping PENDING_APPROVAL plan under R33.
- Reevaluate a REVIEW_REQUIRED plan in place under R31.
- For EXECUTION_FAILED preserve the failure history and require administrator review before incorporating updated actions into a recoverable plan. Apply R39.
- Consolidate overlapping active plans into one, preserving all versions, decisions and failures. Cancel superseded plans with a recorded consolidation reason. Maintain unique membership throughout. Carry forward mandatory administrator review for any failed plan. Require fresh explicit approval and successful revalidation. Never execute or retry automatically on consolidation.
- Preserve historical REJECTED, CANCELLED and EXECUTED plans. Use new planning when needed, respecting committed changes.

<a id="r33"></a>

### R33 — Versioning

Changes to proposed actions or task scope create a new version of the same plan. Preserve prior versions, invalidate previous approval and validate the entire update. Require fresh explicit approval of the latest valid version. Return valid executable updates to PENDING_APPROVAL. Use REVIEW_REQUIRED when validation fails or no valid actions remain with outstanding risks. Do not create a version for unchanged inputs and recommendations. Apply R36 when the need ends.

<a id="r34"></a>

### R34 — Administrator review

Show affected and at-risk tasks, actions and explanations, recommended employees, relevant availability and capacity, schedule, arrangement and deadline changes, and unresolved tasks. Authorized administrators may approve or reject the whole plan, modify or remove individual proposals, or request regeneration. Recheck remaining actions for conflicts and flag newly unresolved tasks. Never approve or execute individual actions independently. A safe partial plan is approved as one unit.

<a id="r35"></a>

### R35 — Rejection

Require a clear operational reason without prohibited or unnecessary personal details. Set REJECTED, invalidate approval and preserve the immutable plan and decision history. Log administrator ID, plan ID, version, reason and timestamp. Preserve arrangements and outstanding review flags. Send no employee change confirmation. Never approve or execute the rejected plan.

On administrator request generate a new unique plan using latest confirmed information, fresh impact, eligibility and capacity checks and applicable rejection reasons. Apply R30 and require independent approval. Never regenerate indefinitely or repeat rejected recommendations without explanation.

<a id="r36"></a>

### R36 — Cancellation and partial resolution

Automatically cancel an active, unexecuted plan (PENDING_APPROVAL, REVIEW_REQUIRED or EXECUTION_FAILED) only when current, reliable operational information confirms that all associated tasks are UNAFFECTED, existing arrangements remain feasible and no unresolved operational risk requires intervention. Silence, expiration and unverified information cannot establish resolution.

Set CANCELLED, record the cancellation reason and timestamp, invalidate any remaining approval, release active task membership and clear obsolete flags. Preserve all previous versions, decisions, approval records and execution failure history. Notify the authorized administrator with M31 and leave existing operational arrangements unchanged. Disable approval, execution and retry. Never reactivate a CANCELLED plan. Cancelling an EXECUTION_FAILED plan never authorizes an automatic retry. Leave previously executed plans unchanged. Analyze later disruptions anew.

If only some tasks recover, remove unnecessary proposals, reassess remaining tasks, eligibility and capacity, and apply R31–R33. Never reverse executed changes automatically. Restoration requires a new validated, explicitly approved plan.

<a id="r37"></a>

### R37 — Approval and final revalidation

Under [ADR-002](../decisions/ADR-002-human-approval.md), explain that **Approve & Execute** authorizes immediate execution on successful final validation. Record the authorized administrator's explicit approval of the current whole version and immediately check current availability, applicable remote readiness, skills, qualifications, actual and projected workloads, task limits, hours, requirements, schedules, deadlines, extension limits, preventive justification, safety, privacy, mandatory rules, action consistency and valid current-version approval.

If any check fails, apply nothing, invalidate approval, set REVIEW_REQUIRED and explain failures. Require successful validation and fresh approval. Never execute a pending, rejected, cancelled, outdated or invalid plan.

<a id="r38"></a>

### R38 — Atomic execution

After final validation, commit all approved assignments, work arrangements, schedule and deadline changes as one unit. In the existing execution audit record, persist each action's complete previous and resulting employee assignment, work arrangement, schedule and deadline. Commit these snapshots atomically with the operational changes and execution status; a rolled-back execution must not retain a partial successful-execution snapshot. Set EXECUTED, record administrator, plan version, approval and execution times, and create persistent in-app notifications for affected employees under R47 only after the operational commitment succeeds. Prevent duplicate execution of the same version. Execution applies operational changes within Istamer without completing tasks. Keep unresolved partial-plan tasks flagged and conditional periods subject to reconfirmation.

<a id="r39"></a>

### R39 — Execution failure and recovery

On technical failure before successful commitment, stop and roll back all changes. Restore assignments, arrangements, schedules and deadlines. Set EXECUTION_FAILED, invalidate approval for execution, retain approval and attempt history, record a privacy-safe failure reason and notify the authorized administrator. Send no employee success notices. Require administrator review, fresh explicit approval and full revalidation before any retry. Apply R33 to modifications. Never retry automatically.

<a id="r40"></a>

### R40 — Metric eligibility

For each metric in section 2 count each task once per reporting period. Include unresolved and overdue eligible tasks. Exclude AT_RISK-only tasks unless they become AFFECTED. Never count incomplete tasks as successes. Display N/A for an empty denominator. Report rates separately for organizational continuity only. Never use them to evaluate individuals.

<a id="r41"></a>

### R41 — Measurement history

Preserve original and current approved deadlines, actual completion timestamp, whether the task was critical and affected, and the extension history in R28. Never overwrite or remove the original deadline because of an extension. Apply R44.

<a id="r42"></a>

### R42 — Employee data minimization

Apply [ADR-003](../decisions/ADR-003-employee-privacy.md) to all planning inputs, displays, processing and storage. Use only necessary permitted information. Optional data remains voluntary and removable without penalty. Keep prohibited and unnecessary personal data out of proposals, explanations, reasons, notices and logs. Never infer availability or rank employees from location, online or device activity or silence.

<a id="r43"></a>

### R43 — Role-based access

Enforce ADR-003 role-based access and least privilege. Employees manage their own availability and permitted profile information and see their tasks and approved changes. They cannot change permissions or verified qualifications independently. Team leaders see only their own team's employees and tasks and relevant team proposals. For a cross-team plan, expose only the impact relevant to the Team Leader's own team; do not expose other teams' employee identities or unauthorized details. Team Leaders may not submit cross-team proposals. Cross-team proposals are restricted to authorized administrators. Team Leaders do not gain plan generation, modification, approval, rejection, or execution authority. Only authorized administrators manage company settings and decide plans within their authority.

<a id="r44"></a>

### R44 — Protection and audit

Apply all mandatory lifecycle safeguards in [ADR-003 section 5](../decisions/ADR-003-employee-privacy.md), including transparency, misuse reporting, secure handling and authentication, fictional data for development, testing and demonstrations, audit, retention and deletion. Log sensitive access, modifications, deletions and administrative actions. Keep versions and decisions under applicable retention policies without unnecessary personal details. Apply retention to logs and backups. Retain notifications and execution audit records throughout the MVP lifecycle, without automatic deletion during the MVP. This does not define post-MVP retention or replace other applicable data-retention requirements.

<a id="r45"></a>

### R45 — Notification restrictions

Respect applicable employee working-hour restrictions. Never require work or replies outside approved hours. Direct unresolved risk notices to authorized administrators within their working hours. Include only necessary operational details. Apply R47 to success messages.

<a id="r46"></a>

### R46 — Concurrent execution consistency

Concurrent execution must not bypass validation. Reflect successful changes in other plans' checks before committing their changes. Reevaluate affected requirements when another execution changes shared capacity or operational facts. Block invalid plans under R37. The combined committed result must satisfy every mandatory rule without conflicts or partial changes.

<a id="r47"></a>

### R47 — Notification delivery after commitment

Use persistent SQLite-backed in-app notifications; Version 1 does not send email, SMS, or notifications through third-party services. A notification is available to its intended recipient when its record is successfully persisted. Support unread and read states. Persist administrator notices so they remain available when the administrator signs in, including when the administrator was offline when the notice was created. Send employee change confirmations only after successful whole-plan commitment. A later notification failure leaves the plan EXECUTED and all changes applied. Retry transient notification processing failures in later scheduler cycles using persistent identifiers and idempotent operations. A failed notification must not block processing other eligible notifications. Distinguish notification failure from R39 and report it with M35. Never invalidate completed execution or execute the plan again because of notification failure. Advanced permanent-failure handling and retry limits are Future Work. Apply the same in-app channel to confirmation requests, reminders and administrator notices required by R7–R8 and other applicable rules, subject to their working-hour restrictions.

## 6. Exact System Messages

Replace placeholders only with verified, permitted operational details. Apply R42–R45 to all messages.

| ID | Trigger | Exact message |
|---|---|---|
| M1 | Confirmation request | Please confirm your current availability for work. You do not need to provide private reasons. |
| M2 | Confirmation received | Your availability has been updated successfully. |
| M3 | Confirmation expired | Your availability confirmation has expired. Please confirm your current availability. |
| M4 | Reminder | Reminder: Please confirm your current availability for work. |
| M5 | Remote readiness | Please confirm whether you are currently able to work remotely. |
| M6 | Continuation | Please confirm your availability before continuing work on task {task_id}. |
| M7 | Missing confirmation | Availability confirmation is missing for {employee_name}. Their availability remains UNKNOWN. |
| M8 | No impact | No affected or at-risk tasks were identified. No continuity plan is required. |
| M9 | Complete plan | Continuity plan {plan_id} is ready for review and approval. |
| M10 | Partial plan | A partial continuity plan has been generated. {unresolved_count} tasks require manual review. |
| M11 | No actions | No safe and valid operational actions could be proposed. Manual review is required. |
| M12 | Unresolved task | Task {task_id} requires manual review. Reason: {reason}. |
| M13 | Conditional schedule | This schedule depends on future availability confirmation. Future working periods are not guaranteed. |
| M14 | Capacity | The proposed assignment exceeds the employee's available workload capacity. |
| M15 | Task limit | The proposed assignment exceeds the company-defined active task limit. |
| M16 | Missing workload data | Workload capacity cannot be verified because required information is missing. |
| M17 | Extension unavailable | A valid deadline extension cannot be proposed. Reason: {reason}. |
| M18 | Preventive justification | Record a legitimate operational reason before approving this preventive action. |
| M19 | Approval explanation | Approving this plan authorizes immediate execution if final validation succeeds. |
| M20 | Approval action | Approve & Execute |
| M21 | Missing reason | Enter an operational reason for rejecting this plan. |
| M22 | Rejected | Continuity plan {plan_id} has been rejected. No operational changes were applied. |
| M23 | Modified | A new version of this plan has been created. Previous approval is no longer valid. |
| M24 | Outdated version | This plan version is outdated. Review the latest version before approval. |
| M25 | Approval disabled | This plan cannot be approved because it contains no executable actions. |
| M26 | Unauthorized | You are not authorized to approve this continuity plan. |
| M27 | Revalidation failure | Execution was blocked because the plan no longer satisfies mandatory requirements. Review the following issues: {validation_issues}. |
| M28 | Success | Continuity plan {plan_id} has been executed successfully. |
| M29 | Execution failure | Execution failed. All operational changes were rolled back. Review and approve the plan again before retrying. |
| M30 | Duplicate execution | This plan version has already been executed. |
| M31 | Cancellation | Continuity plan {plan_id} has been cancelled because all associated tasks are now unaffected. |
| M32 | Consolidation | Continuity plan {plan_id} has been cancelled because its relevant tasks were consolidated into plan {retained_plan_id}. |
| M33 | Employee change | An approved change to task {task_id} has been applied. Change: {approved_change}. |
| M34 | No eligible data | N/A |
| M35 | Delivery failure | Continuity plan {plan_id} was executed successfully, but one or more notifications could not be delivered. |

## 7. Acceptance Criteria

### AC1 — No operational impact

**Related Rules** [R10](#r10), [R12](#r12), [R13](#r13), [R30](#r30)

**Given** a verified disruption and only UNAFFECTED tasks

**When** analysis finishes

**Then** show M8, create no plan and preserve arrangements.

### AC2 — Early administrator request

**Related Rules** [R5](#r5), [R10](#r10)

**Given** a response is pending before timeout

**When** an authorized administrator requests analysis

**Then** analyze immediately without assuming availability.

### AC3 — Confirmed impact

**Related Rules** [R10](#r10), [R12](#r12)

**Given** an employee confirms UNAVAILABLE during required work

**When** analysis runs

**Then** classify the task AFFECTED.

### AC4 — Unknown availability

**Related Rules** [R5](#r5), [R12](#r12), [R18](#r18)

**Given** confirmation is missing with no confirmed obstacle

**When** analysis runs

**Then** classify the task AT_RISK and block new assignments to that employee.

### AC5 — Expiration

**Related Rules** [R5](#r5), [R6](#r6)

**Given** a valid confirmation

**When** any R6 expiration condition first occurs

**Then** set UNKNOWN, block new assignments and reevaluate existing tasks.

### AC6 — Timeout

**Related Rules** [R3](#r3), [R8](#r8), [R10](#r10)

**Given** an unanswered request during working hours

**When** the configured timeout expires during the shift

**Then** create exactly one persistent in-app M4 for the employee and an in-app M7 for the authorized administrator, retain UNKNOWN and trigger analysis.

### AC7 — Shift end

**Related Rules** [R6](#r6), [R7](#r7)

**Given** a request pending before timeout

**When** the shift ends

**Then** cancel request and timeout, set UNKNOWN, send no further reminder and record no overdue response.

### AC8 — Next shift

**Related Rules** [R3](#r3), [R7](#r7)

**Given** a request canceled at shift end

**When** the next shift starts and confirmation is still needed

**Then** issue a fresh request with the full timeout through the in-app workflow and keep UNKNOWN pending confirmation.

### AC9 — Late response

**Related Rules** [R4](#r4), [R9](#r9), [R33](#r33)

**Given** an expired response timeout

**When** the employee confirms availability

**Then** record status and timestamp, reevaluate tasks and revalidate dependent plans.

### AC10 — Remote work first

**Related Rules** [R15](#r15), [R16](#r16)

**Given** an AVAILABLE employee unable to reach work who meets every remote requirement

**When** the task supports remote work

**Then** propose remote work with that employee before reassignment.

### AC11 — Rescheduling

**Related Rules** [R15](#r15), [R17](#r17)

**Given** remote work is unsuitable

**When** the original employee can safely work at another permitted time before the deadline

**Then** propose rescheduling before reassignment.

### AC12 — Eligibility filter

**Related Rules** [R18](#r18), [R19](#r19)

**Given** the candidate with greatest capacity lacks a required qualification

**When** candidates are ranked

**Then** exclude that candidate before ranking.

### AC13 — Employee tie

**Related Rules** [R1](#r1), [R19](#r19)

**Given** eligible employees tied except for ID

**When** planning repeats with identical inputs

**Then** consistently recommend the lowest employee ID.

### AC14 — Additional skills

**Related Rules** [R19](#r19), [R20](#r20)

**Given** eligible candidates tied on capacity and count

**When** one has more unique verified optional matches

**Then** prefer that candidate and explain the contributing skills.

### AC15 — Task order

**Related Rules** [R14](#r14)

**Given** a critical AT_RISK task and non-critical AFFECTED task competing for capacity

**When** planning runs

**Then** evaluate the critical task first.

### AC16 — Insufficient time

**Related Rules** [R18](#r18), [R21](#r21), [R23](#r23), [R24](#r24)

**Given** work exceeds confirmed capacity and no safe conditional schedule exists

**When** the assignment is evaluated

**Then** exclude it and consider another safe alternative.

### AC17 — Task limit

**Related Rules** [R3](#r3), [R22](#r22), [R23](#r23)

**Given** sufficient hours but a proposal exceeds the active task limit

**When** the assignment is evaluated

**Then** block it and show M15.

### AC18 — Projected workload

**Related Rules** [R21](#r21), [R23](#r23)

**Given** two assignments fit individually but overload an employee together

**When** the complete plan is checked

**Then** prevent the overload without changing actual assignments.

### AC19 — Multi-day count

**Related Rules** [R22](#r22), [R24](#r24), [R25](#r25)

**Given** one task spans multiple days

**When** active tasks are counted

**Then** count its ID once.

### AC20 — Conditional schedule

**Related Rules** [R21](#r21), [R24](#r24), [R25](#r25)

**Given** a divisible task exceeds confirmed time but sufficient conditional capacity exists

**When** a multi-period schedule is proposed

**Then** distinguish confirmed and conditional periods, show M13 and require reconfirmation before continuation.

### AC21 — Missing duration

**Related Rules** [R21](#r21), [R31](#r31)

**Given** required workload or duration data is missing

**When** capacity is evaluated

**Then** invent no estimate and consider another eligible employee or flag manual review.

### AC22 — Preventive justification

**Related Rules** [R29](#r29), [R37](#r37)

**Given** a supported AT_RISK proposal

**When** approval is attempted without a recorded operational need

**Then** block approval and show M18.

### AC23 — Missing information alone

**Related Rules** [R5](#r5), [R13](#r13), [R29](#r29)

**Given** UNKNOWN availability without other supporting evidence

**When** reassignment is considered

**Then** preserve assignment and request clarification or flag review.

### AC24 — Extension proposal

**Related Rules** [R26](#r26), [R27](#r27), [R28](#r28)

**Given** earlier actions cannot meet a changeable deadline

**When** a feasible completion within the limit exists

**Then** propose the earliest such deadline, display R28 details and preserve the actual deadline.

### AC25 — Cumulative limit

**Related Rules** [R3](#r3), [R27](#r27), [R28](#r28)

**Given** a previously executed extension

**When** a further proposal exceeds the maximum from the original deadline

**Then** block it, preserve the current deadline and flag review.

### AC26 — Partial plan

**Related Rules** [R30](#r30), [R31](#r31), [R34](#r34)

**Given** only some relevant tasks have solutions

**When** planning finishes

**Then** create a partial PENDING_APPROVAL plan, show M10 and identify unresolved tasks and reasons.

### AC27 — No valid actions

**Related Rules** [R30](#r30), [R31](#r31)

**Given** relevant tasks without any valid executable action

**When** planning finishes

**Then** create a unique REVIEW_REQUIRED plan, disable approval and execution, list tasks and reasons and notify the administrator.

### AC28 — Overlapping pending plans

**Related Rules** [R32](#r32), [R33](#r33)

**Given** analysis spans multiple pending plans

**When** planning updates

**Then** consolidate tasks once, cancel superseded plans and record reasons.

### AC29 — Modification

**Related Rules** [R33](#r33), [R34](#r34), [R37](#r37)

**Given** a proposed action

**When** an administrator changes it

**Then** create a new version, invalidate prior approval, revalidate the whole plan and require new approval.

### AC30 — Last action removed

**Related Rules** [R31](#r31), [R33](#r33), [R34](#r34)

**Given** one executable action and remaining unresolved tasks

**When** the administrator removes that action

**Then** set REVIEW_REQUIRED and disable approval and execution.

### AC31 — Missing rejection reason

**Related Rules** [R35](#r35)

**Given** an administrator reviewing a proposal

**When** rejection is attempted without a reason

**Then** block rejection and show M21.

### AC32 — Rejection

**Related Rules** [R35](#r35), [R44](#r44)

**Given** a valid operational reason

**When** the authorized administrator rejects the plan

**Then** set REJECTED, preserve the required audit record, apply no changes and disable future approval and execution.

### AC33 — Regeneration

**Related Rules** [R30](#r30), [R35](#r35)

**Given** a rejected plan and valid alternatives

**When** an administrator requests regeneration

**Then** use current data, consider the reason, issue a new plan ID and require independent approval.

### AC34 — Automatic cancellation

**Related Rules** [R12](#r12), [R36](#r36)

**Given** an active, unexecuted plan in PENDING_APPROVAL, REVIEW_REQUIRED or EXECUTION_FAILED

**When** current, reliable operational information confirms that all associated tasks are UNAFFECTED, existing arrangements remain feasible and no unresolved operational risk requires intervention

**Then** set CANCELLED, record the reason and timestamp, invalidate any remaining approval, release active task membership, clear obsolete flags and disable approval, execution and retry. Preserve all previous versions, decisions, approval records and execution failure history. Send M31 to the authorized administrator. Leave existing operational arrangements and previously executed plans unchanged.

### AC35 — Partial resolution

**Related Rules** [R33](#r33), [R36](#r36)

**Given** some pending tasks become UNAFFECTED

**When** reevaluation runs

**Then** remove obsolete actions, recalculate capacity, version scope or action changes and revalidate.

### AC36 — Unauthorized approval

**Related Rules** [R37](#r37), [R43](#r43)

**Given** a user lacking approval authority

**When** they attempt approval

**Then** deny approval, show M26 and change nothing.

### AC37 — Successful execution

**Related Rules** [R37](#r37), [R38](#r38), [R44](#r44), [R47](#r47)

**Given** a valid plan awaiting approval

**When** an authorized administrator selects Approve & Execute and final checks pass

**Then** commit all actions and their complete before-and-after execution snapshots together, set EXECUTED, record required audit data, and create persistent in-app notifications for affected employees after commitment.

### AC38 — Failed validation

**Related Rules** [R18](#r18), [R37](#r37)

**Given** a recommended employee becomes unavailable

**When** final validation detects this after approval

**Then** block all changes, invalidate approval and set REVIEW_REQUIRED.

### AC39 — Atomic failure

**Related Rules** [R38](#r38), [R39](#r39), [R47](#r47)

**Given** multiple approved actions pass validation

**When** a technical error prevents commitment

**Then** roll back all changes and snapshots, set EXECUTION_FAILED, invalidate approval and create no employee success notification.

### AC40 — Retry

**Related Rules** [R37](#r37), [R39](#r39)

**Given** an EXECUTION_FAILED plan

**When** retry is attempted without fresh approval

**Then** block execution.

### AC41 — Duplicate execution

**Related Rules** [R38](#r38)

**Given** an executed version

**When** execution is requested again

**Then** apply no changes and show M30.

### AC42 — Privacy

**Related Rules** [R4](#r4), [R42](#r42)

**Given** an employee provides no private reason

**When** they confirm unavailability

**Then** accept the status without requiring sensitive information.

### AC43 — No inference

**Related Rules** [R5](#r5), [R11](#r11), [R42](#r42)

**Given** no current confirmation

**When** the employee logs in, is online or has a recorded general residential area

**Then** keep UNKNOWN regardless of those observations.

### AC44 — Deadline measurement

**Related Rules** [R28](#r28), [R40](#r40), [R41](#r41)

**Given** an affected critical task completed after its original deadline but before its executed extended deadline

**When** both deadlines are due

**Then** count it as unsuccessful for the North Star and successful for the extended rate.

### AC45 — No eligible data

**Related Rules** [R40](#r40)

**Given** an empty metric denominator

**When** results are displayed

**Then** show M34 instead of 0% or 100%.

### AC46 — No automatic reversal

**Related Rules** [R36](#r36), [R38](#r38)

**Given** an executed plan

**When** the disruption ends

**Then** retain changes unless a new validated and approved restoration plan executes.

### AC47 — Confirmation expires mid-task

**Related Rules** [R5](#r5), [R6](#r6), [R24](#r24), [R25](#r25)

**Given** a partially completed multi-day task

**When** confirmation expires without renewal

**Then** set UNKNOWN, require reconfirmation for remaining work, preserve assignment and progress and reassess impact.

### AC48 — Concurrent overload

**Related Rules** [R21](#r21), [R23](#r23), [R37](#r37), [R38](#r38), [R46](#r46)

**Given** two individually valid plans together exceed an employee's workload limit

**When** execution is attempted concurrently

**Then** prevent both conflicting assignments from committing together and block the invalid plan for review.

### AC49 — Delivery failure

**Related Rules** [R38](#r38), [R39](#r39), [R45](#r45), [R47](#r47)

**Given** all changes have committed

**When** an employee notification fails

**Then** retain EXECUTED and all changes, distinguish in-app notification failure with M35 and never repeat execution.

### AC50 — Overlap during review

**Related Rules** [R31](#r31), [R32](#r32), [R33](#r33)

**Given** a task in a REVIEW_REQUIRED plan

**When** new analysis identifies it again

**Then** reevaluate without duplicate active membership and keep approval disabled until validation requirements pass.

### AC51 — Overlap after failure

**Related Rules** [R32](#r32), [R33](#r33), [R39](#r39)

**Given** a task in an EXECUTION_FAILED plan

**When** analysis identifies it again

**Then** preserve failure history, prevent duplicate membership and require administrator review, fresh approval and successful revalidation before execution.

<a id="ac52--execution-snapshots"></a>

### AC52 — Execution snapshots

**Related Rules** [R38](#r38), [R39](#r39), [R44](#r44)

**Given** an approved plan with one or more actions and the current task assignments, arrangements, schedules and deadlines

**When** the whole plan commits successfully

**Then** the existing execution audit record preserves the previous and resulting employee assignment, work arrangement, schedule and deadline for every action. If execution rolls back, no partial successful-execution snapshot is retained.

<a id="ac53--team-leader-view-of-a-cross-team-plan"></a>

### AC53 — Team Leader view of a cross-team plan

**Related Rules** [R43](#r43), [R44](#r44)

**Given** a plan affects tasks in more than one team

**When** a Team Leader views the plan

**Then** show only the impact relevant to that leader's own team, expose no other teams' employee identities or unauthorized details, deny cross-team proposal submission, and deny plan generation, modification, approval, rejection and execution.

<a id="ac54--persistent-notification-states"></a>

### AC54 — Persistent notification states

**Related Rules** [R8](#r8), [R44](#r44), [R47](#r47)

**Given** an in-app notification has been persisted for an employee or authorized administrator

**When** the recipient signs in after application restart and later marks the notification read

**Then** the notification remains available to that recipient across restart, changes from unread to read, and remains retained throughout the MVP lifecycle.

<a id="ac55--scheduler-recovery-and-idempotency"></a>

### AC55 — Scheduler recovery and idempotency

**Related Rules** [R6](#r6), [R7](#r7), [R8](#r8), [R47](#r47)

**Given** due confirmation or notification work is pending while the scheduler is stopped

**When** the scheduler starts or repeats a cycle

**Then** process eligible overdue work using `Asia/Hebron` shift boundaries, cancel work that has passed shift end, resume next-shift reassessment, and do not create duplicate reminders or notifications.

## 8. Out of Scope

The [Version 1 product exclusions](../PRODUCT.md) and [rule-based decision](../decisions/ADR-001-rule-based-system.md) apply. This feature also excludes:

- AI recommendations, automatic learning, inferred skills, weighted skill scoring, proficiency comparisons and employee performance scoring.
- Independent action approval or execution, automatic or timed approval, scheduled execution, automatic changes to approved plans, automatic execution retries and automatic reversal.
- Advanced backup administrator workflows, repeated automatic reminders for one expired request and advanced escalation.

The [ADR-003 implementation scope](../decisions/ADR-003-employee-privacy.md) governs deferred advanced audit, backup management and automated retention features. Mandatory safeguards remain in force.

## 9. Open Details

OD8 was resolved by R32 and AC50–AC51. The remaining IDs retain their original numbering.

| ID | Open detail | Later stage |
|---|---|---|
| OD1 | Priority and criticality representation | Domain modeling |
| OD2 | Disruption verification and affected employee or task identification | Disruption management specification |
| OD3 | Sources and maintenance of estimates, remaining workload and expected progress updates | Task management specification |
| OD4 | Identification of divisible tasks and changeable deadlines | Task management specification |
| OD5 | Time units, calendars and calculation conventions | Domain modeling |
| OD6 | Allocation of operational time across feasible schedules and ranking with conditional capacity | Planning engine design |
| OD7 | Retained plan ID selection during consolidation | Architecture and implementation design |
| OD9 | Verification of operational corrections and qualifications | Employee management specification |
| OD10 | **Resolved for MVP:** SQLite-backed in-app notifications only; a notice is available when persisted, with unread/read states and offline administrator persistence; retry transient failures on later scheduler cycles; and isolate notification work so a failed employee notice does not block other eligible notices. External channels are excluded. Advanced permanent-failure handling and retry limits are Future Work. | Approved owner decision |
| OD11 | Reporting periods and conventions for multiple extensions | Reporting specification |
| OD12 | **Resolved for MVP:** retain notifications and execution audit records throughout the MVP without automatic deletion; Team Leaders see only own-team tasks, employees, and relevant plan impact, with no other-team employee identities or unauthorized details; Team Leaders may not submit cross-team proposals, which remain Administrator-only. Other detailed permissions/security controls and post-MVP retention remain open. | Approved owner decision; remaining permissions require human decision |
| OD13 | **Resolved for MVP:** one lightweight scheduler checks every 60 seconds, uses Asia/Hebron for business/shift calculations and UTC timestamps, resumes eligible overdue work after restart subject to shift rules, and uses persistent identifiers, SQLite uniqueness constraints, and idempotent operations for duplicate prevention. | Approved owner decision |

## 10. Related Decisions

- [Product Definition](../PRODUCT.md) defines the goal, users and boundaries.
- [ADR-001 — Use a Rule-Based System for Version 1](../decisions/ADR-001-rule-based-system.md) governs planning and explainability.
- [ADR-002 — Require Human Approval Before Executing Continuity Plans](../decisions/ADR-002-human-approval.md) governs version-specific approval and revalidation.
- [ADR-003 — Protect Employee Privacy Through Data Minimization and Confirmed Availability](../decisions/ADR-003-employee-privacy.md) governs availability, data use and employee safeguards.
