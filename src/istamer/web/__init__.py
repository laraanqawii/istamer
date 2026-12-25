"""Flask front end for the local fictional demonstration."""
from datetime import timedelta
from dataclasses import replace
from pathlib import Path
import secrets
import hmac
import os
from flask import Flask, render_template, request, session, redirect, url_for, flash, abort, g, jsonify
from ..infrastructure.database import Database
from ..infrastructure.seed import seed
from ..application.web_services import WebServices, number, text
from ..application.services import ACTIVE, generation_message, MODIFIED, OUTDATED, rejected_message, unresolved_message, blocked_message
from ..domain.models import Action

NAV_ADMIN=[('dashboard','Overview','grid'),('employees','Employees','users'),('tasks','Tasks','check'),('disruptions','Disruptions','alert'),('plans','Continuity plans','layers'),('reports','Reports','chart'),('activity','Activity log','clock'),('settings','Settings','settings')]
NAV_TEAM=[('dashboard','Overview','grid'),('employees','Team members','users'),('tasks','Team tasks','check'),('plans','Team plans','layers')]
NAV_EMP=[('dashboard','My overview','grid'),('availability','My availability','check'),('tasks','My tasks','layers'),('changes','Approved changes','clock')]


def hhmm(value):
    if value is None: return '—'
    return f'{value//60:02}:{value%60:02}'


def to_min(value):
    try:
        hour,minute=map(int,value.split(':'))
        if not (0<=hour<=23 and 0<=minute<=59): raise ValueError
        return 60*hour+minute
    except (ValueError,AttributeError): raise ValueError('Enter a valid time (HH:MM).') from None


