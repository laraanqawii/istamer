from dataclasses import replace
import pytest
from istamer.infrastructure.database import Database
from istamer.infrastructure.seed import seed
from istamer.infrastructure.repositories import put, all_rows
from istamer.application.services import load
from istamer.application.web_services import WebServices
from istamer.domain.models import Task
from istamer.domain.impact import current_status

@pytest.fixture
def svc(tmp_path):
    db=Database(tmp_path/'web.sqlite3'); seed(db); s=WebServices(db); s.prepare(); return s

def test_admin_catalog_and_employee(svc):
    svc.add_catalog('A01','departments','Finance'); svc.add_catalog('A01','skills','bookkeeping')
    svc.save_employee('A01','E07','Employee 07','Finance',['bookkeeping'],480,960,True,True,True)
    d=svc.dashboard('A01'); assert d['statuses']['E07']=='UNKNOWN' and d['employees']['E07'].team=='Finance'
    assert svc.login('E07','demo-only')=='E07'
    with pytest.raises(PermissionError): svc.add_catalog('E07','skills','unverified')
    assert list(svc.dashboard('E07')['employees'])==['E07']
    assert 'E07' not in svc.dashboard('L01')['employees']

def test_create_task_requires_current_confirmation(svc):
    svc.save_employee('A01','E07','Employee 07','Operations',['support'],480,960,True,True,True)
    args=('A01','K05','Extra support','E07','support',600,660,720,True,3,True,True,True,True,True)
    with pytest.raises(ValueError,match='confirmed eligibility'): svc.save_task(*args)
    svc.confirm('E07','AVAILABLE',True,True); svc.save_task(*args)
    assert svc.dashboard('A01')['tasks']['K05'].employee_id=='E07'
    with pytest.raises(PermissionError): svc.save_task('E07',*args[1:])

def test_disruption_requires_attestation_and_invalidates_confirmation(svc):
    with pytest.raises(ValueError): svc.create_disruption('A01','New event','Power outage',['K01'],False)
    did=svc.create_disruption('A01','Fictional event','Power outage',['K01'],True)
    d=svc.dashboard('A01'); assert d['statuses']['E01']=='UNKNOWN' and d['impacts']['K01']=='AFFECTED'
    svc.resolve_disruption('A01',did,True)
    assert svc.dashboard('A01')['impacts']['K01']=='AFFECTED' # original fixture event remains

def test_verified_recovery_cancels_unexecuted_plan(svc):
    p=svc.generate_current('A01',['K01']); assert p.status=='PENDING_APPROVAL'
    svc.resolve_disruption('A01','D01',True)
    svc.confirm('E01','AVAILABLE',True,True)
    q=next(x for x in svc.dashboard('A01')['plans'] if x.id==p.id)
    assert q.status=='CANCELLED'; assert svc.dashboard('A01')['tasks']['K01'].arrangement=='ONSITE'
    with pytest.raises(ValueError): svc.approve_and_execute('A01',p.id,p.version,svc.now())

def test_consolidation_preserves_versions_and_unique_membership(svc):
    p=svc.generate_current('A01',['K01']); q=svc.generate_current('A01',['K03'])
    updated=svc.regenerate('A01',p.id,p.version,['K03'])
    assert updated.id==p.id and updated.version==2
    d=svc.dashboard('A01'); assert next(x for x in d['plans'] if x.id==q.id).status=='CANCELLED'
    assert {x.task_id for x in updated.actions}=={'K01','K03'}
    assert d['tasks']['K03'].employee_id=='E05'
    with svc.db.transaction() as c: assert p.id+':1' in all_rows(c,'versions') and q.id+':1' in all_rows(c,'versions')

def test_reassess_invalid_plan_stays_blocked(svc):
    from istamer.application.services import save_plan
    from istamer.domain.models import Action, Plan
    with svc.db.transaction() as c:
        employees,_,_=load(c)
        for eid,employee in employees.items():
            put(c,'employees',eid,replace(employee,availability='UNAVAILABLE',confirmed_at=None,remote_ready=False))
        put(c,'tasks','K05',Task('K05','Fictional access task','E02','support',600,660,720,
            remote_supported=True,obstacle=True,safe_for_demo=True))
        plan=Plan('BUG-01-INVALID',1,[Action('K05','E02','REMOTE',600,660,'REMOTE',
            'Keep original employee; confirmed remote work.')],{},'REVIEW_REQUIRED',[
            'E02: missing current AVAILABLE confirmation.',
            'K05: remote readiness or support missing.',
        ])
        save_plan(c,plan)
    updated=svc.regenerate('A01',plan.id,plan.version,[])
    assert updated.status=='REVIEW_REQUIRED'
    assert updated.errors
    assert not updated.actions
    with pytest.raises(ValueError,match='This plan cannot be approved because it contains no executable actions.'):
        svc.approve_and_execute('A01',updated.id,updated.version,svc.now())

def test_post_commit_scoped_change_view(svc):
    p=svc.generate_current('A01',['K03']); a=p.actions[0]
    assert not svc.dashboard(a.employee_id)['notices']
    svc.approve_and_execute('A01',p.id,1,svc.now())
    assert svc.dashboard(a.employee_id)['notices'][0]['assigned'] is True
    former=svc.dashboard('E05')['notices'][0]; assert former['assigned'] is False and former['start'] is None
    assert not svc.dashboard('E04')['notices']

