import hashlib,json,unittest,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ModelSmoke(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.dest=ROOT/(ROOT/'LATEST').read_text().strip();cls.model=json.loads((cls.dest/'model.json').read_text());cls.queries=[json.loads(x) for x in (cls.dest/'queries.jsonl').read_text().splitlines()]
 def test_every_observed_domain_step_matches_frozen_model(self):
  edges={(e['from'],e['input']):e for e in self.model['transitions']}
  for q in self.queries:
   state=self.model['initial']
   for raw in q['steps']:
    edge=edges[state,raw['input']];self.assertEqual(edge['output'],{k:raw[k] for k in ('status','exception','events')});state=edge['to']
 def test_independent_validation_and_frozen_hash(self):
  plan=json.loads((self.dest/'validation-plan.json').read_text());result=json.loads((self.dest/'result.json').read_text())
  train={tuple(s['input'] for s in q['steps']) for q in self.queries if q['phase']=='learning'}
  for word in plan['words']:self.assertNotIn(tuple(word),train)
  self.assertEqual(hashlib.sha256((self.dest/'model.json').read_bytes()).hexdigest(),plan['frozen_sha256'])
  self.assertEqual(result['covered_transitions'],len(self.model['transitions']));self.assertTrue(result['passed'])
 def test_real_cancel_ship_and_event_semantics(self):
  rows=[s for q in self.queries for s in q['steps']]
  paid_cancel=[s for s in rows if s['before']=='Paid' and s['input']=='SetCancelledStatus']
  self.assertTrue(paid_cancel);self.assertTrue(all(s['status']=='Paid' and s['exception']=='OrderingDomainException' for s in paid_cancel))
  repeated=[s for s in rows if s['before']=='Cancelled' and s['input']=='SetCancelledStatus']
  self.assertTrue(repeated);self.assertTrue(all('OrderCancelledDomainEvent' in s['events'] for s in repeated))
  rejected=[s for s in rows if s['before']=='AwaitingValidation' and s['input']=='SetCancelledStatusWhenStockIsRejected']
  self.assertTrue(rejected);self.assertTrue(all(s['status']=='Cancelled' and s['events']==[] for s in rejected))
  shipped=[s for s in rows if s['before']=='Paid' and s['input']=='SetShippedStatus']
  self.assertTrue(shipped);self.assertTrue(all(s['status']=='Shipped' for s in shipped))
 def test_original_sources_and_history_unchanged(self):
  for item in json.loads((ROOT/'source-manifest.json').read_text()):
   self.assertEqual(hashlib.sha256((ROOT/item['copy']).read_bytes()).hexdigest(),item['sha256'])
   self.assertEqual(hashlib.sha256(Path(item['source']).read_bytes()).hexdigest(),item['sha256'])
  result=json.loads((ROOT/'evidence/historical-result.json').read_text());self.assertTrue(result['passed'])
  for item in json.loads((ROOT/'evidence/historical-manifest.json').read_text()):self.assertEqual(hashlib.sha256(Path(item['source']).read_bytes()).hexdigest(),item['sha256'])
 def test_all_diagrams_are_generated_valid_svg(self):
  self.assertEqual(len(list((ROOT/'diagrams').glob('*.svg'))),9)
  self.assertTrue((ROOT/'diagrams/activity-business-trace.svg').exists())
  for path in (ROOT/'diagrams').glob('*.svg'):
   node=ET.parse(path).getroot();self.assertTrue(node.tag.endswith('svg'));self.assertNotIn('Syntax Error',path.read_text())
  trace=json.loads((ROOT/'diagrams/traceability.json').read_text());self.assertEqual(len(trace['state_changing_edges'])+len(trace['unchanged_edges']),42)
 def test_harness_exited(self):
  self.assertEqual(json.loads((self.dest/'cleanup.json').read_text())['exit_code'],0)
if __name__=='__main__':unittest.main()
