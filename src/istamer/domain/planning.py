from .models import Action
from .impact import impact
from .validation import validate, projected

def generate(tasks, employees, settings, now, selected=None):
    actions=[]; unresolved={}
    relevant=[t for t in tasks.values() if t.active and (selected is None or t.id in selected)]
    relevant.sort(key=lambda t:(not t.critical, impact(t,employees[t.employee_id],now,settings)!='AFFECTED',-t.priority,t.deadline,t.id))
    for t in relevant:
        original=employees[t.employee_id]; status=impact(t,original,now,settings)
        if status=='UNAFFECTED': continue
        if status=='AT_RISK': unresolved[t.id]='Missing confirmation or uncertain impact; manual review only.'; continue
        options=[Action(t.id,original.id,'REMOTE',t.start,t.end,'REMOTE','Keep original employee; confirmed remote work.')]
        duration=t.end-t.start
        # Demonstration uses explicit fixed existing slots; rescheduling only if a different slot fits.
        for start in (range(max(now,original.shift_start),t.deadline-duration+1) if t.flexible_slot else []):
            if start!=t.start: options.append(Action(t.id,original.id,'RESCHEDULE',start,start+duration,t.arrangement,'Reschedule within original deadline.'))
        state=projected(tasks,actions)
        def rank(e):
            own=[x for x in state.values() if x.active and x.employee_id==e.id]
            remaining=min(e.shift_end,(e.confirmed_at or 0)+settings.validity_minutes)-now-sum(max(0,x.end-max(now,x.start)) for x in own)
            return (-remaining,len(own),-len(set(e.skills)&set(t.optional_skills)),t.end,e.team!=original.team,e.id)
        for e in sorted(employees.values(),key=rank):
            if e.id!=original.id: options.append(Action(t.id,e.id,'REASSIGN',t.start,t.end,t.arrangement,'Qualified confirmed replacement; capacity and schedule checked.'))
        failures=[]
        for a in options:
            issues=validate(actions+[a],tasks,employees,settings,now)
            if not issues: actions.append(a); break
            failures.extend(issues)
        else: unresolved[t.id]='; '.join(dict.fromkeys(failures)) or 'No safe option in supported single-shift scope.'
    return actions, unresolved
