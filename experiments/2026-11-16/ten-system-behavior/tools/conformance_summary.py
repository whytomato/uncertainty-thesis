"""Read supplementary evidence without rewriting an accepted model or old result."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def immich_summary():
 base=ROOT/'systems/immich';pointer=base/'CONFORMANCE'
 if not pointer.exists():return None
 d=base/pointer.read_text().strip();r=json.loads((d/'result.json').read_text());p=json.loads((d/'plan.json').read_text());cleanup=json.loads((d/'cleanup.json').read_text())
 old=base/(base/'LATEST').read_text().strip();oldresult=json.loads((old/'result.json').read_text());modelpath=old/oldresult['model_path'];digest=hashlib.sha256(modelpath.read_bytes()).hexdigest();model=json.loads(modelpath.read_text())
 assert r['passed'] and r['model_unchanged'] and r['model_sha256']==p['model_sha256']==digest==oldresult['attempts'][-1]['model_sha256']
 assert r['kind']=='read_transition_conformance' and r['new_business_sequences']==0
 assert cleanup['errors']==[] and cleanup['running_owned_containers']==[] and all(x['closed'] for x in cleanup['ports'])
 edges={(e['from'],e['input']):e for e in model['transitions']};covered=set(map(tuple,p['prior_covered_edges']));seen=set();qs=[json.loads(x) for x in (d/'queries.jsonl').read_text().splitlines()]
 for q in qs:
  assert q['phase']=='read_transition_conformance';state=model['initial']
  for step in q['steps']:
   edge=edges[state,step['input']];assert step['output']==edge['output'];seen.add((state,step['input']));state=edge['to']
 assert len(qs)==r['sequences'] and sum(len(q['steps']) for q in qs)==r['steps']
 assert seen-covered==set(map(tuple,r['newly_covered_edges']))==set(map(tuple,p['target_edges']))
 assert covered|seen==set(edges) and r['combined_covered_transitions']==len(edges)
 return {k:r[k] for k in ['kind','model_sha256','sequences','steps','new_business_sequences','newly_covered_edges','combined_covered_transitions','total_transitions']}|{'evidence':str(d),'passed':True}
