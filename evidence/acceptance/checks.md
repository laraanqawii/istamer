# Execution logs

Saved console output in UTF-8. Local absolute paths are replaced with `<project>`. Windows line endings and trailing spaces are normalized.

## Corrected

### accept-fixes/replay/verify.log

```text
T01 PASS PASS
T02 FAIL PASS
T03 PASS PASS
T04 PASS PASS
T05 FAIL PASS
T06 PASS PASS
T07 PASS PASS
T08 PASS PASS
T09 FAIL PASS
T10 PASS PASS
T11 FAIL PASS
T12 PASS PASS
T13 FAIL PASS
T14 PASS PASS
T15 PASS PASS
T16 PASS PASS
T17 PASS PASS
T18 PASS PASS
T19 PASS PASS
T20 PASS PASS
T21 PASS PASS
T22 PASS PASS
T23 PASS PASS
T24 PASS PASS
T25 PARTIAL PARTIAL
T26 PASS PASS
T27 PASS PASS
Exact catalog checks passed for M10 M11 M15 M19 M20 M21 M24 M28 M29 M33 M35
```

### accept-fixes/pytest2.txt

```text
============================= test session starts =============================
platform win32 -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0 -- <project>\.venv\Scripts\python.exe
rootdir: <project>
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0
collecting ... collected 50 items

tests/test_acceptance_fixes.py::test_final_read_after_approval_blocks_both_actions PASSED [  2%]
tests/test_acceptance_fixes.py::test_confirmation_writer_serializes_after_whole_execution PASSED [  4%]
tests/test_acceptance_fixes.py::test_shared_shift_clock_and_reopened_scheduler PASSED [  6%]
tests/test_acceptance_fixes.py::test_team_leader_mixed_incoming_and_outgoing PASSED [  8%]
tests/test_acceptance_fixes.py::test_catalog_messages_through_routes_and_inbox PASSED [ 10%]
tests/test_phase2.py::test_confirmation_persists_utc_and_expires_to_derived_unknown PASSED [ 12%]
tests/test_phase2.py::test_scheduler_requests_only_during_shift_and_cancels_without_reminder PASSED [ 14%]
tests/test_phase2.py::test_expired_confirmation_gets_a_new_same_shift_request_when_still_needed PASSED [ 16%]
tests/test_phase2.py::test_reminded_request_is_cancelled_at_shift_end PASSED [ 18%]
tests/test_phase2.py::test_expired_confirmation_creates_one_reminder_and_offline_admin_notice PASSED [ 20%]
tests/test_phase2.py::test_failed_reminder_persistence_is_retried_on_a_later_scheduler_cycle PASSED [ 22%]
tests/test_phase2.py::test_notification_read_state_and_recipient_scope_survive_reopen PASSED [ 24%]
tests/test_phase2.py::test_execution_snapshots_are_complete_and_notification_retry_does_not_repeat_execution PASSED [ 26%]
tests/test_phase2.py::test_execution_failure_rolls_back_snapshots PASSED [ 28%]
tests/test_phase2.py::test_team_leader_sees_safe_own_team_impact_without_foreign_identifiers PASSED [ 30%]
tests/test_prototype.py::test_T01_remote PASSED                          [ 32%]
tests/test_prototype.py::test_T02_partial_core PASSED                    [ 34%]
tests/test_prototype.py::test_T03_no_valid_core PASSED                   [ 36%]
tests/test_prototype.py::test_T04_unknown_core PASSED                    [ 38%]
tests/test_prototype.py::test_T05_version PASSED                         [ 40%]
tests/test_prototype.py::test_T06_limit PASSED                           [ 42%]
tests/test_prototype.py::test_T07_atomic_core PASSED                     [ 44%]
tests/test_prototype.py::test_T08_partial_core PASSED                    [ 46%]
tests/test_prototype.py::test_T09_stale_availability PASSED              [ 48%]
tests/test_prototype.py::test_T10_rollback_core PASSED                   [ 50%]
tests/test_prototype.py::test_T11_reject_reason PASSED                   [ 52%]
tests/test_prototype.py::test_T12_stale_version PASSED                   [ 54%]
tests/test_prototype.py::test_permissions PASSED                         [ 56%]
tests/test_web_routes.py::test_admin_pages_and_csrf PASSED               [ 58%]
tests/test_web_routes.py::test_employee_and_team_scope PASSED            [ 60%]
tests/test_web_routes.py::test_team_leader_cannot_read_out_of_scope_records_or_mutate_admin_data PASSED [ 62%]
tests/test_web_routes.py::test_sqlite_state_survives_application_restart PASSED [ 64%]
tests/test_web_routes.py::test_notifications_are_recipient_scoped_and_readable PASSED [ 66%]
tests/test_web_routes.py::test_inbox_header_and_access[A01] PASSED       [ 68%]
tests/test_web_routes.py::test_inbox_header_and_access[L01] PASSED       [ 70%]
tests/test_web_routes.py::test_inbox_header_and_access[E01] PASSED       [ 72%]
tests/test_web_routes.py::test_scoped_execution_history PASSED           [ 74%]
tests/test_web_services.py::test_admin_catalog_and_employee PASSED       [ 76%]
tests/test_web_services.py::test_create_task_requires_current_confirmation PASSED [ 78%]
tests/test_web_services.py::test_disruption_requires_attestation_and_invalidates_confirmation PASSED [ 80%]
tests/test_web_services.py::test_verified_recovery_cancels_unexecuted_plan PASSED [ 82%]
tests/test_web_services.py::test_consolidation_preserves_versions_and_unique_membership PASSED [ 84%]
tests/test_web_services.py::test_post_commit_scoped_change_view PASSED   [ 86%]
tests/test_web_services.py::test_reporting_due_original_deadlines_and_actual_completion PASSED [ 88%]
tests/test_web_services.py::test_extension_single_day_history PASSED     [ 90%]
tests/test_web_services.py::test_unknown_is_not_stale_workplace_obstacle PASSED [ 92%]
tests/test_web_services.py::test_availability_status_requires_current_explicit_confirmation PASSED [ 94%]
tests/test_web_services.py::test_availability_shift_boundaries_are_unknown_outside_shift PASSED [ 96%]
tests/test_web_services.py::test_unknown_employee_is_excluded_from_new_assignment PASSED [ 98%]
tests/test_web_services.py::test_team_leader_service_reads_are_limited_to_team PASSED [100%]

======================== 50 passed in 66.24s (0:01:06) ========================
```

