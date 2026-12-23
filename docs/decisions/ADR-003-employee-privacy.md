# ADR-003 — Protect Employee Privacy Through Data Minimization and Confirmed Availability

**Date:** 2026-12-23  
**Status:** Accepted  
**Decided by:** Lara Anqawi and Sewar Bader — Istamer Project Team

## Context

[Istamer](../PRODUCT.md) helps Palestinian organizations maintain business continuity during unexpected disruptions while protecting employee safety.

To identify affected tasks and generate appropriate continuity plans, Istamer needs information about employee availability, qualifications, work responsibilities, and remote-work readiness.

Istamer generates plans using the predefined business rules described in [ADR-001 — Use a Rule-Based System for Version 1](ADR-001-rule-based-system.md). These plans remain subject to [ADR-002 — Require Human Approval Before Executing Continuity Plans](ADR-002-human-approval.md).

Collecting exact employee locations, movement history, or unnecessary personal information may expose employees to privacy and security risks, especially during security-related disruptions in Palestine.

An employee's physical location or online activity does not necessarily indicate their ability to work. Employees may also be unable to respond because of electricity outages, internet outages, or other circumstances beyond their control.

## Decision

Istamer will follow the principle of data minimization and rely on employee-confirmed availability and remote-work readiness.

The system must collect, store, and use only the employee information necessary for business continuity and appropriate task assignment.

Employees must be able to confirm their availability voluntarily and report unavailability without disclosing private reasons.

Employee privacy and safety requirements remain mandatory during disruptions and emergencies. Administrators, company policies, and automated systems must never override them.

### 1. Permitted Employee Data

#### Required Employee Data

- Unique employee ID.
- Employee name.
- Department or team.
- Job role.
- Work-related skills and qualifications.
- Assigned tasks and responsibilities.
- Normal working hours.
- Whether the employee's job supports remote work.

#### Optional Employee Data

- General residential area, such as a city or district, without an exact address.
- Preferred work arrangement.
- Work-related contact information, when necessary for communication.
- Additional relevant professional skills.

Providing optional information must remain voluntary. Employees must be able to remove optional information they previously provided and must not be penalized for choosing not to provide it.

A general residential area must never be used as proof of employee availability.

#### Disruption-Specific Data

During a disruption, Istamer may collect or update the following information when relevant to operational decisions.

- Availability status.
- Current remote-work readiness.
- Availability of internet access and electricity when relevant to work.
- Expected availability time, if known.
- Work-related limitations affecting task completion.
- Timestamp of the last availability confirmation.

### 2. Prohibited Data and Practices

Istamer must never collect, store, or track the information listed below, even during emergencies.

#### Sensitive Location Data

- Exact residential addresses.
- Live GPS locations.
- Precise geographical coordinates.
- Employee movement history.
- Daily travel routes and location patterns.

#### Sensitive Personal Information

- National identification numbers or passport details.
- Personal financial information and bank account details.
- Medical records and detailed health information.
- Political opinions or affiliations.
- Religious beliefs.
- Family information and private household details.
- Personal passwords or credentials for external accounts.
- Biometric data, such as fingerprints or facial recognition data.

#### Employee Surveillance

Istamer must never track employee locations or engage in any of the following practices.

- Monitor personal messages, emails, or phone calls.
- Record employee screens, keystrokes, or browsing activity.
- Monitor employees through cameras or microphones.
- Track personal devices or activities outside working hours.
- Monitor employee productivity through invasive surveillance tools.

#### Unauthorized Data Collection and Usage

Istamer must prohibit the following practices.

- Collecting personal information from social media accounts.
- Collecting unnecessary information from external sources.
- Sharing employee information with unauthorized users or external services.
- Allowing unauthorized exports of employee data.
- Using employee data for disciplinary actions, punishment, or performance evaluation.
- Inferring employee availability from location, online activity, device activity, login history, or lack of response.

### 3. Employee-Confirmed Availability

Employees confirm their own availability and remote-work readiness. They must be able to update this information whenever their circumstances change. Istamer must record the timestamp of each availability confirmation.

