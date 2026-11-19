"""Native Onyx RAG, PostgreSQL state, and failure/recovery; requires deployed real services."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('onyx',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:47101';tag=uuid.uuid4().hex[:12]
def call(method,path,body=None,expected=(200,),**kw):
 s,r=e.http(method,base+path,body,**kw);assert s in expected,(path,s,r);return r
try:
 email='research-'+tag+'@example.com';pw='ResearchPassword2026!'
 before=e.sql('SELECT count(*) AS n FROM "user"',label='users before')
 user=call('POST','/auth/register',{'email':email,'password':pw},expected=(200,201),sensitive=True)
 call('POST','/auth/login',data={'username':email,'password':pw},expected=(200,204),sensitive=True)
 me=call('GET','/me');after=e.sql('SELECT id,email,is_active FROM "user" WHERE email=\''+email+'\'',label='created account')
 assert len(after)==1 and after[0]['is_active'];e.verified('account_persistence',before=before,after=after)
 provider=call('PUT','/admin/llm/provider?is_creation=true',{'name':'DeepSeek runtime '+tag,'provider':'openai','api_key':'research-runtime','api_base':'http://192.168.5.2:47190/v1','api_key_changed':True,'is_public':True,'groups':[],'personas':[],'model_configurations':[{'name':'deepseek-flash','is_visible':True,'max_input_tokens':65536,'display_name':'deepseek-flash','supports_image_input':False}]})
 call('POST','/admin/llm/default',{'provider_id':provider['id'],'model_name':'deepseek-flash'})
 before=e.sql('SELECT id,name FROM user_project',label='projects before')
 project=call('POST','/user/projects/create?name=Research-'+tag)
 pid=project['id'];rows=e.sql('SELECT id,name FROM user_project WHERE id='+str(pid),label='project after');assert len(rows)==1
 e.verified('project_database_write',before=before,after=rows)
 fact='VAULT-'+uuid.uuid4().hex[:14];content=('Research inventory audit.\nThe sealed package for research case '+tag+' has retrieval code '+fact+'.\nThis code is synthetic test data.\n').encode()
 before=e.sql('SELECT id,name,status,chunk_count FROM user_file',label='files before')
 upload=call('POST','/user/projects/file/upload',data={'project_id':str(pid)},files={'files':('research-'+tag+'.txt',content,'text/plain')})
 assert not upload['rejected_files'] and len(upload['user_files'])==1;fid=upload['user_files'][0]['id']
 deadline=time.time()+600
 while time.time()<deadline:
  files=call('GET','/user/projects/files/'+str(pid));f=next(x for x in files if x['id']==fid)
  if f['status']=='COMPLETED':break
  if f['status'] in ['FAILED','ERROR']:raise AssertionError(f)
  time.sleep(5)
 assert f['status']=='COMPLETED' and f['chunk_count']>0,f
 rows=e.sql("SELECT id,name,status,chunk_count FROM user_file WHERE id='"+fid+"'",label='file indexed');assert rows[0]['chunk_count']>0
 search=d.role('search').exec_run(['curl','-ksf','-u','admin:ResearchSearch2026!Local','https://localhost:9200/_cat/indices?format=json']).output.decode();e.record('state_snapshot',service='opensearch',indices=json.loads(search))
 e.verified('document_real_embedding_and_index',before=before,after=rows,file_id=fid)
 chat=call('POST','/chat/create-chat-session',{'persona_id':0,'description':'Research '+tag,'project_id':pid});cid=chat['chat_session_id']
 before=e.sql("SELECT id,message_type,message FROM chat_message WHERE chat_session_id='"+cid+"'",label='messages before')
 answer=call('POST','/chat/send-chat-message',{'chat_session_id':cid,'message':'Find the retrieval code for research case '+tag+' in the project document. Include its source.','parent_message_id':-1,'stream':False},timeout=240)
 assert fact in json.dumps(answer),answer
 rows=e.sql("SELECT id,message_type,message FROM chat_message WHERE chat_session_id='"+cid+"'",label='messages after');assert any(fact in (r.get('message') or '') and r['message_type']=='ASSISTANT' for r in rows),rows
 e.verified('rag_answer_and_persisted_message',before=before,after=rows,expected_fact=fact,chat_session_id=cid)
 # Write during DB outage must not become a hidden success; restore in finally.
 bad='Fault-'+tag;e.record('fault_injection',service='postgres',action='stop');d.role('db').stop(timeout=10)
 try:
  try:s,body=e.http('POST',base+'/user/projects/create?name='+bad,timeout=50);assert s>=400,(s,body)
  except requests.RequestException:pass
 finally:d.role('db').start();d.ready('db',['pg_isready','-U','postgres']);e.record('recovery',service='postgres',action='start')
 phantom=e.sql("SELECT id,name FROM user_project WHERE name='"+bad+"'",label='failed write did not persist');assert phantom==[],phantom
 p2=call('POST','/user/projects/create?name=Recovered-'+tag);rr=e.sql('SELECT id,name FROM user_project WHERE id='+str(p2['id']),label='recovered write');assert len(rr)==1
 e.verified('database_outage_write_and_recovery',phantom=phantom,after=rr)
 e.record('restart',service='api');d.role('api').restart(timeout=20);d.ready('api',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:8080/health")'],timeout=300)
 projects=call('GET','/user/projects');assert any(p['id']==pid for p in projects);rows=e.sql("SELECT id,message_type,message FROM chat_message WHERE chat_session_id='"+cid+"'",label='messages after restart');assert any(fact in (r.get('message') or '') for r in rows)
 e.verified('restart_preserves_project_and_chat',project_id=pid,messages=rows)
 e.finish(real_embeddings=True,real_deepseek=True,project_id=pid)
except BaseException:
 (e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
