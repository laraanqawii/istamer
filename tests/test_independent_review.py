from dataclasses import replace
from html import unescape
from pathlib import Path

import pytest

from istamer.application.web_services import WebServices
from istamer.domain.validation import validate
from istamer.infrastructure.repositories import all_rows, put
from istamer.web import create_app
from test_prototype import p01
from test_web_routes import login


catalog = {line.split('|')[1].strip(): line.split('|')[3].strip()
           for line in (Path(__file__).parents[1] / 'docs/requirements/001-continuity-planning.md')
           .read_text('utf8').splitlines() if line.startswith('| M')}


@pytest.fixture
def app(tmp_path):
    return create_app(tmp_path / 'review.sqlite3', testing=True)


@pytest.fixture
def svc(app):
    return app.extensions['istamer_service']


def rows(svc, table):
    with svc.db.transaction() as c:
        return all_rows(c, table)


def policy(svc, minutes):
    svc.change_settings('A01', 2, minutes, 30, 60)


def short_confirmation(svc):
    policy(svc, 60)
    svc.confirm('E02', 'AVAILABLE', True, True)
    policy(svc, 480)
    assert rows(svc, 'availability_confirmations')['E02']['valid_until_utc'] == '2027-01-14T07:05:00Z'


def test_increase_does_not_authorize_either_transfer(svc):
    short_confirmation(svc)
    p01(svc)
    before = rows(svc, 'tasks')
    result = svc.approve_and_execute('A01', 'P01', 1)
    assert result.status == 'REVIEW_REQUIRED'
    assert any('K03' in error and 'coverage' in error for error in result.errors)
    assert rows(svc, 'tasks') == before
    assert 'APPROVAL_INVALIDATED' in {e['event'] for e in rows(svc, 'audit').values()}
    assert not rows(svc, 'notifications')


def test_planner_excludes_crossing_and_ranks_by_confirmed_capacity(svc):
    policy(svc, 180)
    svc.confirm('E02', 'AVAILABLE', True, True)
    policy(svc, 480)
    # Both qualify for K03, only E03 has more than three hours left.
    assert svc.generate_current('A01', ['K03']).actions[0].employee_id == 'E03'
    assert svc.generate_current('A01', ['K04']).actions[0].employee_id == 'E03'


@pytest.mark.parametrize('minutes, expected', [(174, 'REVIEW_REQUIRED'), (175, 'EXECUTED'), (176, 'EXECUTED')])
def test_covered_end_boundary(svc, minutes, expected):
    policy(svc, minutes)
    svc.confirm('E02', 'AVAILABLE', True, True)
    policy(svc, 480)
    p01(svc)
    assert svc.approve_and_execute('A01', 'P01', 1).status == expected


def test_reduction_between_generation_and_approval(svc):
    svc.confirm('E02', 'AVAILABLE', True, True)
    plan = svc.generate_current('A01', ['K03'])
    assert plan.actions[0].employee_id == 'E02'
    policy(svc, 60)
    assert svc.approve_and_execute('A01', plan.id, 1).status == 'REVIEW_REQUIRED'
    svc.advance_clock('A01', 545)
    policy(svc, 480)
    assert svc.dashboard('A01')['statuses']['E02'] == 'UNKNOWN'
    assert svc.run_scheduler_cycle()['expired'] == 1


@pytest.mark.parametrize('initial, current', [(60, 480), (480, 60)])
def test_scheduler_expiry_and_fresh_confirmation(svc, initial, current):
    with svc.db.transaction() as c:
        task = all_rows(c, 'tasks')['K01']
        put(c, 'tasks', 'K01', dict(task, start=600, end=660))
    policy(svc, initial)
    svc.confirm('E01', 'AVAILABLE', True, True)
    policy(svc, current)
    scheduler = WebServices(svc.db)
    svc.advance_clock('A01', 544)
    assert scheduler.run_scheduler_cycle()['expired'] == 0
    assert svc.dashboard('A01')['statuses']['E01'] == 'AVAILABLE'
    svc.advance_clock('A01', 545)
    assert svc.dashboard('A01')['statuses']['E01'] == 'UNKNOWN'
    assert scheduler.run_scheduler_cycle()['expired'] == 1
    assert scheduler.run_scheduler_cycle()['expired'] == 0
    assert [n['body'] for n in svc.notifications_for('E01')] == [catalog['M3']]
    policy(svc, 480)
    svc.confirm('E01', 'AVAILABLE', True, True)
    assert scheduler.dashboard('A01')['statuses']['E01'] == 'AVAILABLE'
    assert rows(svc, 'availability_confirmations')['E01']['valid_until_utc'] == '2027-01-14T14:00:00Z'
    assert svc.generate_current('A01', ['K01']).actions[0].employee_id == 'E01'