| Status | Meaning |
| --- | --- |
| `AVAILABLE` | The employee has a current confirmation that they can work. |
| `UNAVAILABLE` | The employee has a current confirmation that they cannot work. |
| `UNKNOWN` | The employee's confirmation is missing or outdated. |

Only employees with a current `AVAILABLE` confirmation who satisfy the applicable eligibility and safety requirements may receive new task assignments.

Missing or outdated availability immediately blocks new task assignments, even before the company-defined confirmation timeout expires. Availability remains `UNKNOWN` until the employee explicitly confirms it. Administrators and automated systems must never assume or override an employee's availability.

A delayed or missing response proves nothing about an employee's availability, absence from work, ability to reach the workplace, or ability to work remotely. Employees must never be penalized for delayed or missing responses during disruptions.

### 4. Availability Confirmation Timeout and Validity

**Availability Confirmation Timeout** is the time a company allows employees to respond to a request to confirm their availability. Each company must define this time limit based on its working hours, operational needs, and internal policies. Authorized administrators must be able to configure it. The system must not hard-code the time limit.

If an employee has not responded by the deadline, Istamer sends a reminder to the employee and notifies the administrator if confirmation is still missing.

**Availability Confirmation Validity** is the period during which a previous confirmation remains valid. Once that period ends, the previous confirmation is outdated. Waiting for a response does not extend its validity.

The project specifications will define the detailed behavior of both periods. This decision sets no fixed durations.

### 5. Employee Data Protection

#### Mandatory Version 1 Safeguards

Version 1 must enforce the privacy boundaries, access restrictions, and necessary security controls in this decision. These obligations apply throughout the employee data lifecycle.

#### Data Collection and Transparency

Istamer must prevent the collection of prohibited information and explain what information it collects, why it is needed, who can access it, and how long it is retained. Employees must have a way to report suspected data misuse.

#### Data Storage and Security

Istamer must:

- Store employee data securely and protect it during transmission between system components.
- Use secure authentication and password handling.
- Never store passwords in plain text.
- Keep employee data separate from unnecessary personal information.
- Use fictional employee data during development, testing, and demonstrations.

#### Access Control

Istamer must apply Role-Based Access Control (RBAC) and the Principle of Least Privilege. Users must receive only the permissions necessary to perform their authorized responsibilities.

| User Role | Access Principles |
| --- | --- |
| Employee | View and update their own availability and permitted profile information. Employees cannot independently change their access permissions or verified qualifications. |
| Team Leader | Access only necessary work-related information about employees within their teams. |
| Company Administrator | Access information necessary for authorized business continuity management. |

#### Data Usage and Accountability

Employee data must be used only for business continuity and approved operational purposes.

Istamer must maintain audit logs of access to sensitive employee data, data modifications, deletions, and administrative actions. Logs must avoid recording unnecessary personal information.

#### Data Retention and Deletion

Istamer must:

- Retain employee data only as long as necessary for its intended purpose.
- Define appropriate retention periods based on data type, company policies, and applicable requirements.
- Delete or anonymize disruption-specific information when it is no longer necessary.
- Remove employee information that is no longer required after employment ends, subject to applicable retention requirements.
- Apply retention and deletion policies to audit logs and backups.
- Prevent indefinite retention of unnecessary sensitive information.

#### Implementation Scope

Advanced audit systems, backup management, and automated retention mechanisms may be deferred to future versions. Deferring these features does not suspend the privacy, security, accountability, or retention requirements above.

The project specifications and architecture will define specific access permissions, retention periods, and security implementation details.

## Why

- **Employee safety:** Exact locations and movement data may expose employees to unnecessary risks during security-related disruptions in Palestine.
- **Privacy and dignity:** Employees should be able to report their availability without exposing their private lives or personal circumstances.
- **Data minimization:** Istamer can support business continuity with only the information needed for operational decisions.
- **Decision accuracy:** Confirmed availability and remote-work readiness provide more relevant information for operational decisions than physical location or online activity.
- **Employee trust:** Avoiding unnecessary surveillance may encourage employees to communicate their actual availability and circumstances more openly.
- **Reduced security risks:** Collecting less sensitive information reduces the potential harm caused by unauthorized access or data breaches.
- **Product focus:** Istamer supports business continuity and human decision-making. Employee monitoring and surveillance fall outside this purpose.