def create_app(database_path=None,testing=False):
    app=Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get('ISTAMER_DEMO_SECRET') or secrets.token_hex(32),TESTING=testing,
        SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',PERMANENT_SESSION_LIFETIME=timedelta(hours=4),MAX_CONTENT_LENGTH=128*1024)
    db=Database(database_path or os.environ.get('ISTAMER_DATABASE') or Path('data')/'web-demo.sqlite3'); seed(db)
    svc=WebServices(db); svc.prepare(); app.extensions['istamer_service']=svc
    app.jinja_env.filters['time']=hhmm
    app.jinja_env.filters['pretty']=lambda x:str(x).replace('_',' ').capitalize()
    app.jinja_env.globals.update(active_statuses=ACTIVE)

    def csrf():
        if '_csrf' not in session: session['_csrf']=secrets.token_urlsafe(32)
        return session['_csrf']
    app.jinja_env.globals['csrf_token']=csrf

    @app.before_request
    def security():
        if request.endpoint=='static': return
        if request.method=='POST':
            token=request.form.get('_csrf','')
            if not session.get('_csrf') or not hmac.compare_digest(token,session['_csrf']): abort(400,description='Invalid form token. Reload the page and try again.')
        g.actor=session.get('actor')
        if request.endpoint in ('login',None): return
        if not g.actor: return redirect(url_for('login'))
        try: g.role=svc.role(g.actor)
        except PermissionError:
            session.clear(); return redirect(url_for('login'))

    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['X-Frame-Options']='DENY'
        response.headers['Referrer-Policy']='no-referrer'
        response.headers['Content-Security-Policy']="default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
        if request.endpoint!='static': response.headers['Cache-Control']='no-store'
        return response

    def page(template,title,**extra):
        data=svc.dashboard(g.actor)
        nav=NAV_ADMIN if g.role=='ADMIN' else NAV_TEAM if g.role=='TEAM_LEADER' else NAV_EMP
        return render_template(template,title=title,nav=nav,actor=g.actor,**data,**extra)
    def roles(*allowed):
        if g.role not in allowed: abort(403)
    def postback(endpoint,fn,success,**values):
        try:
            result=fn()
            if success: flash(success(result) if callable(success) else success,'success')
        except PermissionError: abort(403)
        except (ValueError,KeyError) as exc: flash(str(exc) if isinstance(exc,ValueError) else 'The selected record no longer exists.','error')
        return redirect(url_for(endpoint,**values))
    def check(name): return request.form.get(name)=='yes'

    @app.route('/login',methods=['GET','POST'])
    def login():
        if request.method=='POST':
            user=request.form.get('username','').strip().upper(); password=request.form.get('password','')
            if len(user)<=24 and len(password)<=128 and svc.login(user,password):
                session.clear(); session['actor']=user; session.permanent=True; csrf(); return redirect(url_for('dashboard'))
            flash('Invalid demo account or password.','error')
        elif session.get('actor'): return redirect(url_for('dashboard'))
        return render_template('login.html',title='Sign in')

    @app.post('/logout')
    def logout():
        session.clear(); return redirect(url_for('login'))

    @app.get('/')
    def dashboard(): return page('dashboard.html','Overview')

    @app.get('/employees')
    def employees():
        roles('ADMIN','TEAM_LEADER'); return page('employees.html','Employees',edit_id=request.args.get('edit'))

    @app.post('/employees/save')
    def employee_save():
        roles('ADMIN'); f=request.form
        return postback('employees',lambda:svc.save_employee(g.actor,f.get('id',''),f.get('name',''),f.get('team',''),f.getlist('skills'),to_min(f.get('shift_start')),to_min(f.get('shift_end')),check('remote_supported'),check('verified'),check('create')),'Employee record saved. Availability still requires employee confirmation.')

    @app.post('/catalog/<kind>')
    def catalog(kind):
        roles('ADMIN'); return postback('employees',lambda:svc.add_catalog(g.actor,kind,request.form.get('name','')),'Catalog updated.')

    @app.get('/tasks')
    def tasks(): return page('tasks.html','Tasks',edit_id=request.args.get('edit'))

    @app.post('/tasks/save')
    def task_save():
        roles('ADMIN'); f=request.form
        return postback('tasks',lambda:svc.save_task(g.actor,f.get('id',''),f.get('title',''),f.get('employee_id',''),f.get('skill',''),to_min(f.get('start')),to_min(f.get('end')),to_min(f.get('deadline')),check('critical'),f.get('priority'),check('remote_supported'),check('flexible'),check('changeable'),check('verified'),check('create')),'Task record saved.')

    @app.post('/tasks/<tid>/complete')
    def task_complete(tid):
        roles('ADMIN'); return postback('tasks',lambda:svc.complete_task(g.actor,tid,check('verified')),'Actual fictional completion recorded.')

    @app.get('/disruptions')
    def disruptions():
        roles('ADMIN'); return page('disruptions.html','Disruptions')

    @app.post('/disruptions/create')
    def disruption_create():
        roles('ADMIN'); f=request.form
        return postback('disruptions',lambda:svc.create_disruption(g.actor,f.get('title',''),f.get('kind'),f.getlist('tasks'),check('verified')),'Verified fictional disruption recorded. Impact recalculated; affected employees must reconfirm.')

    @app.post('/disruptions/<did>/resolve')
    def disruption_resolve(did):
        roles('ADMIN'); return postback('disruptions',lambda:svc.resolve_disruption(g.actor,did,check('verified')),'Operational resolution recorded. Availability is not inferred; plans are reassessed.')

    @app.get('/plans')
    def plans():
        roles('ADMIN','TEAM_LEADER'); return page('plans.html','Continuity plans')

    @app.post('/plans/generate')
    def plan_generate():
        roles('ADMIN'); selected=request.form.getlist('tasks')
        if not selected:
            flash('Select at least one task.','error'); return redirect(url_for('plans'))
        try:
            data=svc.dashboard(g.actor)
            if not set(selected)<=set(data['tasks']): raise ValueError('Unknown task.')
            p=svc.generate_current(g.actor,selected)
            if not p: flash('No affected or at-risk tasks were identified. No continuity plan is required.','info'); return redirect(url_for('plans'))
            flash(generation_message(p),'success'); return redirect(url_for('plan_detail',pid=p.id))
        except ValueError as exc: flash(str(exc),'error'); return redirect(url_for('plans'))

    @app.get('/plans/<pid>')
    def plan_detail(pid):
        roles('ADMIN','TEAM_LEADER'); data=svc.dashboard(g.actor); p=next((x for x in data['plans'] if x.id==pid),None)
        if not p: abort(404)
        nav=NAV_ADMIN if g.role=='ADMIN' else NAV_TEAM
        return render_template('plan_detail.html',title='Review continuity plan',nav=nav,actor=g.actor,**data,plan=p)

    @app.post('/plans/<pid>/modify')
    def plan_modify(pid):
        roles('ADMIN'); f=request.form
        def do():
            version=number(f.get('version'),'Version',1,1000000); data=svc.dashboard(g.actor); p=next((x for x in data['plans'] if x.id==pid),None)
            if not p or p.version!=version: raise ValueError(OUTDATED)
            actions=[]
            for a in p.actions:
                if not check('keep_'+a.task_id): continue
                eid=f.get('employee_'+a.task_id,''); t=data['tasks'][a.task_id]
                if eid==a.employee_id: actions.append(a); continue
                if a.kind=='EXTEND': raise ValueError('Regenerate extension proposals to change the recommended employee.')
                kind='REASSIGN' if eid!=t.employee_id else 'REMOTE'
                actions.append(replace(a,employee_id=eid,kind=kind,arrangement=t.arrangement if kind=='REASSIGN' else 'REMOTE',reason='Administrator proposed a different employee; full validation required.'))
            return svc.modify(g.actor,pid,version,actions,svc.now())
        return postback('plan_detail',do,lambda p: MODIFIED if p.version!=int(f['version']) else None,pid=pid)

    @app.post('/plans/<pid>/regenerate')
    def plan_regenerate(pid):
        roles('ADMIN')
        return postback('plan_detail',lambda:svc.regenerate(g.actor,pid,number(request.form.get('version'),'Version',1,1000000),request.form.getlist('include')),lambda p: MODIFIED if p.version!=int(request.form['version']) else 'Reassessment complete. No operational changes executed.',pid=pid)

    @app.post('/plans/<pid>/approve')
    def plan_approve(pid):
        if g.role!='ADMIN': abort(403, description='You are not authorized to approve this continuity plan.')
        if not check('approval'):
            flash('Explicit approval of the whole current version is required.','error'); return redirect(url_for('plan_detail',pid=pid))
        try:
            p=svc.approve_and_execute(g.actor,pid,number(request.form.get('version'),'Version',1,1000000),svc.now())
            if p.status=='EXECUTED': flash(f'Continuity plan {pid} has been executed successfully.','success')
            elif p.status=='REVIEW_REQUIRED':
                flash(blocked_message(p.errors),'error')
            else: flash(p.errors[0],'error')
        except (ValueError,KeyError) as exc: flash(str(exc),'error')
        return redirect(url_for('plan_detail',pid=pid))

    @app.post('/plans/<pid>/reject')
    def plan_reject(pid):
        roles('ADMIN')
        reason=request.form.get('reason','')
        return postback('plan_detail',lambda:svc.reject(g.actor,pid,number(request.form.get('version'),'Version',1,1000000),text(reason,'Operational reason',250) if reason.strip() else '',svc.now()),rejected_message(pid),pid=pid)

    @app.get('/availability')
    def availability():
        roles('EMPLOYEE'); return page('availability.html','My availability')

    @app.post('/availability')
    def confirm():
        roles('EMPLOYEE'); return postback('availability',lambda:svc.confirm(g.actor,request.form.get('status'),check('remote_ready'),check('workplace_access')),'Your availability has been updated successfully.')

    @app.get('/changes')
    def changes():
        roles('EMPLOYEE'); return page('changes.html','Approved changes')

    @app.get('/notifications')
    def notifications():
        return jsonify(svc.notifications_for(g.actor))

    @app.post('/notifications/<notification_id>/read')
    def notification_read(notification_id):
        try:
            return jsonify(svc.mark_notification_read(g.actor,notification_id))
        except PermissionError: abort(404)

    @app.get('/settings')
    def settings():
        roles('ADMIN'); return page('settings.html','Settings')

    @app.post('/settings')
    def settings_save():
        roles('ADMIN'); f=request.form
        return postback('settings',lambda:svc.change_settings(g.actor,f.get('max_tasks'),f.get('validity_minutes'),f.get('timeout_minutes'),f.get('max_extension_minutes')),'Fictional policy updated. Existing plans must pass final revalidation.')

    @app.post('/clock')
    def clock():
        roles('ADMIN'); return postback('settings',lambda:svc.advance_clock(g.actor,to_min(request.form.get('minute'))),'Demo clock advanced.')

    @app.get('/reports')
    def reports():
        roles('ADMIN'); return page('reports.html','Continuity reports',metrics=svc.report(g.actor))

    @app.get('/activity')
    def activity():
        roles('ADMIN'); return page('activity.html','Activity log')

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    def error_page(exc):
        return render_template('error.html',title='Request unavailable',code=exc.code,message=exc.description),exc.code
    app.jinja_env.globals['unresolved_message'] = unresolved_message
    return app
