import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
with Lab('vikunja',46901) as l:
 volume=l.volume('db')
 init=l.run('storage-init','python:3.13-alpine',volumes={volume:{'bind':'/db','mode':'rw'}},command=['python','-c','import os;os.chown("/db",1000,1000)']);assert init.wait()['StatusCode']==0
 app=l.run('app','vikunja/vikunja:2.8.0',env={'VIKUNJA_DATABASE_TYPE':'sqlite','VIKUNJA_DATABASE_PATH':'/db/vikunja.db','VIKUNJA_FILES_BASEPATH':'/db/files','VIKUNJA_SERVICE_PUBLICURL':l.base,'VIKUNJA_SERVICE_JWTSECRET':secrets.token_hex(32),'VIKUNJA_MAILER_ENABLED':'false'},volumes={volume:{'bind':'/db','mode':'rw'}},port=3456)
 l.ready('/api/v1/info')
 pw=secrets.token_urlsafe(24);s,r=l.http('POST','/api/v1/register',{'username':'coverage','email':'coverage@example.invalid','password':pw});assert s==200,(s,r)
 s,r=l.http('POST','/api/v1/login',{'username':'coverage','password':pw});assert s==200,(s,r);l.session.headers['Authorization']='Bearer '+r['token']
 l.verified('register_and_login',limit='credentials redacted, no database acceptance claimed for auth')
 queries={'projects':'select id,title,owner_id from projects order by id','tasks':'select id,title,project_id,done from tasks order by id','labels':'select id,title from labels order by id','label_tasks':'select id,task_id,label_id from label_tasks order by id','task_comments':'select id,task_id,comment from task_comments order by id'}
 def snap(label):return l.snapshot(label,l.sql(volume,'vikunja.db',queries))
 b=snap('project_before');s,r=l.http('PUT','/api/v1/projects',{'title':'Coverage project'});assert s==201,(s,r);pid=r['id'];a=snap('project_after');assert len(a['projects'])==len(b['projects'])+1
 l.verified('create_project','project_before','project_after')
 s,r=l.http('PUT',f'/api/v1/projects/{pid}/tasks',{'title':'Inspect pump'});assert s==201,(s,r);tid=r['id'];a=snap('task_after');assert any(x['id']==tid and x['project_id']==pid for x in a['tasks'])
 l.verified('create_task','project_after','task_after')
 s,r=l.http('PUT','/api/v1/labels',{'title':'recovery','hex_color':'0066cc'});assert s==201,(s,r);lid=r['id']
 s,r=l.http('PUT',f'/api/v1/tasks/{tid}/labels',{'label_id':lid});assert s==201,(s,r)
 s,r=l.http('PUT',f'/api/v1/tasks/{tid}/comments',{'comment':'Independent state witness'});assert s==201,(s,r)
 a=snap('relations_after');assert any(x['task_id']==tid and x['label_id']==lid for x in a['label_tasks']) and any(x['task_id']==tid for x in a['task_comments'])
 l.verified('label_and_comment_relations','task_after','relations_after')
 s,r=l.http('PUT',f'/api/v1/projects/{pid}/tasks',{'title':''});assert s==400,(s,r);assert snap('invalid_after')==a
 l.verified('invalid_task_no_state_change','relations_after','invalid_after')
 lock=l.lock(volume,'vikunja.db')
 try:
  s,r=l.http('PUT',f'/api/v1/projects/{pid}/tasks',{'title':'Recovery task'});assert s==500,(s,r);assert snap('locked_after')==a
 finally:l.unlock(lock)
 l.verified('database_locked_no_partial_task','invalid_after','locked_after')
 s,r=l.http('PUT',f'/api/v1/projects/{pid}/tasks',{'title':'Recovery task'});assert s==201,(s,r)
 a=snap('recovered_after');assert sum(x['title']=='Recovery task' for x in a['tasks'])==1
 l.verified('database_lock_recovery','locked_after','recovered_after')
 s,r=l.http('POST',f'/api/v1/tasks/{tid}',{'title':'Inspect pump','done':True});assert s==200,(s,r)
 a=snap('done_after');assert next(x for x in a['tasks'] if x['id']==tid)['done']==1
 l.verified('complete_task','recovered_after','done_after')
 app.restart(timeout=15);l.ready('/api/v1/info');s,r=l.http('GET',f'/api/v1/tasks/{tid}');assert s==200 and r['done'] is True and r['labels'][0]['id']==lid,(s,r)
 assert snap('restart_after')==a;l.verified('restart_persistence','done_after','restart_after')
 l.success(__file__,database='SQLite WAL; original 5000ms busy timeout',business='project/task/label/comment',external_dependencies='none required for tested business; SMTP disabled')
