# Istamer

Istamer helps Palestinian organizations maintain operations during disruptions through alternative work plans that protect employee safety.

@STATUS.md

## Essential rules

1. Before each task, read the relevant Project Brain files; follow product scope and accepted decisions.
2. Treat detailed requirements as authoritative; do not invent rules or silently resolve open questions.
3. Keep continuity planning deterministic and explainable, as defined by ADR-001.
4. Require authorized human approval and final validation before operational execution, as defined by ADR-002.
5. Keep employee safety, privacy, confirmed availability, and least-privilege access mandatory, as defined by ADR-003.
6. Preserve the approved plan lifecycle, atomic execution, rollback, audit, and concurrency requirements.
7. Keep business logic independent of UI frameworks and persistence; enforce authorization in application logic.
8. Use fictional employee data; distinguish documented expectations from test results; update STATUS.md and relevant documentation after work.

## Where to find things

| Topic | File |
|---|---|
| Project instructions | `CLAUDE.md` (this file) |
| Project overview | `README.md` |
| Current project status | `STATUS.md` |
| Project Brain evidence | `EVIDENCE.md` |
| Product goals, users, and boundaries | `docs/PRODUCT.md` |
| Rule-based planning decision | `docs/decisions/ADR-001-rule-based-system.md` |
| Human approval decision | `docs/decisions/ADR-002-human-approval.md` |
| Employee privacy decision | `docs/decisions/ADR-003-employee-privacy.md` |
| Concise continuity planning specification | `specs/001-continuity-planning.md` |
| Authoritative detailed requirements | `docs/requirements/001-continuity-planning.md` |
| Documented acceptance tests | `tests/tests-001.md` |
| System architecture | `docs/ARCHITECTURE.md` |
| Reusable continuity plan review skill | `.claude/skills/review-continuity-plan/SKILL.md` |
| Web implementation, verification and limits | `docs/WEB_IMPLEMENTATION.md` |
