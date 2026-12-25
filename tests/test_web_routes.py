"""Run on a machine with Flask installed; no browser or network is needed."""
import re
import pytest
pytest.importorskip('flask')
from istamer.web import create_app

@pytest.fixture
def app(tmp_path): return create_app(tmp_path/'routes.sqlite3',testing=True)

def token(client,path='/login'):
    response=client.get(path); assert response.status_code==200
    return re.search(rb'name="_csrf" value="([^"]+)"',response.data).group(1).decode()

def login(client,username='A01'):
    response=client.post('/login',data={'_csrf':token(client),'username':username,'password':'demo-only'},follow_redirects=True)
    assert response.status_code==200; return token(client,'/')

def test_admin_pages_and_csrf(app):
    client=app.test_client(); csrf=login(client)
    for path in ['/','/employees','/tasks','/disruptions','/plans','/reports','/activity','/settings']:
        response=client.get(path); assert response.status_code==200, path
    assert client.post('/plans/generate',data={'tasks':'K01'}).status_code==400
    response=client.post('/plans/generate',data={'_csrf':csrf,'tasks':['K01','K02']},follow_redirects=True)
    assert response.status_code==200 and b'K01' in response.data and b'K02' in response.data
    p=app.extensions['istamer_service'].dashboard('A01')['plans'][0]
    client.post(f'/plans/{p.id}/approve',data={'_csrf':csrf,'version':1},follow_redirects=True)
    assert app.extensions['istamer_service'].dashboard('A01')['plans'][0].status=='PENDING_APPROVAL'
    response=client.post(f'/plans/{p.id}/approve',data={'_csrf':csrf,'version':1,'approval':'yes'},follow_redirects=True)
    assert response.status_code==200 and b'Approved operational changes committed' in response.data

def test_employee_and_team_scope(app):
    employee=app.test_client(); csrf=login(employee,'E01')
    for path in ['/availability','/tasks','/changes']: assert employee.get(path).status_code==200
    for path in ['/employees','/settings','/activity','/disruptions','/plans']: assert employee.get(path).status_code==403
    assert employee.post('/plans/generate',data={'_csrf':csrf,'tasks':'K01'}).status_code==403
    assert employee.post('/availability',data={'_csrf':csrf,'status':'UNAVAILABLE'},follow_redirects=True).status_code==200
    leader=app.test_client(); csrf=login(leader,'L01')
    for path in ['/employees','/tasks','/plans']: assert leader.get(path).status_code==200
    assert leader.post('/plans/generate',data={'_csrf':csrf,'tasks':'K01'}).status_code==403

def test_team_leader_cannot_read_out_of_scope_records_or_mutate_admin_data(app):
    from dataclasses import replace
    from istamer.application.services import load
    from istamer.infrastructure.repositories import put
    svc=app.extensions['istamer_service']
    plan=svc.generate_current('A01',['K01','K04'])
    with svc.db.transaction() as c:
        employees,_,_=load(c)
        put(c,'employees','E06',replace(employees['E06'],team='Finance'))

    leader=app.test_client(); csrf=login(leader,'L01')
    for path in ['/employees','/employees?edit=E06','/tasks','/tasks?edit=K04']:
        response=leader.get(path)
        assert response.status_code==200
        assert b'E06' not in response.data and b'K04' not in response.data
    detail=leader.get(f'/plans/{plan.id}')
    assert detail.status_code==200
    assert b'K01' in detail.data
    assert b'K04' not in detail.data and b'E06' not in detail.data
    assert leader.post('/plans/generate',data={'_csrf':csrf,'tasks':['K01','K04']}).status_code==403

    for path,data in [
        ('/employees/save',{}),
        ('/tasks/save',{}),
        ('/catalog/skills',{}),
        ('/plans/generate',{'tasks':'K01'}),
        (f'/plans/{plan.id}/modify',{}),
        (f'/plans/{plan.id}/regenerate',{}),
        (f'/plans/{plan.id}/approve',{'approval':'yes','version':'1'}),
        (f'/plans/{plan.id}/reject',{'version':'1','reason':'test'}),
        ('/settings',{}),
        ('/clock',{}),
    ]:
        assert leader.post(path,data={'_csrf':csrf,**data}).status_code==403, path

def test_sqlite_state_survives_application_restart(tmp_path):
    database=tmp_path/'restart-check.sqlite3'
    first=create_app(database,testing=True)
    svc=first.extensions['istamer_service']
    svc.confirm('E01','UNAVAILABLE',False,False)
    svc.advance_clock('A01',500)

    # Recreate the Flask app over the same isolated file, as after a process restart.
    second=create_app(database,testing=True)
    state=second.extensions['istamer_service'].dashboard('A01')
    assert state['employees']['E01'].availability=='UNAVAILABLE'
    assert state['statuses']['E01']=='UNAVAILABLE'
    assert state['now']==500

