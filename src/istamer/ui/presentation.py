import streamlit as st
from dataclasses import replace
from ..domain.impact import current_status,impact
from ..application.services import plan_obj

def time_text(n): return f'{n//60:02}:{n%60:02}'
def render(svc):
    st.title('Istamer | استمرّ')
    st.caption('Business continuity • employee safety first')
    st.warning('Fictional, local demonstration only — fixed scenario clock, 14 Jan 2027 at 08:05. Not for operational use. Notification delivery and other open decisions are not implemented.')
    if 'actor' not in st.session_state:
        with st.form('login'):
            st.subheader('Sign in to the fictional demo')
            user=st.text_input('Account ID',value='A01'); password=st.text_input('Password',type='password')
            if st.form_submit_button('Sign in'):
                actor=svc.login(user,password)
                if actor: st.session_state.actor=actor; st.rerun()
                else: st.error('Invalid account or password.')
        st.caption('Demo accounts: A01 administrator, L01 team leader, E01–E06 employees. Password: demo-only. Never use real employee data.')
        return
    user=st.session_state.actor
    st.sidebar.write(f'Account: {user}')
    if st.sidebar.button('Sign out'): del st.session_state.actor; st.rerun()
    employees,tasks,settings,plans=svc.snapshot(user)
    if user.startswith('E'):
        st.subheader('My availability')
        e=employees[user]
        st.write('Current status:',current_status(e,485,settings))
        with st.form('confirmation'):
            status=st.radio('Availability',['AVAILABLE','UNAVAILABLE']); remote=st.checkbox('I confirm remote-work readiness'); access=st.checkbox('I can safely access my workplace')
            if st.form_submit_button('Confirm my own availability'):
                svc.confirm(user,status,remote,access); st.success('Your availability has been updated successfully.')
        st.subheader('My tasks')
        st.dataframe([{'Task':t.title,'Arrangement':t.arrangement,'Schedule':f'{time_text(t.start)}–{time_text(t.end)}'} for t in tasks.values()],hide_index=True)
        return
    tabs=st.tabs(['Overview','Employees','Tasks','Continuity plans'] if user=='A01' else ['Overview','Employees','Tasks'])
    with tabs[0]:
        cols=st.columns(3); cols[0].metric('Employees',len(employees)); cols[1].metric('Active tasks',sum(t.active for t in tasks.values())); cols[2].metric('Affected tasks',sum(impact(t,employees[t.employee_id],485,settings)=='AFFECTED' for t in tasks.values()))
        st.info('Demo policies: 2 active tasks per employee; 08:00–16:00 shift. No real notifications or real employee records.')
    with tabs[1]:
        st.dataframe([{'ID':e.id,'Name':e.name,'Skills':', '.join(e.skills),'Availability':current_status(e,485,settings),'Remote ready':e.remote_ready} for e in employees.values()],hide_index=True)
    with tabs[2]:
        st.dataframe([{'ID':t.id,'Task':t.title,'Assignee':t.employee_id,'Impact':impact(t,employees[t.employee_id],485,settings),'Arrangement':t.arrangement,'Schedule':f'{time_text(t.start)}–{time_text(t.end)}'} for t in tasks.values()],hide_index=True)
        if user=='A01':
            with st.form('obstacle'):
                tid=st.selectbox('Fictional task with a verified assignee-specific obstacle',list(tasks))
                attested=st.checkbox('This is a verified obstacle in the fictional scenario')
                if st.form_submit_button('Record disruption'):
                    if attested: svc.record_obstacle(user,tid); st.rerun()
                    else: st.error('Verification required.')
    if user!='A01': return
    with tabs[3]:
        st.subheader('Generate a proposed continuity plan')
        selected=st.multiselect('Tasks to analyze',list(tasks),default=list(tasks))
        if st.button('Generate plan',disabled=not selected):
            try:
                p=svc.generate(user,selected)
                if p: st.rerun()
                else: st.info('No affected or at-risk tasks were identified. No continuity plan is required.')
            except ValueError as ex: st.error(str(ex))
        for pid,raw in plans.items():
            p=plan_obj(raw)
            with st.expander(f'{pid} • version {p.version} • {p.status}',expanded=True):
                if p.status=='REVIEW_REQUIRED': st.warning('No safe and valid operational actions could be proposed. Manual review is required.' if not p.actions else 'Validation failed. Review the issues below.')
                elif p.unresolved and p.status=='PENDING_APPROVAL': st.info(f'A partial continuity plan has been generated. {len(p.unresolved)} tasks require manual review.')
                for a in p.actions: st.write(f'**{a.task_id}** — {a.kind} → {a.employee_id}, {time_text(a.start)}–{time_text(a.end)}. {a.reason}')
                for k,v in p.unresolved.items(): st.warning(f'{k}: {v}')
                for error in p.errors: st.error(error)
                if p.status in ('PENDING_APPROVAL','REVIEW_REQUIRED','EXECUTION_FAILED'):
                    with st.form(f'edit-{pid}-{p.version}'):
                        st.write('Edit or remove proposed actions')
                        updated=[]
                        for a in p.actions:
                            keep=st.checkbox(f'Keep {a.task_id}',value=True,key=f'keep-{pid}-{p.version}-{a.task_id}')
                            eid=st.selectbox(f'Assignee for {a.task_id}',list(employees),index=list(employees).index(a.employee_id),key=f'emp-{pid}-{p.version}-{a.task_id}')
                            if keep:
                                t=tasks[a.task_id]; kind=a.kind if eid==a.employee_id else ('REASSIGN' if eid!=t.employee_id else 'REMOTE'); arrangement=a.arrangement if eid==a.employee_id else (t.arrangement if kind=='REASSIGN' else 'REMOTE')
                                updated.append(replace(a,employee_id=eid,kind=kind,arrangement=arrangement,reason=a.reason if eid==a.employee_id else 'Administrator proposed replacement; mandatory validation required.'))
                        if st.form_submit_button('Save new version'):
                            if updated!=p.actions:
                                try: svc.modify(user,pid,p.version,updated); st.rerun()
                                except ValueError as ex: st.error(str(ex))
                    st.caption('Approving this plan authorizes immediate execution if final validation succeeds.')
                    acknowledged=st.checkbox('I approve this complete current version',key=f'approval-{pid}-{p.version}')
                    if st.button('Approve & Execute',key=f'approve-{pid}-{p.version}',disabled=not acknowledged or p.status not in ('PENDING_APPROVAL','EXECUTION_FAILED') or not p.actions):
                        try: svc.approve_and_execute(user,pid,p.version); st.rerun()
                        except ValueError as ex: st.error(str(ex))
                    with st.form(f'reject-{pid}-{p.version}'):
                        reason=st.text_input('Operational rejection reason (no private information)')
                        if st.form_submit_button('Reject plan'):
                            try: svc.reject(user,pid,p.version,reason); st.rerun()
                            except ValueError as ex: st.error(str(ex))
                elif p.status=='EXECUTED': st.success('Operational changes committed. Notification delivery is not implemented (OD10).')
