# Istamer — Version 1 Architecture

**Scope** — One organization per local demo database. Hosting remains unverified.

## 1. Purpose and boundaries

Istamer analyzes operational disruptions and proposes alternative work arrangements. Authorized administrators review proposals. Operational changes require explicit approval, final revalidation, and successful execution.

The selected web migration uses Python, Flask, Jinja-rendered HTML, local CSS and vanilla JavaScript, SQLite, internal accounts with role-based authorization, and Pytest. Streamlit remains a local fallback. The lightweight scheduler and persistent SQLite-backed in-app notifications described below are implemented for the MVP. Email, SMS, third-party notification services, multi-tenant hosting, and external scheduling services are out of scope.

The approved product definition, accepted ADRs, feature specification, and detailed requirements are authoritative for business behavior. This document describes the local implementation and its boundaries.

## 2. Project structure

Project Brain documents and source files are marked **Existing**. Existence does not mean full requirement coverage. `tests/tests-001.md` is the acceptance-test specification. Automated tests cover a subset of the approved requirements; the scheduler and notification delivery have focused tests in `tests/test_phase2.py` and route coverage in `tests/test_web_routes.py`.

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
├── evidence/acceptance/                   # Saved reports and replay observations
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
│       │   └── notifications.py           # SQLite-backed in-app notifications and retry processing
│       ├── ui/                            # Existing: Streamlit pages and views
│       │   ├── pages/                     # Proposed
│       │   └── presentation.py            # Existing
│       ├── web/                          # Existing: Flask routes, HTML, local CSS/JS
│       │   ├── __init__.py
│       │   ├── templates/
│       │   └── static/
│       └── scheduler.py                   # Separate 60-second scheduler process; not started by Flask
├── tests/                                 # Existing
│   ├── tests-001.md                      # Existing: documented acceptance tests
│   ├── browser_inbox.py                   # Separate Playwright test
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
| **Authentication** | Fictional accounts use salted PBKDF2 hashes in SQLite and signed Flask sessions. Production provisioning and password reset remain open. |
| **Authorization** | Application-level role and scope checks for Administrators, Team Leaders, and Employees, following ADR-003 and R43. Users cannot set or change their own roles or permissions. |
| **Application layer** | Use-case orchestration and authorization checks for each operation. |
| **Domain layer** | Deterministic impact analysis, planning rules, eligibility, explanations, and validation, independent of UI and storage. |
| **Persistence** | SQLite repositories, transactions, and data-integrity enforcement. |
| **Scheduler** | A lightweight background process finds due time-based work and invokes application services. Contains no duplicate business logic. |
| **Notification service** | Persists and presents in-app notices in SQLite. Handles notification work after relevant events. Execution notices are created only after the operational transaction commits. No external delivery service is used. |
| **Pytest suite** | Tests domain behavior, service authorization, persistence, rollback, scheduler recovery, and integration boundaries. |

The UI may hide controls based on roles, but authorization must also be enforced in application services.

## 4. Service contracts and main logic

[Services](../src/istamer/application/services.py) checks account scope, manages plan versions and coordinates execution. [WebServices](../src/istamer/application/web_services.py) adds management workflows, role-scoped projections, business time and scheduler cycles. The domain receives employee, task and settings values and a local minute. SQLite connections stay outside domain rules. These internal interfaces are still subject to change.

Application services coordinate the workflows; domain logic performs the decisions. Core capabilities include:

- Recording an employee’s explicit availability and readiness confirmation.
- Analyzing task impact from current verified inputs.
- Generating deterministic proposals with reasons and unresolved-task explanations.
- Creating a new plan version when plan scope or actions change.
- Authorizing and revalidating a specific plan version before execution.
- Committing all approved operational changes together or rolling them all back.
- Processing due confirmation and shift-related events.
- Calculating metrics from the stored history required by R40–R41.

Supported operational changes refresh impact and reassess recovery. Scheduler timeouts trigger impact analysis. Administrators request plan generation or reassessment. Automatic generation and consolidation across every specified event remain incomplete.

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
| **Notification and delivery state** | Notifications are persistent JSON rows in SQLite with recipient, unread/read state, UTC creation time, and idempotency key. Confirmation requests and execution delivery state are separate persisted rows/fields. Notices and execution audit history are retained throughout the MVP; transient processing failures are retried in later scheduler cycles. |
| **MetricHistory** | Historical values needed to report measures without rewriting prior outcomes. |

