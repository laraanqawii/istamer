def require_admin(actor):
    if actor['role']!='ADMIN': raise PermissionError('Administrator required.')
def require_self(actor,eid):
    if actor['role']!='EMPLOYEE' or actor['employee_id']!=eid: raise PermissionError('Employees confirm only their own availability.')
