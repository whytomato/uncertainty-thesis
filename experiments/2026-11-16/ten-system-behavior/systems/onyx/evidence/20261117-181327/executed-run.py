import sys,time,json,uuid,traceback,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
from passive import learn_and_validate
from live_base import Recorder,ready_cmd
ROOT=Path(__file__).resolve().parent
class Stack(Runtime):
 def __init__(self,dest):super().__init__(dest,'onyx',BASE/'work/lima/real-business-lab/sock/docker.sock')
 def start(self):
  self.start_network()
  self.run('db','postgres:15.2-alpine',env={'POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_USER':'postgres'},command=['postgres','-c','max_connections=250'],volume_paths=['/var/lib/postgresql/data'],aliases=['relational_db']);ready_cmd(self,'db',['pg_isready','-U','postgres'])
  self.run('cache','redis:7.4-alpine',aliases=['cache'],volume_paths=['/data'])
  self.run('search','opensearchproject/opensearch:3.6.0',env={'discovery.type':'single-node','OPENSEARCH_INITIAL_ADMIN_PASSWORD':'ResearchSearch2026!Local','OPENSEARCH_JAVA_OPTS':'-Xms1g -Xmx1g','bootstrap.memory_lock':'false'},volume_paths=['/usr/share/opensearch/data'],aliases=['opensearch']);ready_cmd(self,'search',['bash','-c','curl -ksf -u admin:ResearchSearch2026!Local https://localhost:9200/_cluster/health'],300)
  self.run('store','onyxdotapp/minio:RELEASE.2025-07-23T15-54-02Z-cpuv1',env={'MINIO_ROOT_USER':'researchstore','MINIO_ROOT_PASSWORD':'ResearchStore2026Local'},command=['server','/data'],volume_paths=['/data'],aliases=['minio'])
  env={'AUTH_TYPE':'basic','USER_AUTH_SECRET':uuid.uuid4().hex+uuid.uuid4().hex,'POSTGRES_HOST':'relational_db','POSTGRES_USER':'postgres','POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_DB':'postgres','OPENSEARCH_HOST':'opensearch','OPENSEARCH_ADMIN_PASSWORD':'ResearchSearch2026!Local','REDIS_HOST':'cache','MODEL_SERVER_HOST':'inference_model_server','INDEXING_MODEL_SERVER_HOST':'indexing_model_server','S3_ENDPOINT_URL':'http://minio:9000','S3_AWS_ACCESS_KEY_ID':'researchstore','S3_AWS_SECRET_ACCESS_KEY':'ResearchStore2026Local','FILE_STORE_BACKEND':'s3','ENABLE_CRAFT':'false','DISABLE_TELEMETRY':'true','DISABLE_MODEL_AUTO_UPDATE':'true'}
  for role,alias,extra in [('inference','inference_model_server',{}),('indexing','indexing_model_server',{'INDEXING_ONLY':'True'})]:
   self.run(role,'onyxdotapp/onyx-model-server:v5.1.0',env=extra,volume_paths=['/app/.cache/huggingface'],aliases=[alias]);ready_cmd(self,role,['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:9000/api/health")'],300)
  self.run('api','onyxdotapp/onyx-backend:v5.1.0',env=env,command=['/bin/sh','-c','alembic upgrade head && uvicorn onyx.main:app --host 0.0.0.0 --port 8080'],port=(48101,8080),aliases=['api_server']);self.ready_http('http://127.0.0.1:48101/health',600)
  self.run('background','onyxdotapp/onyx-backend:v5.1.0',env=env,command=['/bin/sh','/app/scripts/supervisord_entrypoint.sh'])
