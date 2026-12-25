# Istamer acceptance review

Branch `lara/final-acceptance-fixes` at `82dc9ea` with uncommitted changes. Baseline 21 PASS, 5 FAIL, 1 PARTIAL. Replay 26 PASS, 0 FAIL, 1 PARTIAL. Review remains open on T25. This is local MVP evidence only.

## Verification

- [Pytest](checks.md#corrected) passed all 50 tests, including the original 45. [Chrome](checks.md#corrected) passed the separate Playwright inbox test across 360, 768 and 1440 px, including simulated GET and POST failures. The first sandbox run could not create pytest temporary directories. The first isolated browser run skipped for missing Playwright. Final runs used separate temporary directories and Playwright in the verification folder.
- [Static checks](checks.md#corrected) passed Node syntax and git diff whitespace checks. Git reported Windows line-ending warnings.
- [Replay assertions](checks.md#corrected) and checker compare logged state, rendered responses, receipts and the message catalog. [Additional observations](diagnostics.md#corrected-trigger) cover the in-transaction trigger, short validity and shift changes. [Independent scheduler CLI log](diagnostics.md#clock) covers the unchanged eight-hour policy and cross-process clock.
- See the [original report](baseline.html). New logs use isolated SQLite files. The first copied harness retained the static 08:05 Flask injection. During T20 its dashboard read moved the pre-shift simulation to 08:05, so the 08:30 tick was too early for that request. The reviewed replay adds one line to tick(), setting the injected Flask time to the same instant as each scheduler tick. Scenario inputs, tick times and expected outcomes remain unchanged. This archive includes the reviewed replay. T25 in the copied harness was already a 60-minute diagnostic. clock_check.py separately runs the eight-hour precondition with a prior request.
- T09's ordinary thread trace records an execution followed by a confirmation. The synthetic trace and the Flask trigger regression establish the blocked case. The PASS requires both observations. It does not imply a competing SQLite writer committed between approval and validation.

## Root causes and changes

| Area | Rules and criteria | Finding and correction |
|---|---|---|
| T09, T10, T23 | ADR-002, R18, R21–23, R37–39, R46, AC37–39, AC52 | The service loaded employees, tasks and policy before logging approval. Inside the same BEGIN IMMEDIATE transaction it now rechecks the plan and administrator, refreshes time and operational data after the audit, then runs whole-plan validation and the existing extension check. The trigger produced REVIEW_REQUIRED, E02 confirmed UNAVAILABLE, invalidation and no transfers. The competing writer waited until both assignments committed. K04 failure and first-write failure each rolled back both assignments and success snapshots. |
| Business time | R3–9, R18, R37, R47, AC5–8, AC38, AC54–55 | Flask used the simulated minute while confirmation persistence and the scheduler read wall time. The database now supplies one local date and minute to both processes. Asia/Hebron controls shifts and UTC controls stored request, confirmation and notice timestamps. An injected aware clock or explicit cycle can drive the simulation. A first tick can initialize a pre-shift fixture. Subsequent published advances block stale rewinds. The scheduler polls every 60 real seconds but the default demo advances manually. The CLI and Flask honor ISTAMER_DATABASE. |
| T13, T24 | ADR-003, R42–44, AC36, AC53 | A local task suppressed the incoming summary. Hidden incoming actions now contribute a count independently. Outgoing transfers use the local task with a generic explanation. Other-team IDs, titles, schedules and readiness stay hidden. All five mutation attempts returned 403. |
| T02 | R30–31, AC26–27 | Action presence alone selected the complete-plan text. One generation function supplies the exact M10 count to Flask and the persisted admin notice. M11 remains intact. |
| T05, T07, T08 | R33–34, R37–38, AC29, AC37 | Paraphrased approval text, button capitalization and generic success text were replaced with M19, M20 and M28 including the plan ID. Approval still requires explicit whole-version acknowledgement. |
| T11 | R35, AC31 | Native required-field handling and the generic length validator intercepted blanks. Blank or whitespace-only input now reaches the service's M21. Nonblank validation remains. |
| Change notifications | R42, R45, R47, AC37, AC49, AC54 | The M33 body ended before the change description. Assigned recipients now see their arrangement, time and deadline. Former assignees see only that their assignment ended. T18 and T22 retained a single execution, isolated failures, M35 and four unique employee notices after retry. |
| Settings and fallback | R7–8, R47, OD10 | Outdated copy implied reminders and persistence were absent. Settings now describes simulated time, the separate scheduler and SQLite inbox. Streamlit remains a fixed-time fallback without an inbox. External channels and advanced permanent-failure handling remain outside the MVP. |

## Message checks

The replay checker matched M10, M11, M15, M19, M20, M21, M24, M28, M29, M33 and M35 against the approved catalog. Dynamic checks include one unresolved task, P01 and P02, and recipient-specific K01, K03 and K04 changes. The new Flask regression also checks M27 on failed final validation.

## Clock and recovery observations

At 08:05 local, the confirmation and notification timestamp was 06:05Z. At 16:00 local, availability was UNKNOWN and an old 08:05 cycle could not reopen the shift. At 08:00 the following day, a fresh request was due at 08:30 and the employee could confirm at 06:00Z. T16–17 and T20 verified separate-process restarts. T26 rolled back a failed reminder and persisted one on retry. T27 cancelled an unanswered reminded request. This work does not add multi-day task planning or an automatic real-time demo clock.

## T25 requires fixture approval

The common fixture in tests/tests-001.md specifies 480 minutes of validity and an 08:00–16:00 shift. R6 takes the earliest applicable expiry. A response at 08:05 has a duration endpoint of 16:05, so the observed expiry is 16:00. At 15:59 the confirmation was still current. At 16:00 R7 disallows a new in-shift request. R3 permits configuring validity but does not specify a T25 exception. AC5 covers expiration alongside the listed AC6 and AC7.

Proposed clarification for owner approval only — for T25 alone, use 60-minute validity, keep the 30-minute timeout and 08:00–16:00 shift, issue the first request at 08:04 and confirm at 08:05. At 09:05 expect UNKNOWN and a distinct request due at 09:35 while the original remains CONFIRMED. This diagnostic succeeded. Keep T25 PARTIAL pending approval, a documented fixture exception and rerun.

## Changed files and tests

Under src/istamer the changes are application/services.py, application/web_services.py, domain/validation.py, infrastructure/notifications.py, ui/presentation.py, web/__init__.py, web/templates/plan_detail.html and web/templates/settings.html. New tests/test_acceptance_fixes.py covers the post-audit mutation, competing writer and atomic commitment, cross-instance shift clock, mixed incoming and outgoing privacy with denied actions, and exact route and inbox messages. No original test was edited.

## Following review

Update EVIDENCE.md and STATUS.md with reviewed results and limitations. Update README.md, docs/WEB_IMPLEMENTATION.md and docs/ARCHITECTURE.md with shared database selection, clock and scheduler operation, scope of the Flask inbox, fallback limits and reproduction commands. Update tests/tests-001.md only after reviewing the evidence and approving the T25 fixture. Keep baseline evidence separate.

## Scenario comparison

| Case | Criteria | Baseline | Replay |
|---|---|---|---|
| [T01](corrected-traces.md#t01) | AC10 | PASS | PASS |
| [T02](corrected-traces.md#t02) | AC26 | FAIL | PASS |
| [T03](corrected-traces.md#t03) | AC27 | PASS | PASS |
| [T04](corrected-traces.md#t04) | AC27 | PASS | PASS |
| [T05](corrected-traces.md#t05) | AC29 | FAIL | PASS |
| [T06](corrected-traces.md#t06) | AC29, AC17, AC18 | PASS | PASS |
| [T07](corrected-traces.md#t07) | AC37, AC52 | PASS | PASS |
| [T08](corrected-traces.md#t08) | AC26, AC37 | PASS | PASS |
| [T09](corrected-traces.md#t09) | AC38 | FAIL | PASS |
| [T10](corrected-traces.md#t10) | AC39, AC52 | PASS | PASS |
| [T11](corrected-traces.md#t11) | AC31 | FAIL | PASS |
| [T12](corrected-traces.md#t12) | AC29 (indirect) | PASS | PASS |
| [T13](corrected-traces.md#t13) | AC53 | FAIL | PASS |
| [T14](corrected-traces.md#t14) | AC6 | PASS | PASS |
| [T15](corrected-traces.md#t15) | AC54 | PASS | PASS |
| [T16](corrected-traces.md#t16) | AC55 | PASS | PASS |
| [T17](corrected-traces.md#t17) | AC7, AC8, AC55 | PASS | PASS |
| [T18](corrected-traces.md#t18) | AC37, AC49, AC54 | PASS | PASS |
| [T19](corrected-traces.md#t19) | AC5, AC6 | PASS | PASS |
| [T20](corrected-traces.md#t20) | AC7, AC8, AC55 | PASS | PASS |
| [T21](corrected-traces.md#t21) | AC54 | PASS | PASS |
| [T22](corrected-traces.md#t22) | AC37, AC49, AC52, AC54 | PASS | PASS |
| [T23](corrected-traces.md#t23) | AC39, AC52 | PASS | PASS |
| [T24](corrected-traces.md#t24) | AC53 | PASS | PASS |
| [T25](corrected-traces.md#t25) | AC6, AC7 | PARTIAL | PARTIAL |
| [T26](corrected-traces.md#t26) | AC8, AC55 | PASS | PASS |
| [T27](corrected-traces.md#t27) | AC7, AC8 | PASS | PASS |
