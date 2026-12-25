# Istamer — Product Definition

## 1. The Problem

Palestinian organizations face unexpected disruptions such as road closures, movement restrictions, electricity and internet outages, and sudden employee unavailability.

These disruptions can prevent employees from reaching their workplaces or completing their assigned tasks, leading to delayed services, missed deadlines, and operational difficulties.

Managers may have to communicate with employees individually, check their availability, redistribute tasks, and reschedule activities manually. This process can be time-consuming and inefficient.

Istamer aims to help organizations respond to these disruptions, maintain business continuity, reduce administrative workload, and protect employee safety.

## 2. Target Users

The primary target customers are Palestinian small and medium-sized organizations whose daily operations are affected by unexpected disruptions.

Istamer has three main types of users.

### 2.1 Company Administrator (Admin)

Company administrators need Istamer to:

- Manage employees, departments, skills, and company policies.
- Monitor employee availability and operational disruptions.
- Review alternative work plans automatically proposed by the system.
- Approve, modify, or reject proposed plans before execution.
- Maintain business continuity while protecting employee safety.

### 2.2 Team Leader

Team leaders need Istamer to:

- Monitor team availability, assigned tasks, and deadlines.
- Identify tasks affected by disruptions.
- Review proposed task redistribution within their teams.
- For plans spanning multiple teams, see only the impact relevant to their own team.
- Coordinate work and communicate changes to team members.

### 2.3 Employee

Employees need Istamer to:

- Manage their work profiles, skills, and remote-work readiness.
- Update their availability during unexpected disruptions.
- Receive notifications about approved changes to their tasks or work arrangements.
- View their assigned tasks and updated schedules.
- Report their circumstances.

## 3. North Star

> Enable organizations to complete at least 90% of affected critical tasks by their deadlines during disruptions, without compromising employee safety.

Measure completion against original deadlines. Among affected critical tasks whose original deadlines are due, count those completed on or before those deadlines. Report extended-deadline success separately and show N/A when no tasks qualify. The 90% figure is an initial target. It has not been validated and is not guaranteed.

## 4. Glossary

| Term | Definition |
| --- | --- |
| Business Continuity | The ability of an organization to maintain its critical operations during unexpected disruptions. |
| Disruption | An unexpected event that affects employee availability or normal business operations, such as road closures or internet outages. |
| Employee Availability | The employee's confirmed ability to perform work at a given time. |
| Remote Work Readiness | An employee's ability to work remotely based on job requirements, equipment, internet access, and current circumstances. |
| Critical Task | A high-priority task whose delay or interruption significantly affects business operations. |
| Impact Analysis | The process of identifying employees, tasks, and operations affected by a disruption. |
| Continuity Plan | A proposed alternative work plan designed to maintain operations during a disruption. |
| Task Redistribution | The process of reassigning affected tasks to available and qualified employees. |
| Approval Workflow | The process through which an administrator reviews, modifies, approves, or rejects a proposed continuity plan before execution. |
| Continuity Engine | The system component responsible for generating alternative work plans based on employee availability, skills, task priorities, and company policies. |

## 5. Non-goals and Boundaries

### 5.1 What Istamer Must Never Do

- Compromise employee safety to maintain business operations.
- Force employees to travel or work under unsafe conditions.
- Track employees' live locations or require employees to share their exact home addresses or live locations.
- Assume employee availability without confirmation.
- Assign tasks to unavailable or unqualified employees.
- Execute continuity plans without human approval.
- Punish employees for disruptions beyond their control.
- Make decisions based on unverified information.
- Expose private employee information to unauthorized users.
- Replace human management and decision-making.

### 5.2 Out of Scope — Version 1

- Route recommendations.
- Payroll, salary calculation, and financial management.
- Recruitment and employee performance evaluation.
- Full human resources management (HRMS).
- Predicting future political or security events.
- Autonomous AI agents that execute operational decisions.
- Automatic integration with external news sources or Telegram channels.
- Integration with external enterprise management systems.

### 5.3 Version 1 Focus

The first version focuses on managing disruptions, confirming employee availability, identifying affected tasks, generating alternative work plans using predefined rules, and executing approved plans.
