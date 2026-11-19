from common import *
import yaml
d=Deployment('wrenai');source=ROOT/'work/thesis-ten-screening-2026-11-09/repos/wrenai'
try:
 data=d.volume('application-data');qdata=d.volume('vectors');pgdata=d.volume('business-postgres')
 d.run('db','postgres:15.2-alpine',env={'POSTGRES_USER':'postgres','POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_DB':'research'},aliases=['business-db'],volumes={pgdata:{'bind':'/var/lib/postgresql/data','mode':'rw'}});d.ready('db',['pg_isready','-U','postgres','-d','research'])
 # Synthetic business dataset is setup, never a replacement for model/engine output.
 seed='CREATE TABLE orders (id integer PRIMARY KEY, customer text NOT NULL, amount numeric(12,2) NOT NULL, status text NOT NULL); INSERT INTO orders VALUES (1,\'Alice\',120.50,\'paid\'),(2,\'Bob\',80.25,\'paid\'),(3,\'Chris\',99.00,\'cancelled\');'
 r=d.role('db').exec_run(['psql','-U','postgres','-d','research','-v','ON_ERROR_STOP=1','-c',seed]);assert r.exit_code==0;d.record('dataset_setup',sql=seed)
 boot=d.run('bootstrap','ghcr.io/canner/wren-bootstrap:0.1.5',env={'DATA_PATH':'/app/data'},command=['/bin/sh','/app/init.sh'],volumes={data:{'bind':'/app/data','mode':'rw'}});assert boot.wait(timeout=120)['StatusCode']==0
 d.run('engine','ghcr.io/canner/wren-engine:0.22.0',aliases=['wren-engine'],volumes={data:{'bind':'/usr/src/app/etc','mode':'rw'}})
 d.run('ibis','ghcr.io/canner/wren-engine-ibis:0.22.0',env={'WREN_ENGINE_ENDPOINT':'http://wren-engine:8080'},aliases=['ibis-server'])
 d.run('vectors','qdrant/qdrant:v1.15.0',aliases=['qdrant'],volumes={qdata:{'bind':'/qdrant/storage','mode':'rw'}})
 docs=list(yaml.safe_load_all((source/'docker/config.example.yaml').read_text()))
 for doc in docs:
  if doc.get('type')=='llm':doc.update(api_base='http://192.168.5.2:47190/v1',api_key_name='RESEARCH_LLM_KEY',models=[{'alias':'default','model':'openai/deepseek-flash','context_window_size':65536,'kwargs':{'max_tokens':4096,'temperature':0,'json_schema_compat':True}}])
  elif doc.get('type')=='embedder':doc.update(api_base='http://192.168.5.2:47191',models=[{'alias':'default','model':'ollama/nomic-embed-text','timeout':120}])
  elif doc.get('type')=='document_store':doc.update(embedding_model_dim=768,recreate_index=False)
  elif 'settings' in doc:doc['settings'].update(langfuse_enable=False,logging_level='INFO')
 config=yaml.safe_dump_all(docs,sort_keys=False);(d.dest/'config.yaml').write_text(config)
 d.run('api','ghcr.io/canner/wren-ai-service:0.29.3',env={'CONFIG_PATH':'/app/config.yaml','PYTHONUNBUFFERED':'1','RESEARCH_LLM_KEY':'research-runtime','QDRANT_HOST':'qdrant','WREN_AI_SERVICE_PORT':'5555','WREN_UI_PORT':'3000','WREN_UI_ENDPOINT':'http://wren-ui:3000','SHOULD_FORCE_DEPLOY':'1'},aliases=['wren-ai-service'],port=(47301,5555),files={'/app/config.yaml':config,'/src/providers/llm/litellm.py':(source/'wren-ai-service/src/providers/llm/litellm.py').read_text()})
 env={'DB_TYPE':'sqlite','SQLITE_FILE':'/app/data/db.sqlite3','WREN_ENGINE_ENDPOINT':'http://wren-engine:8080','WREN_AI_ENDPOINT':'http://wren-ai-service:5555','IBIS_SERVER_ENDPOINT':'http://ibis-server:8000','GENERATION_MODEL':'deepseek-flash','TELEMETRY_ENABLED':'false','NEXT_PUBLIC_TELEMETRY_ENABLED':'false','WREN_PRODUCT_VERSION':'0.29.2','WREN_AI_SERVICE_VERSION':'0.29.3','WREN_UI_VERSION':'0.32.3','WREN_ENGINE_VERSION':'0.22.0','WREN_ENGINE_PORT':'8080'}
 d.run('web','ghcr.io/canner/wren-ui:0.32.3',env=env,aliases=['wren-ui'],port=(47302,3000),volumes={data:{'bind':'/app/data','mode':'rw'}})
 deadline=time.time()+360
 while time.time()<deadline:
  try:
   a=requests.get('http://127.0.0.1:47301/health',timeout=5);b=requests.get('http://127.0.0.1:47302',timeout=5)
   if a.status_code==200 and b.status_code==200:break
  except requests.RequestException:pass
  time.sleep(3)
 else:raise RuntimeError('WrenAI did not become ready')
 d.record('deployed',scope='native UI SQLite, AI service, Java engine, Ibis, Qdrant, PostgreSQL business data, real DeepSeek and Nomic embedding')
 print('WRENAI DEPLOYED',d.dest,flush=True)
except BaseException:d.logs();raise