SQLite primary keys and transaction-protected service checks preserve record uniqueness and execution consistency. The current generic `id, data` tables do not declare foreign keys; relationship checks remain in application services.

## 6. Data flow and plan lifecycle

### Operational events and planning

1. A user signs in. Application services resolve identity and check role and scope before protected reads or changes.
2. An employee confirms availability/readiness, or an authorized user records relevant operational information. The application validates and persists permitted data and required audit history.
3. The dashboard derives current task impact. A missing or expired confirmation means UNKNOWN immediately. Only a currently confirmed AVAILABLE employee may receive a new assignment.
4. Domain services evaluate impact and deterministic planning rules against current persisted information. They produce proposals, explanations, and unresolved-task reasons.
5. The application stores the plan and version. The UI presents it for review. Planning itself does not change operational assignments or schedules.
6. Generation blocks overlapping active scope. Explicit consolidation keeps the selected plan ID. Edits preserve earlier versions. A partial plan leaves unresolved tasks unchanged. Team Leaders see own-team actions and safe incoming counts even when a plan also contains local tasks. Cross-team submissions and plan decisions remain administrator-only.
7. The administrator approves the whole current version. Inside `BEGIN IMMEDIATE`, the service verifies authority, version and executable status, writes `APPROVAL_ATTEMPT`, then compares the stored plan with the approved plan and rechecks authority. It refreshes time and reloads employees, tasks and settings before validating availability, readiness, qualifications, safety, schedule, workload, deadlines and applicable restrictions. Extension actions must still match the deterministic recommendation. The same transaction holds the write lock through execution. A competing writer waits. An in-transaction trigger can change data before the final read, as [T09 demonstrates](../evidence/acceptance/diagnostics.md#final-trigger).
8. If final validation fails, block all operational changes, invalidate approval, and set the plan to `REVIEW_REQUIRED` as required by R37. If validation succeeds, commit all approved operational changes, execution status, and required audit records in one SQLite transaction. Each execution audit entry includes the complete prior and resulting assignment, work arrangement, schedule, and deadline for its action, as required by R38. On a technical execution failure, roll back operational changes and successful-execution snapshots; after rollback, a separate safe persistence transaction records `EXECUTION_FAILED`, invalidates approval for execution, and records the privacy-safe failure audit information required by R39. The application must not claim the failure was recorded if that follow-up persistence also fails; it must surface the persistence problem for recovery.
9. If execution committed successfully, persistent in-app notification processing begins. A notification failure never undoes execution or causes the plan to execute again. The existing execution audit event remains durable pending work; later scheduler cycles retry using deterministic notification IDs.

### Approved notification approach

Use persistent SQLite-backed in-app notifications for confirmation requests, reminders, employee change confirmations, and administrator notices. A notice is available when successfully persisted for its recipient. Persist notices for administrators even while they are offline. Support unread and read states and retain notices and execution audit records throughout the MVP without automatic deletion. Do not add external email, SMS, or third-party notification services. Use the existing execution audit event as durable pending work for post-commit employee notices; retry transient notification processing failures in later scheduler cycles with deterministic identifiers and idempotent inserts. Do not repeat plan execution.

R47 governs execution notices: create them only after successful whole-plan commitment; later notification failure leaves the plan executed and must never trigger repeated plan execution. Persist the M35 failure notice for administrators. R8's exactly-one reminder per expired request and R7's shift boundaries also apply. A persisted notice is available to its intended recipient. Process each employee notice independently so one failure does not block other eligible notices; retry failures on a later scheduler cycle. Offline administrator notices remain available on sign-in. Advanced permanent-failure handling and retry limits are Future Work. The backend exposes recipient-scoped notification retrieval at `GET /notifications` and read-state updates at `POST /notifications/<id>/read`; existing employee approved-change history remains compatible.

## 7. SQLite and scheduler

Flask and one separately started scheduler share the same SQLite file. [Database.transaction](../src/istamer/infrastructure/database.py) sets a ten-second connection timeout, begins an immediate transaction, commits on success and rolls back on exceptions. The database serializes writers. This behavior does not establish throughput or resilience under sustained contention.

The `scenario` clock stores a business date and local minute. Under the transaction lock, `WebServices.business_time` resolves the stored value, an injected aware clock or an explicit cycle instant. The first test tick can initialize a pre-shift fixture. After an advance, stale ticks cannot rewind the clock. Day rollover clears minute-only confirmations. `Asia/Hebron` governs working hours and dates. Confirmation timestamps, request deadlines and notification timestamps use UTC. Task schedules and approval/execution audit minutes remain local minute values in this single-day model.

The application projects each persisted UTC confirmation onto the single-day employee schedule on load. Domain checks use the minimum of this bound, current policy validity from the original confirmation, and shift end. Minute-only seed fixtures use policy and shift end. A shorter policy takes effect in live checks. Once its window has elapsed, a later increase cannot revive that confirmation. A scheduler cycle records expiry and starts a distinct request when work still requires one during the shift.

The [scheduler](../src/istamer/scheduler.py) runs immediately and then waits 60 real seconds between checks. It neither advances the default simulated time nor executes plans. Flask startup does not spawn it. Each cycle expires confirmations, cancels out-of-shift requests before issuing reminders and reassesses active commitments. Eligible unanswered requests receive one reminder and an administrator notice at timeout. A fresh in-shift request gets a full timeout. The scheduler stores request IDs, state and notices transactionally. A failed cycle rolls back for retry. On restart the same checks process eligible overdue work while respecting shift end.

Post-commit delivery runs separately. The execution event holds pending work. Deterministic IDs include plan, version, task and recipient. A failed recipient leaves retryable work while other notices can persist. Later cycles reuse the IDs. The event becomes complete when all expected notices exist. See [recovery observations](../evidence/acceptance/final-traces.md#t22).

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

Use the [local setup and startup guide](../README.md#set-up-the-local-demo) and [test commands](../README.md#run-the-checks). Keep all fixtures fictional under ADR-003. The [evidence index](../EVIDENCE.md#software-verification) distinguishes automated regression, scenario replay and browser scope.

## 10. Traceability

| Architecture concern | Authoritative reference |
|---|---|
| Product purpose, roles, safety boundaries, and MVP scope | [Product definition](PRODUCT.md) |
| Rule-based, deterministic, explainable planning | [ADR-001](decisions/ADR-001-rule-based-system.md); R1, R10–R31 |
| Approval, version-specific approval, revalidation, execution and recovery | [ADR-002](decisions/ADR-002-human-approval.md); R33–R39 |
| Privacy, confirmed availability, secure authentication, least privilege, audit and retention | [ADR-003](decisions/ADR-003-employee-privacy.md); R4–R9, R42–R44 |
| Execution snapshots and post-commit in-app notifications | R38–R39, R44, R47; AC37, AC39, AC49, AC52, AC54 |
| Team Leader scope, including cross-team plan impact | R43; AC53 |
| Scheduler timing, timezone, restart recovery, and duplicate prevention | R6–R8; AC55 |
| Concise approved feature scope | [Continuity planning specification](../specs/001-continuity-planning.md) |
| Detailed behavior and acceptance criteria | [Continuity planning requirements](requirements/001-continuity-planning.md); R1–R47 and AC1–AC55 |

The references match the requirement IDs and files in the repository. Relative document paths are resolved from `docs/ARCHITECTURE.md`.

## 11. Open implementation details and risks

The following details remain unresolved and are not decided here:

- Requirements OD1–OD7, OD9, OD11, and remaining OD12 details, including representation and time conventions, disruption verification, plan consolidation ID selection, qualification verification, metric periods, other detailed permissions/security controls, and post-MVP retention. OD10 and OD13 are resolved for the MVP in the requirements.
- Production administrator bootstrap, account provisioning, password recovery, session lifetime and password storage policy.
- Production lock handling, load limits, process supervision and durable database backup and recovery.
- Final service contract data shapes and integration details between the frontend and backend. Administrator-only plan mutations and own-team-only cross-team plan impact remain required by R43.

## 12. Local web migration implementation

See [web implementation notes](WEB_IMPLEMENTATION.md) for the actual routes, fixture-only decisions, verification outcomes and gaps. This migration changes the UI technology, not the accepted ADRs or business requirements. The independent Brain review recorded in EVIDENCE.md predates the migration.
