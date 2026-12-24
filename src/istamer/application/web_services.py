"""Administrative and reporting workflows for the local, fictional web demo.

Unresolved production conventions (OD1–OD12) are not approved here. All time
values are minutes on the explicitly fixed demo date; no real notification is sent.
"""
from dataclasses import replace
import re
from uuid import uuid4
from .services import Services, load, audit, plan_obj, save_plan, ACTIVE
from .authorization import require_admin, require_self
from ..domain.models import Employee, Task, Settings, Action, Plan
from ..domain.impact import impact, current_status
from ..domain.planning import generate
from ..domain.validation import validate
from ..infrastructure.repositories import put, all_rows
from ..infrastructure.authentication import hash_password


def text(value, label, max_length=80):
    value=str(value).strip()
    if not value or len(value)>max_length or any(ord(c)<32 for c in value):
        raise ValueError(f'{label}: enter 1–{max_length} characters.')
    return value


def number(value, label, low, high):
    try: n=int(value)
    except (ValueError, TypeError): raise ValueError(f'{label}: enter a whole number.') from None
    if not low<=n<=high: raise ValueError(f'{label}: must be between {low} and {high}.')
    return n


def ident(value, prefix):
    value=str(value).strip().upper()
    if not re.fullmatch(prefix+r'[A-Z0-9]{1,11}',value): raise ValueError(f'Use an identifier beginning with {prefix} (letters or digits).')
    return value


def task_scope(p):
    return {a.task_id for a in p.actions}|set(p.unresolved)


def active_plans(c):
    return [plan_obj(p) for p in all_rows(c,'plans').values() if p['status'] in ACTIVE]


def require_free(c,tid):
    if any(tid in task_scope(p) for p in active_plans(c)):
        raise ValueError('This task belongs to an active plan. Resolve that plan before editing or completing the task.')


def capture_impact(c, now):
    em,ts,s=load(c)
    for t in ts.values():
        affected=t.active and t.critical and impact(t,em[t.employee_id],now,s)=='AFFECTED'
        if (affected and not t.affected_critical) or t.original_deadline is None:
            put(c,'tasks',t.id,replace(t,affected_critical=t.affected_critical or affected,
                original_deadline=t.original_deadline if t.original_deadline is not None else t.deadline))


def feasible_existing(t, em, ts, s, now):
    e=em[t.employee_id]
    if not t.active or impact(t,e,now,s)!='UNAFFECTED' or not (e.safe_for_demo and t.safe_for_demo): return False
    if t.skill not in e.skills or current_status(e,now,s)!='AVAILABLE': return False
    if t.arrangement=='REMOTE' and not (e.remote_supported and e.remote_ready and t.remote_supported): return False
    if t.arrangement=='ONSITE' and not e.workplace_access: return False
    if not (e.shift_start<=t.start<t.end<=min(t.deadline,e.shift_end,(e.confirmed_at or 0)+s.validity_minutes)) or t.end<=now: return False
    own=sorted((x for x in ts.values() if x.active and x.employee_id==e.id),key=lambda x:x.start)
    return len(own)<=s.max_tasks and not any(a.end>b.start for a,b in zip(own,own[1:])) and sum(max(0,x.end-max(now,x.start)) for x in own)<=min(e.shift_end,(e.confirmed_at or 0)+s.validity_minutes)-now


def reconcile_recoveries(c,user,now):
    """Only remove recovered scope after reliable feasibility checks, never execute."""
    em,ts,s=load(c)
    for p in active_plans(c):
        scope=task_scope(p)
        recovered={k for k in scope if k in ts and feasible_existing(ts[k],em,ts,s,now)}
        if not recovered: continue
        if scope and recovered==scope:
            p.status='CANCELLED'; p.errors=[]; put(c,'plans',p.id,p)
            audit(c,'PLAN_CANCELLED',user,now,plan_id=p.id,version=p.version,reason='All associated tasks reliably unaffected and feasible; no operational changes.',approval_invalidated=True)
        else:
            actions=[a for a in p.actions if a.task_id not in recovered]
            unresolved={k:v for k,v in p.unresolved.items() if k not in recovered}
            errors=validate(actions,ts,em,s,now)
            # A recovered failed plan still requires explicit review before retry.
            if p.status=='EXECUTION_FAILED': errors.append('Prior execution failed; administrator review required.')
            updated=Plan(p.id,p.version+1,actions,unresolved,'REVIEW_REQUIRED' if errors else 'PENDING_APPROVAL',errors)
            save_plan(c,updated); audit(c,'SCOPE_REEVALUATED',user,now,plan_id=p.id,version=updated.version,recovered=sorted(recovered),approval_invalidated=True)


