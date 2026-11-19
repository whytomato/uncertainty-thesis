"""Real Ollama + SQLite + persistent Chroma; no response substitutes. Sequential."""
import sys, os, json, sqlite3, subprocess, time, uuid, importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from support import *
REPO=ROOT/'work/services-behavior-2026-11-04/repos/smartfix'
PYTHON=ROOT/'work/services-behavior-2026-11-04/smartfix-venv/bin/python'
RUN_ID=time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]
DEST=OUT/'evidence'/('smartfix-'+RUN_ID);DEST.mkdir()
DATA=WORK/'data'/('smartfix-'+RUN_ID)
env={'SMARTFIX_DATA_DIR':str(DATA),'OLLAMA_URL':'http://127.0.0.1:11435','OLLAMA_TIMEOUT_SECONDS':'60','OLLAMA_GUARD_TIMEOUT':'120','OLLAMA_NUM_PREDICT':'768'}
e=LiveEvidence(DEST/'events.json')
names=['coverage-ollama','coverage-llm','coverage-safety','coverage-rag']
def ollama():
 proc.start(names[0],['/opt/homebrew/bin/ollama','serve'],11435,env={'OLLAMA_HOST':'127.0.0.1:11435','OLLAMA_NUM_PARALLEL':'1'})
 proc.ready('http://127.0.0.1:11435/api/tags',names[0])
def service(module,port,extra=None):
 proc.start('coverage-'+module,[PYTHON,'-m','uvicorn','services.'+module+'.main:app','--host','127.0.0.1','--port',str(port)],port,REPO,env|(extra or {}))
 proc.ready(f'http://127.0.0.1:{port}/health','coverage-'+module)
def db():
 with sqlite3.connect(DATA/'knowledge-base.db') as c:
  c.row_factory=sqlite3.Row
  docs=[dict(r) for r in c.execute('select * from documents order by created_at,id')]
  chunks=[dict(r) for r in c.execute('select * from chunks order by id')]
 # Independent process opens persisted Chroma; no API count substitution.
 code='import chromadb,json; c=chromadb.PersistentClient(path='+repr(str(DATA/'chroma'))+').get_collection("smartfix_chunks"); r=c.get(include=["metadatas"]); print(json.dumps({"count":c.count(),"ids":r["ids"],"metadata":r["metadatas"]}))'
 vec=json.loads(subprocess.check_output([PYTHON,'-c',code],text=True))
 return {'sqlite_documents':docs,'sqlite_chunks':chunks,'chroma':vec}
def snap(label):
 v=db();e.snapshot(label,v);return v
def replay(case,file,index,status):
 row=json.loads((OLD/'evidence/smartfix'/file).read_text())[index]
 s,r=e.call(row['method'],row['url'],row['request']);assert s==status,(case,s,r)
 if case=='provider_truncation':assert r['done_reason']=='length'
 e.verified(case,original_source=str(OLD/'evidence/smartfix'/file),original_pointer='/'+str(index))
try:
 e.event('setup',data=str(DATA),purpose='new synthetic database; existing November data preserved',environment=env)
 ollama();service('llm',45707);service('safety',45703,{'LLAMA_GUARD_MODEL':'coverage-deliberately-missing:1b'})
 e.event('fault_injection',dependency='safety model',configured_model='coverage-deliberately-missing:1b')
 replay('missing_diagnostic_model','fixed-failure-events.json',0,503)
 replay('missing_safety_model','fixed-failure-events.json',2,503)
 proc.stop('coverage-safety');service('safety',45703)
 row=json.loads((OLD/'evidence/smartfix/fixed-failure-events.json').read_text())[2]
 s,r=e.call(row['method'],row['url'],row['request']);assert s==200,(s,r)
 e.verified('safety_model_restored',assertion='original real llama-guard3:1b returned evaluation; no default verdict')
 replay('provider_truncation','truncation-baseline-events.json',0,200)
 service('rag',45701)
 before=snap('upload_before')
 s,r=e.call('POST','http://127.0.0.1:45701/documents/upload',files={'file':('reject.exe','synthetic text')});assert s==400
 assert snap('invalid_extension_after')==before
 e.verified('unsupported_upload_no_state_change',state_labels=['upload_before','invalid_extension_after'])
 proc.stop('coverage-ollama');e.event('fault_injection',dependency='Ollama',action='owned provider stopped')
 text='Coverage verification manual. Before servicing the BLUE-739 pump, disconnect power and inspect the amber valve.'
 s,r=e.call('POST','http://127.0.0.1:45701/documents/upload',files={'file':('recovery.txt',text)});assert s==500,(s,r)
 failed=snap('provider_failure_after');assert len(failed['sqlite_documents'])==1 and failed['sqlite_documents'][0]['status']=='error'
 assert failed['sqlite_chunks']==[] and failed['chroma']['count']==0
 e.verified('embedding_outage_retains_error_record',state_labels=['upload_before','provider_failure_after'])
 ollama();e.event('recovery',dependency='Ollama',action='original provider restarted')
 s,r=e.call('POST','http://127.0.0.1:45701/documents/upload',files={'file':('recovery.txt',text)});assert s==200,(s,r)
 docid=r['id'];recovered=snap('provider_recovered_after')
 assert len(recovered['sqlite_documents'])==2 and len(recovered['sqlite_chunks'])==1 and recovered['chroma']['count']==1
 assert sum(x['status']=='error' for x in recovered['sqlite_documents'])==1
 assert recovered['sqlite_chunks'][0]['document_id']==docid and recovered['chroma']['metadata'][0]['document_id']==docid
 s,r=e.call('GET',f'http://127.0.0.1:45701/documents/{docid}');assert s==200 and r['status']=='processed' and r['chunk_count']==1
 e.verified('embedding_restored_new_document',state_labels=['provider_failure_after','provider_recovered_after'],finding='retry creates a second document; old error record persists, not idempotent')
 proc.stop('coverage-rag');service('rag',45701)
 assert snap('rag_restart_after')==recovered
 s,r=e.call('POST','http://127.0.0.1:45701/rag/retrieve',{'query':'How should the BLUE-739 pump be serviced?','top_k':1});assert s==200 and docid in json.dumps(r),(s,r)
 e.verified('rag_restart_persists_and_retrieves',state_labels=['provider_recovered_after','rag_restart_after'])
 # Open the same REAL persistent collection with incorrect dimensions; must fail without deleting.
 code='import sys; sys.path.insert(0,'+repr(str(REPO/'services/knowledge-base'))+'); import vector_store; vector_store.VectorStore()'
 bad=subprocess.run([PYTHON,'-c',code],env=os.environ|env|{'EMBEDDING_DIMENSIONS':'3'},text=True,capture_output=True)
 (DEST/'dimension-mismatch-stderr.txt').write_text(bad.stderr)
 assert bad.returncode!=0 and 'Existing data was preserved' in bad.stderr,bad.stderr
 assert snap('dimension_mismatch_after')==recovered
 e.event('verified_non_http',case='wrong_dimension_preserves_real_collection',state_labels=['provider_recovered_after','dimension_mismatch_after'],exit_code=bad.returncode)
 (DEST/'result.json').write_text(json.dumps({'passed':True,'http_cases':8,'non_http_cases':1,'test_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'source_sha256':hashlib.sha256((REPO/'services/knowledge-base/vector_store.py').read_bytes()).hexdigest()},indent=2))
 print('PASS',DEST,flush=True)
finally:
 cleanup(names,[11435,45707,45703,45701],DEST/'cleanup.json')