def test_task_creation_and_projected_capacity(svc):
    short_confirmation(svc)
    def add(tid, start, end):
        svc.save_task('A01', tid, 'Support', 'E02', 'support', start, end, 720,
                      True, 3, True, False, False, True, True)
    with pytest.raises(ValueError, match='covered working hours'):
        add('K05', 540, 546)
    add('K05', 540, 545)
    with pytest.raises(ValueError) as err:
        add('K06', 485, 545)
    assert str(err.value) == catalog['M14']
    add('K06', 485, 540)
    with pytest.raises(ValueError) as err:
        add('K07', 540, 545)
    assert str(err.value) == catalog['M15']


def post(app, url, user='A01', **data):
    client = app.test_client()
    response = client.post(url, data=dict(_csrf=login(client, user), **data), follow_redirects=True)
    return unescape(response.get_data(as_text=True))


def test_confirmation_and_no_impact_messages(app, svc):
    svc.resolve_disruption('A01', 'D01', True)
    page = post(app, '/availability', 'E01', status='AVAILABLE', workplace_access='yes')
    assert catalog['M2'] in page and catalog['M5'] in page
    assert catalog['M8'] in post(app, '/plans/generate', tasks='K01')


def test_version_messages(app, svc):
    p01(svc)
    url = '/plans/P01/'
    assert catalog['M26'] in post(app, url+'approve', 'L01', version=1, approval='yes')
    assert catalog['M23'] in post(app, url+'modify', version=1, keep_K03='yes', employee_K03='E03')
    for action in ['modify', 'regenerate', 'reject']:
        assert catalog['M24'] in post(app, url+action, version=1, reason='Coverage')
    assert catalog['M22'].format(plan_id='P01') in post(app, url+'reject', version=2, reason='Coverage')


def test_duplicate_message_and_no_repeat(app, svc):
    p01(svc)
    svc.approve_and_execute('A01', 'P01', 1)
    before = rows(svc, 'audit')
    tasks, notices = rows(svc, 'tasks'), rows(svc, 'notifications')
    assert catalog['M30'] in post(app, '/plans/P01/approve', version=1, approval='yes')
    assert rows(svc, 'tasks') == tasks and rows(svc, 'notifications') == notices
    assert {k: v for k, v in rows(svc, 'audit').items() if v['event'] != 'SCOPED_READ'} == before


def test_manual_review_messages(app, svc):
    page = post(app, '/plans/generate', tasks='K02')
    plan = svc.dashboard('A01')['plans'][0]
    assert catalog['M12'].format(task_id='K02', reason=plan.unresolved['K02'].rstrip('.')) in page
    assert catalog['M25'] in page
    with pytest.raises(ValueError) as err:
        svc.approve_and_execute('A01', plan.id, 1)
    assert str(err.value) == catalog['M25']


def test_cancellation_messages(svc):
    p = svc.generate_current('A01', ['K01'])
    q = svc.generate_current('A01', ['K03'])
    assert catalog['M9'].format(plan_id=p.id) in [n['body'] for n in svc.notifications_for('A01')]
    svc.regenerate('A01', p.id, 1, ['K03'])
    assert catalog['M32'].format(plan_id=q.id, retained_plan_id=p.id) in [
        n['body'] for n in svc.notifications_for('A01')]
    svc.resolve_disruption('A01', 'D01', True)
    svc.confirm('E01', 'AVAILABLE', True, True)
    svc.confirm('E05', 'AVAILABLE', True, True)
    assert catalog['M31'].format(plan_id=p.id) in [n['body'] for n in svc.notifications_for('A01')]


def test_extension_failure_message(svc):
    action = replace(p01(svc).actions[0], kind='EXTEND', new_deadline=660)
    em, tasks, settings, _ = svc.snapshot('A01')
    assert catalog['M17'].format(reason='K03 has a fixed deadline, invalid extension or exceeded cumulative limit') in validate(
        [action], tasks, em, settings, 485)


def test_request_and_empty_report(app, svc):
    svc.create_disruption('A01', 'Access', 'Workplace access', ['K01'], True)
    svc.run_scheduler_cycle()
    assert catalog['M1'] in [n['body'] for n in svc.notifications_for('E01')]
    client = app.test_client()
    login(client)
    assert catalog['M34'] in client.get('/reports').get_data(as_text=True)


def test_execution_failure_flash(app, svc):
    p01(svc)
    with svc.db.transaction() as c:
        c.execute("""CREATE TRIGGER interrupt BEFORE UPDATE ON tasks WHEN NEW.id='K04'
                     BEGIN SELECT RAISE(ABORT, 'failed'); END""")
    assert catalog['M29'] in post(app, '/plans/P01/approve', version=1, approval='yes')
    assert rows(svc, 'plans')['P01']['status'] == 'EXECUTION_FAILED'
