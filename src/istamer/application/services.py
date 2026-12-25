from dataclasses import replace
from uuid import uuid4
from .authorization import require_admin,require_self
from ..domain.models import Employee,Task,Settings,Action,Plan
from ..domain.planning import generate
from ..domain.validation import validate,projected
from ..domain.impact import impact
from ..infrastructure.repositories import put,all_rows
from ..infrastructure.authentication import verify_password
from ..infrastructure.notifications import NotificationService

ACTIVE={'PENDING_APPROVAL','REVIEW_REQUIRED','EXECUTION_FAILED'}
def audit(c,event,actor,now,**details):
    put(c,'audit',uuid4().hex,dict(event=event,actor=actor,minute=now,**details))
def load(c):
    return ({k:Employee(**v) for k,v in all_rows(c,'employees').items()}, {k:Task(**v) for k,v in all_rows(c,'tasks').items()},Settings(**all_rows(c,'settings')['demo']))
def plan_obj(raw):
    return Plan(**{**raw,'actions':[Action(**a) for a in raw['actions']]})
def save_plan(c,p):
    put(c,'plans',p.id,p); put(c,'versions',f'{p.id}:{p.version}',p)
def notify_admins(c,notifications,kind,title,body,key,payload=None):
    for account_id,account in all_rows(c,'accounts').items():
        if account.get('role')=='ADMIN':
            notifications.persist_in_transaction(c,f'{key}:{account_id}',account_id,kind,title,body,payload)