def test_reassess_review_required_refreshes_same_version_and_enables_approval(app):
    from dataclasses import replace
    from istamer.application.services import load, save_plan
    from istamer.domain.models import Action, Plan, Task
    from istamer.infrastructure.database import Database
    from istamer.infrastructure.repositories import all_rows, put
    from istamer.application.web_services import WebServices

    svc=app.extensions['istamer_service']
    action=Action('K05','E02','REMOTE',600,660,'REMOTE','Keep original employee; confirmed remote work.')
    plan=Plan('BUG-01',1,[action],{},'REVIEW_REQUIRED',[
        'E02: missing current AVAILABLE confirmation.',
        'K05: remote readiness or support missing.',
    ])
    with svc.db.transaction() as c:
        employees,_,_=load(c)
        for eid,employee in employees.items():
            put(c,'employees',eid,replace(employee,availability='UNAVAILABLE',confirmed_at=None,remote_ready=False))
        put(c,'tasks','K05',Task('K05','Fictional access task','E02','support',600,660,720,
            remote_supported=True,obstacle=True,safe_for_demo=True))
        save_plan(c,plan)
        put(c,'employees','E02',replace(employees['E02'],availability='AVAILABLE',confirmed_at=480,remote_ready=True))

    client=app.test_client(); csrf=login(client)
    response=client.post(f'/plans/{plan.id}/regenerate',data={'_csrf':csrf,'version':'1'},follow_redirects=True)
    assert response.status_code==200
    reopened=WebServices(Database(svc.db.path))
    persisted=next(p for p in reopened.dashboard('A01')['plans'] if p.id==plan.id)
    assert persisted.version==1
    assert persisted.status=='PENDING_APPROVAL'
    assert persisted.errors==[]
    assert persisted.actions==[action]
    assert reopened.dashboard('A01')['tasks']['K05'].arrangement=='ONSITE'
    assert reopened.dashboard('A01')['tasks']['K05'].employee_id=='E02'
    with reopened.db.transaction() as c:
        version=all_rows(c,'versions')['BUG-01:1']
    assert version['status']=='PENDING_APPROVAL' and version['errors']==[]
    html=response.get_data(as_text=True)
    approval=html.split(f'action="/plans/{plan.id}/approve"',1)[1].split('</form>',1)[0]
    assert 'disabled' not in approval

def test_notifications_are_recipient_scoped_and_readable(app):
    svc=app.extensions['istamer_service']
    svc.notifications.create('A01','TEST','Admin notice','Offline safe',key='test:admin')
    admin=app.test_client(); csrf=login(admin,'A01')
    response=admin.get('/notifications')
    assert response.status_code==200 and response.json[0]['id']=='test:admin'
    response=admin.post('/notifications/test:admin/read',data={'_csrf':csrf})
    assert response.status_code==200 and response.json['state']=='READ'

    employee=app.test_client(); csrf=login(employee,'E01')
    assert employee.get('/notifications').json==[]
    assert employee.post('/notifications/test:admin/read',data={'_csrf':csrf}).status_code==404

@pytest.mark.parametrize('actor', ['A01','L01','E01'])
def test_inbox_header_and_access(app, actor):
    svc=app.extensions['istamer_service']
    client=app.test_client()
    assert b'id="bell"' not in client.get('/login').data
    assert client.get('/notifications').status_code==302
    csrf=login(client,actor)
    assert b'Notifications, 0 unread' in client.get('/').data
    for recipient in ('A01','L01','E01'):
        svc.notifications.create(recipient,'TEST','Private '+recipient,'Body',key=recipient)
    assert [n['id'] for n in client.get('/notifications').json]==[actor]
    assert b'Notifications, 1 unread' in client.get('/').data
    other='A01' if actor!='A01' else 'E01'
    assert client.post(f'/notifications/{other}/read',data={'_csrf':csrf}).status_code==404
    path=f'/notifications/{actor}/read'
    assert client.post(path).status_code==400
    assert client.post(path,data={'_csrf':csrf}).json['state']=='READ'
    assert b'Notifications, 0 unread' in client.get('/').data


def test_scoped_execution_history(app):
    from istamer.infrastructure.repositories import all_rows, put
    svc=app.extensions['istamer_service']
    admin=app.test_client()
    login(admin)
    plan=svc.generate_current('A01',['K03'])
    path=f'/plans/{plan.id}'
    proposal=admin.get(path).data
    assert b'Proposed changes' in proposal and b'Before execution' not in proposal
    svc.approve_and_execute('A01',plan.id,plan.version,svc.now())
    with svc.db.transaction() as c:
        key,event=next((k,v) for k,v in all_rows(c,'audit').items() if v['event']=='EXECUTED')
        change=event['changes'][0]
        change['before']['deadline']=613
        change['after']['deadline']=677
        put(c,'audit',key,event)
        former=all_rows(c,'employees')['E05']
        former['team']='Finance'
        put(c,'employees','E05',former)
    page=admin.get(path).data
    assert all(x in page for x in (b'Before execution',b'After execution',b'10:13',b'11:17'))
    for actor in ('L01',change['employee_id'],'E05'):
        client=app.test_client()
        login(client,actor)
        page=client.get(path if actor=='L01' else '/changes').data
        assert b'Before execution' in page
        if actor=='E05':
            assert b'10:13' in page and b'11:17' not in page and change['employee_id'].encode() not in page
        else:
            assert b'11:17' in page and b'10:13' not in page and b'E05' not in page
    with svc.db.transaction() as c:
        del change['before']
        del change['after']['deadline']
        put(c,'audit',key,event)
    page=admin.get(path).data
    assert page.count(b'historical details are unavailable')==2
    assert b'11:17' not in page
