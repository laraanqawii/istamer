from dataclasses import replace
import pytest
from istamer.infrastructure.database import Database
from istamer.infrastructure.seed import seed
from istamer.infrastructure.repositories import put,all_rows
from istamer.application.services import Services,load,save_plan
from istamer.domain.models import Action,Plan,Task
from istamer.domain.impact import current_status
@pytest.fixture
def svc(tmp_path):
    db=Database(tmp_path/'demo.sqlite3'); seed(db); return Services(db)
def restrict(svc,*ids):
    with svc.db.transaction() as c:
        for tid in all_rows(c,'tasks'):
            if tid not in ids: c.execute('DELETE FROM tasks WHERE id=?',(tid,))
def p01(svc):
    restrict(svc,'K03','K04')
    p=Plan('P01',1,[Action('K03','E02','REASSIGN',540,660,'ONSITE','fixture'),Action('K04','E03','REASSIGN',720,840,'ONSITE','fixture')])
    with svc.db.transaction() as c: save_plan(c,p)
    return p
def test_T01_remote(svc):
    restrict(svc,'K01'); p=svc.generate('A01'); assert [(a.kind,a.employee_id) for a in p.actions]==[('REMOTE','E01')]
def test_T02_partial_core(svc):
    restrict(svc,'K01','K02'); p=svc.generate('A01'); assert p.status=='PENDING_APPROVAL' and len(p.actions)==1 and 'K02' in p.unresolved
def test_T03_no_valid_core(svc):
    restrict(svc,'K02'); p=svc.generate('A01'); assert p.status=='REVIEW_REQUIRED' and not p.actions and 'qualification' in p.unresolved['K02']
    with pytest.raises(ValueError): svc.approve_and_execute('A01',p.id,1)
def test_T04_unknown_core(svc):
    restrict(svc,'K02')
    with svc.db.transaction() as c:
        em,_,s=load(c); e=replace(em['E02'],skills=('inspection',),confirmed_at=None); put(c,'employees',e.id,e); assert current_status(e,485,s)=='UNKNOWN'
    p=svc.generate('A01'); assert p.status=='REVIEW_REQUIRED' and 'confirmation' in p.unresolved['K02']
def test_T05_version(svc):
    p=p01(svc); p2=svc.modify('A01',p.id,1,[replace(p.actions[0],employee_id='E03'),p.actions[1]]); assert p2.version==2 and p2.status=='PENDING_APPROVAL'
    with svc.db.transaction() as c: assert all_rows(c,'versions')['P01:1']['actions'][0]['employee_id']=='E02'
def test_T06_limit(svc):
    p=p01(svc)
    with svc.db.transaction() as c: put(c,'tasks','K05',Task('K05','Existing','E03','support',840,900,900,safe_for_demo=True))
    p2=svc.modify('A01',p.id,1,[replace(p.actions[0],employee_id='E03'),p.actions[1]]); assert p2.status=='REVIEW_REQUIRED' and any('active task limit' in x for x in p2.errors)
    with pytest.raises(ValueError): svc.approve_and_execute('A01',p.id,2)
def test_T07_atomic_core(svc):
    p=p01(svc); assert svc.approve_and_execute('A01',p.id,1).status=='EXECUTED'
    _,ts,_,_=svc.snapshot('A01'); assert (ts['K03'].employee_id,ts['K04'].employee_id)==('E02','E03')
    with svc.db.transaction() as c: assert any(x['event']=='EXECUTED' and x['actor']=='A01' and x['version']==1 for x in all_rows(c,'audit').values())
def test_T08_partial_core(svc):
    restrict(svc,'K01','K02'); p=svc.generate('A01'); p=svc.approve_and_execute('A01',p.id,1); assert p.status=='EXECUTED' and 'K02' in p.unresolved
    _,ts,_,_=svc.snapshot('A01'); assert ts['K01'].arrangement=='REMOTE' and ts['K02'].employee_id=='E04'
def test_T09_stale_availability(svc):
    p=p01(svc); svc.confirm('E02','UNAVAILABLE',False,False); p=svc.approve_and_execute('A01',p.id,1); assert p.status=='REVIEW_REQUIRED'
    _,ts,_,_=svc.snapshot('A01'); assert (ts['K03'].employee_id,ts['K04'].employee_id)==('E05','E06')
def test_T10_rollback_core(svc):
    p=p01(svc); assert svc.approve_and_execute('A01',p.id,1,_test_fail_after=1).status=='EXECUTION_FAILED'
    _,ts,_,_=svc.snapshot('A01'); assert (ts['K03'].employee_id,ts['K04'].employee_id)==('E05','E06')
def test_T11_reject_reason(svc):
    p=p01(svc)
    with pytest.raises(ValueError,match='Enter an operational reason'): svc.reject('A01',p.id,1,'')
def test_T12_stale_version(svc):
    p=p01(svc); svc.modify('A01',p.id,1,[replace(p.actions[0],employee_id='E03'),p.actions[1]])
    with pytest.raises(ValueError,match='outdated'): svc.approve_and_execute('A01',p.id,1)
def test_permissions(svc):
    assert svc.login('A01','wrong') is None
    assert svc.login('A01','demo-only')=='A01'
    with pytest.raises(PermissionError): svc.generate('E01')
    with pytest.raises(PermissionError): svc.confirm('A01','AVAILABLE',True,True)
    em,ts,_,plans=svc.snapshot('E01'); assert list(em)==['E01'] and list(ts)==['K01'] and not plans