### accept-fixes/browser2.txt

```text
.                                                                        [100%]
1 passed in 10.86s
```

### accept-fixes/replay/static.log

```text
node --check src/istamer/web/static/app.js exit 0
git diff --check exit 0
git : warning: in the working copy of 'src/istamer/application/services.py', LF will be replaced by CRLF the next time
Git touches it
At line:2 char:131
+ ... 1; $nodeCode=$LASTEXITCODE; $diffResult=git diff --check 2>&1; $diffC ...
+                                             ~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: (warning: in the... Git touches it:String) [], RemoteException
    + FullyQualifiedErrorId : NativeCommandError

warning: in the working copy of 'src/istamer/application/web_services.py', LF will be replaced by CRLF the next time
Git touches it
warning: in the working copy of 'src/istamer/domain/validation.py', LF will be replaced by CRLF the next time Git
touches it
warning: in the working copy of 'src/istamer/infrastructure/notifications.py', LF will be replaced by CRLF the next
time Git touches it
warning: in the working copy of 'src/istamer/ui/presentation.py', LF will be replaced by CRLF the next time Git
touches it
warning: in the working copy of 'src/istamer/web/__init__.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/istamer/web/templates/plan_detail.html', LF will be replaced by CRLF the next
time Git touches it
warning: in the working copy of 'src/istamer/web/templates/settings.html', LF will be replaced by CRLF the next time
Git touches it
```

