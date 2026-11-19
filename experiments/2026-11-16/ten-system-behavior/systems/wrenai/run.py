import sys,time,json,uuid,traceback,shutil,hashlib
from pathlib import Path
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
from passive import learn_and_validate
from live_base import Recorder,ready_cmd
import yaml
ROOT=Path(__file__).resolve().parent
class Stack(Runtime):
 def __init__(self,dest):super().__init__(dest,'wrenai',BASE/'work/lima/real-business-lab/sock/docker.sock')
 def start(self):
  self.start_network();source=BASE/'work/thesis-ten-screening-2026-11-09/repos/wrenai'
  self.run('db','postgres:15.2-alpine',env={'POSTGRES_USER':'postgres','POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_DB':'research'},aliases=['business-db'],volume_paths=['/var/lib/postgresql/data']);ready_cmd(self,'db',['pg_isready','-U','postgres','-d','research'])
  seed="CREATE TABLE orders (id integer PRIMARY KEY, customer text NOT NULL, amount numeric(12,2) NOT NULL, status text NOT NULL); INSERT INTO orders VALUES (1,'Alice',120.50,'paid'),(2,'Bob',80.25,'paid'),(3,'Chris',99.00,'cancelled');";r=self.roles['db'].exec_run(['psql','-U','postgres','-d','research','-v','ON_ERROR_STOP=1','-c',seed]);assert r.exit_code==0;self.events.append({'dataset_setup':seed});self.save()
  v=self.c.volumes.create(self.tag+'-application-data',labels=self.labels);self.volumes.append(v.name);data=v.name
  boot=self.run('bootstrap','ghcr.io/canner/wren-bootstrap:0.1.5',env={'DATA_PATH':'/app/data'},command=['/bin/sh','/app/init.sh'],shared_volumes={data:'/app/data'});assert boot.wait(timeout=120)['StatusCode']==0
  self.run('engine','ghcr.io/canner/wren-engine:0.22.0',aliases=['wren-engine'],shared_volumes={data:'/usr/src/app/etc'})
  self.run('ibis','ghcr.io/canner/wren-engine-ibis:0.22.0',env={'WREN_ENGINE_ENDPOINT':'http://wren-engine:8080'},aliases=['ibis-server'])
  self.run('vectors','qdrant/qdrant:v1.15.0',aliases=['qdrant'],volume_paths=['/qdrant/storage'])
  docs=list(yaml.safe_load_all((source/'docker/config.example.yaml').read_text()))
  for doc in docs:
   if doc.get('type')=='llm':doc.update(api_base='http://192.168.5.2:47190/v1',api_key_name='RESEARCH_LLM_KEY',models=[{'alias':'default','model':'openai/deepseek-flash','context_window_size':65536,'kwargs':{'max_tokens':4096,'temperature':0,'json_schema_compat':True}}])
   elif doc.get('type')=='embedder':doc.update(api_base='http://192.168.5.2:47191',models=[{'alias':'default','model':'ollama/nomic-embed-text','timeout':120}])
   elif doc.get('type')=='document_store':doc.update(embedding_model_dim=768,recreate_index=False)
   elif 'settings' in doc:doc['settings'].update(langfuse_enable=False,logging_level='INFO')
  config=yaml.safe_dump_all(docs,sort_keys=False);(self.dest/'config.yaml').write_text(config)
  provider=source/'wren-ai-service/src/providers/llm/litellm.py';raw=provider.read_bytes();(self.dest/'provider-json-compat.py').write_bytes(raw)
  if b'validate_json_schema' not in raw:raise ValueError('Missing explicit schema validation in historical provider compatibility adapter')
  self.events.append({'provider_compatibility':str(provider),'sha256':hashlib.sha256(raw).hexdigest(),'scope':'Historical explicit JSON object transport plus local strict schema validation; no fabricated model response. Not pristine upstream.'});self.save()
  utils_path=source/'wren-ai-service/src/utils.py';original_utils=utils_path.read_text();start=original_utils.index('def fetch_wren_ai_docs(');end=original_utils.index('\ndef extract_braces_content',start)
  strict_parser=(ROOT/'patches/doc_index.py').read_text()
  function='''def fetch_wren_ai_docs(doc_endpoint: str, is_oss: bool) -> list[dict]:
    base = remove_trailing_slash(doc_endpoint) + ('/oss' if is_oss else '/cloud')
    response = requests.get(base + '/llms.md', timeout=10)
    response.raise_for_status()
    return parse_index(response.text, base)

'''
  patched_utils=original_utils[:start]+strict_parser+'\n'+function+original_utils[end:]
  (self.dest/'utils-original.py').write_text(original_utils);(self.dest/'utils-doc-index-compat.py').write_text(patched_utils)
  self.events.append({'docs_index_compatibility':{'original_sha256':hashlib.sha256(original_utils.encode()).hexdigest(),'patched_sha256':hashlib.sha256(patched_utils.encode()).hexdigest(),'scope':'Recognize official Markdown preamble; strictly parse every entry; no empty-list network fallback'}});self.save()
  self.run('api','ghcr.io/canner/wren-ai-service:0.29.3',env={'CONFIG_PATH':'/app/config.yaml','PYTHONUNBUFFERED':'1','RESEARCH_LLM_KEY':'research-runtime','QDRANT_HOST':'qdrant','WREN_AI_SERVICE_PORT':'5555','WREN_UI_PORT':'3000','WREN_UI_ENDPOINT':'http://wren-ui:3000','SHOULD_FORCE_DEPLOY':'1'},aliases=['wren-ai-service'],port=(48301,5555),files={'/app/config.yaml':config.encode(),'/src/providers/llm/litellm.py':raw,'/src/utils.py':patched_utils.encode()})
  env={'DB_TYPE':'sqlite','SQLITE_FILE':'/app/data/db.sqlite3','WREN_ENGINE_ENDPOINT':'http://wren-engine:8080','WREN_AI_ENDPOINT':'http://wren-ai-service:5555','IBIS_SERVER_ENDPOINT':'http://ibis-server:8000','GENERATION_MODEL':'deepseek-flash','TELEMETRY_ENABLED':'false','NEXT_PUBLIC_TELEMETRY_ENABLED':'false','WREN_PRODUCT_VERSION':'0.29.2','WREN_AI_SERVICE_VERSION':'0.29.3','WREN_UI_VERSION':'0.32.3','WREN_ENGINE_VERSION':'0.22.0','WREN_ENGINE_PORT':'8080'}
  self.run('web','ghcr.io/canner/wren-ui:0.32.3',env=env,aliases=['wren-ui'],port=(48302,3000),shared_volumes={data:'/app/data'});self.ready_http('http://127.0.0.1:48301/health',360);self.ready_http('http://127.0.0.1:48302',360)
