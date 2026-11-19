"""Actual RAG, safety model, diagnosis model and ticket readback. No stubs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 e=Evidence(Path(__file__).resolve().parents[1]/'evidence/smartfix/orchestration-complete-events.json')
 question='My washing machine HA-WASH-04 shows a drain warning. I have unplugged it. Summarize the user manual drain-filter maintenance precautions and create a service ticket for a qualified technician. Do not advise bypassing safeguards.'
 s,result=e.request('POST','http://127.0.0.1:45700/ask',{'question':question,'equipment_id':'HA-WASH-04','model':'qwen2.5-coder:1.5b'},timeout=480)
 assert s==200,result
 assert result['model']=='qwen2.5-coder:1.5b' and result['answer'].strip(),result
 assert result['rag']['retrieved_count']>0
 trace=result['execution_trace'];assert len(trace)==7 and all(x['status']=='COMPLETED' and x['http_code']==200 for x in trace),trace
 safety=next(x['output'] for x in trace if x['step_name'].startswith('Safety'))
 llm=next(x['output'] for x in trace if x['step_name']=='LLM Service')
 assert llm['execution_mode']=='ollama' and llm['generation']['done_reason']=='stop'
 tid=result['ticket']['ticket_id'];s,ticket=e.request('GET','http://127.0.0.1:45706/tickets/'+tid);assert s==200 and ticket['equipment_id']=='HA-WASH-04' and ticket['status']=='OPEN_DISPATCH_REQUIRED'
 e.verified('smartfix_real_models_rag_ticket_readback',ticket_id=tid,model=llm['model'],dependency_steps=7,safety_decision=result['safety_decision'],limits='Functional pipeline verification; not a certification of repair guidance correctness; tickets remain in memory')
 print('Real RAG + safety + diagnosis + ticket chain passed:',tid)
if __name__=='__main__':main()
