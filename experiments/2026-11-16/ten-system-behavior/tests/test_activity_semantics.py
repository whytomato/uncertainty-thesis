"""Business activities must be backed by real state/action/output records."""
import hashlib,json,unittest,sys,tempfile
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import activity_views
class ActivitySemantics(unittest.TestCase):
 def test_every_branch_has_actual_training_and_validation_evidence(self):
  audit=json.loads((ROOT/'evidence/behavior-semantic-audit.json').read_text());self.assertEqual(len(audit['systems']),10);self.assertEqual(audit['total_transitions'],305);cache={}
  for system in audit['systems']:
   p=ROOT/'systems'/system['system']/'activity-evidence.json';proof=json.loads(p.read_text());model=json.loads(Path(proof['model_source']).read_text());initial=model.get('initial',model.get('initial_state'));edges={(e['from'],e['input']):e for e in model['transitions']}
   self.assertEqual(hashlib.sha256(Path(proof['model_source']).read_bytes()).hexdigest(),proof['model_sha256'])
   self.assertEqual({(e['from'],e['input']) for e in proof['transitions']},set(edges))
   self.assertEqual(len(proof['transitions']),len(edges))
   for entry in proof['transitions']:
    self.assertEqual({k:entry[k] for k in ['from','input','output','to']},edges[entry['from'],entry['input']])
    self.assertEqual(set(entry['witnesses']),{'training','validation'})
    for category,ref in entry['witnesses'].items():
     if ref['source'] not in cache:cache[ref['source']]=[json.loads(x) for x in Path(ref['source']).read_text().splitlines()]
     q=cache[ref['source']][ref['line']-1];self.assertEqual(q['phase'],ref['phase']);self.assertEqual(activity_views.phase_category(q['phase']),category);state=initial
     for step in q['steps'][:ref['step_index']]:state=edges[state,step['input']]['to']
     raw=q['steps'][ref['step_index']];self.assertEqual((state,raw['input']),(entry['from'],entry['input']))
     observed={k:raw[k] for k in ['status','exception','events']} if system['system']=='eshop' else json.loads(raw['output']) if isinstance(raw['output'],str) else raw['output']
     self.assertEqual(observed,entry['output'])
 def test_activity_guards_are_exact_model_states_without_default_else(self):
  for p in (ROOT/'systems').glob('*/activity-evidence.json'):
   proof=json.loads(p.read_text());edges={(e['from'],e['input']):e for e in proof['transitions']}
   expected_actions={e['input'] for e in proof['transitions']}
   if proof['system']=='eshop':expected_actions.remove('Read')
   self.assertEqual({a['action'] for a in proof['activities']},expected_actions)
   for activity in proof['activities']:
    src=Path(activity['source']);self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),activity['source_sha256']);text=src.read_text();self.assertNotIn('\nelse',text);seen=[]
    for branch in activity['branches']:
     self.assertEqual(branch['guard_state_ids'],[key[0] for key in branch['transitions']])
     for rawkey in branch['transitions']:
      key=tuple(rawkey);self.assertEqual(key[1],activity['action']);self.assertEqual(edges[key]['output'],branch['output']);seen.append(key)
    self.assertEqual(len(seen),len(set(seen)));self.assertEqual(set(seen),{k for k in edges if k[1]==activity['action']})
    self.assertIn('一次操作结束',text)
 def test_home_and_activity_pages_do_not_present_test_trace_as_business_flow(self):
  home=(ROOT/'report.html').read_text()
  for phrase in ['这次追加的是','读取边','后续换一个会话']:self.assertNotIn(phrase,home)
  manifest=json.loads((ROOT/'evidence/report-pages.json').read_text())
  for page in manifest['pages']:
   if not page['system']:continue
   text=(ROOT/page['path']).read_text();self.assertIn('class="activity-catalog"',text);self.assertIn('单次业务操作的活动图',text);self.assertIn('测试执行记录，非业务流程图',text)
   self.assertNotIn('活动图：一条真实的新业务验证路径',text)
 def test_unknown_evidence_phase_is_not_treated_as_validation(self):
  with self.assertRaises(ValueError):activity_views.phase_category('failed-attempt')
 def test_conflicting_or_missing_state_observations_fail(self):
  for snapshots in [[],[{'exists':True},{'exists':False}]]:
   with self.assertRaises(ValueError):activity_views.unique_observation({'id':'s0','observed_snapshots':snapshots})
 def test_missing_validation_and_mismatched_output_fail(self):
  model={'initial':'s0','transitions':[{'from':'s0','input':'read','output':{'exists':True},'to':'s0'}]}
  with tempfile.TemporaryDirectory() as folder:
   base=Path(folder);source=base/'model.json';source.write_text(json.dumps(model));queries=base/'queries.jsonl'
   for out in [{'exists':True},{'exists':False}]:
    queries.write_text(json.dumps({'phase':'training','id':1,'steps':[{'input':'read','output':out}]})+'\n')
    with patch.object(activity_views,'load',return_value=(base,base,source,model,[queries])):
     with self.assertRaises(AssertionError):activity_views.audit('example')
if __name__=='__main__':unittest.main()
