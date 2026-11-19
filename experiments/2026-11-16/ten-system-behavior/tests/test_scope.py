import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ScopeSmoke(unittest.TestCase):
 def test_ten_systems_retained(self):
  systems=json.loads((ROOT/'inventory.json').read_text())['systems']
  self.assertEqual({s['system'] for s in systems},{'petclinic','quarkus','banking','eshop','otel','aks-store','onyx','weknora','wrenai','immich'})
  for s in systems:
   self.assertTrue(s['business_scope']);self.assertTrue(s['evidence_inventory']);self.assertTrue(s['source_inventory'])
 def test_source_and_run_evidence_not_invented(self):
  for s in json.loads((ROOT/'inventory.json').read_text())['systems']:
   for e in s['evidence_inventory']+s['source_inventory']:
    p=Path(e['path']);self.assertTrue(p.is_file());self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),e['sha256'])
 def test_all_ten_scopes_have_accepted_live_evidence_and_views(self):
  systems=json.loads((ROOT/'inventory.json').read_text())['systems']
  self.assertEqual(len(systems),10)
  self.assertTrue(all(s['complete'] for s in systems),[s['system'] for s in systems if not s['complete']])
 def test_completion_requires_all_four_acceptance_gates(self):
  for s in json.loads((ROOT/'inventory.json').read_text())['systems']:
   if s['complete']:
    for k in ['uml_activity_verified','uml_state_machine_verified','uml_sequence_verified','fresh_business_validation']:self.assertTrue(s[k],(s['system'],k))
if __name__=='__main__':unittest.main()
