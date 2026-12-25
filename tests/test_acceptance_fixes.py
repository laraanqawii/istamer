from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from html import unescape
from threading import Event

import pytest

from istamer.application import services
from istamer.application.web_services import WebServices
from istamer.infrastructure.repositories import all_rows, put
from istamer.web import create_app
from test_prototype import p01
from test_web_routes import login


@pytest.fixture
def app(tmp_path):
    return create_app(tmp_path / 'acceptance.sqlite3', testing=True)


@pytest.fixture
def svc(app):
    return app.extensions['istamer_service']


def test_final_read_after_approval_blocks_both_actions(app, svc):
    p01(svc)
    with svc.db.transaction() as c:
        before = all_rows(c, 'tasks')
        c.execute("""CREATE TRIGGER unavailable AFTER INSERT ON audit
            WHEN json_extract(NEW.data,'$.event')='APPROVAL_ATTEMPT'
            BEGIN UPDATE employees SET data=json_set(data,'$.availability','UNAVAILABLE')
            WHERE id='E02'; END""")
    client = app.test_client()
    response = client.post('/plans/P01/approve', follow_redirects=True,
                           data=dict(_csrf=login(client), approval='yes', version=1))
    assert (b'Execution was blocked because the plan no longer satisfies mandatory requirements. '
            b'Review the following issues: E02: confirmed UNAVAILABLE.') in response.data
    with svc.db.transaction() as c:
        assert all_rows(c, 'plans')['P01']['status'] == 'REVIEW_REQUIRED'
        assert before == all_rows(c, 'tasks')
        events = [row['event'] for row in all_rows(c, 'audit').values()]
        assert 'APPROVAL_INVALIDATED' in events and 'EXECUTED' not in events
        assert not all_rows(c, 'notifications')


def test_confirmation_writer_serializes_after_whole_execution(svc, monkeypatch):
    p01(svc)
    validate = services.validate
    started = Event()
    finished = Event()

    def confirm():
        started.set()
        svc.confirm('E02', 'UNAVAILABLE', False, False)
        finished.set()

    def concurrent_validation(*args):
        pending.append(pool.submit(confirm))
        assert started.wait(3) and not finished.wait(0.1)
        return validate(*args)

    pending = []
    monkeypatch.setattr(services, 'validate', concurrent_validation)
    with ThreadPoolExecutor(max_workers=1) as pool:
        assert svc.approve_and_execute('A01', 'P01', 1).status == 'EXECUTED'
        pending[0].result(timeout=5)
    data = svc.dashboard('A01')
    assert data['statuses']['E02'] == 'UNAVAILABLE'
    assert [data['tasks'][k].employee_id for k in ('K03', 'K04')] == ['E02', 'E03']
    assert len([e for e in data['events'] if e['event'] == 'EXECUTED']) == 1


def test_shared_shift_clock_and_reopened_scheduler(svc):
    initial = datetime(2027, 1, 14, 6, 5, tzinfo=timezone.utc)
    svc.utc_clock = lambda: initial
    svc.confirm('E01', 'AVAILABLE', True, True)
    plan = svc.generate_current('A01', ['K01'])
    assert svc.now() == 485
    scheduler = WebServices(svc.db)
    assert scheduler.run_scheduler_cycle()['requests'] == 0
    svc.advance_clock('A01', 960)
    assert scheduler.now() == 960
    assert scheduler.run_scheduler_cycle(initial)['expired'] == 1
    assert svc.dashboard('A01')['statuses']['E01'] == 'UNKNOWN'
    assert svc.approve_and_execute('A01', plan.id, 1).status == 'REVIEW_REQUIRED'
    with pytest.raises(ValueError, match='Outside scheduled hours'):
        svc.confirm('E01', 'AVAILABLE', True, True)
    tomorrow = initial + timedelta(days=1, minutes=-5)
    scheduler.run_scheduler_cycle(tomorrow)
    assert svc.now() == 480
    assert set(svc.dashboard('A01')['statuses'].values()) == {'UNKNOWN'}
    svc.confirm('E01', 'AVAILABLE', True, True)
    assert scheduler.dashboard('A01')['statuses']['E01'] == 'AVAILABLE'
    with svc.db.transaction() as c:
        assert all_rows(c, 'availability_confirmations')['E01']['confirmed_at_utc'] == '2027-01-15T06:00:00Z'
        request = all_rows(c, 'confirmation_requests')['reconfirm:E01:2027-01-15:2027-01-14T14:00:00Z']
        assert request['state'] == 'CONFIRMED'
        assert request['due_at_utc'] == '2027-01-15T06:30:00Z'


def test_team_leader_mixed_incoming_and_outgoing(app, svc):
    p01(svc)
    with svc.db.transaction() as c:
        employees, _, _ = services.load(c)
        for eid in ('E02', 'E06'):
            put(c, 'employees', eid, replace(employees[eid], team='Finance'))
    client = app.test_client()
    csrf = login(client, 'L01')
    page = client.get('/plans/P01').data
    assert b'1 proposed assignment(s) incoming' in page
    assert b'Outgoing assignment' in page and b'K03' in page
    for secret in (b'Finance', b'E02', b'E06', b'K04', b'Service review', b'Omar'):
        assert secret not in page
    for action in ('modify', 'approve', 'reject', 'regenerate'):
        assert client.post('/plans/P01/' + action, data={'_csrf': csrf}).status_code == 403
    assert svc.dashboard('A01')['plans'][0].status == 'PENDING_APPROVAL'


def test_catalog_messages_through_routes_and_inbox(app, svc):
    client = app.test_client()
    csrf = login(client)

    def post(path, **fields):
        return unescape(client.post('/plans/' + path, data=dict(_csrf=csrf, **fields),
                                    follow_redirects=True).get_data(as_text=True))

    page = post('generate', tasks=['K01', 'K02'])
    m10 = 'A partial continuity plan has been generated. 1 tasks require manual review.'
    assert m10 in page and client.get('/notifications').json[0]['body'] == m10
    assert 'Approving this plan authorizes immediate execution if final validation succeeds.' in page
    assert '>Approve & Execute</button>' in page
    pid = svc.dashboard('A01')['plans'][0].id
    for reason in ('', '  '):
        assert 'Enter an operational reason for rejecting this plan.' in post(pid + '/reject', version=1, reason=reason)
    assert f'Continuity plan {pid} has been executed successfully.' in post(pid + '/approve', version=1, approval='yes')
    employee = app.test_client()
    login(employee, 'E01')
    notice, = employee.get('/notifications').json
    assert notice['body'] == ('An approved change to task K01 has been applied. '
                              'Change: assigned to you for remote work from 09:00 to 11:00, due 11:00.')
    assert notice['created_at_utc'] == '2027-01-14T06:05:00Z'
