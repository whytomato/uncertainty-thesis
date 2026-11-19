"""Default-collected smoke checks replay preserved real business observations."""
import unittest,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def lines(p):return [json.loads(s) for s in p.read_text().splitlines()]
class LiveModels(unittest.TestCase):
 def test_real_queries_replay_frozen_models(self):
  for base in (ROOT/'systems').iterdir():
   if not (base/'LATEST').exists() or base.name in ['eshop','petclinic']:continue
   with self.subTest(system=base.name):
    d=base/(base/'LATEST').read_text().strip();result=json.loads((d/'result.json').read_text());mfile=d/result.get('model_path','model.json');m=json.loads(mfile.read_text());report=result['attempts'][-1] if 'attempts' in result else result
    self.assertTrue(result['passed']);self.assertEqual(hashlib.sha256(mfile.read_bytes()).hexdigest(),report['model_sha256'])
    edges={(t['from'],t['input']):t for t in m['transitions']};self.assertEqual(len(edges),len(m['transitions']));qs=lines(d/'queries.jsonl');final='validation-v'+str(result['accepted_revision']) if 'accepted_revision' in result else 'validation'
    validation=[q for q in qs if q['phase']==final];self.assertEqual(len(validation),report['validation_sequences']);seen=set()
    for q in validation:
     state=m['initial']
     for step in q['steps']:
      edge=edges[(state,step['input'])];self.assertEqual(edge['output'],step['output'],(base.name,q['id'],step['input']));seen.add((state,step['input']));state=edge['to']
    # Initial observation is recorded separately from reported experiment steps.
    self.assertGreaterEqual(len(seen),report['covered_transitions'])
    self.assertTrue(any(e['kind']=='database_read' for e in lines(d/'events.jsonl')))
 def test_selected_object_snapshots_recompute_from_raw_databases(self):
  for name in ['aks-store','banking']:
   base=ROOT/'systems'/name;d=base/(base/'LATEST').read_text().strip();events=lines(d/'events.jsonl')
   byquery={}
   for e in events:byquery.setdefault(e['query_id'],[]).append(e)
   for q in lines(d/'queries.jsonl'):
    for i,step in enumerate(q['steps']):
     end=q['steps'][i+1]['action_event'] if i+1<len(q['steps']) else float('inf')
     snapshots=[e for e in byquery[q['id']] if e['kind']=='database_read' and step['action_event']<e['event_id']<end]
     if name=='aks-store':
      selected=[r for r in snapshots[-1]['rows'] if r['orderid']==step['selected_id']];self.assertLessEqual(len(selected),1)
      out={'selected_exists':bool(selected),'status':selected[0]['status'] if selected else None}
      if selected:self.assertEqual(selected[0]['customerid'],step['customer_id'])
     else:
      accounts=[e for e in snapshots if all(spec[0]=='Accounts' for spec in e['specs'])][-1]['rows'];self.assertEqual([r['id'] for r in accounts],step['account_ids']);out={'a_balance':accounts[0]['balance'],'b_balance':accounts[1]['balance']};self.assertEqual(sum(out.values()),25)
     self.assertEqual(out,step['output']['observed'],(name,q['id'],i))
 def test_rpni_independence_means_new_business_actions(self):
  for base in (ROOT/'systems').iterdir():
   if not (base/'LATEST').exists():continue
   d=base/(base/'LATEST').read_text().strip()
   if not (d/'result.json').exists():continue
   r=json.loads((d/'result.json').read_text())
   if 'accepted_revision' not in r:continue
   with self.subTest(system=base.name):
    qs=lines(d/'queries.jsonl');final='validation-v'+str(r['accepted_revision']);previous=set();validation=[]
    for q in qs:
     word=tuple(s['input'] for s in q['steps'] if s['input']!='observe')
     if q['phase']==final:validation.append(word)
     else:previous.add(word)
    self.assertEqual(len(validation),len(set(validation)));self.assertFalse(previous.intersection(validation))
 def test_every_finished_attempt_cleaned_its_own_runtime(self):
  for d in (ROOT/'systems').glob('*/evidence/*'):
   if not d.is_dir() or not (d/'runtime.json').exists():continue
   if not (d/'result.json').exists() and not (d/'failure.txt').exists():continue
   with self.subTest(run=str(d)):
    cleanup=json.loads((d/'cleanup.json').read_text());self.assertEqual(cleanup['errors'],[]);self.assertEqual(cleanup['running_owned_containers'],[]);self.assertTrue(all(p['closed'] for p in cleanup['ports']))
 def test_view_sources_match_frozen_models(self):
  for p in (ROOT/'systems').glob('*/view-manifest.json'):
   info=json.loads(p.read_text());self.assertEqual(info['model_sha256'],hashlib.sha256(Path(info['frozen_model']).read_bytes()).hexdigest())
   diagrams=p.parent/'diagrams'
   for name in ['state-machine','sequence']:
    self.assertTrue((diagrams/(name+'.puml')).exists());self.assertTrue((diagrams/(name+'.svg')).exists())
   self.assertTrue(list(diagrams.glob('activity-*.svg')))
   for svg in diagrams.glob('*.svg'):self.assertNotIn('Syntax Error?',svg.read_text())
if __name__=='__main__':unittest.main()
