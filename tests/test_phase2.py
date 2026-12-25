from dataclasses import asdict, replace
from datetime import datetime, timezone

import pytest

from istamer.application.services import load
from istamer.application.web_services import WebServices
from istamer.domain.models import Action
from istamer.infrastructure.database import Database
from istamer.infrastructure.repositories import all_rows, put
from istamer.infrastructure.seed import seed


UTC = timezone.utc


@pytest.fixture
def system(tmp_path):
    db = Database(tmp_path / 'phase2.sqlite3')
    seed(db)
    clock = lambda: datetime(2027, 1, 14, 6, 5, tzinfo=UTC)  # 08:05 Asia/Hebron
    svc = WebServices(db, utc_clock=clock)
    svc.prepare()
    return db, svc


def test_confirmation_persists_utc_and_expires_to_derived_unknown(system):
    db, svc = system
    svc.confirm('E01', 'AVAILABLE', True, True)
    with db.transaction() as c:
        row = all_rows(c, 'availability_confirmations')['E01']
        assert row['confirmed_at_utc'] == '2027-01-14T06:05:00Z'
        assert row['valid_until_utc'] == '2027-01-14T14:00:00Z'
        assert all_rows(c, 'employees')['E01']['confirmed_at'] == 485
    assert svc.dashboard('A01')['statuses']['E01'] == 'AVAILABLE'
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 14, 5, tzinfo=UTC))
    assert svc.dashboard('A01')['statuses']['E01'] == 'UNKNOWN'
    with db.transaction() as c:
        assert all_rows(c, 'availability_confirmations')['E01']['state'] == 'EXPIRED'


def test_scheduler_requests_only_during_shift_and_cancels_without_reminder(system):
    db, svc = system
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 5, 59, tzinfo=UTC))  # 07:59 local
    with db.transaction() as c:
        assert not all_rows(c, 'confirmation_requests')
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 0, tzinfo=UTC))
    with db.transaction() as c:
        request = all_rows(c, 'confirmation_requests')['shift:E01:2027-01-14']
        assert request['due_at_utc'] == '2027-01-14T06:30:00Z'
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 14, 0, tzinfo=UTC))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 14, 1, tzinfo=UTC))
    with db.transaction() as c:
        request = all_rows(c, 'confirmation_requests')['shift:E01:2027-01-14']
        assert request['state'] == 'CANCELLED_SHIFT_END'
        assert not [n for n in all_rows(c, 'notifications').values() if n['kind'] == 'AVAILABILITY_REMINDER']
    svc.run_scheduler_cycle(datetime(2027, 1, 15, 6, 0, tzinfo=UTC))
    with db.transaction() as c:
        assert 'shift:E01:2027-01-15' in all_rows(c, 'confirmation_requests')


def test_expired_confirmation_gets_a_new_same_shift_request_when_still_needed(system):
    db, svc = system
    svc.change_settings('A01', 2, 60, 30, 60)
    svc.confirm('E01', 'AVAILABLE', True, True)
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 7, 5, tzinfo=UTC))  # 09:05 local
    with db.transaction() as c:
        rows = all_rows(c, 'confirmation_requests')
        assert 'reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z' in rows
        assert rows['reconfirm:E01:2027-01-14:2027-01-14T07:05:00Z']['due_at_utc'] == '2027-01-14T07:35:00Z'


def test_reminded_request_is_cancelled_at_shift_end(system):
    db, svc = system
    with db.transaction() as c:
        employees, _, _ = load(c)
        put(c, 'employees', 'E01', replace(employees['E01'], confirmed_at=None))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 0, tzinfo=UTC))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 30, tzinfo=UTC))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 14, 0, tzinfo=UTC))
    with db.transaction() as c:
        request = all_rows(c, 'confirmation_requests')['shift:E01:2027-01-14']
        assert request['state'] == 'CANCELLED_SHIFT_END'
        reminders = [n for n in all_rows(c, 'notifications').values()
                     if n['kind'] == 'AVAILABILITY_REMINDER' and n['recipient'] == 'E01']
        assert len(reminders) == 1


def test_expired_confirmation_creates_one_reminder_and_offline_admin_notice(system):
    db, svc = system
    with db.transaction() as c:
        employees, _, _ = load(c)
        put(c, 'employees', 'E01', replace(employees['E01'], confirmed_at=None))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 0, tzinfo=UTC))
    due = datetime(2027, 1, 14, 6, 30, tzinfo=UTC)
    svc.run_scheduler_cycle(due)
    svc.run_scheduler_cycle(due)
    with db.transaction() as c:
        notices = list(all_rows(c, 'notifications').values())
        assert sum(n['kind'] == 'AVAILABILITY_REMINDER' and n['recipient'] == 'E01' for n in notices) == 1
        assert sum(n['kind'] == 'AVAILABILITY_MISSING' and n['recipient'] == 'A01'
                   and n['payload']['employee_id'] == 'E01' for n in notices) == 1
        assert all_rows(c, 'confirmation_requests')['shift:E01:2027-01-14']['state'] == 'REMINDER_SENT'
    assert svc.dashboard('A01')['statuses']['E01'] == 'UNKNOWN'


