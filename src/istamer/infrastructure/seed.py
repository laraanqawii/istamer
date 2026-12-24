"""Fictional single-day fixture based on tests/tests-001.md. Not production data."""
from ..domain.models import Employee, Task, Settings
from .repositories import put,all_rows
from .authentication import hash_password

def seed(db):
    with db.transaction() as c:
        if all_rows(c,'settings'): return
        put(c,'settings','demo',Settings(2,480,30,60))
        for i,name,skills,available,remote,access in [
            (1,'Lina',('report',),True,True,False),
            (2,'Omar',('report','support'),True,True,True),
            (3,'Noor',('support',),True,True,True),
            (4,'Employee 04',('inspection',),False,False,False),
            (5,'Employee 05',('support',),False,False,False),
            (6,'Employee 06',('support',),False,False,False)]:
            eid=f'E{i:02}'; e=Employee(eid,name,skills,'Operations',availability='AVAILABLE' if available else 'UNAVAILABLE',confirmed_at=480,remote_ready=remote,remote_supported=remote,workplace_access=access,safe_for_demo=True)
            put(c,'employees',eid,e)
            put(c,'accounts',eid,dict(role='EMPLOYEE',employee_id=eid,password_hash=hash_password('demo-only')))
        put(c,'accounts','A01',dict(role='ADMIN',password_hash=hash_password('demo-only')))
        put(c,'accounts','L01',dict(role='TEAM_LEADER',team='Operations',password_hash=hash_password('demo-only')))
        for t in [Task('K01','Prepare report','E01','report',540,660,660,remote_supported=True,obstacle=True,safe_for_demo=True),Task('K02','Inspect equipment','E04','inspection',540,600,600,obstacle=True,safe_for_demo=True),Task('K03','Support queue','E05','support',540,660,660,obstacle=True,safe_for_demo=True),Task('K04','Service review','E06','support',720,840,840,obstacle=True,safe_for_demo=True)]: put(c,'tasks',t.id,t)
