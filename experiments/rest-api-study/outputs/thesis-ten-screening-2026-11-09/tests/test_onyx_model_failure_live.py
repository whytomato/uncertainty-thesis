"""Real native provider failure must be visible; retry with the real provider and DB readback."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('onyx',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:47101'
def call(method,path,body=None,expected=(200,),**kw):
 s,r=e.http(method,base+path,body,**kw);assert s in expected,(s,r);return r
try:
 email=e.sql('SELECT email FROM "user" WHERE email LIKE \'research-%@example.com\' ORDER BY email LIMIT 1')[0]['email']
 call('POST','/auth/login',data={'username':email,'password':'ResearchPassword2026!'},expected=(200,204),sensitive=True)
 old=next(json.loads(p.read_text()) for p in sorted(d.dest.glob('test-*/result.json')) if json.loads(p.read_text()).get('project_id'))
 pid=old['project_id'];source=json.loads((next(p for p in sorted(d.dest.glob('test-*/result.json')) if json.loads(p.read_text()).get('project_id')).parent/'events.json').read_text());proof=next(x['facts'] for x in source if x.get('case')=='rag_answer_and_persisted_message');fact=proof['expected_fact'];tag=uuid.uuid4().hex[:10]
 provider=call('PUT','/admin/llm/provider?is_creation=true',{'name':'Fault provider '+tag,'provider':'openai','api_key':'invalid-research-credential','api_base':'http://192.168.5.2:47190/v1','api_key_changed':True,'is_public':True,'groups':[],'personas':[],'model_configurations':[{'name':'deepseek-flash','is_visible':True,'max_input_tokens':65536,'display_name':'deepseek-flash','supports_image_input':False}]})
 cid=call('POST','/chat/create-chat-session',{'persona_id':0,'description':'Provider failure '+tag,'project_id':pid})['chat_session_id']
 before=e.sql("SELECT id,message,error FROM chat_message WHERE chat_session_id='"+cid+"'",label='before provider failure')
 e.record('fault_injection',service='provider authentication',action='select native provider configured with deliberately invalid relay credential')
 response=call('POST','/chat/send-chat-message',{'chat_session_id':cid,'message':'What is the retrieval code in the document?','stream':False,'llm_override':{'model_provider':provider['name'],'model_version':'deepseek-flash'}},timeout=240)
 assert response.get('error_msg') and not response.get('answer'),response
 after=e.sql("SELECT id,message,error FROM chat_message WHERE chat_session_id='"+cid+"'",label='failed provider state');e.verified('provider_failure_is_not_default_success',before=before,after=after,response=response)
 e.record('recovery',service='provider authentication',action='omit override to use actual configured DeepSeek provider')
 response=call('POST','/chat/send-chat-message',{'chat_session_id':cid,'message':'What is the retrieval code in the document? Cite its source.','stream':False},timeout=240)
 assert not response.get('error_msg') and fact in response['answer'] and response['citation_info'],response
 rows=e.sql("SELECT id,message_type,message,error FROM chat_message WHERE chat_session_id='"+cid+"'",label='provider recovery persisted');assert any(r['message_type']=='ASSISTANT' and fact in r['message'] and r['error'] is None for r in rows)
 e.verified('provider_recovery_citation_and_message',after=rows,citations=response['citation_info'],top_documents=response['top_documents'])
 e.finish(real_deepseek=True)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