class Services:
    def __init__(self,db,notifications=None):
        self.db=db; self.notifications=notifications or NotificationService(db)
    def effective_now(self,c,now): return now
    def login(self,username,password):
        with self.db.transaction() as c:
            row=all_rows(c,'accounts').get(username)
            return username if row and verify_password(password,row['password_hash']) else None
    def actor(self,c,user):
        a=all_rows(c,'accounts').get(user)
        if not a: raise PermissionError('Sign in required.')
        return a
    def snapshot(self,user,now=485):
        with self.db.transaction() as c:
            a=self.actor(c,user); employees,tasks,settings=load(c)
            if a['role']=='EMPLOYEE':
                eid=a['employee_id']; employees={eid:employees[eid]}; tasks={k:t for k,t in tasks.items() if t.employee_id==eid}
                plans={}
            elif a['role']=='TEAM_LEADER':
                employees={k:e for k,e in employees.items() if e.team==a['team']}; tasks={k:t for k,t in tasks.items() if t.employee_id in employees}; plans={}
            else: require_admin(a); plans=all_rows(c,'plans')
            return employees,tasks,settings,plans
    def confirm(self,user,status,remote_ready,workplace_access,now=485):
        if status not in ('AVAILABLE','UNAVAILABLE'): raise ValueError('Explicit confirmation required.')
        with self.db.transaction() as c:
            a=self.actor(c,user); eid=a.get('employee_id'); require_self(a,eid); em,_,_=load(c); e=em[eid]
            if not e.shift_start<=now<e.shift_end: raise ValueError('Outside scheduled hours.')
            put(c,'employees',eid,replace(e,availability=status,confirmed_at=now,remote_ready=bool(remote_ready),workplace_access=bool(workplace_access)))
            audit(c,'CONFIRMATION',user,now,employee_id=eid)
    def record_obstacle(self,user,task_id,now=485):
        # Demo only: operator attests an already verified, assignee-specific obstacle.
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); em,ts,_=load(c); t=ts[task_id]
            put(c,'tasks',task_id,replace(t,obstacle=True)); e=em[t.employee_id]
            put(c,'employees',e.id,replace(e,confirmed_at=None)); audit(c,'VERIFIED_DEMO_OBSTACLE',user,now,task_id=task_id)
    def generate(self,user,selected=None,now=485):
        with self.db.transaction() as c:
            now=self.effective_now(c,now)
            require_admin(self.actor(c,user)); em,ts,s=load(c)
            acts,unresolved=generate(ts,em,s,now,selected)
            if not acts and not unresolved: return None
            scope={a.task_id for a in acts}|set(unresolved)
            for p in all_rows(c,'plans').values():
                if p['status'] in ACTIVE and scope & ({a['task_id'] for a in p['actions']}|set(p['unresolved'])): raise ValueError('Overlapping active plan: review the existing plan. Do not create duplicate active membership.')
            p=Plan(uuid4().hex[:12],1,acts,unresolved,'PENDING_APPROVAL' if acts else 'REVIEW_REQUIRED'); save_plan(c,p); audit(c,'PLAN_GENERATED',user,now,plan_id=p.id,version=p.version)
            message='Continuity plan '+p.id+' is ready for review and approval.' if acts else 'No safe and valid operational actions could be proposed. Manual review is required.'
            notify_admins(c,self.notifications,'PLAN_REVIEW','Continuity plan requires review',message,f'plan-review:{p.id}:{p.version}',{'plan_id':p.id,'version':p.version})
            return p
    def modify(self,user,pid,version,actions,now=485):
        with self.db.transaction() as c:
            now=self.effective_now(c,now)
            require_admin(self.actor(c,user)); em,ts,s=load(c); p=plan_obj(all_rows(c,'plans')[pid])
            if p.version!=version or p.status not in ACTIVE: raise ValueError('Outdated or inactive plan.')
            old_scope={a.task_id for a in p.actions}|set(p.unresolved)
            if not {a.task_id for a in actions}<=old_scope: raise ValueError('Adding new scope not supported.')
            unresolved={k:v for k,v in p.unresolved.items() if k not in {a.task_id for a in actions}}
            for k in old_scope-{a.task_id for a in actions}: unresolved.setdefault(k,'Removed during administrator review.')
            if actions==p.actions and unresolved==p.unresolved: return p
            errors=validate(actions,ts,em,s,now); p=Plan(pid,version+1,actions,unresolved,'REVIEW_REQUIRED' if errors else 'PENDING_APPROVAL',errors); save_plan(c,p); audit(c,'PLAN_MODIFIED',user,now,plan_id=pid,version=p.version); return p
    def reject(self,user,pid,version,reason,now=485):
        if not reason.strip(): raise ValueError('Enter an operational reason for rejecting this plan.')
        with self.db.transaction() as c:
            now=self.effective_now(c,now)
            require_admin(self.actor(c,user)); p=plan_obj(all_rows(c,'plans')[pid]);
            if p.version!=version or p.status not in ACTIVE: raise ValueError('Outdated or inactive plan.')
            p.status='REJECTED'; put(c,'plans',pid,p); audit(c,'REJECTED',user,now,plan_id=pid,version=version,reason=reason); return p
    def approve_and_execute(self,user,pid,version,now=485,*,_test_fail_after=None):
        attempted=False
        committed=False
        try:
            with self.db.transaction() as c:
                now=self.effective_now(c,now)
                require_admin(self.actor(c,user)); p=plan_obj(all_rows(c,'plans')[pid])
                if p.version!=version: raise ValueError('This plan version is outdated. Review the latest version before approval.')
                if p.status not in ('PENDING_APPROVAL','EXECUTION_FAILED'): raise ValueError('Outdated or non-executable plan.')
                em,ts,s=load(c); attempted=True
                audit(c,'APPROVAL_ATTEMPT',user,now,plan_id=pid,version=version)
                errors=validate(p.actions,ts,em,s,now)
                if not errors and any(a.kind=='EXTEND' for a in p.actions):
                    # Conservatively require the earliest extension to remain the current deterministic recommendation.
                    fresh,_=generate(ts,em,s,now,{a.task_id for a in p.actions}|set(p.unresolved))
                    by_id={a.task_id:a for a in fresh}
                    for a in p.actions:
                        if a.kind=='EXTEND' and by_id.get(a.task_id)!=a:
                            errors.append(f'{a.task_id}: extension no longer matches the earliest valid current recommendation; reassess the plan.')
                if errors:
                    p.status='REVIEW_REQUIRED'; p.errors=errors; put(c,'plans',pid,p); audit(c,'APPROVAL_INVALIDATED',user,now,plan_id=pid,version=version); return p
                state=projected(ts,p.actions)
                changes=[]
                for i,a in enumerate(p.actions,1):
                    before=ts[a.task_id]; after=state[a.task_id]
                    original=before.original_deadline if before.original_deadline is not None else before.deadline
                    history=list(before.extension_history)
                    if a.new_deadline is not None:
                        history.append(dict(old_deadline=before.deadline,new_deadline=after.deadline,reason=a.reason,plan_id=pid,version=version,actor=user,minute=now))
                    after=replace(after,original_deadline=original,extension_history=history,affected_critical=before.affected_critical or before.critical)
                    put(c,'tasks',a.task_id,after)
                    before_state=dict(employee_id=before.employee_id,arrangement=before.arrangement,start=before.start,end=before.end,deadline=before.deadline)
                    after_state=dict(employee_id=after.employee_id,arrangement=after.arrangement,start=after.start,end=after.end,deadline=after.deadline)
                    changes.append(dict(task_id=a.task_id,previous_employee=before.employee_id,employee_id=after.employee_id,arrangement=after.arrangement,start=after.start,end=after.end,deadline=after.deadline,before=before_state,after=after_state))
                    if _test_fail_after==i: raise RuntimeError('Injected test write failure')
                p.status='EXECUTED'; p.errors=[]; put(c,'plans',pid,p); audit(c,'EXECUTED',user,now,plan_id=pid,version=version,approval_minute=now,execution_minute=now,notifications_state='PENDING',changes=changes)
            committed=True
        except (RuntimeError, __import__('sqlite3').Error):
            if not attempted: raise
            with self.db.transaction() as c:
                p=plan_obj(all_rows(c,'plans')[pid]);
                if p.version==version and p.status!='EXECUTED':
                    audit(c,'APPROVAL_ATTEMPT_ROLLED_BACK',user,now,plan_id=pid,version=version); p.status='EXECUTION_FAILED'; p.errors=['Execution failed. All operational changes were rolled back. Review and approve the plan again before retrying.']; put(c,'plans',pid,p); audit(c,'EXECUTION_FAILED',user,now,plan_id=pid,version=version,approval_invalidated=True)
                    notify_admins(c,self.notifications,'EXECUTION_FAILURE','Continuity plan execution failed',p.errors[0],f'execution-failure:{pid}:{version}',{'plan_id':pid,'version':version})
                return p
        if committed:
            # This is a separate post-commit transaction. Notification errors
            # leave the committed plan intact and its audit event retryable.
            try: self.notifications.process_pending_execution_notifications()
            except Exception: pass
        return p