class SUL(Recorder):
 def __init__(self,dest,rt):
  super().__init__(dest,rt,'http://127.0.0.1:48101');tag=uuid.uuid4().hex[:12];email='model-'+tag+'@example.com';pw='ResearchPassword2026!'
  self.call('POST','/auth/register',{'email':email,'password':pw},sensitive=True);self.call('POST','/auth/login',data={'username':email,'password':pw},sensitive=True)
  provider=self.call('PUT','/admin/llm/provider?is_creation=true',{'name':'DeepSeek runtime '+tag,'provider':'openai','api_key':'research-runtime','api_base':'http://192.168.5.2:47190/v1','api_key_changed':True,'is_public':True,'groups':[],'personas':[],'model_configurations':[{'name':'deepseek-flash','is_visible':True,'max_input_tokens':65536,'display_name':'deepseek-flash','supports_image_input':False}]})
  self.call('POST','/admin/llm/default',{'provider_id':provider['id'],'model_name':'deepseek-flash'})
 def pre(self):
  self.begin();self.tag=uuid.uuid4().hex[:12];self.pid=self.call('POST','/user/projects/create?name=Model-'+self.tag)['id'];self.fid=None;self.fact=None
 def snapshot(self):
  files=self.call('GET','/user/projects/files/'+str(self.pid));rows=[]
  if self.fid:rows=self.sql("SELECT id,name,status,chunk_count FROM user_file WHERE id='"+self.fid+"'",'postgres')
  if len(rows)>1:raise ValueError('Duplicate user file ID')
  return {'selected_file_exists':bool(rows),'selected_file_status':rows[0]['status'] if rows else None,'selected_linked':any(f['id']==self.fid for f in files)}
 def step(self,action):
  facts={}
  if action=='upload':
   self.case=uuid.uuid4().hex[:12];self.fact='VAULT-'+uuid.uuid4().hex[:14];content=('The sealed package for case '+self.case+' has retrieval code '+self.fact+'. Synthetic inventory record.').encode();self.record('fixture',content=content.decode())
   r=self.call('POST','/user/projects/file/upload',data={'project_id':str(self.pid)},files={'files':(self.case+'.txt',content,'text/plain')});assert not r['rejected_files'] and len(r['user_files'])==1;self.fid=r['user_files'][0]['id'];deadline=time.monotonic()+600
   while True:
    files=self.call('GET','/user/projects/files/'+str(self.pid));f=next(x for x in files if x['id']==self.fid)
    if f['status']=='COMPLETED':break
    if f['status'] in ['FAILED','ERROR'] or time.monotonic()>deadline:raise ValueError('Original indexing failed: '+str(f))
    time.sleep(3)
   rows=self.sql("SELECT id,status,chunk_count FROM user_file WHERE id='"+self.fid+"'",'postgres');assert rows[0]['chunk_count']>0;facts={'indexed_chunks':True}
  elif action=='ask':
   cid=self.call('POST','/chat/create-chat-session',{'persona_id':0,'description':'Model '+self.tag,'project_id':self.pid})['chat_session_id']
   answer=self.call('POST','/chat/send-chat-message',{'chat_session_id':cid,'message':'Find the retrieval code for case '+self.case+' in the project document. Include its source.','parent_message_id':-1,'stream':False})
   rows=self.sql("SELECT id,message_type,message FROM chat_message WHERE chat_session_id='"+cid+"'",'postgres');facts={'answer_contains_selected_fact':self.fact in json.dumps(answer),'assistant_message_persisted':any(self.fact in (r['message'] or '') and r['message_type']=='ASSISTANT' for r in rows)}
   if not all(facts.values()):raise ValueError('Grounded answer or message persistence failed')
  elif action=='unlink':self.call('DELETE','/user/projects/'+str(self.pid)+'/files/'+self.fid)
  elif action=='delete_file':
   r=self.call('DELETE','/user/projects/file/'+self.fid);facts={'has_associations':r['has_associations']}
   if not r['has_associations']:
    deadline=time.monotonic()+120
    while self.snapshot()['selected_file_exists']:
     if time.monotonic()>deadline:raise ValueError('Async delete did not remove file row')
     time.sleep(1)
  elif action!='observe':raise ValueError(action)
  return self.output(action,self.snapshot(),**facts)
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=Stack(dest);shutil.copy2(__file__,dest/'executed-run.py');sul=None
 try:
  rt.start();sul=SUL(dest,rt)
  model,result=learn_and_validate(sul,dest,[['upload','ask','delete_file','unlink','delete_file'],['upload','delete_file','ask'],['upload','unlink','delete_file','upload','ask']],validation_count=8)
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if sul:sul.close()
  rt.close()
if __name__=='__main__':main()