def test_reporting_due_original_deadlines_and_actual_completion(svc):
    assert svc.report('A01')['north_star']['rate'] is None
    p=svc.generate_current('A01',['K01']); svc.approve_and_execute('A01',p.id,1,svc.now())
    assert svc.dashboard('A01')['tasks']['K01'].active
    svc.advance_clock('A01',660); svc.complete_task('A01','K01',True)
    m=svc.report('A01')['north_star']; assert m=={'eligible':3,'success':1,'rate':33.3}
    with pytest.raises(ValueError): svc.advance_clock('A01',600)

def test_extension_single_day_history(svc):
    # E02 and E03 cannot take an earlier slot; an explicit changeable deadline permits later safe work.
    with svc.db.transaction() as c:
        em,ts,s=load(c)
        for k in list(ts): c.execute('DELETE FROM tasks WHERE id=?',(k,))
        for k,e in em.items():
            if k not in ('E02','E05'): put(c,'employees',k,replace(e,availability='UNAVAILABLE'))
        put(c,'tasks','K10',Task('K10','Existing','E02','support',540,660,660,safe_for_demo=True))
        put(c,'tasks','K11',Task('K11','Delayed','E05','support',600,660,660,obstacle=True,flexible_slot=True,safe_for_demo=True,deadline_changeable=True,original_deadline=660,affected_critical=True))
    p=svc.generate_current('A01',['K11']); assert p.actions[0].kind=='EXTEND' and p.actions[0].new_deadline==720
    svc.approve_and_execute('A01',p.id,1,svc.now()); t=svc.dashboard('A01')['tasks']['K11']
    assert t.deadline==720 and t.original_deadline==660 and len(t.extension_history)==1

def test_unknown_is_not_stale_workplace_obstacle(svc):
    with svc.db.transaction() as c:
        em,ts,s=load(c); put(c,'tasks','K01',replace(ts['K01'],obstacle=False)); put(c,'employees','E01',replace(em['E01'],confirmed_at=None,workplace_access=False))
    assert svc.dashboard('A01')['impacts']['K01']=='AT_RISK'

def test_availability_status_requires_current_explicit_confirmation(svc):
    from istamer.domain.impact import current_status
    with svc.db.transaction() as c:
        em,_,s=load(c)
        e=em['E01']
        assert current_status(replace(e,confirmed_at=None),485,s)=='UNKNOWN'
        assert current_status(replace(e,availability='UNAVAILABLE'),485,s)=='UNAVAILABLE'
        assert current_status(replace(e,availability='AVAILABLE'),485,s)=='AVAILABLE'
        short_validity=replace(s,validity_minutes=60)
        assert current_status(replace(e,confirmed_at=480),539,short_validity)=='AVAILABLE'
        assert current_status(replace(e,confirmed_at=480),540,short_validity)=='UNKNOWN'

def test_ac3_confirmed_unavailability_during_required_work_is_affected(svc):
    svc.advance_clock('A01',570)  # 09:30, during K01's 09:00–11:00 required work
    with svc.db.transaction() as c:
        employees,tasks,_=load(c)
        put(c,'employees','E01',replace(employees['E01'],workplace_access=True))
        put(c,'tasks','K01',replace(tasks['K01'],arrangement='ONSITE',obstacle=False))

    before=svc.dashboard('A01')
    assert before['statuses']['E01']=='AVAILABLE'
    assert before['impacts']['K01']=='UNAFFECTED'

    svc.confirm('E01','UNAVAILABLE',False,False)

    after=svc.dashboard('A01')
    assert after['statuses']['E01']=='UNAVAILABLE'
    assert after['impacts']['K01']=='AFFECTED'

def test_availability_shift_boundaries_are_unknown_outside_shift(svc):
    from istamer.domain.impact import current_status
    with svc.db.transaction() as c:
        em,_,s=load(c)
        e=em['E01']
        assert current_status(e,479,s)=='UNKNOWN'
        assert current_status(e,480,s)=='AVAILABLE'
        assert current_status(e,959,s)=='AVAILABLE'
        assert current_status(e,960,s)=='UNKNOWN'

def test_unknown_employee_is_excluded_from_new_assignment(svc):
    from dataclasses import replace
    with svc.db.transaction() as c:
        em,ts,s=load(c)
        # Make E02 the only otherwise-qualified inspection candidate, but leave
        # confirmation missing. The task must remain unresolved for confirmation.
        for eid,e in em.items():
            if eid=='E02':
                put(c,'employees',eid,replace(e,skills=('inspection',),confirmed_at=None))
            else:
                put(c,'employees',eid,replace(e,availability='UNAVAILABLE'))
        for tid in list(ts):
            if tid!='K02': c.execute('DELETE FROM tasks WHERE id=?',(tid,))
    p=svc.generate('A01',['K02'])
    assert p.status=='REVIEW_REQUIRED'
    assert not p.actions
    assert 'confirmation' in p.unresolved['K02'].lower()

def test_team_leader_service_reads_are_limited_to_team(svc):
    from dataclasses import replace
    with svc.db.transaction() as c:
        em,_,_=load(c)
        put(c,'employees','E06',replace(em['E06'],team='Finance'))
    employees,tasks,_,plans=svc.snapshot('L01')
    dashboard=svc.dashboard('L01')
    assert 'E06' not in employees and 'E06' not in dashboard['employees']
    assert 'K04' not in tasks and 'K04' not in dashboard['tasks']
    assert plans=={}
    with pytest.raises(PermissionError): svc.add_catalog('L01','skills','restricted')
