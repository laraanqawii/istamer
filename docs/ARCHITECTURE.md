# Istamer — Version 1 Architecture

**Scope:** One organization per hosted instance

## 1. Purpose and boundaries

Istamer analyzes operational disruptions and proposes alternative work arrangements. Authorized administrators review proposals. Operational changes require explicit approval, final revalidation, and successful execution.

The selected web migration uses Python, Flask, Jinja-rendered HTML, local CSS and vanilla JavaScript, SQLite, internal accounts with role-based authorization, and Pytest. Streamlit remains a local fallback. A separate lightweight Python scheduler remains planned, not implemented. SQLite-backed in-app notifications are a proposed V1 approach pending confirmation of OD10. Multi-tenant hosting and external scheduling services are out of scope.

The approved product definition, accepted ADRs, feature specification, and detailed requirements are authoritative for business behavior. This document defines component boundaries and proposed implementation structure; it does not replace or extend those rules.

## 2. Project structure

Project Brain documents and implemented source files are marked **Existing**. Existence does not mean full requirement coverage. `tests/tests-001.md` is the acceptance-test specification. The prototype automated tests cover a subset; the scheduler and delivery mechanisms remain proposed.

```text
istamer/
├── .claude/                                              # Existing
│   └── skills/                                           # Existing
│       └── review-continuity-plan/
│           └── SKILL.md                                  # Existing: reusable review skill
├── CLAUDE.md                              # Existing: project identity and purpose
├── README.md                              # Existing: project summary
├── STATUS.md                              # Existing: current project status
├── EVIDENCE.md                            # Existing: Project Brain evidence
├── app.py                                 # Existing: Streamlit fallback
├── web_app.py                             # Existing: Flask local entry point
├── pyproject.toml                         # Existing: package and dependencies
├── src/                                   # Existing
│   └── istamer/                           # Existing
│       ├── domain/                        # Existing: business concepts and rules
│       │   ├── models.py                  # Existing
│       │   ├── enums.py                   # Existing
│       │   ├── impact.py                  # Existing
│       │   ├── planning.py                # Existing
│       │   └── validation.py              # Existing
│       ├── application/                   # Existing: use cases and contracts
│       │   ├── web_services.py            # Existing: demo management workflows
│       │   ├── services.py                # Existing
│       │   ├── authorization.py           # Existing
│       │   └── ports.py                   # Existing
│       ├── infrastructure/                # Existing: storage and security details
│       │   ├── database.py                # Existing
│       │   ├── repositories.py            # Existing
│       │   ├── authentication.py          # Existing
│       │   └── notifications.py           # Proposed
│       ├── ui/                            # Existing: Streamlit pages and views
│       │   ├── pages/                     # Proposed
│       │   └── presentation.py            # Existing
│       ├── web/                          # Existing: Flask routes, HTML, local CSS/JS
│       │   ├── __init__.py
│       │   ├── templates/
│       │   └── static/
│       └── scheduler.py                   # Proposed: scheduler process entry point
├── tests/                                 # Existing
│   ├── tests-001.md                      # Existing: documented acceptance tests
│   └── test_*.py                         # Existing: automated Pytest files
├── docs/
│   ├── PRODUCT.md                         # Existing
│   ├── WEB_IMPLEMENTATION.md              # Existing: implementation and test limits
│   ├── ARCHITECTURE.md                    # Existing
│   ├── decisions/
│   │   ├── ADR-001-rule-based-system.md   # Existing
│   │   ├── ADR-002-human-approval.md      # Existing
│   │   └── ADR-003-employee-privacy.md    # Existing
│   └── requirements/
│       └── 001-continuity-planning.md     # Existing
└── specs/
    └── 001-continuity-planning.md         # Existing
```

`domain` must not depend on UI frameworks or SQLite. `application` coordinates workflows through service and repository contracts. `infrastructure` implements persistence and authentication. Flask routes and the Streamlit fallback call application services and present results; they do not contain business rules or direct SQL.

## 3. Components and responsibilities

| Component | Responsibility |
|---|---|
| **Web UI (Flask/Jinja) and Streamlit fallback** | Navigation, forms, display, and collection of user actions. Calls application services. |
| **Authentication** | Internal account creation, secure password hashing, password reset, and session identity. Plain-text passwords are never stored. |
| **Authorization** | Application-level role and scope checks for Administrators, Team Leaders, and Employees, following ADR-003 and R43. Users cannot set or change their own roles or permissions. |
| **Application layer** | Use-case orchestration and authorization checks for each operation. |
| **Domain layer** | Deterministic impact analysis, planning rules, eligibility, explanations, and validation, independent of UI and storage. |
| **Persistence** | SQLite repositories, transactions, and data-integrity enforcement. |
| **Scheduler** | Finds due time-based work and invokes application services. Contains no duplicate business logic. |
| **Notification service** | Handles notification work after relevant events. SQLite-backed in-app notifications are a proposed V1 approach pending OD10. Execution notices are processed only after the operational transaction commits. |
| **Pytest suite** | Tests domain behavior, service authorization, persistence, rollback, scheduler recovery, and integration boundaries. |

