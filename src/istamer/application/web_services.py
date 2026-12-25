"""Administrative workflows and persisted notification/scheduler use cases."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import re
from uuid import uuid4
from zoneinfo import ZoneInfo
from .services import Services, load, audit, plan_obj, save_plan, ACTIVE, notify_admins, OUTDATED
from .authorization import require_admin, require_self
from ..domain.models import Employee, Task, Settings, Action, Plan
from ..domain.impact import impact, current_status, confirmation_end
from ..domain.planning import generate
from ..domain.validation import validate
from ..infrastructure.repositories import put, all_rows
from ..infrastructure.notifications import as_utc, utc_text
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
    if not (e.shift_start<=t.start<t.end<=min(t.deadline,confirmation_end(e, s))) or t.end<=now: return False
    own=sorted((x for x in ts.values() if x.active and x.employee_id==e.id),key=lambda x:x.start)
    return len(own)<=s.max_tasks and not any(a.end>b.start for a,b in zip(own,own[1:])) and sum(max(0,x.end-max(now,x.start)) for x in own)<=confirmation_end(e, s)-now


def cancellation_notice(service, c, pid, retained=None):
    if retained:
        body = f'Continuity plan {pid} has been cancelled because its relevant tasks were consolidated into plan {retained}.'
    else:
        body = f'Continuity plan {pid} has been cancelled because all associated tasks are now unaffected.'
    notify_admins(c, service.notifications, 'PLAN_CANCELLED', 'Continuity plan cancelled',
                  body, f'cancelled:{pid}', {'plan_id': pid}, now=service.timestamp(c))


def reconcile_recoveries(service,c,user,now):
    """Only remove recovered scope after reliable feasibility checks, never execute."""
    em,ts,s=load(c)
    for p in active_plans(c):
        scope=task_scope(p)
        recovered={k for k in scope if k in ts and feasible_existing(ts[k],em,ts,s,now)}
        if not recovered: continue
        if scope and recovered==scope:
            p.status='CANCELLED'; p.errors=[]; put(c,'plans',p.id,p)
            cancellation_notice(service, c, p.id)
            audit(c,'PLAN_CANCELLED',user,now,plan_id=p.id,version=p.version,reason='All associated tasks reliably unaffected and feasible; no operational changes.',approval_invalidated=True)
        else:
            actions=[a for a in p.actions if a.task_id not in recovered]
            unresolved={k:v for k,v in p.unresolved.items() if k not in recovered}
            errors=validate(actions,ts,em,s,now)
            # A recovered failed plan still requires explicit review before retry.
            if p.status=='EXECUTION_FAILED': errors.append('Prior execution failed; administrator review required.')
            updated=Plan(p.id,p.version+1,actions,unresolved,'REVIEW_REQUIRED' if errors else 'PENDING_APPROVAL',errors)
            save_plan(c,updated); audit(c,'SCOPE_REEVALUATED',user,now,plan_id=p.id,version=updated.version,recovered=sorted(recovered),approval_invalidated=True)


def after_change(service,c,user,now):
    capture_impact(c,now); reconcile_recoveries(service,c,user,now)


HEBRON=ZoneInfo('Asia/Hebron')
UTC=timezone.utc


def confirmation_expiry(row, settings):
    return min(datetime.fromisoformat(row['valid_until_utc'].replace('Z', '+00:00')),
               datetime.fromisoformat(row['shift_end_at_utc'].replace('Z', '+00:00')),
               datetime.fromisoformat(row['confirmed_at_utc'].replace('Z', '+00:00')) + timedelta(minutes=settings.validity_minutes))


class WebServices(Services):
    def __init__(self,db,notifications=None,utc_clock=None):
        super().__init__(db,notifications)
        self.utc_clock=utc_clock

    def timestamp(self,c):
        clock=all_rows(c,'scenario')['clock']
        midnight=datetime.fromisoformat(clock['date']).replace(tzinfo=HEBRON)
        return (midnight+timedelta(minutes=clock['minute'])).astimezone(UTC)

    def business_time(self,c,instant=None):
        """Resolve time under the SQLite lock, shared across Flask and scheduler.

        The demo is paused between advances. An injected UTC source (including
        a wall clock) or explicit cycle can drive it. The first explicit tick
        can initialize a pre-shift fixture. Published ticks never rewind.
        """
        clock=all_rows(c,'scenario')['clock']
        previous=self.timestamp(c)
        explicit=instant is not None
        if not explicit:
            if self.utc_clock is None:
                return previous
            instant=self.utc_clock()
        now=as_utc(instant).replace(second=0,microsecond=0)
        if now==previous and not explicit:
            return previous
        if clock.get('advanced') and now<=previous:
            return previous
        local=now.astimezone(HEBRON)
        date=local.date().isoformat()
        minute=local.hour*60+local.minute
        if date!=clock['date'] or now<previous:
            # Minute-only fixture confirmations must never carry into a new day.
            for employee in load(c)[0].values():
                if employee.confirmed_at is not None and (date!=clock['date'] or employee.confirmed_at>minute):
                    put(c,'employees',employee.id,replace(employee,confirmed_at=None))
        put(c,'scenario','clock',dict(date=date,minute=minute,advanced=True))
        return now

    def effective_now(self,c,now=None):
        instant=self.business_time(c)
        # Do not depend on a scheduler tick to enforce persisted expiration.
        employees=all_rows(c,'employees')
        settings=Settings(**all_rows(c,'settings')['demo'])
        for eid,row in all_rows(c,'availability_confirmations').items():
            employee=employees.get(eid)
            if not employee or employee['confirmed_at'] is None:
                continue
            if (row['state']!='CURRENT' or row['status']!=employee['availability']
                    or not datetime.fromisoformat(row['confirmed_at_utc'].replace('Z', '+00:00'))<=instant<confirmation_expiry(row, settings)):
                employee['confirmed_at']=None
                put(c,'employees',eid,employee)
        local=instant.astimezone(HEBRON)
        return local.hour*60+local.minute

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
        with self.db.transaction() as c: return self.effective_now(c)

    @staticmethod
    def _shift_end_utc(employee, local_now):
        end=local_now.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(minutes=employee.shift_end)
        if end<=local_now:
            end=end+timedelta(days=1)
        return end.astimezone(UTC)

    def _create_confirmation_request(self,c,employee,settings,source_key,now):
        now=as_utc(now); local=now.astimezone(HEBRON)
        minute=local.hour*60+local.minute
        if not employee.shift_start<=minute<employee.shift_end:
            return None
        request_id=source_key
        existing=all_rows(c,'confirmation_requests').get(request_id)
        if existing:
            return existing
        shift_end=self._shift_end_utc(employee,local)
        request={
            'id':request_id,'employee_id':employee.id,'business_date':local.date().isoformat(),
            'created_at_utc':utc_text(now),
            'due_at_utc':utc_text(now+timedelta(minutes=settings.timeout_minutes)),
            'shift_end_at_utc':utc_text(shift_end),'state':'PENDING','reminder_created':False,
            'source_key':source_key,
        }
        put(c,'confirmation_requests',request_id,request)
        self.notifications.persist_in_transaction(
            c,f'confirmation-request:{request_id}:{employee.id}',employee.id,
            'AVAILABILITY_REQUEST','Availability confirmation requested',
            ('Your availability confirmation has expired. Please confirm your current availability.'
             if source_key.startswith('reconfirm:') else
             'Please confirm your current availability for work. You do not need to provide private reasons.'),
            {'request_id':request_id,'employee_id':employee.id},now=now)
        return request

    def _record_confirmation(self,c,employee,status,now):
        now=as_utc(now); local=now.astimezone(HEBRON)
        end=self._shift_end_utc(employee,local)
        _,_,settings=load(c)
        valid_until=min(now+timedelta(minutes=settings.validity_minutes),end)
        row={'employee_id':employee.id,'status':status,'state':'CURRENT',
             'confirmed_at_utc':utc_text(now),'valid_until_utc':utc_text(valid_until),
             'shift_end_at_utc':utc_text(end)}
        put(c,'availability_confirmations',employee.id,row)
        for key,request in all_rows(c,'confirmation_requests').items():
            if request.get('employee_id')==employee.id and request.get('business_date')==local.date().isoformat() and request.get('state') in ('PENDING','REMINDER_SENT'):
                request['state']='CONFIRMED'; put(c,'confirmation_requests',key,request)

    def mark_notification_read(self,user,notification_id,now=None):
        with self.db.transaction() as c:
            self.actor(c,user)
            row=all_rows(c,'notifications').get(notification_id)
            if not row or row.get('recipient')!=user:
                raise PermissionError('Notification is not available to this account.')
            instant=self.business_time(c,now)
        return self.notifications.mark_read(user,notification_id,now=instant)

    def notifications_for(self,user):
        with self.db.transaction() as c:
            self.actor(c,user)
            return self.notifications.for_recipient_in_transaction(c,user)

    def run_scheduler_cycle(self,now=None):
        """Run due work once; safe to call on startup and on each 60-second tick."""
        counts={'expired':0,'cancelled':0,'requests':0,'reminders':0,'notifications':0}
        with self.db.transaction() as c:
            now=self.business_time(c,now)
            local=now.astimezone(HEBRON)
            minute=local.hour*60+local.minute
            em,ts,settings=load(c)
            confirmations=all_rows(c,'availability_confirmations')
            requests=all_rows(c,'confirmation_requests')
            for eid,row in confirmations.items():
                if row.get('state')!='CURRENT': continue
                if now>=confirmation_expiry(row, settings):
                    employee=em.get(eid)
                    if employee and employee.confirmed_at is not None:
                        put(c,'employees',eid,replace(employee,confirmed_at=None))
                        em[eid]=replace(employee,confirmed_at=None)
                    row['valid_until_utc']=utc_text(confirmation_expiry(row, settings))
                    row['state']='EXPIRED'; put(c,'availability_confirmations',eid,row)
                    confirmations[eid]=row; counts['expired']+=1

            for request_id,request in requests.items():
                if request.get('state') not in ('PENDING','REMINDER_SENT'): continue
                shift_end=datetime.fromisoformat(request['shift_end_at_utc'].replace('Z','+00:00'))
                if now>=shift_end or local.date().isoformat()>request['business_date']:
                    request['state']='CANCELLED_SHIFT_END'
                    put(c,'confirmation_requests',request_id,request)
                    employee=em.get(request['employee_id'])
                    latest=confirmations.get(request['employee_id'])
                    if (employee and employee.confirmed_at is not None and
                            not (latest and latest['state']=='CURRENT' and latest['confirmed_at_utc']>=request['shift_end_at_utc'])):
                        employee=replace(employee,confirmed_at=None)
                        put(c,'employees',employee.id,employee); em[employee.id]=employee
                    counts['cancelled']+=1
                    continue
                if request.get('state')!='PENDING': continue
                due=datetime.fromisoformat(request['due_at_utc'].replace('Z','+00:00'))
                if now<due: continue
                employee=em.get(request['employee_id'])
                if not employee or not employee.shift_start<=minute<employee.shift_end: continue
                request['state']='REMINDER_SENT'; request['reminder_created']=True
                put(c,'confirmation_requests',request_id,request)
                self.notifications.persist_in_transaction(
                    c,f'availability-reminder:{request_id}',employee.id,'AVAILABILITY_REMINDER',
                    'Availability confirmation reminder',
                    'Reminder: Please confirm your current availability for work.',
                    {'request_id':request_id,'employee_id':employee.id},now=now)
                for admin_id,account in all_rows(c,'accounts').items():
                    if account.get('role')=='ADMIN':
                        self.notifications.persist_in_transaction(
                            c,f'availability-missing:{request_id}:{admin_id}',admin_id,
                            'AVAILABILITY_MISSING','Availability confirmation is missing',
                            f'Availability confirmation is missing for {employee.name}. Their availability remains UNKNOWN.',
                            {'request_id':request_id,'employee_id':employee.id},now=now)
                impacts={task.id:impact(task,employee,minute,settings) for task in ts.values()
                         if task.active and task.employee_id==employee.id}
                audit(c,'IMPACT_ANALYZED','scheduler',minute,employee_id=employee.id,request_id=request_id,impacts=impacts)
                counts['reminders']+=1

            # On startup or during the current shift, reassess employees with
            # active commitments whose latest persisted confirmation is absent or expired.
            for eid,employee in em.items():
                if not employee.shift_start<=minute<employee.shift_end: continue
                if not any(task.active and task.employee_id==eid for task in ts.values()): continue
                latest=confirmations.get(eid)
                confirmed_at=(datetime.fromisoformat(latest['confirmed_at_utc'].replace('Z','+00:00')) if latest else None)
                valid=bool(latest and latest.get('state')=='CURRENT' and confirmed_at<=now
                           and now<confirmation_expiry(latest, settings))
                # The single-day seed has minute-only confirmations. Apply the
                # same shift and validity checks as the planner until rollover.
                if (valid or latest is None) and current_status(employee,minute,settings)!='UNKNOWN':
                    continue
                if employee.confirmed_at is not None:
                    employee=replace(employee,confirmed_at=None)
                    put(c,'employees',eid,employee)
                same_shift=[r for r in all_rows(c,'confirmation_requests').values()
                            if r.get('employee_id')==eid and r.get('business_date')==local.date().isoformat()
                            and r.get('state') in ('PENDING','REMINDER_SENT')]
                if same_shift: continue
                source_key=(f'shift:{eid}:{local.date().isoformat()}' if not latest else
                    f"reconfirm:{eid}:{local.date().isoformat()}:{latest.get('valid_until_utc','expired')}")
                request=self._create_confirmation_request(c,employee,settings,
                    source_key,now)
                if request: counts['requests']+=1

        # Notification processing is separate from operational plan execution.
        try:
            counts['notifications']=self.notifications.process_pending_execution_notifications(now=now)
        except Exception:
            # Committed audit events remain PENDING/RETRY and are picked up next cycle.
            pass
        return counts

    def role(self,user):
        with self.db.transaction() as c:
            a=self.actor(c,user); return a['role']

    def dashboard(self,user):
        with self.db.transaction() as c:
            a=self.actor(c,user); now=self.effective_now(c); em,ts,s=load(c)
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
                    incoming=[x for x in p.actions if x.task_id not in scoped and x.employee_id in em]
                    if scoped or incoming:
                        safe_actions=[replace(x,reason='Team-scoped proposal; administrator reviews full plan.') for x in p.actions if x.task_id in scoped and x.employee_id in em]
                        hidden=(scoped-{x.task_id for x in safe_actions})
                        unresolved={k:'Requires administrator coordination or review.' for k in hidden}
                        for action in p.actions:
                            if action.task_id in hidden:
                                unresolved[action.task_id]='Outgoing assignment from your team. An administrator reviews the transfer.'
                        if incoming:
                            unresolved['Team impact']=f'{len(incoming)} proposed assignment(s) incoming to your team. An administrator reviews the full plan.'
                        plans.append(Plan(p.id,p.version,safe_actions,unresolved,p.status,[]))
            notices=[]
            if a['role'] in ('EMPLOYEE','TEAM_LEADER'):
                visible={(p.id,p.version): {x.task_id for x in p.actions}
                         for p in plans if p.status=='EXECUTED'}

                def scoped_change(change):
                    result={'task_id':change['task_id']}
                    for side in ('before','after'):
                        state=change.get(side)
                        if state and state.get('employee_id') in em:
                            result[side]={k:state.get(k) for k in
                                          ('employee_id','arrangement','start','end','deadline')}
                    return result

                for event in all_rows(c,'audit').values():
                    if event['event']!='EXECUTED':
                        continue
                    minute=event.get('execution_minute',event['minute'])
                    if a['role']=='TEAM_LEADER':
                        key=(event.get('plan_id'),event.get('version'))
                        if key in visible:
                            events.append(dict(event='EXECUTED',plan_id=key[0],version=key[1],
                                               execution_minute=minute,
                                               changes=[scoped_change(x) for x in event.get('changes',[])
                                                        if x['task_id'] in visible[key]]))
                    else:
                        for change in event.get('changes',[]):
                            if a['employee_id'] in (change.get('previous_employee'),change.get('employee_id')):
                                assigned=change.get('employee_id')==a['employee_id']
                                legacy={k:change.get(k) if assigned else None for k in ('arrangement','start','end')}
                                notices.append(dict(scoped_change(change),minute=minute,assigned=assigned,**legacy))
            notifications=self.notifications.for_recipient_in_transaction(c,user)
            audit(c,'SCOPED_READ',user,now,scope=a['role'])
            return dict(business_date=all_rows(c,'scenario')['clock']['date'],role=a['role'],employees=em,tasks=ts,settings=s,plans=plans,events=events,disruptions=disruptions,departments=departments,skills=skills,statuses=statuses,impacts=impacts,notices=notices,notifications=notifications,now=now)

    def add_catalog(self,user,kind,name):
        if kind not in ('skills','departments'): raise ValueError('Invalid catalog.')
        name=text(name,'Name',48)
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c)
            if name.casefold() in {k.casefold() for k in all_rows(c,kind)}: raise ValueError('This entry already exists.')
            put(c,kind,name,{'name':name}); audit(c,'CATALOG_ADDED',user,now,catalog=kind,name=name)

    def save_employee(self,user,eid,name,team,skills,shift_start,shift_end,remote_supported,verified,create=False):
        eid=ident(eid,'E'); name=text(name,'Fictional display name',60); start=number(shift_start,'Shift start',0,1439); end=number(shift_end,'Shift end',1,1440)
        if end<=start or not verified: raise ValueError('A valid shift and explicit fictional qualification verification are required.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,s=load(c)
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
            put(c,'employees',eid,e); audit(c,'EMPLOYEE_CREATED' if create else 'EMPLOYEE_UPDATED',user,now,employee_id=eid); after_change(self,c,user,now)

    def save_task(self,user,tid,title,eid,skill,start,end,deadline,critical,priority,remote_supported,flexible,changeable,verified,create=False):
        tid=ident(tid,'K'); title=text(title,'Task title',100)
        start=number(start,'Start',0,1439); end=number(end,'End',1,1440); deadline=number(deadline,'Deadline',1,1440); priority=number(priority,'Priority',1,5)
        if not start<end<=deadline or not verified: raise ValueError('Verify the fictional task and enter start < end ≤ deadline.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,s=load(c)
            if eid not in em or skill not in all_rows(c,'skills'): raise ValueError('Choose an existing employee and skill.')
            if create:
                if tid in ts: raise ValueError('Task ID already exists.')
                e=em[eid]; own=[t for t in ts.values() if t.active and t.employee_id==eid]
                if not (e.safe_for_demo and current_status(e,now,s)=='AVAILABLE' and e.workplace_access and skill in e.skills and max(now,e.shift_start)<=start<end<=confirmation_end(e, s)): raise ValueError('New assignments need confirmed eligibility, safe onsite access and covered working hours.')
                if len(own)>=s.max_tasks: raise ValueError('The proposed assignment exceeds the company-defined active task limit.')
                if end-start+sum(max(0,t.end-max(now,t.start)) for t in own)>confirmation_end(e,s)-now:
                    raise ValueError("The proposed assignment exceeds the employee's available workload capacity.")
                if any(start<t.end and t.start<end for t in own): raise ValueError('New assignment would overlap an existing task.')
                t=Task(tid,title,eid,skill,start,end,deadline,critical,priority,remote_supported,flexible_slot=flexible,safe_for_demo=True,deadline_changeable=changeable,original_deadline=deadline)
            else:
                if tid not in ts: raise ValueError('Task not found.')
                require_free(c,tid); old=ts[tid]
                if not old.active: raise ValueError('Completed records are historical.')
                if (eid,skill,start,end,deadline)!=(old.employee_id,old.skill,old.start,old.end,old.deadline): raise ValueError('Existing assignment, skill, schedule and deadline cannot be changed here. Use a validated continuity plan for operational changes.')
                if old.arrangement=='REMOTE' and not remote_supported: raise ValueError('Cannot remove remote support from a currently remote assignment through metadata editing.')
                if old.affected_critical and not critical: raise ValueError('Preserve affected critical history.')
                t=replace(old,title=title,critical=critical,priority=priority,remote_supported=remote_supported,flexible_slot=flexible,deadline_changeable=changeable)
            put(c,'tasks',tid,t); audit(c,'TASK_CREATED' if create else 'TASK_UPDATED',user,now,task_id=tid); after_change(self,c,user,now)

    def create_disruption(self,user,title,kind,task_ids,verified):
        title=text(title,'Operational title',100)
        if kind not in ('Workplace access','Power outage','Connectivity interruption','Staff availability','Other verified obstacle'): raise ValueError('Choose a disruption category.')
        if not verified or not task_ids: raise ValueError('Administrator verification and affected task selection are required.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,s=load(c)
            if not set(task_ids)<=set(ts) or any(not ts[k].active for k in task_ids): raise ValueError('Select active tasks only.')
            did='D'+uuid4().hex[:8].upper()
            put(c,'disruptions',did,dict(id=did,title=title,kind=kind,task_ids=sorted(set(task_ids)),state='VERIFIED',created_at=now,actor=user))
            for k in set(task_ids):
                t=ts[k]; put(c,'tasks',k,replace(t,obstacle=True)); e=em[t.employee_id]; put(c,'employees',e.id,replace(e,confirmed_at=None))
                old=all_rows(c,'availability_confirmations').get(e.id)
                if old and old.get('state')=='CURRENT':
                    old['state']='INVALIDATED'; put(c,'availability_confirmations',e.id,old)
            audit(c,'DISRUPTION_VERIFIED',user,now,disruption_id=did,task_ids=sorted(set(task_ids))); after_change(self,c,user,now); return did

    def resolve_disruption(self,user,did,verified):
        if not verified: raise ValueError('Verified operational resolution is required.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,s=load(c); ds=all_rows(c,'disruptions'); d=ds.get(did)
            if not d or d['state']!='VERIFIED': raise ValueError('Active verified disruption not found.')
            d['state']='RESOLVED'; d['resolved_at']=now; put(c,'disruptions',did,d)
            remaining={k for key,other in ds.items() if key!=did and other['state']=='VERIFIED' for k in other['task_ids']}
            for k in d['task_ids']:
                if k in ts and k not in remaining: put(c,'tasks',k,replace(ts[k],obstacle=False))
            audit(c,'DISRUPTION_RESOLVED',user,now,disruption_id=did); after_change(self,c,user,now)

    def confirm(self,user,status,remote_ready,workplace_access,now=None):
        if status not in ('AVAILABLE','UNAVAILABLE'): raise ValueError('Explicit confirmation required.')
        with self.db.transaction() as c:
            instant=self.business_time(c,now)
            local=instant.astimezone(HEBRON)
            minute=local.hour*60+local.minute
            a=self.actor(c,user); eid=a.get('employee_id'); require_self(a,eid); em,_,_=load(c); e=em[eid]
            if not e.shift_start<=minute<e.shift_end: raise ValueError('Outside scheduled hours. No response is required.')
            updated=replace(e,availability=status,confirmed_at=minute,remote_ready=bool(remote_ready and status=='AVAILABLE'),workplace_access=bool(workplace_access and status=='AVAILABLE'))
            put(c,'employees',eid,updated); self._record_confirmation(c,updated,status,instant)
            audit(c,'CONFIRMATION',user,minute,employee_id=eid); after_change(self,c,user,minute)

    def change_settings(self,user,max_tasks,validity_minutes,timeout_minutes,max_extension_minutes):
        s=Settings(number(max_tasks,'Active tasks',1,30),number(validity_minutes,'Confirmation validity',1,1440),number(timeout_minutes,'Response timeout',1,1440),number(max_extension_minutes,'Cumulative extension',0,1440))
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,previous=load(c)
            if any(sum(t.active and t.employee_id==e for t in ts.values())>s.max_tasks for e in em): raise ValueError('Existing active assignments exceed the new limit. Resolve them first.')
            # An elapsed policy window cannot reopen on a subsequent increase.
            instant = self.timestamp(c)
            for eid, row in all_rows(c, 'availability_confirmations').items():
                expiry = min(confirmation_expiry(row, previous), confirmation_expiry(row, s))
                if row['state']=='CURRENT' and instant >= expiry:
                    row['valid_until_utc'] = utc_text(expiry)
                    put(c, 'availability_confirmations', eid, row)
            put(c,'settings','demo',s); audit(c,'POLICY_UPDATED',user,now); after_change(self,c,user,now)

    def advance_clock(self,user,minute):
        minute=number(minute,'Demo minute',0,1439)
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); old=self.effective_now(c)
            if minute<old: raise ValueError('The demo clock cannot move backwards.')
            # Retain evidence that a task was affected before expiry changes the impact classification.
            capture_impact(c,old)
            local=self.timestamp(c).astimezone(HEBRON)
            self.business_time(c,local.replace(hour=minute//60,minute=minute%60))
            audit(c,'DEMO_CLOCK_ADVANCED',user,minute); after_change(self,c,user,minute)

    def complete_task(self,user,tid,verified):
        if not verified: raise ValueError('Confirm actual fictional task completion.')
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,s=load(c); require_free(c,tid)
            t=ts.get(tid)
            if not t or not t.active: raise ValueError('Active task not found.')
            if now<t.end: raise ValueError('The simulated clock must reach the task end before recording completion.')
            capture_impact(c,now); _,ts,_=load(c); t=ts[tid]
            put(c,'tasks',tid,replace(t,active=False,completed_at=now)); audit(c,'TASK_COMPLETED',user,now,task_id=tid)

    def report(self,user):
        with self.db.transaction() as c:
            require_admin(self.actor(c,user)); now=self.effective_now(c); _,ts,_=load(c)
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
            require_admin(self.actor(c,user)); now=self.effective_now(c); em,ts,s=load(c)
            active=active_plans(c); p=next((x for x in active if x.id==pid),None)
            if p and p.version!=version: raise ValueError(OUTDATED)
            if not p: raise ValueError('Outdated or inactive plan.')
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
                        cancellation_notice(self, c, item.id)
                    return p
            errors=validate(acts,ts,em,s,now)
            status='REVIEW_REQUIRED' if errors else 'PENDING_APPROVAL'
            if not merged and acts==p.actions and unresolved==p.unresolved and p.status!='EXECUTION_FAILED':
                if p.status==status and p.errors==errors: return p
                # A review-only refresh does not create a plan version when
                # actions and scope are unchanged, per R32–R33.
                refreshed=Plan(pid,p.version,acts,unresolved,status,errors)
                save_plan(c,refreshed)
                audit(c,'PLAN_REASSESSED',user,now,plan_id=pid,version=p.version,status=status,errors=errors)
                return refreshed
            # This explicit regeneration constitutes review of prior failure, never approval or retry.
            updated=Plan(pid,p.version+1,acts,unresolved,status,errors)
            save_plan(c,updated)
            for other in merged:
                other.status='CANCELLED'; put(c,'plans',other.id,other); audit(c,'PLAN_CONSOLIDATED',user,now,plan_id=other.id,version=other.version,retained=pid,approval_invalidated=True)
                cancellation_notice(self, c, other.id, pid)
            audit(c,'PLAN_REGENERATED',user,now,plan_id=pid,version=updated.version,merged=[x.id for x in merged],approval_invalidated=True)
            return updated