## Options We Rejected

### Option 1 — Real-Time GPS Tracking

Track employees' live locations to determine whether they are affected by disruptions.

**Reasons for rejection:**

- It creates unnecessary privacy and security risks.
- Physical location does not determine whether an employee is available for work.
- It requires collecting sensitive information that is unnecessary for business continuity.
- It conflicts with Istamer's employee safety and privacy principles.

### Option 2 — Mandatory Location Reporting

Require employees to report their exact locations or residential addresses during disruptions.

**Reasons for rejection:**

- Employees should not be forced to disclose sensitive personal information.
- Exact locations are unnecessary for confirming work availability.
- Mandatory location reporting may reduce employee trust.
- Employees may be unable or unwilling to share their locations during emergencies.

### Option 3 — Automatic Availability Detection

Determine employee availability automatically using online status, device activity, or login history.

**Reasons for rejection:**

- Being online does not necessarily mean an employee is available for work.
- Being offline does not necessarily mean an employee is unavailable.
- Activity-based monitoring may produce incorrect availability assessments.
- It introduces unnecessary employee surveillance.

### Option 4 — Manager-Assumed Availability

Allow administrators to determine employee availability without direct employee confirmation.

**Reasons for rejection:**

- Administrators may have incomplete or outdated information.
- Employee circumstances may change unexpectedly.
- Incorrect assumptions may result in inappropriate task assignments.
- It conflicts with Istamer's requirement for confirmed employee availability.

## Consequences

### Expected Benefits

#### For Employees

- Greater protection of personal privacy and safety.
- Reduced pressure to disclose sensitive personal information.
- Greater control over reporting their actual work availability.
- Reduced risk of inappropriate task assignments based on incorrect assumptions.
- Increased trust in the organization and the system.
- Freedom to report unavailability without disclosing private reasons.

#### For Managers

- More relevant information for operational decision-making.
- Better understanding of confirmed employee availability and remote-work readiness.
- Reduced risk of assigning tasks to unavailable employees.
- Less unnecessary information to process and manage.
- Improved coordination and communication during disruptions.

#### For Organizations

- Reduced exposure to privacy and data security risks.
- Lower complexity in storing, managing, and protecting employee data.
- Stronger employee trust and cooperation.
- More responsible and transparent disruption management.
- Better alignment with Istamer's business continuity and employee safety objectives.

These benefits are expected outcomes and must be evaluated through future testing and user feedback.

### Negative Consequences

- **Delayed availability confirmation:** Electricity outages, internet outages, or other disruptions may prevent employees from confirming their availability.
- **Incomplete information:** The system may have insufficient availability information to generate a complete continuity plan.
- **Outdated information:** Previously confirmed availability may no longer reflect an employee's current circumstances.
- **Reduced resource utilization:** Employees who are actually available may be excluded from task assignments because they have not confirmed their availability.
- **Additional administrative effort:** Administrators may need to communicate with employees to resolve missing availability information.
- **Limited impact analysis:** Without precise location data, the system cannot automatically determine which employees are affected by location-specific disruptions.
- **Reduced planning speed:** Waiting for availability confirmation may delay continuity plan generation and affect business operations.
- **Human reporting errors:** Employees may accidentally provide incorrect or outdated availability information.

### Mitigation

Istamer should provide a simple and quick availability confirmation process. When information is incomplete, Istamer may generate partial or alternative continuity plans using confirmed and eligible employees.

Istamer must flag unresolved tasks and missing information for manual review. Before executing an approved plan, it must revalidate employee availability as required by [ADR-002](ADR-002-human-approval.md).

Employee privacy and safety must take priority over complete data collection, planning speed, maximum resource utilization, and the business continuity targets defined in [Istamer's product definition](../PRODUCT.md).
