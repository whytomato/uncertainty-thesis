import hashlib,json,random,time,traceback
from pathlib import Path
from aalpy.learning_algs import run_Lstar
from aalpy.oracles import StatePrefixEqOracle
from adapter import ROOT,ALPHABET,AKSRuntime,AKSSUL

def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=AKSRuntime(dest,'aks-store');sul=None
 try:
  rt.start();sul=AKSSUL(dest);random.seed(2026111703)
  model,info=run_Lstar(ALPHABET,sul,StatePrefixEqOracle(ALPHABET,sul,walks_per_state=5,walk_len=6),automaton_type='mealy',return_data=True,print_level=1)
  data={'method':'AALpy L*','scope':'selected real order; submit includes awaiting queue consumption; state values 0/1/2/99; repeated submit creates a new selected order without deleting old orders','initial':model.initial_state.state_id,'alphabet':ALPHABET,'learning_info':info,'states':[{'id':s.state_id,'access':list(s.prefix),'observation':json.loads(s.output_fun['read_order'])['observed']} for s in model.states],'transitions':[{'from':s.state_id,'input':a,'to':s.transitions[a].state_id,'output':json.loads(s.output_fun[a])} for s in model.states for a in ALPHABET]}
  p=dest/'model.json';p.write_text(json.dumps(data,indent=2));digest=hashlib.sha256(p.read_bytes()).hexdigest()
  training={tuple(x['input'] for x in q['steps']) for q in sul.completed};words=[]
  for s in data['states']:
   for a in ALPHABET:
    word=tuple(s['access'])+(a,'read_order')
    while word in training or word in words:word+=('read_order',)
    words.append(word)
  rng=random.Random(2026111704)
  while len(words)<50:
   word=tuple(rng.choice(ALPHABET) for _ in range(10))
   if word not in training and word not in words:words.append(word)
  (dest/'validation-plan.json').write_text(json.dumps({'model_sha256':digest,'words':words},indent=2));sul.phase='validation';failures=[];covered=set();n=0
  for word in words:
   sul.pre();model.reset_to_initial()
   for a in word:
    covered.add((model.current_state.state_id,a));pred=model.step(a);actual=sul.step(a);n+=1
    if pred!=actual:failures.append({'query':sul.qid,'action':a,'predicted':json.loads(pred),'actual':json.loads(actual)})
   sul.post()
  trace_count=sul.drain_trace()
  result={'passed':not failures and hashlib.sha256(p.read_bytes()).hexdigest()==digest,'model_sha256':digest,'states':len(data['states']),'transitions':len(data['transitions']),'validation_sequences':len(words),'validation_steps':n,'covered_transitions':len(covered),'failures':failures,'rabbit_trace_records':trace_count,'queries':sul.qid,'http_database_and_queue_live':True}
  (dest/'result.json').write_text(json.dumps(result,indent=2))
  if not result['passed']:raise AssertionError('Validation counterexamples retained')
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if sul:sul.close()
  rt.close()
if __name__=='__main__':main()
