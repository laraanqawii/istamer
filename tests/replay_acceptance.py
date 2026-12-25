"""Run T01-T27 with isolated SQLite files, fresh traces and catalog assertions."""
import sys,sqlite3,subprocess,threading,time,html,re,json,tempfile
from pathlib import Path
from datetime import datetime,timezone,timedelta
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'tests')]
from test_prototype import Database, seed, load, all_rows, put, save_plan, Plan, Action, Task, replace, p01, restrict, current_status
from test_web_routes import login
from istamer.web import create_app
from istamer.application.services import plan_obj
from istamer.domain.validation import validate
from istamer.scheduler import BackgroundScheduler
from istamer.application.web_services import WebServices

base=datetime(2027,1,14,6,tzinfo=timezone.utc)
def at(m):return base+timedelta(minutes=m)
if __name__=='__main__' and len(sys.argv)>1:
 s=WebServices(Database(sys.argv[1]));s.prepare()
 print(BackgroundScheduler(s).run_once(at(int(sys.argv[2]))));sys.exit()
def rows(t):
 with s.db.transaction() as c:return all_rows(c,t)
def log(*x):print(*x,file=f,flush=True)
def state():
 for t in ['plans','audit','notifications','confirmation_requests','availability_confirmations']:
  for k,v in rows(t).items():
   if t=='availability_confirmations' and k!='E01' and n!=9:continue
   log(t,k,v)
 log('tasks',[(k,v['employee_id'],v['arrangement'],v['start'],v['end'],v['deadline']) for k,v in rows('tasks').items()],'identical',before==rows('tasks'))
 log('clock',rows('scenario'),'statuses',s.dashboard('A01')['statuses'])
def page(r):
 raw=r.get_data(as_text=True)
 log(r.status_code,' '.join(html.unescape(re.sub('<[^>]*>',' ',raw)).split()))
 return raw
def post(url,**data):return page(cl.post('/plans/'+url,data=dict(_csrf=csrf,**data),follow_redirects=True))
def trace(frame,event,arg):
 if event!='call':return
 if frame.f_code==validate.__code__:
  log('validate',[(a.task_id,a.employee_id) for a in frame.f_locals['actions']])
  if n==9:
   c=frame.f_back.f_locals['c']
   log('before validation',all_rows(c,'audit'),all_rows(c,'employees')['E02'])
   th.start();started.wait();time.sleep(.25);log('confirmation blocked',th.is_alive())
 if frame.f_code==s.notifications.persist_in_transaction.__code__:
  with sqlite3.connect(path) as z:
   log('notice attempt',frame.f_locals['notification_id'],'committed plans',[(k,v['status']) for k,v in all_rows(z,'plans').items()],'executions',sum(v['event']=='EXECUTED' for v in all_rows(z,'audit').values()))
def change():
 started.set();s.confirm('E02','UNAVAILABLE',False,False);log('confirmation returned')
def tick(m,restart=False):
 s.utc_clock=lambda:at(m)
 if restart:
  result=subprocess.check_output([sys.executable,'-B',__file__,str(path),str(m)],text=True)
 else:result=BackgroundScheduler(s).run_once(at(m))
 log('restart' if restart else 'cycle',at(m),result,[(k,v['state']) for k,v in rows('confirmation_requests').items()],list(rows('notifications')),s.dashboard('A01')['statuses']['E01'])