## Final

### accept-t25/run.log

```text
replay exit 0
extra exit 0
```

### accept-t25/verify.log

```text
T01 PASS PASS
T02 FAIL PASS
T03 PASS PASS
T04 PASS PASS
T05 FAIL PASS
T06 PASS PASS
T07 PASS PASS
T08 PASS PASS
T09 FAIL PASS
T10 PASS PASS
T11 FAIL PASS
T12 PASS PASS
T13 FAIL PASS
T14 PASS PASS
T15 PASS PASS
T16 PASS PASS
T17 PASS PASS
T18 PASS PASS
T19 PASS PASS
T20 PASS PASS
T21 PASS PASS
T22 PASS PASS
T23 PASS PASS
T24 PASS PASS
T25 PARTIAL PASS
T26 PASS PASS
T27 PASS PASS
Exact catalog checks passed for M4 M7 M10 M11 M15 M19 M20 M21 M24 M28 M29 M33 M35
```

### accept-t25/formal/verify.log

```text
Formal T25 PASS including distinct request, deadline, M4, M7 and impact analysis
```

### accept-t25/pytest.log

```text
============================= test session starts =============================
platform win32 -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0 -- <project>\.venv\Scripts\python.exe
rootdir: <project>
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0
collecting ... collected 50 items

tests/test_acceptance_fixes.py::test_final_read_after_approval_blocks_both_actions PASSED [  2%]
tests/test_acceptance_fixes.py::test_confirmation_writer_serializes_after_whole_execution PASSED [  4%]
tests/test_acceptance_fixes.py::test_shared_shift_clock_and_reopened_scheduler PASSED [  6%]
tests/test_acceptance_fixes.py::test_team_leader_mixed_incoming_and_outgoing PASSED [  8%]
tests/test_acceptance_fixes.py::test_catalog_messages_through_routes_and_inbox PASSED [ 10%]
tests/test_phase2.py::test_confirmation_persists_utc_and_expires_to_derived_unknown PASSED [ 12%]
tests/test_phase2.py::test_scheduler_requests_only_during_shift_and_cancels_without_reminder PASSED [ 14%]
tests/test_phase2.py::test_expired_confirmation_gets_a_new_same_shift_request_when_still_needed PASSED [ 16%]
tests/test_phase2.py::test_reminded_request_is_cancelled_at_shift_end PASSED [ 18%]
tests/test_phase2.py::test_expired_confirmation_creates_one_reminder_and_offline_admin_notice PASSED [ 20%]
tests/test_phase2.py::test_failed_reminder_persistence_is_retried_on_a_later_scheduler_cycle PASSED [ 22%]
tests/test_phase2.py::test_notification_read_state_and_recipient_scope_survive_reopen PASSED [ 24%]
tests/test_phase2.py::test_execution_snapshots_are_complete_and_notification_retry_does_not_repeat_execution PASSED [ 26%]
tests/test_phase2.py::test_execution_failure_rolls_back_snapshots PASSED [ 28%]
tests/test_phase2.py::test_team_leader_sees_safe_own_team_impact_without_foreign_identifiers PASSED [ 30%]
tests/test_prototype.py::test_T01_remote PASSED                          [ 32%]
tests/test_prototype.py::test_T02_partial_core PASSED                    [ 34%]
tests/test_prototype.py::test_T03_no_valid_core PASSED                   [ 36%]
tests/test_prototype.py::test_T04_unknown_core PASSED                    [ 38%]
tests/test_prototype.py::test_T05_version PASSED                         [ 40%]
tests/test_prototype.py::test_T06_limit PASSED                           [ 42%]
tests/test_prototype.py::test_T07_atomic_core PASSED                     [ 44%]
tests/test_prototype.py::test_T08_partial_core PASSED                    [ 46%]
tests/test_prototype.py::test_T09_stale_availability PASSED              [ 48%]
tests/test_prototype.py::test_T10_rollback_core PASSED                   [ 50%]
tests/test_prototype.py::test_T11_reject_reason PASSED                   [ 52%]
tests/test_prototype.py::test_T12_stale_version PASSED                   [ 54%]
tests/test_prototype.py::test_permissions PASSED                         [ 56%]
tests/test_web_routes.py::test_admin_pages_and_csrf PASSED               [ 58%]
tests/test_web_routes.py::test_employee_and_team_scope PASSED            [ 60%]
tests/test_web_routes.py::test_team_leader_cannot_read_out_of_scope_records_or_mutate_admin_data PASSED [ 62%]
tests/test_web_routes.py::test_sqlite_state_survives_application_restart PASSED [ 64%]
tests/test_web_routes.py::test_notifications_are_recipient_scoped_and_readable PASSED [ 66%]
tests/test_web_routes.py::test_inbox_header_and_access[A01] PASSED       [ 68%]
tests/test_web_routes.py::test_inbox_header_and_access[L01] PASSED       [ 70%]
tests/test_web_routes.py::test_inbox_header_and_access[E01] PASSED       [ 72%]
tests/test_web_routes.py::test_scoped_execution_history PASSED           [ 74%]
tests/test_web_services.py::test_admin_catalog_and_employee PASSED       [ 76%]
tests/test_web_services.py::test_create_task_requires_current_confirmation PASSED [ 78%]
tests/test_web_services.py::test_disruption_requires_attestation_and_invalidates_confirmation PASSED [ 80%]
tests/test_web_services.py::test_verified_recovery_cancels_unexecuted_plan PASSED [ 82%]
tests/test_web_services.py::test_consolidation_preserves_versions_and_unique_membership PASSED [ 84%]
tests/test_web_services.py::test_post_commit_scoped_change_view PASSED   [ 86%]
tests/test_web_services.py::test_reporting_due_original_deadlines_and_actual_completion PASSED [ 88%]
tests/test_web_services.py::test_extension_single_day_history PASSED     [ 90%]
tests/test_web_services.py::test_unknown_is_not_stale_workplace_obstacle PASSED [ 92%]
tests/test_web_services.py::test_availability_status_requires_current_explicit_confirmation PASSED [ 94%]
tests/test_web_services.py::test_availability_shift_boundaries_are_unknown_outside_shift PASSED [ 96%]
tests/test_web_services.py::test_unknown_employee_is_excluded_from_new_assignment PASSED [ 98%]
tests/test_web_services.py::test_team_leader_service_reads_are_limited_to_team PASSED [100%]

======================== 50 passed in 76.75s (0:01:16) ========================
```

