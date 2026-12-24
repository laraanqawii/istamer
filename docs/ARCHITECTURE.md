# Istamer — Version 1 Architecture

**Scope:** One organization per hosted instance

## 1. Purpose and boundaries

Istamer analyzes operational disruptions and proposes alternative work arrangements. Authorized administrators review proposals. Operational changes require explicit approval, final revalidation, and successful execution.

Version 1 uses Python, Streamlit, SQLite, internal accounts with role-based authorization, a separate lightweight Python scheduler, in-app notifications stored in SQLite, and Pytest. Multi-tenant hosting, email and external notification services, and external scheduling services are out of scope.

The approved product definition, accepted ADRs, feature specification, and detailed requirements are authoritative for business behavior. This document defines component boundaries and proposed implementation structure; it does not replace or extend those rules.

## 2. Project structure

Existing Project Brain and requirements documents are marked **Existing**. Application source and test paths are **Proposed**.

```text
istamer/
├── CLAUDE.md                              # Existing: project identity and purpose
├── README.md                              # Existing: project summary
├── EVIDENCE.md                            # Existing: Project Brain evidence
├── app.py                                 # Proposed: Streamlit entry point
├── pyproject.toml                         # Proposed: package and dependencies
├── src/
│   └── istamer/
│       ├── domain/                        # Proposed: business concepts and rules
│       │   ├── models.py
│       │   ├── enums.py
│       │   ├── impact.py
│       │   ├── planning.py
│       │   └── validation.py
│       ├── application/                   # Proposed: use cases and contracts
│       │   ├── services.py
│       │   ├── authorization.py
│       │   └── ports.py
│       ├── infrastructure/                # Proposed: storage and security details
│       │   ├── database.py
│       │   ├── repositories.py
│       │   ├── authentication.py
│       │   └── notifications.py
│       ├── ui/                            # Proposed: Streamlit pages and views
│       │   ├── pages/
│       │   └── presentation.py
│       └── scheduler.py                   # Proposed: scheduler process entry point
├── tests/                                 # Proposed: automated test suite
├── docs/
│   ├── PRODUCT.md                         # Existing
│   ├── ARCHITECTURE.md                    # Proposed document
│   ├── decisions/
│   │   ├── ADR-001-rule-based-system.md   # Existing
│   │   ├── ADR-002-human-approval.md      # Existing
│   │   └── ADR-003-employee-privacy.md    # Existing
│   └── requirements/
│       └── 001-continuity-planning.md     # Existing
└── specs/
    └── 001-continuity-planning.md         # Existing
```

`domain` must not depend on Streamlit or SQLite. `application` coordinates workflows through service and repository contracts. `infrastructure` implements persistence and authentication. Streamlit pages call application services and present results; they do not contain business rules or direct SQL.

## 3. Components and responsibilities

| Component | Responsibility |
|---|---|
| **Streamlit UI** | Navigation, forms, display, and collection of user actions. Calls application services. |
| **Authentication** | Internal account creation, secure password hashing, password reset, and session identity. Plain-text passwords are never stored. |
| **Authorization** | Application-level role and scope checks for Administrators, Team Leaders, and Employees, following ADR-003 and R43. Users cannot set or change their own roles or permissions. |
| **Application layer** | Use-case orchestration and authorization checks for each operation. |
| **Domain layer** | Deterministic impact analysis, planning rules, eligibility, explanations, and validation, independent of UI and storage. |
| **Persistence** | SQLite repositories, transactions, and data-integrity enforcement. |
| **Scheduler** | Finds due time-based work and invokes application services. Contains no duplicate business logic. |
| **Notification service** | Persists in-app notification work and records notices after relevant events. Execution notices are processed only after the operational transaction commits. |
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
| **Notification / NotificationOutbox** | Durable in-app notification work and recipient/event identity, with idempotency state. |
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

### Durable in-app notification recovery

Use a small SQLite-backed outbox. The successful execution transaction records a notification intent with a stable unique key for the event, plan version, and recipient. The intent becomes visible only when that transaction commits.

The scheduler processes pending intents after commit and creates the in-app notification idempotently, then marks the intent complete in the same database transaction. A unique key prevents duplicate notices if processing restarts. Pending intents remain durable for later processing after a restart. This retries notification processing only; it never retries plan execution.

If notification processing cannot complete, preserve the executed plan and report delivery failure according to R47, including M35 where applicable. Exact delivery recovery policy and details remain open under OD10; this mechanism does not add a new business rule.

## 7. SQLite and scheduler

The app and scheduler use the same persistent SQLite database on the hosted instance, through repository implementations. The scheduler calls application services for confirmation expiry, timeout reminders, shift-end cancellation, and next-shift reassessment. It does not independently implement those rules.

Persist processing state so restarts can resume due work without duplicate reminders or notifications. Use transaction boundaries, uniqueness constraints, and current-state rechecks to prevent conflicting plan execution and concurrent overload, as required by R32–R39 and R46–R47.

The exact transaction mode, lock handling, busy timeout, scheduler cadence, timezone treatment, backup process, and deployment process manager need implementation detail. Avoid running multiple scheduler instances against the same database unless coordination is designed and tested.

## 8. Adding a feature

1. Check the product definition, accepted ADRs, feature specification, and detailed requirements. Identify applicable requirement IDs and acceptance criteria.
2. If behavior is missing or a proposed change affects approved behavior, resolve it in the authoritative requirements/decision docs before implementation. Do not infer a business rule.
3. Agree on domain inputs, outputs, invariants, service contract data, authorization, and failure outcomes.
4. Implement domain behavior independently from Streamlit and SQLite, then expose it through an application service.
5. Add only required persistence through repositories and preserve transaction, privacy, audit, and data-integrity requirements.
6. Add Pytest coverage for the rule, service authorization, persistence/rollback, and relevant scheduler behavior.
7. Build the Streamlit interaction against the agreed service contract. UI visibility is not a substitute for service authorization.
8. Update traceability and run the agreed checks.

## 9. Run and test

```bash
python -m pip install -e ".[dev]"
streamlit run app.py
python -m istamer.scheduler
pytest
```

Run the scheduler as a separate process from Streamlit, configured to use the same persistent SQLite database. Use fictional employee data in development, testing, and demonstrations as required by ADR-003.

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

- Requirements OD1–OD7 and OD9–OD12, including representation and time conventions, disruption verification, plan consolidation ID selection, qualification verification, notification recovery details, metric periods, and retention/permissions/security specifics.
- First administrator bootstrap, account creation authority/workflow, password reset recovery, session lifetime, and choice of password-hashing library.
- Notification display/read behavior and delivery-failure recovery details within R47 and OD10.
- Scheduler cadence, timezone handling, and process coordination.
- SQLite transaction configuration and durable database backup/recovery.
- Final service contract data shapes and integration details between the frontend and backend.