def test_failed_reminder_persistence_is_retried_on_a_later_scheduler_cycle(system):
    db, svc = system
    with db.transaction() as c:
        employees, _, _ = load(c)
        put(c, 'employees', 'E01', replace(employees['E01'], confirmed_at=None))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 0, tzinfo=UTC))
    svc.notifications.fail_next_persist = True
    due = datetime(2027, 1, 14, 6, 30, tzinfo=UTC)
    with pytest.raises(RuntimeError):
        svc.run_scheduler_cycle(due)
    svc.run_scheduler_cycle(due)
    with db.transaction() as c:
        notices = [n for n in all_rows(c, 'notifications').values()
                   if n['kind'] == 'AVAILABILITY_REMINDER' and n['recipient'] == 'E01']
        assert len(notices) == 1
        assert all_rows(c, 'confirmation_requests')['shift:E01:2027-01-14']['state'] == 'REMINDER_SENT'


def test_notification_read_state_and_recipient_scope_survive_reopen(system, tmp_path):
    db, svc = system
    svc.notifications.create('A01', 'TEST', 'Persisted', 'Still available', key='notice:one',
                             now=datetime(2027, 1, 14, 6, 5, tzinfo=UTC))
    assert svc.notifications_for('A01')[0]['state'] == 'UNREAD'
    with pytest.raises(PermissionError):
        svc.mark_notification_read('E01', 'notice:one')
    svc.mark_notification_read('A01', 'notice:one', datetime(2027, 1, 14, 6, 6, tzinfo=UTC))
    reopened = WebServices(Database(db.path))
    assert reopened.notifications_for('A01')[0]['state'] == 'READ'
    assert reopened.notifications_for('E01') == []


def test_execution_snapshots_are_complete_and_notification_retry_does_not_repeat_execution(system):
    db, svc = system
    plan = svc.generate_current('A01', ['K03'])
    svc.notifications.fail_next_persist = True
    result = svc.approve_and_execute('A01', plan.id, plan.version, svc.now())
    assert result.status == 'EXECUTED'
    with db.transaction() as c:
        event = next(e for e in all_rows(c, 'audit').values() if e.get('event') == 'EXECUTED')
        change = event['changes'][0]
        assert set(change['before']) == {'employee_id', 'arrangement', 'start', 'end', 'deadline'}
        assert set(change['after']) == {'employee_id', 'arrangement', 'start', 'end', 'deadline'}
        assert event['notifications_state'] == 'RETRY'
        already_delivered = [n for n in all_rows(c, 'notifications').values() if n['kind'] == 'TASK_CHANGE']
        assert len(already_delivered) == 1  # one recipient failure did not block the other
        executed_count = sum(e.get('event') == 'EXECUTED' for e in all_rows(c, 'audit').values())
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 10, tzinfo=UTC))
    svc.run_scheduler_cycle(datetime(2027, 1, 14, 6, 11, tzinfo=UTC))
    with db.transaction() as c:
        events = [e for e in all_rows(c, 'audit').values() if e.get('event') == 'EXECUTED']
        assert len(events) == executed_count and events[0]['notifications_state'] == 'COMPLETE'
        notices = [n for n in all_rows(c, 'notifications').values() if n['kind'] == 'TASK_CHANGE']
        assert len(notices) == 2
        failures = [n for n in all_rows(c, 'notifications').values() if n['kind'] == 'DELIVERY_FAILURE']
        assert len(failures) == 1 and 'executed successfully' in failures[0]['body']


def test_execution_failure_rolls_back_snapshots(system):
    db, svc = system
    plan = svc.generate_current('A01', ['K03'])
    result = svc.approve_and_execute('A01', plan.id, plan.version, svc.now(), _test_fail_after=1)
    assert result.status == 'EXECUTION_FAILED'
    with db.transaction() as c:
        assert not [e for e in all_rows(c, 'audit').values() if e.get('event') == 'EXECUTED']


def test_team_leader_sees_safe_own_team_impact_without_foreign_identifiers(system):
    db, svc = system
    with pytest.raises(PermissionError):
        svc.generate_current('L01', ['K01', 'K04'])
    plan = svc.generate_current('A01', ['K01', 'K04'])
    with db.transaction() as c:
        employees, _, _ = load(c)
        put(c, 'employees', 'E06', replace(employees['E06'], team='Finance'))
        raw = all_rows(c, 'plans')[plan.id]
        raw['actions'] = [asdict(Action('K04', 'E01', 'REASSIGN', 540, 600, 'REMOTE', 'proposal'))]
        put(c, 'plans', plan.id, raw)
    data = svc.dashboard('L01')
    scoped_plan = next(p for p in data['plans'] if p.id == plan.id)
    serialized = repr(scoped_plan)
    assert 'E06' not in serialized and 'K04' not in serialized
    assert 'Team impact' in scoped_plan.unresolved
    assert '1 proposed assignment' in scoped_plan.unresolved['Team impact']
    assert 'E01' not in serialized  # no cross-team action identity is exposed
