import sys,time,json,uuid,traceback,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
from passive import learn_and_validate
from live_base import Recorder,ready_cmd
ROOT=Path(__file__).resolve().parent
class Stack(Runtime):
 def __init__(self,dest):super().__init__(dest,'weknora',BASE/'work/lima/real-business-lab/sock/docker.sock')
 def start(self):
  self.start_network()
  self.run('db','paradedb/paradedb:v0.25.11-pg17',env={'POSTGRES_USER':'postgres','POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_DB':'weknora'},aliases=['postgres'],volume_paths=['/var/lib/postgresql/data']);ready_cmd(self,'db',['pg_isready','-U','postgres','-d','weknora'])
  self.run('cache','redis:7.0-alpine',command=['redis-server','--appendonly','yes','--requirepass','ResearchCache2026Local'],aliases=['redis'],volume_paths=['/data'])
  self.run('docreader','wechatopenai/weknora-docreader:v0.9.0',env={'DOCREADER_IMAGE_OUTPUT_DIR':'/tmp/docreader','LOG_LEVEL':'info'},aliases=['docreader'],volume_paths=['/tmp/docreader'])
  env={'GIN_MODE':'release','LOG_LEVEL':'info','DB_DRIVER':'postgres','DB_HOST':'postgres','DB_PORT':'5432','DB_USER':'postgres','DB_PASSWORD':'ResearchDb2026Local','DB_NAME':'weknora','RETRIEVE_DRIVER':'postgres','REDIS_ADDR':'redis:6379','REDIS_PASSWORD':'ResearchCache2026Local','REDIS_DB':'0','STORAGE_TYPE':'local','LOCAL_STORAGE_BASE_DIR':'/data/files','DOCREADER_ADDR':'docreader:50051','DOCREADER_TRANSPORT':'grpc','JWT_SECRET':'SyntheticResearchAuth2026NotAProductionSecret','OLLAMA_BASE_URL':'http://192.168.5.2:47191','SSRF_WHITELIST':'192.168.5.2','AUTO_MIGRATE':'true','WEKNORA_SANDBOX_DOCKER_ENABLED':'false','LLM_DEBUG_LOG':'false'}
  self.run('api','wechatopenai/weknora-app:v0.9.0',env=env,aliases=['app'],port=(48201,8080),volume_paths=['/data/files','/tmp/docreader']);self.ready_http('http://127.0.0.1:48201/health',300)
class SUL(Recorder):
 def __init__(self,dest,rt):super().__init__(dest,rt,'http://127.0.0.1:48201/api/v1')
 def api(self,method,path,body=None,**kw):
  r=self.call(method,path,body,**kw)
  return r['data'] if isinstance(r,dict) and 'data' in r else r
 def pre(self):
  self.begin();self.http.headers.pop('Authorization',None);self.tag=uuid.uuid4().hex[:12];email='model-'+self.tag+'@example.com';pw='ResearchPassword2026!'
  self.api('POST','/auth/register',{'username':'model-'+self.tag,'email':email,'password':pw},sensitive=True)
  login=self.api('POST','/auth/login',{'email':email,'password':pw},sensitive=True);self.http.headers['Authorization']='Bearer '+login['token']
  self.chat=self.api('POST','/models',{'name':'deepseek-flash','display_name':'chat','type':'KnowledgeQA','source':'remote','parameters':{'base_url':'http://192.168.5.2:47190/v1','api_key':'research-runtime','provider':'openai','interface_type':'openai'}})['id']
  embed=self.api('POST','/models',{'name':'nomic-embed-text','display_name':'embedding','type':'Embedding','source':'local','parameters':{'base_url':'http://192.168.5.2:47191','embedding_parameters':{'dimension':768}}})
  self.kid=self.api('POST','/knowledge-bases',{'name':'Research '+self.tag,'type':'document','embedding_model_id':embed['id'],'summary_model_id':self.chat,'chunking_config':{'chunk_size':512,'chunk_overlap':50}})['id'];self.fid=None;self.fact=None
 def snapshot(self):
  rows=self.sql("SELECT id,parse_status FROM knowledges WHERE knowledge_base_id='"+self.kid+"' AND deleted_at IS NULL",'weknora')
  chosen=[r for r in rows if r['id']==self.fid]
  if len(chosen)>1:raise ValueError('Duplicate document ID')
  return {'documents':str(len(rows)) if len(rows)<2 else '2+','selected_document_exists':bool(chosen),'parse_status':chosen[0]['parse_status'] if chosen else None}
 def step(self,action):
  facts={}
  if action=='upload':
   self.fact='VAULT-'+uuid.uuid4().hex[:14];self.case=uuid.uuid4().hex[:12];content=('Research inventory audit. The sealed package for case '+self.case+' has retrieval code '+self.fact+'. This is synthetic data.').encode()
   self.record('fixture',filename=self.case+'.txt',content=content.decode());self.fid=self.api('POST','/knowledge-bases/'+self.kid+'/knowledge/file',files={'file':(self.case+'.txt',content,'text/plain')})['id'];deadline=time.monotonic()+480
   while True:
    r=self.api('GET','/knowledge/'+self.fid)
    if r['parse_status']=='completed':break
    if r['parse_status']=='failed' or time.monotonic()>deadline:raise ValueError('Document parsing failed or timed out: '+str(r))
    time.sleep(2)
   chunks=self.sql("SELECT id,knowledge_id,content FROM chunks WHERE knowledge_id='"+self.fid+"'",'weknora');assert any(self.fact in r['content'] for r in chunks)
   facts={'persisted_fact_in_chunks':True}
  elif action=='retrieve':
   result=self.api('POST','/knowledge-search',{'query':'What is the retrieval code for case '+self.case+'?','knowledge_base_ids':[self.kid],'disable_keywords_match':True,'match_count':5});facts={'retrieved_selected_fact':self.fact in json.dumps(result)}
   if not all(facts.values()):raise ValueError('Vector retrieval missed uploaded fact')
  elif action=='ask':
   sid=self.api('POST','/sessions',{'title':'Model '+self.tag})['id']
   answer=self.api('POST','/knowledge-chat/'+sid,{'query':'What is the retrieval code for case '+self.case+'? Cite the source document.','knowledge_base_ids':[self.kid],'summary_model_id':self.chat,'disable_title':True,'reasoning_effort':'low'})
   rows=self.sql("SELECT id,role,content FROM messages WHERE session_id='"+sid+"'",'weknora')
   facts={'answer_contains_selected_fact':self.fact in str(answer),'assistant_message_persisted':any(r['role']=='assistant' and self.fact in (r['content'] or '') for r in rows)}
   if not all(facts.values()):raise ValueError('Grounded answer or persisted message missing')
  elif action=='delete_document':
   self.api('DELETE','/knowledge/'+self.fid)
   deadline=time.monotonic()+30
   while self.snapshot()['selected_document_exists']:
    if time.monotonic()>deadline:raise ValueError('Deleted document remains visible in database')
    time.sleep(.3)
  elif action!='observe':raise ValueError(action)
  return self.output(action,self.snapshot(),**facts)
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=Stack(dest);shutil.copy2(__file__,dest/'executed-run.py');sul=None
 try:
  rt.start();sul=SUL(dest,rt)
  model,result=learn_and_validate(sul,dest,[['upload','retrieve','ask','delete_document'],['upload','ask','retrieve'],['upload','delete_document','upload','retrieve','ask'],['upload','retrieve','retrieve']],validation_count=8)
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if sul:sul.close()
  rt.close()
if __name__=='__main__':main()