### accept-t25/browser.log

```text
.                                                                        [100%]
1 passed in 6.59s
```

### accept-t25/diff.log

```text
git : warning: in the working copy of 'src/istamer/application/services.py', LF will be replaced by CRLF the next time
Git touches it
At line:2 char:290
+ ... me | Select-Object -Last 2; git diff --check *> "$d/diff.log"; "git d ...
+                                 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: (warning: in the... Git touches it:String) [], RemoteException
    + FullyQualifiedErrorId : NativeCommandError

warning: in the working copy of 'src/istamer/application/web_services.py', LF will be replaced by CRLF the next time
Git touches it
warning: in the working copy of 'src/istamer/domain/validation.py', LF will be replaced by CRLF the next time Git
touches it
warning: in the working copy of 'src/istamer/infrastructure/notifications.py', LF will be replaced by CRLF the next
time Git touches it
warning: in the working copy of 'src/istamer/ui/presentation.py', LF will be replaced by CRLF the next time Git
touches it
warning: in the working copy of 'src/istamer/web/__init__.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/istamer/web/templates/plan_detail.html', LF will be replaced by CRLF the next
time Git touches it
warning: in the working copy of 'src/istamer/web/templates/settings.html', LF will be replaced by CRLF the next time
Git touches it
warning: in the working copy of 'tests/tests-001.md', LF will be replaced by CRLF the next time Git touches it
git diff --check exit 0
```
