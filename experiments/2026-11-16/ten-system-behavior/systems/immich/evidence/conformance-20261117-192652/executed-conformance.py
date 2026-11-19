"""Execute only missing read transitions against an immutable learned model."""
import hashlib,json,time,traceback,shutil
from pathlib import Path
from run import ROOT,Stack,SUL

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def records(p):return [json.loads(x) for x in p.read_text().splitlines()]
def make_plan():
 source=ROOT/(ROOT/'LATEST').read_text().strip();result=json.loads((source/'result.json').read_text());frozen=source/result['model_path'];model=json.loads(frozen.read_text());digest=sha(frozen)
 assert digest==result['attempts'][-1]['model_sha256']
 edges={(t['from'],t['input']):t for t in model['transitions']};covered=set()
 for q in records(source/'queries.jsonl'):
  if q['phase']!='validation-v'+str(result['accepted_revision']):continue
  state=model['initial']
  for step in q['steps']:
   edge=edges[state,step['input']];assert edge['output']==step['output'];covered.add((state,step['input']));state=edge['to']
 missing=sorted(set(edges)-covered)
 if not missing or any(a!='observe' for s,a in missing):raise ValueError('Expected uncovered read transitions; refuse to alter scope or model')
 states={s['id']:s for s in model['states']}
 cases=[{'target':[s,a],'word':states[s]['access']+[a]} for s,a in missing]
 return {'kind':'read_transition_conformance','model_source':str(frozen),'model_sha256':digest,'prior_evidence':str(source),'prior_validation_sequences':result['attempts'][-1]['validation_sequences'],'prior_validation_steps':result['attempts'][-1]['validation_steps'],'prior_covered_edges':[list(x) for x in sorted(covered)],'target_edges':[list(x) for x in missing],'cases':cases,'new_business_sequences':0,'rule':'Read-only coverage extension. No learning, no model edits, no claim of new business sequences.'},model

def main():
 plan,model=make_plan();dest=ROOT/'evidence'/('conformance-'+time.strftime('%Y%m%d-%H%M%S'));dest.mkdir(parents=True);(dest/'plan.json').write_text(json.dumps(plan,indent=2));shutil.copy2(__file__,dest/'executed-conformance.py');shutil.copy2(ROOT/'run.py',dest/'executed-adapter.py')
 rt=Stack(dest);sul=None;edges={(t['from'],t['input']):t for t in model['transitions']};covered=set();results=[];failure=None
 try:
  assert sha(Path(plan['model_source']))==plan['model_sha256'];rt.start();sul=SUL(dest,rt);sul.phase='read_transition_conformance'
  for case in plan['cases']:
   sul.pre();state=model['initial'];initial=sul.snapshot();assert initial==next(s['observation'] for s in model['states'] if s['id']==state)
   visited=[];bad=[]
   for i,action in enumerate(case['word']):
    edge=edges[state,action];actual=json.loads(sul.step(action));visited.append([state,action]);covered.add((state,action))
    if actual!=edge['output']:bad.append({'step':i,'state':state,'input':action,'expected':edge['output'],'actual':actual})
    state=edge['to']
   qid=sul.qid;sul.post();results.append({'query_id':qid,'word':case['word'],'target':case['target'],'visited':visited,'asset_id':sul.aid,'album_id':sul.album,'mismatches':bad})
  if any(r['mismatches'] for r in results):raise AssertionError('Frozen model counterexample; preserve and stop')
  assert set(map(tuple,plan['target_edges'])).issubset(covered)
  assert sha(Path(plan['model_source']))==plan['model_sha256']
 except BaseException:
  failure=traceback.format_exc();(dest/'failure.txt').write_text(failure);raise
 finally:
  try:
   if sul:sul.close()
  finally:rt.close()
 combined=set(map(tuple,plan['prior_covered_edges']))|covered
 result={'passed':True,'kind':plan['kind'],'model_sha256':plan['model_sha256'],'model_unchanged':sha(Path(plan['model_source']))==plan['model_sha256'],'sequences':len(results),'steps':sum(len(r['word']) for r in results),'new_business_sequences':0,'newly_covered_edges':[list(x) for x in sorted(covered-set(map(tuple,plan['prior_covered_edges'])))],'combined_covered_transitions':len(combined),'total_transitions':len(edges),'results':results}
 assert result['model_unchanged'] and combined==set(edges)
 (dest/'result.json').write_text(json.dumps(result,indent=2));(ROOT/'CONFORMANCE').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps({k:v for k,v in result.items() if k!='results'}),flush=True)
if __name__=='__main__':main()