class SUL(Recorder):
 def __init__(self,dest,rt):
  super().__init__(dest,rt,'http://127.0.0.1:48302/api/graphql')
  self.gql('mutation($d:DataSourceInput!){saveDataSource(data:$d){type}}',{'d':{'type':'POSTGRES','properties':{'displayName':'Research orders','host':'business-db','port':5432,'database':'research','user':'postgres','password':'ResearchDb2026Local','ssl':False}}})
  self.gql('mutation($d:SaveTablesInput!){saveTables(data:$d)}',{'d':{'tables':['public.orders']}})
  deployment=self.gql('mutation{deploy(force:true)}')['deploy']
  if deployment['status']!='SUCCESS':raise ValueError('Semantic model deployment failed: '+str(deployment))
  if not self.sqlite('SELECT id FROM project') or not self.sqlite('SELECT id FROM model'):raise ValueError('Datasource/model not persisted')
 def gql(self,query,variables=None):
  b=self.call('POST','',{'query':query,'variables':variables or {}})
  if b.get('errors'):raise ValueError('GraphQL errors: '+str(b['errors']))
  return b['data']
 def sqlite(self,q):
  code="const db=require('better-sqlite3')('/app/data/db.sqlite3',{readonly:true});console.log(JSON.stringify(db.prepare(process.argv[1]).all()));db.close()";r=self.rt.roles['web'].exec_run(['node','-e',code,q]);self.record('database_read',database='SQLite',query=q,rows=r.output.decode(),returncode=r.exit_code)
  if r.exit_code:raise ValueError(r.output.decode())
  return json.loads(r.output)
 def pre(self):self.begin();self.task=None;self.thread=None;self.generated=None
 def task_read(self):
  return self.gql('query($id:String!){askingTask(taskId:$id){status candidates{sql type} error{code message} retrievedTables queryId}}',{'id':self.task})['askingTask']
 def snapshot(self):
  task=self.task_read() if self.task else None;rows=self.sqlite('SELECT id FROM thread WHERE id='+str(self.thread)) if self.thread else []
  return {'selected_task_status':task['status'] if task else None,'selected_thread_exists':bool(rows)}
 def step(self,action):
  facts={}
  if action=='ask_sql':
   self.question='What is the total amount of paid orders? Exclude cancelled orders.';self.task=self.gql('mutation($d:AskingTaskInput!){createAskingTask(data:$d){id}}',{'d':{'question':self.question}})['createAskingTask']['id'];deadline=time.monotonic()+240
   while True:
    r=self.task_read()
    if r and r['status'] in ['FINISHED','FAILED','STOPPED']:break
    if time.monotonic()>deadline:raise ValueError('SQL generation timed out')
    time.sleep(2)
   if r['status']!='FINISHED' or not r['candidates']:raise ValueError('SQL generation failed: '+str(r))
   self.generated=r['candidates'][0]['sql'];facts={'candidate_sql_present':True}
  elif action=='execute_sql':
   result=self.gql('mutation($d:PreviewSQLDataInput){previewSql(data:$d)}',{'d':{'sql':self.generated,'limit':10,'dryRun':False}})['previewSql'];truth=self.sql("SELECT sum(amount) AS total FROM orders WHERE status='paid'",'research')
   facts={'independent_result_matches':len(result['columns'])==1 and len(result['data'])==1 and len(result['data'][0])==1 and len(truth)==1 and Decimal(str(result['data'][0][0]))==Decimal(str(truth[0]['total']))==Decimal('200.75')}
   if not all(facts.values()):raise ValueError('Generated SQL execution disagrees with independent business oracle')
  elif action=='save_thread':
   self.thread=self.gql('mutation($d:CreateThreadInput!){createThread(data:$d){id}}',{'d':{'question':self.question,'sql':self.generated,'taskId':self.task}})['createThread']['id'];rows=self.sqlite('SELECT id,thread_id FROM thread_response WHERE thread_id='+str(self.thread));facts={'thread_response_persisted':bool(rows)}
   if not all(facts.values()):raise ValueError('Thread response not persisted')
  elif action!='observe':raise ValueError(action)
  return self.output(action,self.snapshot(),**facts)
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=Stack(dest);shutil.copy2(__file__,dest/'executed-run.py');sul=None
 try:
  rt.start();sul=SUL(dest,rt)
  model,result=learn_and_validate(sul,dest,[['ask_sql','execute_sql','save_thread'],['ask_sql','save_thread','execute_sql'],['ask_sql','execute_sql','execute_sql'],['ask_sql','save_thread','ask_sql','execute_sql','save_thread']],validation_count=8)
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if sul:sul.close()
  rt.close()
if __name__=='__main__':main()