def run():
 global s,path,cl,csrf,before,th,started
 path=folder/f'T{n:02}.sqlite'
 db=Database(path);seed(db)
 ids={1:[1],2:[1,2],3:[2],4:[2],8:[1,2],24:[4],13:[1,4],6:[3,4,5],15:[],21:[]}.get(n,[3,4] if n<=12 or n in (18,22,23,24) else [1])
 with db.transaction() as c:
  em,ts,cfg=load(c)
  c.execute('DELETE FROM tasks')
  for i in ids:
   k=f'K{i:02}'
   put(c,'tasks',k,replace(ts[k],priority=5) if i!=5 else Task(k,'Existing','E03','support',840,900,900,safe_for_demo=True))
  if n in (13,24):put(c,'employees','E06',replace(em['E06'],team='Finance'))
  if n==4:put(c,'employees','E02',replace(em['E02'],skills=['support','report','inspection'],confirmed_at=None,availability='UNKNOWN'))
  if n in (14,16,17,20,25,26,27):put(c,'employees','E01',replace(em['E01'],confirmed_at=None,availability='UNKNOWN'))
 app=create_app(path,testing=True);s=app.extensions['istamer_service'];s.utc_clock=lambda:at(4 if n==25 else 5)
 with db.transaction() as c:
  em,ts,cfg=load(c)
  for e in em.values():
   if e.confirmed_at!=None:s._record_confirmation(c,e,e.availability,at(0))
  if n==4:s._create_confirmation_request(c,em['E02'],cfg,'A01-request',at(0))
  if n in (14,16,17,20,25,26,27):pass
  if ids[:2]==[3,4]:
   save_plan(c,Plan('P01',1,[Action('K03','E02','REASSIGN',540,660,'ONSITE','fixture'),Action('K04','E03','REASSIGN',720,840,'ONSITE','fixture')]))
  if n==8:
   from istamer.domain.planning import generate
   save_plan(c,Plan('P02',1,*generate(ts,em,cfg,485)))
 before=rows('tasks');log('initial',before,rows('plans'),s.dashboard('A01')['impacts'])
 if n<=12:
  cl=app.test_client();csrf=login(cl)
  pid='P02' if n==8 else 'P01'
  if n==9:
   started=threading.Event();th=threading.Thread(target=change)
  if n==10:
   with db.transaction() as c:c.execute("""CREATE TRIGGER stop BEFORE UPDATE ON tasks WHEN NEW.id='K04' AND json_extract(NEW.data,'$.employee_id')='E03' AND (SELECT json_extract(data,'$.employee_id') FROM tasks WHERE id='K03')='E02' BEGIN SELECT RAISE(ABORT,'K04 failed'); END""")
  sys.setprofile(trace)
  if n<=4:
   raw=post('generate',tasks=list(before));pid=next(iter(rows('plans')))
   log('disabled',bool(re.search('disabled[^>]*>Approve',raw)))
   if n>=3:post(pid+'/approve',version=1,approval='yes')
  else:
   raw=page(cl.get('/plans/'+pid))
   if n in (5,6,12):
    if n==12:page(cl.get('/plans/'+pid))
    old=rows('versions')['P01:1']
    raw2=post(pid+'/modify',version=1,keep_K03='yes',keep_K04='yes',employee_K03='E03',employee_K04='E03')
    log('v1 preserved',old==rows('versions')['P01:1'],'disabled',bool(re.search('disabled[^>]*>Approve',raw2)),rows('versions'))
    if n==5:post(pid+'/approve',version=2)
    if n==6:post(pid+'/approve',version=2,approval='yes')
    if n==12:post(pid+'/approve',version=re.search('name="version" value="(.*?)"',raw)[1],approval='yes')
   elif n==11:
    post(pid+'/reject',version=1,reason='')
    try:s.reject('A01',pid,1,'')
    except ValueError as err:log('service',err)
   else:
    post(pid+'/approve',version=1,approval='yes')
    if n==9:th.join()
  sys.setprofile(None)
 else:later(app)
 state()
