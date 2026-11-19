import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
with Lab('kanboard',46905) as l:
 volume=l.volume('data');token=secrets.token_urlsafe(32)
 app=l.run('app','kanboard/kanboard:v1.2.57',env={'API_AUTHENTICATION_TOKEN':token},volumes={volume:{'bind':'/var/www/app/data','mode':'rw'}},port=80)
 l.session.auth=('jsonrpc',token);l.ready('/healthcheck.php')
 seq=0
 def rpc(method,params):
  global seq
  seq+=1;return l.http('POST','/jsonrpc.php',{'jsonrpc':'2.0','id':seq,'method':method,'params':params})
 s,r=rpc('getAllProjects',{});assert s==200 and isinstance(r['result'],list),(s,r);l.verified('authenticated_project_list')
 queries={'project':'select id,name,is_active from projects order by id','columns':'select id,title,project_id,position from columns order by id','task':'select id,title,project_id,column_id,is_active from tasks order by id','subtask':'select id,task_id,title,status from subtasks order by id','comment':'select id,task_id,comment from comments order by id'}
 def snap(label):return l.snapshot(label,l.sql(volume,'db.sqlite',queries))
 b=snap('project_before');s,r=rpc('createProject',{'name':'Coverage project'});assert s==200 and type(r['result']) is int and r['result']>0,(s,r);pid=r['result'];a=snap('project_after');assert len(a['project'])==len(b['project'])+1 and len(a['columns'])>=4;l.verified('create_project_and_columns','project_before','project_after')
 s,r=rpc('createTask',{'title':'Inspect pump','project_id':pid});assert s==200 and type(r['result']) is int and r['result']>0,(s,r);tid=r['result'];a=snap('task_after');assert len(a['task'])==1;l.verified('create_task','project_after','task_after')
 s,r=rpc('createSubtask',{'task_id':tid,'title':'Disconnect power'});assert s==200 and r['result']>0,(s,r)
 s,r=rpc('createComment',{'task_id':tid,'user_id':1,'content':'Independent witness'});assert s==200 and r['result']>0,(s,r);a=snap('children_after');assert len(a['subtask'])==1 and len(a['comment'])==1;l.verified('create_subtask_and_comment','task_after','children_after')
 s,r=rpc('createTask',{'title':'','project_id':pid});assert s==200 and r['result'] is False,(s,r);assert snap('invalid_after')==a;l.verified('invalid_task_rpc_false_no_write','children_after','invalid_after',note='HTTP 200 with result=false is business failure')
 lock=l.lock(volume,'db.sqlite')
 try:
  s,r=rpc('createTask',{'title':'Recovered task','project_id':pid});assert isinstance(r,dict) and (r.get('error') or r.get('result') is False),(s,r);assert snap('locked_after')==a
 finally:l.unlock(lock)
 l.verified('database_write_lock_failure','invalid_after','locked_after')
 s,r=rpc('createTask',{'title':'Recovered task','project_id':pid});assert s==200 and type(r['result']) is int and r['result']>0,(s,r);a=snap('recovery_after');assert sum(t['title']=='Recovered task' for t in a['task'])==1;l.verified('database_write_lock_recovery','locked_after','recovery_after')
 s,r=rpc('closeTask',{'task_id':tid});assert s==200 and r['result'] is True,(s,r);a=snap('closed_after');assert next(t for t in a['task'] if t['id']==tid)['is_active']==0;l.verified('close_task','recovery_after','closed_after')
 app.restart(timeout=15);l.ready('/healthcheck.php');s,r=rpc('getTask',{'task_id':tid});assert s==200 and str(r['result']['is_active'])=='0',(s,r);assert snap('restart_after')==a;l.verified('restart_persistence','closed_after','restart_after')
 l.success(__file__,database='SQLite via original PHP PDO',business='project/column/task/subtask/comment',protocol='JSON-RPC over HTTP; method count separate from route count')
