"""Replay the real read supplement and independently recheck its database observations."""
import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def lines(p):return [json.loads(x) for x in p.read_text().splitlines()]
class ImmichReadConformance(unittest.TestCase):
 def test_frozen_model_and_original_evidence_unchanged(self):
  baseline=json.loads((ROOT/'content/editorial-baseline.json').read_text())
  for ref in baseline['files']:
   with self.subTest(path=ref['path']):self.assertEqual(hashlib.sha256(Path(ref['path']).read_bytes()).hexdigest(),ref['sha256'])
 def test_supplement_covers_two_existing_edges_without_learning(self):
  base=ROOT/'systems/immich';old=base/(base/'LATEST').read_text().strip();d=base/(base/'CONFORMANCE').read_text().strip();r=json.loads((d/'result.json').read_text());plan=json.loads((d/'plan.json').read_text());oldresult=json.loads((old/'result.json').read_text());mp=old/oldresult['model_path'];m=json.loads(mp.read_text());edges={(t['from'],t['input']):t for t in m['transitions']}
  self.assertEqual(hashlib.sha256(mp.read_bytes()).hexdigest(),'c57995f6f28274782ddaf68c89eeff8e77c47bd8d2fb99c4893a98bcb896e1ea')
  self.assertEqual(r['model_sha256'],plan['model_sha256']);self.assertTrue(r['passed']);self.assertTrue(r['model_unchanged']);self.assertEqual((r['sequences'],r['steps'],r['new_business_sequences']),(2,9,0))
  oldcoverage=set()
  for q in lines(old/'queries.jsonl'):
   if q['phase']!='validation-v1':continue
   state=m['initial']
   for step in q['steps']:oldcoverage.add((state,step['input']));state=edges[state,step['input']]['to']
  self.assertEqual(len(oldcoverage),21);coverage=set()
  for q in lines(d/'queries.jsonl'):
   self.assertEqual(q['phase'],'read_transition_conformance');state=m['initial']
   for step in q['steps']:
    edge=edges[state,step['input']];self.assertEqual(step['output'],edge['output']);coverage.add((state,step['input']));state=edge['to']
  self.assertEqual(coverage-oldcoverage,{('s4','observe'),('s9','observe')});self.assertEqual(coverage|oldcoverage,set(edges));self.assertEqual(r['combined_covered_transitions'],23)
  self.assertEqual(oldresult['attempts'][-1]['validation_sequences'],8);self.assertEqual(oldresult['attempts'][-1]['validation_steps'],115)
  cleanup=json.loads((d/'cleanup.json').read_text());self.assertFalse(cleanup['errors']);self.assertFalse(cleanup['running_owned_containers']);self.assertTrue(all(x['closed'] for x in cleanup['ports']))
 def test_target_reads_match_selected_asset_album_and_vector_rows(self):
  base=ROOT/'systems/immich';d=base/(base/'CONFORMANCE').read_text().strip();r=json.loads((d/'result.json').read_text());events=lines(d/'events.jsonl');queries=lines(d/'queries.jsonl')
  for case,q in zip(r['results'],queries):
   self.assertEqual(case['query_id'],q['id']);self.assertEqual(q['steps'][-1]['input'],'observe');end=q['steps'][-1]['last_event']
   db=[e for e in events if e['query_id']==q['id'] and e['kind']=='database_read' and e['event_id']<=end][-3:]
   self.assertEqual(len(db),3);self.assertTrue(all(e['returncode']==0 for e in db));rows,links,vectors=[json.loads(e['rows']) for e in db]
   self.assertEqual(len(rows),1);self.assertEqual(rows[0]['id'],case['asset_id']);self.assertIn(case['album_id'],db[1]['query']);self.assertEqual([v['assetId'] for v in vectors],[case['asset_id']])
   observed={'selected_asset_exists':True,'trashed':rows[0]['deletedAt'] is not None,'asset_status':rows[0]['status'],'album_linked':any(x['assetId']==case['asset_id'] for x in links),'embedding_persisted':True}
   self.assertEqual(observed,q['steps'][-1]['output']['observed']);self.assertTrue(observed['album_linked'])
if __name__=='__main__':unittest.main()