The UI may hide controls based on roles, but authorization must also be enforced in application services.

## 4. Service contracts and main logic

Before implementation, agree on service contract behavior and data shapes. Contracts must not depend on UI-specific types or database-specific objects.

The service contracts should define:

- Request and result data for availability updates, impact analysis, plan generation, plan edits, approval/execution, rejection, and notifications.
- The identity and authorization context supplied with each operation.
- How plans, versions, actions, unresolved tasks, and explanations are represented.
- Expected validation, authorization, conflict, and persistence failure outcomes.
- Transaction boundaries and the state guaranteed after success or failure.

These are contract topics, not final function signatures.

Application services coordinate the workflows; domain logic performs the decisions. Core capabilities include:

- Recording an employee’s explicit availability and readiness confirmation.
- Analyzing task impact from current verified inputs.
- Generating deterministic proposals with reasons and unresolved-task explanations.
- Creating a new plan version when plan scope or actions change.
- Authorizing and revalidating a specific plan version before execution.
- Committing all approved operational changes together or rolling them all back.
- Processing due confirmation and shift-related events.
- Calculating metrics from the stored history required by R40–R41.

Impact analysis and plan generation can be triggered by the operational and time-based events specified in the requirements, as well as by an authorized administrator. Human approval remains mandatory before operational execution.

## 5. Data model

This is a logical model, not a final schema. Exact fields, time units, calendars, and unresolved relationships remain subject to the requirements’ open details.

| Entity | Purpose and relationships |
|---|---|
| **OrganizationSettings** | One organization’s configurable confirmation, workload, and extension settings. |
| **UserAccount** | Login identity, password hash, role, account state, and authorization scope; may link to an Employee. |
| **Employee** | Permitted work profile, team/department, working hours, role, and remote-work support. |
| **Skill / Qualification** | Verified work-related qualifications linked to employees and task requirements. |
| **AvailabilityConfirmation** | Employee-confirmed availability/readiness and timestamp; supports deriving current status under approved expiry rules. |
| **ConfirmationRequest** | Request timing and processing state used for timeout, reminder, and shift behavior. |
| **Disruption** | Recorded disruption and its verified operational information. Verification and affected-party identification are open in OD2. |
| **Task** | Work requirements, priority/criticality, deadline, workload, status, and remote suitability. Missing values are not estimated. |
| **TaskAssignment / Schedule** | Current assignment and schedule, plus state changed by executed plans. |
| **ContinuityPlan** | Plan identity and lifecycle status, related to task membership and versions. |
| **PlanVersion** | Versioned snapshot of plan scope and proposed actions. |
| **PlanAction / UnresolvedTask** | Proposed change with explanation, or task requiring manual review with its reason. |
| **PlanDecision** | Authorized approval/rejection tied to a specific version, including required decision history. |
| **DeadlineHistory** | Original and executed deadline-extension history for validation and metrics. |
| **AuditEvent** | Privacy-minimized sensitive access, modification, deletion, decision, and execution history. |
| **Notification / NotificationOutbox** | Proposed SQLite-backed in-app notification and outbox structures, pending OD10 confirmation of delivery channels and recovery behavior. |
| **MetricHistory** | Historical values needed to report measures without rewriting prior outcomes. |

Use foreign keys and uniqueness constraints for data integrity. Active plan membership and execution consistency must also be checked in application services and protected by transactions.

## 6. Data flow and plan lifecycle

### Operational events and planning

1. A user signs in. Application services resolve identity and check role and scope before protected reads or changes.
2. An employee confirms availability/readiness, or an authorized user records relevant operational information. The application validates and persists permitted data and required audit history.
3. Approved operational events and time-based events invoke impact analysis and, where required by the requirements, plan generation. An authorized administrator can also request analysis or planning.
4. Domain services evaluate impact and deterministic planning rules against current persisted information. They produce proposals, explanations, and unresolved-task reasons.
5. The application stores the plan and version. The UI presents it for review. Planning itself does not change operational assignments or schedules.
6. Overlapping-plan consolidation, partial-plan behavior, manual review, cancellation, versioning, rejection, and execution failure follow the authoritative requirements R30–R39 and AC26–AC35, AC39–AC41, AC50–AC51.
7. An authorized administrator explicitly approves the whole plan version for immediate execution. The application revalidates that version against the latest available information.
8. If final validation fails, block all operational changes, invalidate approval, and set the plan to `REVIEW_REQUIRED` as required by R37. If validation succeeds, commit all approved operational changes, execution status, and required audit records in one SQLite transaction. On a technical execution failure, roll back operational changes; after rollback, a separate safe persistence transaction records `EXECUTION_FAILED`, invalidates approval for execution, and records the privacy-safe failure audit information required by R39. The application must not claim the failure was recorded if that follow-up persistence also fails; it must surface the persistence problem for recovery.
9. If execution committed successfully, notification processing begins. A notification failure never undoes execution or causes the plan to execute again.

