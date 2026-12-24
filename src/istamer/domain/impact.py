# R5–R6, R10–R13. Single-shift fictional demonstration clock.
def current_status(employee, now, settings):
    if employee.confirmed_at is None or not (employee.shift_start <= now < employee.shift_end):
        return 'UNKNOWN'
    if not (employee.confirmed_at <= now < min(employee.confirmed_at + settings.validity_minutes, employee.shift_end)):
        return 'UNKNOWN'
    return employee.availability

def impact(task, employee, now, settings):
    status = current_status(employee, now, settings)
    if task.obstacle or status == 'UNAVAILABLE':
        return 'AFFECTED'
    if status == 'UNKNOWN':
        return 'AT_RISK'
    if (task.arrangement == 'ONSITE' and not employee.workplace_access) or (task.arrangement == 'REMOTE' and not employee.remote_ready):
        return 'AFFECTED'
    return 'UNAFFECTED'
