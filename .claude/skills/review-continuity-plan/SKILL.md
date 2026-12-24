---
name: review-continuity-plan
description: Review a proposed Istamer continuity plan against approved requirements. Use when a developer wants to identify violations, missing information, safety concerns, or approval issues before human review.
---

# Review Continuity Plan

This read-only AI review helps developers. It runs outside Istamer's
rule-based engine and cannot replace human approval.

## Required Brain files

- `docs/PRODUCT.md`
- `docs/decisions/ADR-001-rule-based-system.md`
- `docs/decisions/ADR-002-human-approval.md`
- `docs/decisions/ADR-003-employee-privacy.md`
- `specs/001-continuity-planning.md`
- `docs/requirements/001-continuity-planning.md`
- `tests/tests-001.md`

## Review procedure

1. **Read the project documents.**
   Read the product definition, accepted decisions, concise specification,
   and relevant tests. Use the specification and tests to locate and read
   only the relevant sections of the authoritative detailed requirements.
   Report missing sources or conflicts. Leave affected checks unverified
   and flag them for human review. Never resolve conflicts silently.

2. **Validate the supplied information.**
   Check the plan ID, version, status, disruption, task impact, proposed
   actions, employee information, and company settings. Identify missing,
   outdated, or conflicting information. See R1–R13 and R30–R34.

3. **Check employee eligibility and safety.**
   Check confirmed availability and its validity, skills, qualifications,
   remote readiness, working arrangements, and safety.
   See R2, R4–R9, R16–R20, and ADR-003.

4. **Check workload and working hours.**
   Check existing commitments, approved hours, remaining task durations,
   and active task limits. Recalculate cumulative workload after each
   proposed assignment and for the whole plan. Separate confirmed capacity
   from conditional future capacity. See R3 and R21–R25.

5. **Review proposed actions.**
   Check task priorities, action order, employee selection, deadlines,
   extensions, preventive actions, company policies, and unresolved tasks.
   See R14–R20 and R26–R31.

6. **Check privacy, approval, and execution safeguards.**
   Review data minimization, access permissions, overlapping plans, version
   history, authorized human approval, final revalidation, atomic execution,
   failure recovery, and notifications. See R32–R39, R42–R47, ADR-002,
   and ADR-003.

7. **Return a structured review report.**
   Include these sections in order.

   - Plan ID and version
   - Review summary
   - Findings
   - Business rule violations
   - Missing or unverified information
   - Recommendations
   - Verified requirement references

   For each finding, state the evidence or gap and cite the relevant
   rule, acceptance criterion, ADR, or test ID verified in the source.
   Separate confirmed violations from unverified checks.
   A **Pass** means the supplied evidence supports that review check only.
   It says nothing about whether a software test ran or passed.

## Restrictions

- Never invent facts, estimates, company settings, requirements, or references.
- Never assume employee availability or remote readiness.
- Never introduce new business rules.
- Never claim verification without supporting evidence in the supplied
  material or cited sources. Missing evidence cannot establish compliance.
- Use fictional employee data for development, testing, and demonstrations.
- Never request or repeat prohibited personal information.
- Never approve, reject, execute, or change a plan.
- Never modify files, operational data, or system state.
- Report software test results only when supported by actual run records.
  Expected results alone are insufficient.

Return only the report. Explain incomplete checks and recommend human
review where needed. Human approval remains mandatory.
