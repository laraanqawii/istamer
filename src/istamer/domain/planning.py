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
        duration=t.end-t.start
        state=projected(tasks,actions)
        def rank(e,completion):
            own=[x for x in state.values() if x.active and x.employee_id==e.id and x.id!=t.id]
            remaining=min(e.shift_end,(e.confirmed_at or 0)+settings.validity_minutes)-now-sum(max(0,x.end-max(now,x.start)) for x in own)
            return (-remaining,len(own),-len((set(e.skills)&set(t.optional_skills))-{t.skill}),completion,e.team!=original.team,e.id)
        failures=[]
        def valid(a):
            issues=validate(actions+[a],tasks,employees,settings,now)
            if issues: failures.extend(issues)
            return not issues
        def candidates(e,kind,arrangement,limit,extension=False):
            starts=range(max(now,e.shift_start),min(limit,e.shift_end)-duration+1) if t.flexible_slot else [t.start]
            for start in starts:
                if kind=='RESCHEDULE' and start==t.start: continue
                end=start+duration
                if extension and end<=t.deadline: continue
                if end>limit: continue
                reason={'REMOTE':'Keep original employee; confirmed remote work.', 'RESCHEDULE':'Reschedule within current approved deadline.', 'REASSIGN':'Qualified confirmed replacement; capacity and schedule checked.', 'EXTEND':'Earlier actions unavailable; changeable deadline within cumulative policy.'}[kind]
                a=Action(t.id,e.id,kind,start,end,arrangement,reason,end if extension else None)
                if valid(a): return a
        remote=Action(t.id,original.id,'REMOTE',t.start,t.end,'REMOTE','Keep original employee; confirmed remote work.')
        if valid(remote): actions.append(remote); continue
        # Flexible remote slots are checked before other arrangements.
        a=candidates(original,'REMOTE','REMOTE',t.deadline) if t.flexible_slot else None
        if a: actions.append(a); continue
        a=candidates(original,'RESCHEDULE',t.arrangement,t.deadline) if t.flexible_slot else None
        if a: actions.append(a); continue
        alternatives=[]
        for e in employees.values():
            if e.id!=original.id:
                a=candidates(e,'REASSIGN',t.arrangement,t.deadline)
                if a: alternatives.append(a)
        if alternatives: actions.append(min(alternatives,key=lambda a:rank(employees[a.employee_id],a.end))); continue
        if t.deadline_changeable and t.flexible_slot:
            original_deadline=t.original_deadline if t.original_deadline is not None else t.deadline
            limit=min(1440,original_deadline+settings.max_extension_minutes)
            alternatives=[]
            for e in employees.values():
                arrangements=[t.arrangement]+(['REMOTE'] if e.id==original.id and t.arrangement!='REMOTE' else [])
                for arrangement in arrangements:
                    a=candidates(e,'EXTEND',arrangement,limit,True)
                    if a: alternatives.append(a)
            if alternatives: actions.append(min(alternatives,key=lambda a:(a.end,rank(employees[a.employee_id],a.end)))); continue
        unresolved[t.id]='; '.join(dict.fromkeys(failures)) or 'No safe option in supported single-shift scope.'
    return actions, unresolved