def later(app):
 if n in (13,24):
  p=s.generate_current('A01',list(before))
  log('leader',s.dashboard('L01')['plans'])
  client=app.test_client();token=login(client,'L01')
  url='/plans/'+p.id
  page(client.get(url))
  for action in ['generate','modify','approve','reject','regenerate']:
   r=client.post(('/plans' if action=='generate' else url)+'/'+action,data=dict(_csrf=token,version=1,tasks=list(before),approval='yes',reason='Conflict',keep_K04='yes',employee_K04='E02'))
   log(action,r.status_code)
  try:s.modify('L01',p.id,1,[replace(p.actions[-1],employee_id='E02')])
  except PermissionError as e:log('service denied',e)
 elif n in (15,21):
  users=['E01','A01'] if n==15 else ['E01']
  for u in users:s.notifications.create(u,'TEST','Notice','Offline '+u,key='notice'+u,now=at(5))
  for i in range(2):
   app=create_app(path,testing=True);app.extensions['istamer_service'].utc_clock=lambda:at(6)
   for u in users:
    client=app.test_client();token=login(client,u)
    log(i,u,client.get('/notifications').json)
    if not i:log('read',client.post('/notifications/notice'+u+'/read',data={'_csrf':token}).json)
   if n==21:
    other=app.test_client();tok=login(other,'A01')
    log('other',other.get('/notifications').json,other.post('/notifications/noticeE01/read',data={'_csrf':tok}).status_code)
 elif n in (18,22,23):
  sys.setprofile(trace)
  if n!=23:s.notifications.fail_next_persist=True
  s.approve_and_execute('A01','P01',1,_test_fail_after=1 if n==23 else None)
  state()
  if n!=23:tick(10);tick(11)
  sys.setprofile(None)
 elif n==25:
  s.change_settings('A01',2,60,30,60)
  tick(4)
  prior,=rows('confirmation_requests').values()
  log('prior',prior)
  assert prior['state']=='PENDING' and prior['employee_id']=='E01'
  assert 'E01' not in rows('availability_confirmations')
  s.utc_clock=lambda:at(5)
  s.confirm('E01','AVAILABLE',True,True)
  current=rows('availability_confirmations')['E01']
  log('current',current,rows('settings'))
  assert current['confirmed_at_utc']=='2027-01-14T06:05:00Z'
  assert current['valid_until_utc']=='2027-01-14T07:05:00Z'
  assert rows('confirmation_requests')[prior['id']]['state']=='CONFIRMED'
  def status(): return s.dashboard('A01')['statuses']['E01']
  tick(64)
  assert status()=='AVAILABLE' and len(rows('confirmation_requests'))==1
  tick(65)
  assert status()=='UNKNOWN' and rows('availability_confirmations')['E01']['state']=='EXPIRED'
  requests=rows('confirmation_requests')
  assert requests[prior['id']]['state']=='CONFIRMED'
  new_id,=set(requests)-{prior['id']}
  new=requests[new_id]
  log('at_expiry',new)
  assert new_id==new['id'] and new['employee_id']=='E01' and new['state']=='PENDING'
  assert new['created_at_utc']=='2027-01-14T07:05:00Z' and new['due_at_utc']=='2027-01-14T07:35:00Z'
  assert datetime.fromisoformat(new['due_at_utc'])-datetime.fromisoformat(new['created_at_utc'])==timedelta(minutes=30)
  tick(65,True)
  tick(94)
  assert rows('confirmation_requests')==requests and status()=='UNKNOWN'
  assert not any(x['kind']=='AVAILABILITY_REMINDER' for x in rows('notifications').values())
  tick(95)
  tick(96,True)
  assert set(rows('confirmation_requests'))==set(requests)
  assert rows('confirmation_requests')[new_id]['state']=='REMINDER_SENT' and status()=='UNKNOWN'
  assert rows('tasks')==before
 elif n==19:
  s.confirm('E01','AVAILABLE',True,True)
  log('current',rows('availability_confirmations')['E01'])
  m=480
  tick(m-1);tick(m);tick(m+1)
 else:
  if n==20:tick(-1)
  tick(5 if n in (14,16,17) else 0)
  if n==17:tick(481,True);tick(1440)
  elif n==16:tick(36,True);tick(37);tick(38,True)
  elif n==14:tick(35);tick(36)
  else:
   if n==26:
    s.notifications.fail_next_persist=True
    try:tick(30)
    except RuntimeError as err:log(err,rows('confirmation_requests'),list(rows('notifications')))
   else:tick(30)
   tick(31)
   if n!=26:tick(480);tick(481,True)
   if n==20:tick(1440);tick(1441)
