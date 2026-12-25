"""Deterministic validation for the explicitly single-day fictional prototype."""
from dataclasses import replace
from .impact import confirmation_end, current_status, impact


def projected(tasks, actions):
    result = dict(tasks)
    for a in actions:
        t = result[a.task_id]
        result[a.task_id] = replace(t, employee_id=a.employee_id, start=a.start, end=a.end,
            arrangement=a.arrangement, obstacle=False,
            deadline=a.new_deadline if a.new_deadline is not None else t.deadline)
    return result


def validate(actions, tasks, employees, settings, now):
    errors = []
    if not actions: return ['No safe and valid operational actions could be proposed. Manual review is required.']
    if len({a.task_id for a in actions}) != len(actions): return ['Duplicate task action.']
    for a in actions:
        t, e = tasks.get(a.task_id), employees.get(a.employee_id)
        if t is None or e is None: errors.append('Missing task or employee.'); continue
        if not (t.safe_for_demo and e.safe_for_demo): errors.append('Safety not established in fictional fixture.')
        if not t.active or impact(t, employees[t.employee_id], now, settings) != 'AFFECTED': errors.append(f'{a.task_id}: no verified current obstacle for this supported scenario.')
        status = current_status(e, now, settings)
        if status == 'UNAVAILABLE':
            errors.append(f'{a.employee_id}: confirmed UNAVAILABLE.')
        elif status != 'AVAILABLE':
            errors.append(f'{a.employee_id}: missing current AVAILABLE confirmation.')
        if t.skill not in e.skills: errors.append(f'{a.employee_id}: missing qualification {t.skill}.')
        if a.kind not in ('REMOTE','RESCHEDULE','REASSIGN','EXTEND'): errors.append('Unsupported action.')
        if a.arrangement not in ('ONSITE','REMOTE'): errors.append('Unsupported arrangement.')
        if a.kind == 'REMOTE' and (a.employee_id != t.employee_id or a.arrangement != 'REMOTE'): errors.append('Invalid remote action.')
        if (a.start,a.end)!=(t.start,t.end) and not t.flexible_slot: errors.append('Fixed task slot.')
        if a.kind == 'RESCHEDULE' and (a.employee_id != t.employee_id or a.arrangement != t.arrangement or (a.start,a.end)==(t.start,t.end)): errors.append('Invalid rescheduling.')
        if a.kind == 'REASSIGN' and a.employee_id == t.employee_id: errors.append('Invalid reassignment.')
        if a.kind not in ('REMOTE','EXTEND') and a.arrangement != t.arrangement: errors.append('Unsupported arrangement change.')
        deadline=t.deadline
        if a.kind=='EXTEND':
            original=t.original_deadline if t.original_deadline is not None else t.deadline
            if (not t.deadline_changeable or not t.flexible_slot or a.new_deadline is None or a.new_deadline != a.end or not t.deadline < a.end <= min(1440,original+settings.max_extension_minutes)):
                errors.append(f'A valid deadline extension cannot be proposed. Reason: {a.task_id} has a fixed deadline, invalid extension or exceeded cumulative limit.')
            else: deadline=a.new_deadline
            if a.arrangement!=t.arrangement and not (a.employee_id==t.employee_id and a.arrangement=='REMOTE'): errors.append('Unsupported extension arrangement.')
        elif a.new_deadline is not None: errors.append('Only an extension may change the deadline.')
        if a.arrangement == 'REMOTE' and not (e.remote_ready and e.remote_supported and t.remote_supported): errors.append(f'{a.task_id}: remote readiness or support missing.')
        if a.arrangement == 'ONSITE' and (not e.workplace_access or t.obstacle):
            if not e.workplace_access or a.employee_id == t.employee_id: errors.append(f'{a.task_id}: workplace access not confirmed.')
        expiry = confirmation_end(e, settings)
        if not (max(now,e.shift_start) <= a.start < a.end <= min(deadline,expiry)) or a.end-a.start != t.end-t.start:
            errors.append(f'{a.task_id}: schedule, duration or confirmation coverage invalid.')
    if errors: return errors
    state = projected(tasks, actions)
    for eid in {a.employee_id for a in actions}:
        e=employees[eid]; active=[t for t in state.values() if t.active and t.employee_id==eid]
        if len(active)>settings.max_tasks: errors.append('The proposed assignment exceeds the company-defined active task limit.')
        ordered=sorted(active,key=lambda t:t.start)
        if any(x.end>y.start for x,y in zip(ordered,ordered[1:])): errors.append(f'{eid}: overlapping commitments.')
        if sum(max(0,t.end-max(now,t.start)) for t in active)>confirmation_end(e, settings)-now: errors.append("The proposed assignment exceeds the employee's available workload capacity.")
    return errors
