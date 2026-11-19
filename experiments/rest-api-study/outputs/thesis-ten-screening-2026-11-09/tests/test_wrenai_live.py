"""Real WrenAI GraphQL->model/engine->PostgreSQL, SQLite persistence, outage recovery."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('wrenai',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:47302/api/graphql'
def gql(query,variables=None,allow_error=False):
 status,body=e.http('POST',base,{'query':query,'variables':variables or {}},timeout=180)
 assert status==200,(status,body)
 if not allow_error:assert not body.get('errors'),body
 return body

def sqlite(query,label):
 code="const db=require('better-sqlite3')('/app/data/db.sqlite3',{readonly:true});console.log(JSON.stringify(db.prepare(process.argv[1]).all()));db.close()"
 r=d.role('web').exec_run(['node','-e',code,query]);assert r.exit_code==0,r.output.decode();rows=json.loads(r.output);e.record('database_read',database='SQLite /app/data/db.sqlite3',query=query,rows=rows,label=label);return rows

def ask(question):
 task=gql('mutation($d:AskingTaskInput!){createAskingTask(data:$d){id}}',{'d':{'question':question}})['data']['createAskingTask']['id'];deadline=time.time()+240
 while time.time()<deadline:
  result=gql('query($id:String!){askingTask(taskId:$id){status candidates{sql type} error{code message} retrievedTables queryId}}',{'id':task})['data']['askingTask']
  if result and result['status'] in ['FINISHED','FAILED','STOPPED']:break
  time.sleep(3)
 assert result['status']=='FINISHED' and result['candidates'],result
 return task,result['candidates'][0]['sql'],result
try:
 before=sqlite('SELECT id FROM project','projects before')
 if not before:
  gql('mutation($d:DataSourceInput!){saveDataSource(data:$d){type}}',{'d':{'type':'POSTGRES','properties':{'displayName':'Research orders','host':'business-db','port':5432,'database':'research','user':'postgres','password':'ResearchDb2026Local','ssl':False}}})
 after=sqlite('SELECT id,type FROM project','project after');assert after;e.verified('datasource_persisted_in_sqlite',before=before,after=after,created_this_attempt=not bool(before))
 before=sqlite('SELECT id FROM model','models before')
 if not before:
  gql('mutation($d:SaveTablesInput!){saveTables(data:$d)}',{'d':{'tables':['public.orders']}})
 else:gql('mutation{deploy(force:true)}')
 after=sqlite('SELECT id FROM model','models after');assert after;e.verified('semantic_model_persisted',before=before,after=after,created_this_attempt=not bool(before))
 task,sql,result=ask('What is the total amount of paid orders? Exclude cancelled orders.')
 data=gql('mutation($d:PreviewSQLDataInput){previewSql(data:$d)}',{'d':{'sql':sql,'limit':10,'dryRun':False}})['data']['previewSql']
 assert '200.75' in json.dumps(data),data
 truth=e.sql("SELECT sum(amount) AS total FROM orders WHERE status='paid'",db='research',label='independent business SQL oracle');assert str(truth[0]['total'])=='200.75'
 e.verified('real_text_to_sql_and_execution',generated_sql=sql,application_result=data,independent_database_result=truth,model_result=result)
 before=sqlite('SELECT id FROM thread','thread before');thread=gql('mutation($d:CreateThreadInput!){createThread(data:$d){id}}',{'d':{'question':'What is the total amount of paid orders?','sql':sql,'taskId':task}})['data']['createThread'];after=sqlite('SELECT id FROM thread','thread after');assert len(after)==len(before)+1
 messages=sqlite('SELECT id,thread_id FROM thread_response','persisted thread response');assert any(r['thread_id']==thread['id'] for r in messages)
 e.verified('question_thread_persistence',before=before,after=after,responses=messages)
 e.record('fault_injection',service='business-postgres',action='stop');d.role('db').stop(timeout=10)
 try:
  failed=gql('mutation($d:PreviewSQLDataInput){previewSql(data:$d)}',{'d':{'sql':sql,'limit':10,'dryRun':False}},allow_error=True);assert failed.get('errors'),failed
 finally:d.role('db').start();d.ready('db',['pg_isready','-U','postgres','-d','research']);e.record('recovery',service='business-postgres',action='start')
 recovered=gql('mutation($d:PreviewSQLDataInput){previewSql(data:$d)}',{'d':{'sql':sql,'limit':10,'dryRun':False}})['data']['previewSql'];assert '200.75' in json.dumps(recovered)
 rows=e.sql('SELECT id,customer,amount,status FROM orders ORDER BY id',db='research',label='orders unchanged by failed read');assert len(rows)==3;e.verified('database_read_outage_and_recovery',after=rows,recovered_result=recovered)
 e.record('restart',service='ai');d.role('api').restart(timeout=20);deadline=time.time()+180
 while time.time()<deadline:
  try:
   if requests.get('http://127.0.0.1:47301/health',timeout=3).ok:break
  except requests.RequestException:pass
  time.sleep(2)
 status,old=e.http('GET','http://127.0.0.1:47301/v1/asks/'+task+'/result');e.record('state_snapshot',description='old in-memory task after AI restart',status=status,result=old)
 task2,sql2,result2=ask('What is the total amount of paid orders? Exclude cancelled orders.');again=gql('mutation($d:PreviewSQLDataInput){previewSql(data:$d)}',{'d':{'sql':sql2,'limit':10,'dryRun':False}})['data']['previewSql'];assert '200.75' in json.dumps(again)
 threads=sqlite('SELECT id FROM thread','thread after AI restart');assert any(r['id']==thread['id'] for r in threads);e.verified('ai_restart_retry_and_sqlite_persistence',old_task_status=status,old_task_result=old,retry_result=again,persisted_threads=threads)
 e.finish(real_embeddings=True,real_deepseek=True,generated_sql=sql)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
