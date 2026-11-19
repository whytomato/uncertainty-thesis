"""Native WeKnora upload/retrieval/chat persistence and dependency recovery."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('weknora',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:47201/api/v1';tag=uuid.uuid4().hex[:12]
def call(method,path,body=None,expected=(200,201),**kw):
 s,r=e.http(method,base+path,body,**kw);assert s in expected,(path,s,r);return r.get('data',r) if isinstance(r,dict) else r
def sql(q,label):return e.sql(q,db='weknora',label=label)
try:
 email='research-'+tag+'@example.com';pw='ResearchPassword2026!'
 before=sql('SELECT count(*) AS n FROM users','users before')
 call('POST','/auth/register',{'username':'research-'+tag,'email':email,'password':pw},sensitive=True)
 login=call('POST','/auth/login',{'email':email,'password':pw},sensitive=True);e.session.headers['Authorization']='Bearer '+login['token']
 after=sql("SELECT id,email FROM users WHERE email='"+email+"'",'account after');assert len(after)==1;e.verified('account_persistence',before=before,after=after)
 chat=call('POST','/models',{'name':'deepseek-flash','display_name':'DeepSeek research '+tag,'type':'KnowledgeQA','source':'remote','parameters':{'base_url':'http://192.168.5.2:47190/v1','api_key':'research-runtime','provider':'openai','interface_type':'openai'}})
 embed=call('POST','/models',{'name':'nomic-embed-text','display_name':'Nomic research '+tag,'type':'Embedding','source':'local','parameters':{'base_url':'http://192.168.5.2:47191','embedding_parameters':{'dimension':768}}})
 before=sql('SELECT id,name FROM knowledge_bases','KB before')
 kb=call('POST','/knowledge-bases',{'name':'Research '+tag,'type':'document','embedding_model_id':embed['id'],'summary_model_id':chat['id'],'chunking_config':{'chunk_size':512,'chunk_overlap':50}});kid=kb['id']
 after=sql("SELECT id,name,embedding_model_id FROM knowledge_bases WHERE id='"+kid+"'",'KB after');assert len(after)==1;e.verified('knowledge_base_database_write',before=before,after=after)
 fact='VAULT-'+uuid.uuid4().hex[:14];content=('Research inventory audit. The sealed package for research case '+tag+' has retrieval code '+fact+'. The record is synthetic test data.').encode()
 before=sql("SELECT id,parse_status FROM knowledges WHERE knowledge_base_id='"+kid+"'",'knowledge before')
 upload=call('POST','/knowledge-bases/'+kid+'/knowledge/file',files={'file':('research-'+tag+'.txt',content,'text/plain')});fid=upload['id']
 deadline=time.time()+480
 while time.time()<deadline:
  f=call('GET','/knowledge/'+fid)
  if f['parse_status']=='completed':break
  if f['parse_status']=='failed':raise AssertionError(f)
  time.sleep(4)
 assert f['parse_status']=='completed',f
 rows=sql("SELECT id,parse_status FROM knowledges WHERE id='"+fid+"'",'knowledge after')
 chunks=sql("SELECT id,knowledge_id,content FROM chunks WHERE knowledge_id='"+fid+"'",'persisted chunks');assert any(fact in r['content'] for r in chunks),chunks
 result=call('POST','/knowledge-search',{'query':'What is the retrieval code for research case '+tag+'?','knowledge_base_ids':[kid],'disable_keywords_match':True,'match_count':5})
 assert fact in json.dumps(result),result;e.verified('document_real_vector_retrieval',before=before,after=rows,chunks=chunks,retrieval=result)
 session=call('POST','/sessions',{'title':'Research '+tag});sid=session['id']
 before=sql("SELECT id,role,content FROM messages WHERE session_id='"+sid+"'",'messages before')
 answer=call('POST','/knowledge-chat/'+sid,{'query':'What is the retrieval code for research case '+tag+'? Cite the source document.','knowledge_base_ids':[kid],'summary_model_id':chat['id'],'disable_title':True,'reasoning_effort':'low'},timeout=240)
 assert fact in str(answer),str(answer)[-3000:]
 rows=sql("SELECT id,role,content FROM messages WHERE session_id='"+sid+"'",'messages after');assert any(r['role']=='assistant' and fact in (r['content'] or '') for r in rows),rows
 e.verified('rag_answer_and_persisted_message',before=before,after=rows,expected_fact=fact)
 bad='Fault-'+tag;e.record('fault_injection',service='postgres',action='stop');d.role('db').stop(timeout=10)
 try:
  try:s,body=e.http('POST',base+'/sessions',{'title':bad},timeout=45);assert s>=400,(s,body)
  except requests.RequestException:pass
 finally:d.role('db').start();d.ready('db',['pg_isready','-U','postgres','-d','weknora']);e.record('recovery',service='postgres',action='start')
 phantom=sql("SELECT id,title FROM sessions WHERE title='"+bad+"'",'no phantom session');assert phantom==[]
 recovered=call('POST','/sessions',{'title':'Recovered-'+tag});rows=sql("SELECT id,title FROM sessions WHERE id='"+recovered['id']+"'",'recovered session');assert len(rows)==1;e.verified('database_outage_write_and_recovery',phantom=phantom,after=rows)
 e.record('restart',service='api');d.role('api').restart(timeout=20);d.ready('api',['curl','-f','http://localhost:8080/health'])
 call('GET','/sessions/'+sid);result=call('POST','/knowledge-search',{'query':'retrieval code research case '+tag,'knowledge_base_ids':[kid],'disable_keywords_match':True});assert fact in json.dumps(result)
 e.verified('restart_preserves_knowledge_and_session',session_id=sid,retrieval=result)
 e.finish(real_embeddings=True,real_deepseek=True,knowledge_base_id=kid)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