if __name__=='__main__':
 if not __debug__: raise RuntimeError('Replay requires assertions enabled')
 with tempfile.TemporaryDirectory() as output:
  D=Path(output)
  with tempfile.TemporaryDirectory(dir=D) as tmp:
   folder=Path(tmp)
   for n in range(1,28):
    with (D/f'T{n:02}.txt').open('w',encoding='utf8') as f:run()

  with (D/'extra.txt').open('w',encoding='utf8') as f:
   with tempfile.TemporaryDirectory(dir=D) as tmp:
    for i in [9,25,28]:
     db=Database(Path(tmp)/str(i));seed(db);s=WebServices(db,utc_clock=lambda:at(5))
     restrict(s,*(['K03','K04'] if i==9 else ['K01']));s.prepare()
     if i==9:
      p01(s)
      with db.transaction() as c:
       em,ts,cfg=load(c)
       for t in ts.values():put(c,'tasks',t.id,replace(t,priority=5))
       for e in em.values():s._record_confirmation(c,e,e.availability,at(0))
       c.execute("""CREATE TRIGGER inject AFTER INSERT ON audit WHEN json_extract(NEW.data,'$.event')='APPROVAL_ATTEMPT' BEGIN
       UPDATE employees SET data=json_set(data,'$.availability','UNAVAILABLE','$.confirmed_at',485,'$.remote_ready',0,'$.workplace_access',0) WHERE id='E02';
       UPDATE availability_confirmations SET data=json_set(data,'$.status','UNAVAILABLE','$.confirmed_at_utc','2027-01-14T06:05:00Z') WHERE id='E02';
       END""")
      log('T09 synthetic',s.approve_and_execute('A01','P01',1))
      with db.transaction() as c:log(all_rows(c,'employees')['E02'],all_rows(c,'audit'))
     if i==25:
      s.change_settings('A01',2,60,30,60)
      with db.transaction() as c:
       em,ts,cfg=load(c)
       s._create_confirmation_request(c,em['E01'],cfg,'prior',at(4))
      s.confirm('E01','AVAILABLE',True,True)
      s.run_scheduler_cycle(at(65))
      with db.transaction() as c:log('T25',all_rows(c,'confirmation_requests'))
     if i==28:
      s.confirm('E01','AVAILABLE',True,True)
      s.advance_clock('A01',960)
      log('clock',s.now(),s.dashboard('A01')['statuses']['E01'],s.run_scheduler_cycle(at(5)))
      with db.transaction() as c:log(all_rows(c,'availability_confirmations'),all_rows(c,'confirmation_requests'))
      s.run_scheduler_cycle(at(1440))
      log('next day',s.now())
      try:s.confirm('E01','AVAILABLE',True,True,at(1440))
      except ValueError as e:log(e)

  import ast,re

  extra=(D/'extra.txt').read_text('utf8')
  catalog={row.split('|')[1].strip():row.split('|')[3].strip() for row in (ROOT/'docs/requirements/001-continuity-planning.md').read_text('utf8').splitlines() if row.startswith('| M')}
  baseline=(ROOT/'evidence/acceptance/baseline.html').read_text('utf8')
  spec=(ROOT/'tests/tests-001.md').read_text('utf8')
  results=[]
  for i in range(1,28):
   k=f'T{i:02}'
   s=(D/(k+'.txt')).read_text('utf8')
   def rows(table):
    return {line.split(' ',2)[1]:ast.literal_eval(line.split(' ',2)[2]) for line in s.splitlines() if line.startswith(table+' ')}
   def lines(prefix):
    return [l for l in s.splitlines() if l.startswith(prefix)]
   page=' '.join(lines('200 '))
   p=next(iter(rows('plans').values()),{})
   ns=list(rows('notifications').values())
   events=list(rows('audit').values())
   ex=[e for e in events if e['event']=='EXECUTED']
   req=list(rows('confirmation_requests').values())
   reminders=[n for n in ns if n['kind']=='AVAILABILITY_REMINDER']
   if i in (1,2):
    assert p['status']=='PENDING_APPROVAL' and [(a['task_id'],a['employee_id'],a['kind']) for a in p['actions']]==[('K01','E01','REMOTE')]
   if i==2:
    assert 'qualification' in p['unresolved']['K02']
    m=catalog['M10'].format(unresolved_count=1)
    assert m in page and ns[0]['body']==m
   if i in (3,4):
    assert not p['actions'] and p['status']=='REVIEW_REQUIRED' and 'disabled True' in s
    assert ('qualification' if i==3 else 'E02: missing current AVAILABLE confirmation') in p['unresolved']['K02']
    assert any(n['recipient']=='A01' and n['body']==catalog['M11'] for n in ns)
   if i in (5,6,12):
    assert 'v1 preserved True' in s and p['version']==2 and [a['employee_id'] for a in p['actions']]==['E03','E03']
    if i==6: assert p['status']=='REVIEW_REQUIRED' and catalog['M15'] in page and 'disabled True' in s
    else: assert p['status']=='PENDING_APPROVAL'
    if i==5: assert catalog['M19'] in page and catalog['M20'] in page and 'Explicit approval' in page
    if i==12: assert catalog['M24'] in page
   if i in (7,8,18,22):
    assert p['status']=='EXECUTED' and len(ex)==1
    e=ex[0]
    assert e['actor']=='A01' and e['approval_minute']==e['execution_minute']==485 and e['version']==1 and e['plan_id']==p['id']
    assert len(e['changes'])==(1 if i==8 else 2)
    for change in e['changes']:
     for side in ('before','after'):
      assert set(change[side])==set('employee_id arrangement start end deadline'.split())
    assert all(" 'EXECUTED')] executions 1" in l for l in lines('notice attempt execution:'))
    if i in (7,8): assert catalog['M28'].format(plan_id=p['id']) in page
    if i==8: assert "('K01', 'E01', 'REMOTE'" in s and "('K02', 'E04', 'ONSITE'" in s and 'K02' in p['unresolved']
    else: assert "('K03', 'E02', 'ONSITE'" in s and "('K04', 'E03', 'ONSITE'" in s
    changes=[n for n in ns if n['kind']=='TASK_CHANGE']
    assert sorted(n['recipient'] for n in changes)==(['E01'] if i==8 else ['E02','E03','E05','E06'])
    for n in changes:
     desc={'E01':'assigned to you for remote work from 09:00 to 11:00, due 11:00','E02':'assigned to you for onsite work from 09:00 to 11:00, due 11:00','E03':'assigned to you for onsite work from 12:00 to 14:00, due 14:00'}.get(n['recipient'],'your assignment ended')
     assert n['body']==catalog['M33'].format(task_id=n['payload']['task_id'],approved_change=desc)
    if i in (18,22):
     assert "'notifications_state': 'RETRY'" in s and e['notifications_state']=='COMPLETE'
     assert sum(n['body']==catalog['M35'].format(plan_id='P01') for n in ns)==1
     assert len(lines('notice attempt execution:P01:1:K03:E02'))==2
   if i==9:
    assert 'confirmation blocked True' in s and 'confirmation returned' in s and len(ex)==1
    assert "status='REVIEW_REQUIRED'" in extra and 'E02: confirmed UNAVAILABLE' in extra and 'APPROVAL_INVALIDATED' in extra
   if i in (10,23):
    assert p['status']=='EXECUTION_FAILED' and not ex and "'approval_invalidated': True" in s
    assert [n['body'] for n in ns]==[catalog['M29']]
   if i==11: assert catalog['M21'] in page and p['status']=='PENDING_APPROVAL'
   if i in (13,24):
    assert 'incoming to your team' in page and not any(x in page+lines('leader ')[0] for x in ('K04','E06','Finance','Service review'))
    assert all(a+' 403' in s for a in ('generate','modify','approve','reject','regenerate')) and 'service denied' in s
    if i==13: assert 'K01' in page
   if i not in (7,8,9,18,22): assert 'identical True' in s and not ex
   if i in (14,16,20,26,27):
    assert len(reminders)==1 and reminders[0]['recipient']=='E01'
    assert sum(n['kind']=='AVAILABILITY_MISSING' and n['recipient']=='A01' for n in ns)==1
    assert any(e['event']=='IMPACT_ANALYZED' for e in events)
    assert "'E01': 'UNKNOWN'" in s
   if i in (15,21):
    for user in (['E01','A01'] if i==15 else ['E01']):
     assert "'state': 'UNREAD'" in lines('0 '+user)[0] and "'state': 'READ'" in lines('1 '+user)[0]
    if i==21: assert len(lines('other [] 404'))==2
   if i==16: assert len(lines('restart '))==2
   if i in (17,20,27):
    assert lines('restart ') and req[0]['state']=='CANCELLED_SHIFT_END'
    if i==17: assert not reminders
    if i!=27: assert len(req)==2 and req[1]['due_at_utc']=='2027-01-15T06:30:00Z'
   if i==20: assert "'requests': 0" in lines('cycle ')[0] and "'requests': 1" in lines('cycle ')[1] and "'reminders': 1" in lines('cycle ')[2]
   if i==19:
    assert [x.split()[-1] for x in lines('cycle ')]==['AVAILABLE','UNKNOWN','UNKNOWN']
    assert rows('availability_confirmations')['E01']['state']=='EXPIRED'
   if i==25:
    req.sort(key=lambda row:row['created_at_utc'])
    assert len(req)==2 and req[0]['id']!=req[1]['id']
    assert req[0]['state']=='CONFIRMED' and req[1]['state']=='REMINDER_SENT'
    assert req[1]['created_at_utc']=='2027-01-14T07:05:00Z' and req[1]['due_at_utc']=='2027-01-14T07:35:00Z'
    assert rows('availability_confirmations')['E01']['state']=='EXPIRED'
    assert len(lines('restart '))==2 and s.split('restart ')[-1].splitlines()[1].endswith('UNKNOWN')
    assert len(reminders)==1 and reminders[0]['body']==catalog['M4'] and reminders[0]['recipient']=='E01'
    missing,=[n for n in ns if n['kind']=='AVAILABILITY_MISSING']
    assert missing['recipient']=='A01' and missing['body']==catalog['M7'].format(employee_name='Lina')
    for n in (missing,reminders[0]):
     assert n['created_at_utc']=='2027-01-14T07:35:00Z' and n['payload']['request_id']==req[1]['id']
    analyzed,=[ev for ev in events if ev['event']=='IMPACT_ANALYZED']
    assert analyzed['minute']==575 and analyzed['request_id']==req[1]['id'] and 'K01' in analyzed['impacts']
   if i==26: assert "'state': 'PENDING'" in lines('Injected transient')[0]
   old=re.search('class="([A-Z]+)" href="#'+k+'"',baseline)[1]
   ac=next(l.split('|')[2].strip() for l in spec.splitlines() if l.startswith('| '+k+' |'))
   result='PASS'
   results.append(f'| [{k}]({k}.txt) | {ac} | {old} | {result} |')
   print(k,old,result)
  print('Exact catalog checks passed for M4 M7 M10 M11 M15 M19 M20 M21 M24 M28 M29 M33 M35')
  (D/'cases.md').write_text('| Case | Criteria | Baseline | Replay |\n|---|---|---|---|\n'+'\n'.join(results),'utf8')