### Existing notification approach

SQLite-backed in-app notifications, potentially using an outbox, are a proposed V1 approach pending confirmation of OD10. The delivery channel and notification recovery details, including whether and how an outbox is used, remain unresolved under OD10.

Any confirmed approach must follow R47: employee change notifications follow successful whole-plan commitment; later notification failure leaves the plan executed and must never trigger repeated plan execution. Notification failure must be reported according to R47, including M35 where applicable. Administrator notification delivery and handling when no authorized administrator is working also remain unresolved under OD10.

## 7. SQLite and scheduler

The app and scheduler use the same persistent SQLite database on the hosted instance, through repository implementations. The scheduler calls application services for confirmation expiry, timeout reminders, shift-end cancellation, and next-shift reassessment. It does not independently implement those rules.

Persist scheduler processing state so restarts can resume due time-based work without sending duplicate confirmation reminders. Notification recovery details remain unresolved under OD10. Use transaction boundaries, uniqueness constraints, and current-state rechecks to prevent conflicting plan execution and concurrent overload, as required by R32–R39 and R46–R47.

The exact transaction mode, lock handling, busy timeout, scheduler cadence, timezone treatment, backup process, and deployment process manager need implementation detail. Avoid running multiple scheduler instances against the same database unless coordination is designed and tested.

## 8. Adding a feature

1. Check the product definition, accepted ADRs, feature specification, and detailed requirements. Identify applicable requirement IDs and acceptance criteria.
2. If behavior is missing or a proposed change affects approved behavior, resolve it in the authoritative requirements/decision docs before implementation. Do not infer a business rule.
3. Agree on domain inputs, outputs, invariants, service contract data, authorization, and failure outcomes.
4. Implement domain behavior independently from UI frameworks and SQLite, then expose it through an application service.
5. Add only required persistence through repositories and preserve transaction, privacy, audit, and data-integrity requirements.
6. Add Pytest coverage for the rule, service authorization, persistence/rollback, and relevant scheduler behavior.
7. Build the Flask interaction against the agreed service contract. UI visibility is not a substitute for service authorization.
8. Update traceability and run the agreed checks.

## 9. Run and test

```bash
python -m pip install -e ".[dev]"
streamlit run app.py
python -m istamer.scheduler
pytest
```

When implemented, run the scheduler as a separate process from the web server, configured to use the same persistent SQLite database. Use fictional employee data in development, testing, and demonstrations as required by ADR-003.

## 10. Traceability

| Architecture concern | Authoritative reference |
|---|---|
| Product purpose, roles, safety boundaries, and MVP scope | [Product definition](PRODUCT.md) |
| Rule-based, deterministic, explainable planning | [ADR-001](decisions/ADR-001-rule-based-system.md); R1, R10–R31 |
| Approval, version-specific approval, revalidation, execution and recovery | [ADR-002](decisions/ADR-002-human-approval.md); R33–R39 |
| Privacy, confirmed availability, secure authentication, least privilege, audit and retention | [ADR-003](decisions/ADR-003-employee-privacy.md); R4–R9, R42–R44 |
| Concise approved feature scope | [Continuity planning specification](../specs/001-continuity-planning.md) |
| Detailed behavior and acceptance criteria | [Continuity planning requirements](requirements/001-continuity-planning.md); R1–R47 and AC1–AC51 |

The references match the requirement IDs and files in the repository. Relative document paths are resolved from `docs/ARCHITECTURE.md`.

## 11. Open implementation details and risks

The following details remain unresolved and are not decided here:

- Requirements OD1–OD7 and OD9–OD12, including representation and time conventions, disruption verification, plan consolidation ID selection, qualification verification, metric periods, and retention/permissions/security specifics. Under OD10, notification delivery channels, notification recovery details, and handling when no authorized administrator is working remain unresolved.
- First administrator bootstrap, account creation authority/workflow, password reset recovery, session lifetime, and choice of password-hashing library.
- Notification display/read behavior remains an implementation detail. Any SQLite-backed in-app notification approach is proposed for V1 pending confirmation of OD10.
- Scheduler cadence, timezone handling, and process coordination.
- SQLite transaction configuration and durable database backup/recovery.
- Final service contract data shapes and integration details between the frontend and backend.

## 12. Local web migration implementation

See [web implementation notes](WEB_IMPLEMENTATION.md) for the actual routes, fixture-only decisions, verification outcomes and gaps. This migration changes the UI technology, not the accepted ADRs or business requirements. The independent Brain review recorded in EVIDENCE.md predates the migration.
