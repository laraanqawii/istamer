# ADR-001 — Use a Rule-Based System for Version 1

**Date:** 2026-12-23  
**Status:** Accepted  
**Decided by:** Lara Anqawi and Sewar Bader — Istamer Project Team

## Context

[Istamer](../PRODUCT.md) helps Palestinian organizations maintain business continuity during unexpected disruptions, such as road closures, electricity and internet outages, and employee unavailability.

The system needs to identify affected tasks and generate alternative continuity plans based on employee availability, skills, task priorities, and company policies.

Employee safety, predictable results, and human control are essential. Administrators must be able to understand, review, modify, approve, or reject proposed continuity plans before execution.

## Decision

For Version 1, Istamer will use a rule-based system to automatically generate continuity plans using predefined business rules.

The system will consider:

- Confirmed employee availability.
- Employee skills and qualifications.
- Remote work readiness.
- Task priorities.
- Company policies.
- Employee safety requirements.

All proposed continuity plans must receive human approval before execution.

AI agents may be introduced in future versions without replacing the core business rules or removing human approval.

## Why

- **Employee safety:** Predefined rules make it easier to enforce safety requirements and prevent inappropriate task assignments.
- **Predictability:** The same inputs and conditions should produce consistent results.
- **Explainability:** Administrators can understand why the system proposed a particular plan or reassigned a task.
- **Testability:** Predefined rules are easier to test and validate against specific acceptance criteria.
- **Simplicity:** A rule-based system reduces implementation complexity and allows the team to focus on core business logic.
- **Reliability and cost:** Continuity plans can be generated without depending on external AI services, API costs, or AI service availability.
- **Future scalability:** A reliable foundation allows AI capabilities to be introduced gradually in future versions.

## Options We Rejected

### Option 1 — Fully AI-Based System

Use AI agents to analyze disruptions and generate continuity plans.

**Reasons for rejection:**

- AI-generated results may be inconsistent.
- Compliance with employee safety rules is more difficult to guarantee.
- Testing and explaining decisions would be more complex.
- External AI services may introduce additional dependencies and costs.

### Option 2 — Hybrid System (Rule-Based + AI Agents)

Combine predefined business rules with AI agents to generate and improve continuity plans.

**Reasons for rejection:**

- It increases implementation complexity in Version 1.
- It requires testing both business rules and AI-generated outputs.
- The core business rules should be established and validated before introducing AI capabilities.

This option is deferred to future versions.

### Option 3 — Manual Planning System

Provide administrators with a dashboard to review disruptions and manually redistribute tasks without automated plan generation.

**Reasons for rejection:**

- It does not sufficiently reduce administrative workload.
- Managers must manually analyze affected tasks and employee availability.
- It does not fully address Istamer's goal of generating alternative continuity plans.

## Consequences

### Expected Benefits

- More predictable and consistent continuity plans.
- Greater control over employee safety and business rules.
- Easier testing, debugging, and validation.
- Clearer explanations of proposed continuity plans.
- Lower implementation complexity and development costs.
- No dependency on external AI services for generating continuity plans.
- A reliable foundation for future AI integration.

### Negative Consequences

- Limited flexibility when handling situations outside predefined rules.
- Business rules require manual maintenance and updates.
- The system cannot automatically learn from previous disruptions or decisions.
- Complex situations may require additional rules, increasing maintenance effort.
- Some situations may require manual intervention by administrators.
- AI-powered analysis and advanced recommendations are deferred to future versions.

### Mitigation

To reduce these limitations, Istamer should:

- Use modular business rules that are easier to maintain and update.
- Maintain human approval before executing continuity plans.
- Allow future AI integration without compromising employee safety or replacing human decision-making.

If the system cannot generate a safe and valid continuity plan, it must flag the case for manual review instead of proposing an unsafe or unsupported plan.
