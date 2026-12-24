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
