"""AALpy RPNI with explicit unknown edges; frozen independent live walks.
No sink state, epsilon output or self-loop completion is permitted.
"""
import json,hashlib,random,collections,traceback,shutil
from pathlib import Path
from aalpy.learning_algs import run_RPNI

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def learn_and_validate(sul,dest,words,validation_count=12):
 dest=Path(dest);shutil.copy2(__file__,dest/'executed-learner.py');samples=[];executed=set();business_executed=set();all_results=[]
 def execute(word,phase):
  sul.phase=phase;sul.pre();initial=sul.step('observe');outputs=[]
  if phase=='training':samples.append(((),initial))
  for action in word:outputs.append(sul.step(action))
  sul.post();executed.add(tuple(word));business_executed.add(tuple(a for a in word if a!='observe'));return outputs
 def train_sample(word,outputs):
  for i,output in enumerate(outputs):samples.append((tuple(word[:i+1]),output))
 for word in words:
  expanded=['observe']
  for action in word:expanded.extend((action,'observe'))
  train_sample(expanded,execute(expanded,'training'))
 for revision in range(1,4):
  run=dest/f'model-v{revision}';run.mkdir()
  model=run_RPNI(samples,'moore',input_completeness=None,print_info=False)
  if model is None:raise ValueError('Observed non-determinism conflict; raw traces retained')
  access={model.initial_state.state_id:[]};queue=collections.deque([model.initial_state])
  while queue:
   s=queue.popleft()
   for a,t in s.transitions.items():
    if t.state_id not in access:access[t.state_id]=access[s.state_id]+[a];queue.append(t)
  data={'method':'AALpy 2.0.0 Moore RPNI generalized state merging; transition output is destination Moore output','input_completion':None,'unknown_edges':'not specified; fail prediction if requested','initial':model.initial_state.state_id,'states':[{'id':s.state_id,'access':access[s.state_id],'observation':json.loads(s.output)['observed']} for s in model.states],'transitions':[{'from':s.state_id,'input':a,'output':json.loads(t.output),'to':t.state_id} for s in model.states for a,t in s.transitions.items()]}
  if any(s['observation'] is None for s in data['states']):raise ValueError('Unobserved state caption; supply real observe queries, never invent state')
  path=run/'model.json';path.write_text(json.dumps(data,indent=2));frozen=hashlib.sha256(path.read_bytes()).hexdigest()
  rng=random.Random(2026111700+revision);validation=[]
  # Novel composed business words; only learned edges are traversed. Missing edges are coverage gaps.
  for _ in range(10000):
   state=model.initial_state;word=[]
   for _ in range(rng.randint(2,24)):
    actions=list(state.transitions)
    if not actions:break
    a=rng.choice(actions);word.append(a);state=state.transitions[a]
   if sum(a!='observe' for a in word)>=2 and tuple(a for a in word if a!='observe') not in business_executed and tuple(a for a in word if a!='observe') not in {tuple(a for a in w if a!='observe') for w in validation}:validation.append(word)
   if len(validation)==validation_count:break
  if len(validation)<validation_count:raise ValueError('Cannot generate enough genuinely new business sequences')
  (run/'validation-plan.json').write_text(json.dumps({'frozen_sha256':frozen,'words':validation,'training_samples':len(samples),'novelty':'business action projections excluding observe are disjoint from all prior training and validation'},indent=2))
  failed=[];steps=0;coverage=set()
  for word in validation:
   model.reset_to_initial();predicted=[]
   for action in word:coverage.add((model.current_state.state_id,action));predicted.append(model.step(action))
   outputs=execute(word,'validation-v'+str(revision));steps+=len(word)
   if predicted!=outputs:failed.append({'word':word,'predicted':predicted,'actual':outputs})
  result={'revision':revision,'passed':not failed,'model_sha256':frozen,'states':len(model.states),'transitions':len(data['transitions']),'validation_sequences':len(validation),'validation_steps':steps,'covered_transitions':len(coverage),'failures':failed}
  (run/'result.json').write_text(json.dumps(result,indent=2));all_results.append(result)
  if hashlib.sha256(path.read_bytes()).hexdigest()!=frozen:raise ValueError('Frozen model changed during validation')
  if not failed:
   (dest/'result.json').write_text(json.dumps({'passed':True,'accepted_revision':revision,'model_path':str(path.relative_to(dest)),'attempts':all_results,'note':'Earlier failed validation, if any, becomes explicitly labelled refinement data; final validation words are fresh and disjoint.'},indent=2));return data,result
  # Counterexample refinement is explicit and retains the failed model/test. Next tests are new.
  for counterexample in failed:train_sample(counterexample['word'],counterexample['actual'])
 raise AssertionError('Three revisions did not generalize; keep all counterexamples and fail')