def after_change(c,user,now):
    capture_impact(c,now); reconcile_recoveries(c,user,now)


class WebServices(Services):
    def effective_now(self,c,now):
        return all_rows(c,'scenario')['clock']['minute']

    def prepare(self):
        with self.db.transaction() as c:
            if all_rows(c,'scenario'): return
            em,ts,s=load(c)
            for team in sorted({e.team for e in em.values()}): put(c,'departments',team,{'name':team})
            for skill in sorted({x for e in em.values() for x in e.skills}|{t.skill for t in ts.values()}): put(c,'skills',skill,{'name':skill})
            put(c,'scenario','clock',{'minute':485,'date':'2027-01-14'})
            affected=[t.id for t in ts.values() if t.obstacle]
            if affected: put(c,'disruptions','D01',{'id':'D01','title':'Fictional access interruption','kind':'Workplace access','task_ids':affected,'state':'VERIFIED','created_at':480,'actor':'fixture'})
            capture_impact(c,485)

    def now(self):
        with self.db.transaction() as c: return all_rows(c,'scenario')['clock']['minute']

    def role(self,user):
        with self.db.transaction() as c:
            a=self.actor(c,user); return a['role']

    def dashboard(self,user):
        with self.db.transaction() as c:
            a=self.actor(c,user); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c)
            all_em=em
            if a['role']=='EMPLOYEE':
                em={a['employee_id']:em[a['employee_id']]}; ts={k:t for k,t in ts.items() if t.employee_id in em}
            elif a['role']=='TEAM_LEADER':
                em={k:e for k,e in em.items() if e.team==a['team']}; ts={k:t for k,t in ts.items() if t.employee_id in em}
            else: require_admin(a)
            statuses={k:current_status(e,now,s) for k,e in em.items()}
            impacts={k:impact(t,all_em[t.employee_id],now,s) if t.active else 'COMPLETED' for k,t in ts.items()}
            plans=[]; events=[]; disruptions=[]; departments=[]; skills=[]
            if a['role']=='ADMIN':
                plans=[plan_obj(p) for p in all_rows(c,'plans').values()]; events=sorted(all_rows(c,'audit').values(),key=lambda r:r['minute'],reverse=True)
                disruptions=list(all_rows(c,'disruptions').values()); departments=list(all_rows(c,'departments')); skills=list(all_rows(c,'skills'))
            elif a['role']=='TEAM_LEADER':
                # No full cross-team plan or employee data leaks. Show only current team tasks and safe operational summaries.
                for raw in all_rows(c,'plans').values():
                    p=plan_obj(raw); scoped={k for k in task_scope(p) if k in ts}
                    if scoped:
                        safe_actions=[replace(x,reason='Team-scoped proposal; administrator reviews full plan.') for x in p.actions if x.task_id in scoped and x.employee_id in em]
                        hidden=(scoped-{x.task_id for x in safe_actions})
                        plans.append(Plan(p.id,p.version,safe_actions,{k:'Requires administrator coordination or review.' for k in hidden},p.status,[]))
            notices=[]
            # Post-commit changes read from the durable audit. This is a view, not delivery or recovery under OD10.
            if a['role']=='EMPLOYEE':
                for event in all_rows(c,'audit').values():
                    if event['event']=='EXECUTED':
                        for change in event.get('changes',[]):
                            if a['employee_id'] in (change['previous_employee'],change['employee_id']):
                                notices.append({'task_id':change['task_id'],'assigned':change['employee_id']==a['employee_id'],'arrangement':change['arrangement'] if change['employee_id']==a['employee_id'] else None,'start':change['start'] if change['employee_id']==a['employee_id'] else None,'end':change['end'] if change['employee_id']==a['employee_id'] else None,'minute':event['minute']})
            audit(c,'SCOPED_READ',user,now,scope=a['role'])
            return dict(role=a['role'],employees=em,tasks=ts,settings=s,plans=plans,events=events,disruptions=disruptions,departments=departments,skills=skills,statuses=statuses,impacts=impacts,notices=notices,now=now)

    def add_catalog(self,user,kind,name):
        if kind not in ('skills','departments'): raise ValueError('Invalid catalog.')
        name=text(name,'Name',48)
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']
            if name.casefold() in {k.casefold() for k in all_rows(c,kind)}: raise ValueError('This entry already exists.')
            put(c,kind,name,{'name':name}); audit(c,'CATALOG_ADDED',user,now,catalog=kind,name=name)

    def save_employee(self,user,eid,name,team,skills,shift_start,shift_end,remote_supported,verified,create=False):
        eid=ident(eid,'E'); name=text(name,'Fictional display name',60); start=number(shift_start,'Shift start',0,1439); end=number(shift_end,'Shift end',1,1440)
        if end<=start or not verified: raise ValueError('A valid shift and explicit fictional qualification verification are required.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c)
            if team not in all_rows(c,'departments') or not skills or not set(skills)<=set(all_rows(c,'skills')): raise ValueError('Choose a department and verified skills from the catalog.')
            if create:
                if eid in em or eid in all_rows(c,'accounts'): raise ValueError('Employee ID already exists.')
                e=Employee(eid,name,sorted(set(skills)),team,start,end,remote_supported=remote_supported,workplace_access=False,safe_for_demo=True)
                put(c,'accounts',eid,dict(role='EMPLOYEE',employee_id=eid,password_hash=hash_password('demo-only')))
            else:
                old=em.get(eid)
                if not old: raise ValueError('Employee not found.')
                # Do not silently invalidate existing assigned requirements or change confirmed status.
                own=[t for t in ts.values() if t.active and t.employee_id==eid]
                if any(t.skill not in skills or t.start<start or t.end>end or (t.arrangement=='REMOTE' and not remote_supported) for t in own): raise ValueError('Existing commitments conflict with these qualifications or hours; review tasks first.')
                e=replace(old,name=name,team=team,skills=sorted(set(skills)),shift_start=start,shift_end=end,remote_supported=remote_supported)
                if (start,end,remote_supported)!=(old.shift_start,old.shift_end,old.remote_supported): e=replace(e,confirmed_at=None)
            put(c,'employees',eid,e); audit(c,'EMPLOYEE_CREATED' if create else 'EMPLOYEE_UPDATED',user,now,employee_id=eid); after_change(c,user,now)

    def save_task(self,user,tid,title,eid,skill,start,end,deadline,critical,priority,remote_supported,flexible,changeable,verified,create=False):
        tid=ident(tid,'K'); title=text(title,'Task title',100)
        start=number(start,'Start',0,1439); end=number(end,'End',1,1440); deadline=number(deadline,'Deadline',1,1440); priority=number(priority,'Priority',1,5)
        if not start<end<=deadline or not verified: raise ValueError('Verify the fictional task and enter start < end ≤ deadline.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c)
            if eid not in em or skill not in all_rows(c,'skills'): raise ValueError('Choose an existing employee and skill.')
            if create:
                if tid in ts: raise ValueError('Task ID already exists.')
                e=em[eid]; own=[t for t in ts.values() if t.active and t.employee_id==eid]
                if not (e.safe_for_demo and current_status(e,now,s)=='AVAILABLE' and e.workplace_access and skill in e.skills and max(now,e.shift_start)<=start<end<=min(e.shift_end,(e.confirmed_at or 0)+s.validity_minutes)): raise ValueError('New assignments need confirmed eligibility, safe onsite access and covered working hours.')
                if len(own)>=s.max_tasks or any(start<t.end and t.start<end for t in own): raise ValueError('New assignment would exceed capacity or overlap an existing task.')
                t=Task(tid,title,eid,skill,start,end,deadline,critical,priority,remote_supported,flexible_slot=flexible,safe_for_demo=True,deadline_changeable=changeable,original_deadline=deadline)
            else:
                if tid not in ts: raise ValueError('Task not found.')
                require_free(c,tid); old=ts[tid]
                if not old.active: raise ValueError('Completed records are historical.')
                if (eid,skill,start,end,deadline)!=(old.employee_id,old.skill,old.start,old.end,old.deadline): raise ValueError('Existing assignment, skill, schedule and deadline cannot be changed here. Use a validated continuity plan for operational changes.')
                if old.arrangement=='REMOTE' and not remote_supported: raise ValueError('Cannot remove remote support from a currently remote assignment through metadata editing.')
                if old.affected_critical and not critical: raise ValueError('Preserve affected critical history.')
                t=replace(old,title=title,critical=critical,priority=priority,remote_supported=remote_supported,flexible_slot=flexible,deadline_changeable=changeable)
            put(c,'tasks',tid,t); audit(c,'TASK_CREATED' if create else 'TASK_UPDATED',user,now,task_id=tid); after_change(c,user,now)

    def create_disruption(self,user,title,kind,task_ids,verified):
        title=text(title,'Operational title',100)
        if kind not in ('Workplace access','Power outage','Connectivity interruption','Staff availability','Other verified obstacle'): raise ValueError('Choose a disruption category.')
        if not verified or not task_ids: raise ValueError('Administrator verification and affected task selection are required.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c)
            if not set(task_ids)<=set(ts) or any(not ts[k].active for k in task_ids): raise ValueError('Select active tasks only.')
            did='D'+uuid4().hex[:8].upper()
            put(c,'disruptions',did,dict(id=did,title=title,kind=kind,task_ids=sorted(set(task_ids)),state='VERIFIED',created_at=now,actor=user))
            for k in set(task_ids):
                t=ts[k]; put(c,'tasks',k,replace(t,obstacle=True)); e=em[t.employee_id]; put(c,'employees',e.id,replace(e,confirmed_at=None))
            audit(c,'DISRUPTION_VERIFIED',user,now,disruption_id=did,task_ids=sorted(set(task_ids))); after_change(c,user,now); return did

    def resolve_disruption(self,user,did,verified):
        if not verified: raise ValueError('Verified operational resolution is required.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c); ds=all_rows(c,'disruptions'); d=ds.get(did)
            if not d or d['state']!='VERIFIED': raise ValueError('Active verified disruption not found.')
            d['state']='RESOLVED'; d['resolved_at']=now; put(c,'disruptions',did,d)
            remaining={k for key,other in ds.items() if key!=did and other['state']=='VERIFIED' for k in other['task_ids']}
            for k in d['task_ids']:
                if k in ts and k not in remaining: put(c,'tasks',k,replace(ts[k],obstacle=False))
            audit(c,'DISRUPTION_RESOLVED',user,now,disruption_id=did); after_change(c,user,now)

    def confirm(self,user,status,remote_ready,workplace_access,now=None):
        if status not in ('AVAILABLE','UNAVAILABLE'): raise ValueError('Explicit confirmation required.')
        with self.db.transaction() as c:
            now=all_rows(c,'scenario')['clock']['minute']; a=self.actor(c,user); eid=a.get('employee_id'); require_self(a,eid); em,_,_=load(c); e=em[eid]
            if not e.shift_start<=now<e.shift_end: raise ValueError('Outside scheduled hours. No response is required.')
            put(c,'employees',eid,replace(e,availability=status,confirmed_at=now,remote_ready=bool(remote_ready and status=='AVAILABLE'),workplace_access=bool(workplace_access and status=='AVAILABLE')))
            audit(c,'CONFIRMATION',user,now,employee_id=eid); after_change(c,user,now)

    def change_settings(self,user,max_tasks,validity_minutes,timeout_minutes,max_extension_minutes):
        s=Settings(number(max_tasks,'Active tasks',1,30),number(validity_minutes,'Confirmation validity',1,1440),number(timeout_minutes,'Response timeout',1,1440),number(max_extension_minutes,'Cumulative extension',0,1440))
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,_=load(c)
            if any(sum(t.active and t.employee_id==e for t in ts.values())>s.max_tasks for e in em): raise ValueError('Existing active assignments exceed the new limit. Resolve them first.')
            put(c,'settings','demo',s); audit(c,'POLICY_UPDATED',user,now); after_change(c,user,now)

    def advance_clock(self,user,minute):
        minute=number(minute,'Demo minute',0,1439)
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); old=all_rows(c,'scenario')['clock']['minute']
            if minute<old: raise ValueError('The demo clock cannot move backwards.')
            # Retain evidence that a task was affected before expiry changes the impact classification.
            capture_impact(c,old); put(c,'scenario','clock',{'minute':minute,'date':'2027-01-14'}); audit(c,'DEMO_CLOCK_ADVANCED',user,minute); after_change(c,user,minute)

    def complete_task(self,user,tid,verified):
        if not verified: raise ValueError('Confirm actual fictional task completion.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c); require_free(c,tid)
            t=ts.get(tid)
            if not t or not t.active: raise ValueError('Active task not found.')
            if now<t.end: raise ValueError('The simulated clock must reach the task end before recording completion.')
            capture_impact(c,now); _,ts,_=load(c); t=ts[tid]
            put(c,'tasks',tid,replace(t,active=False,completed_at=now)); audit(c,'TASK_COMPLETED',user,now,task_id=tid)

    def report(self,user):
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; _,ts,_=load(c)
            def metric(items,deadline):
                good=sum(t.completed_at is not None and t.completed_at<=deadline(t) for t in items)
                return {'eligible':len(items),'success':good,'rate':round(100*good/len(items),1) if items else None}
            original=lambda t:t.original_deadline if t.original_deadline is not None else t.deadline
            eligible=[t for t in ts.values() if t.affected_critical and original(t)<=now]
            extended=[t for t in ts.values() if t.affected_critical and t.extension_history and t.deadline<=now]
            return {'north_star':metric(eligible,original),'extended':metric(extended,lambda t:t.deadline),'eligible':eligible,'extended_tasks':extended,'now':now}

    def generate_current(self,user,selected):
        # Existing service has a conservative overlap block. Explicit consolidation uses a selected retained ID below.
        return super().generate(user,selected,self.now())

    def regenerate(self,user,pid,version,include):
        """Explicit administrator-selected retention (demo proposal for unresolved OD7)."""
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=all_rows(c,'scenario')['clock']['minute']; em,ts,s=load(c)
            active=active_plans(c); p=next((x for x in active if x.id==pid),None)
            if not p or p.version!=version: raise ValueError('Outdated or inactive plan.')
            scope=task_scope(p)|set(include)
            if not scope<=set(ts): raise ValueError('Invalid task scope.')
            merged=[]; changed=True
            while changed:
                changed=False
                for other in active:
                    if other.id!=pid and other.id not in {x.id for x in merged} and scope & task_scope(other):
                        merged.append(other); scope|=task_scope(other); changed=True
            acts,unresolved=generate(ts,em,s,now,scope)
            # Uncertain or infeasible existing arrangements remain in review, never cancel solely from missing input.
            for k in scope-{a.task_id for a in acts}-set(unresolved):
                if not feasible_existing(ts[k],em,ts,s,now): unresolved[k]='Existing arrangement requires verified feasibility or manual review.'
            if not acts and not unresolved:
                if all(feasible_existing(ts[k],em,ts,s,now) for k in scope):
                    for item in [p]+merged:
                        item.status='CANCELLED'; put(c,'plans',item.id,item); audit(c,'PLAN_CANCELLED',user,now,plan_id=item.id,version=item.version,reason='Verified recovery; no operational changes.')
                    return p
            if not merged and acts==p.actions and unresolved==p.unresolved and p.status!='EXECUTION_FAILED': return p
            errors=validate(acts,ts,em,s,now)
            # This explicit regeneration constitutes review of prior failure, never approval or retry.
            updated=Plan(pid,p.version+1,acts,unresolved,'REVIEW_REQUIRED' if errors else 'PENDING_APPROVAL',errors)
            save_plan(c,updated)
            for other in merged:
                other.status='CANCELLED'; put(c,'plans',other.id,other); audit(c,'PLAN_CONSOLIDATED',user,now,plan_id=other.id,version=other.version,retained=pid,approval_invalidated=True)
            audit(c,'PLAN_REGENERATED',user,now,plan_id=pid,version=updated.version,merged=[x.id for x in merged],approval_invalidated=True)
            return updated
