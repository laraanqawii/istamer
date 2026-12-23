# ADR-002 — Require Human Approval Before Executing Continuity Plans

**Date:** 2026-12-23  
**Status:** Accepted  
**Decided by:** Lara Anqawi and Sewar Bader — Istamer Project Team

## Context

[Istamer](../PRODUCT.md) helps Palestinian organizations maintain business continuity during unexpected disruptions while protecting employee safety.

As defined in [ADR-001 — Use a Rule-Based System for Version 1](ADR-001-rule-based-system.md), Istamer automatically generates proposed continuity plans using predefined business rules.

However, employee availability and disruption conditions may change after a plan is generated. Administrators may also have additional information about employee circumstances that the system does not have.

Even when a proposed plan satisfies all predefined rules, human judgment is necessary to consider exceptional circumstances and prevent inappropriate operational decisions.

## Decision

Every continuity plan must receive explicit approval from an authorized administrator before execution. Approval applies only to the specific version the administrator approved.

Administrators must be able to review, modify, approve, or reject proposed plans.

- Human approval cannot override employee safety requirements or mandatory business rules.
- Any modification invalidates the previous approval. Istamer must validate the modified version again before an administrator can give the new approval required for execution.
- A pending plan is waiting for an administrator’s decision. A rejected plan is one an administrator has declined. Neither may be executed.
- Before execution, Istamer must revalidate the approved version against the latest available information. If changed conditions make the plan invalid, Istamer must block execution and return the plan for review.
- If no safe and valid plan is available, the system must flag the situation for manual review, as defined in [ADR-001](ADR-001-rule-based-system.md).

Istamer is a decision-support system. Final operational decisions remain the responsibility of authorized human administrators.

## Why

- **Employee safety:** Administrators may know about employee circumstances or safety concerns that the system does not have.
- **Human accountability:** Authorized administrators remain responsible for final operational decisions.
- **Incomplete or outdated information:** Employee availability and disruption conditions may change after plan generation.
- **Contextual judgment:** Administrators can consider exceptional circumstances that predefined rules cannot cover.
- **Error prevention:** Human review provides additional protection against incorrect data, inappropriate task assignments, and system errors.
- **Organizational control:** Administrators retain the authority to approve, modify, or reject proposed plans.
- **Employee trust:** Employees can have greater confidence that responsible administrators review decisions affecting their work arrangements.

## Options We Rejected

### Option 1 — Fully Automatic Execution

Automatically execute every continuity plan that satisfies the predefined business rules.

**Reasons for rejection:**

- The system may rely on incomplete or outdated information.
- Employee circumstances may change after plan generation.
- Business rules cannot cover every real-world situation.
- Administrators would lose direct control over operational decisions.

### Option 2 — Risk-Based Approval

Automatically execute low-risk plans and require human approval only for high-risk plans.

**Reasons for rejection:**

- Accurately classifying risk is difficult when information is incomplete.
- A plan classified as low-risk may still negatively affect employees.
- Risk classification introduces additional complexity in Version 1.
- All operational changes should remain under human control.

### Option 3 — Automatic Execution Unless Rejected

Give administrators a limited time to reject a proposed plan before it is automatically executed.

**Reasons for rejection:**

- An administrator's lack of response does not mean approval.
- Internet or electricity outages may prevent administrators from reviewing plans.
- Plans could be executed without actual human authorization.

## Consequences

### Expected Benefits

#### For Employees

- Better protection of employee safety and well-being.
- Reduced risk of inappropriate task assignments.
- Greater consideration of individual circumstances and changes in availability.
- Increased trust in the system and management decisions.
- Protection from automatic decisions based on incomplete or outdated information.

#### For Administrators

- Full control over continuity plan approval and execution.
- The ability to review, modify, or reject proposed plans.
- Reduced risk of implementing incorrect or unsuitable plans.
- Less manual planning effort because the system generates initial proposals.
- Clear accountability for final operational decisions.

#### For the Organization

- More controlled and responsible disruption management.
- Reduced risk of operational errors.
- Better coordination between employees and management.
- Improved alignment between continuity plans and company policies.
- A better balance between business continuity and employee safety.

### Negative Consequences

- **Response delays:** Waiting for approval may delay plan execution during urgent disruptions.
- **Administrator unavailability:** Electricity outages, internet outages, or personal circumstances may prevent administrators from reviewing plans.
- **Additional workload:** Reviewing every proposed plan may increase administrative workload, especially during multiple simultaneous disruptions.
- **Human error:** Administrators may overlook important information or make incorrect judgments.
- **Outdated plans:** Employee availability or disruption conditions may change while a plan is waiting for approval.
- **Reduced automation:** The system cannot execute plans independently, even when all predefined rules are satisfied.

### Mitigation

To reduce these limitations, Istamer should:

- Prioritize continuity plans according to task urgency.
- Provide clear and concise information to help administrators review plans efficiently.

A future version could allow authorized backup administrators to review plans when the primary administrator is unavailable.

Although mandatory human approval may reduce execution speed, employee safety and responsible decision-making take priority over full automation.
