"""Offline integrity/traceability checks, separate from real business acceptance."""
import sys,json,hashlib,unittest
from pathlib import Path
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from support import OUT
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=[];self.articles=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'href' in a:self.links.append(a['href'])
  if 'id' in a:self.ids.append(a['id'])
  if tag=='article':self.articles+=1
class DeliveryEvidence(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.runs=json.loads((OUT/'evidence/accepted-model-sources.json').read_text());cls.models=json.loads((OUT/'evidence/model-correspondence.json').read_text())
 def test_selected_run_and_test_hashes(self):
  self.assertEqual(len(self.runs),2)
  for r in self.runs:
   self.assertEqual(hashlib.sha256((OUT/r['source']).read_bytes()).hexdigest(),r['sha256'])
   self.assertEqual(hashlib.sha256((OUT/r['test']).read_bytes()).hexdigest(),r['result']['test_sha256'])
   self.assertTrue(r['result']['passed'])
 def test_model_and_snapshot_pointers(self):
  self.assertEqual(len(self.models),19)
  for m in self.models:
   source=json.loads((OUT/m['source']).read_text());model=json.loads((OUT/m['model']).read_text())
   self.assertEqual(m['steps'],model['steps']);self.assertEqual(m['evidence_sha256'],hashlib.sha256((OUT/m['source']).read_bytes()).hexdigest())
   self.assertEqual(source[int(m['verification_pointer'][1:])]['case'],m['case'])
   previous=None
   for step in m['steps']:
    event=source[int(step['evidence_pointer'][1:])]
    self.assertEqual(event['status'],step['status'])
    for part in ['request','response']:
     self.assertEqual(hashlib.sha256(json.dumps(event[part],sort_keys=True).encode()).hexdigest(),step[part+'_sha256'])
    if previous is not None:self.assertGreaterEqual(step['start'],previous)
    previous=step['end']
   for s in m['states']:self.assertEqual(source[int(s['pointer'][1:])],s['snapshot'])
   self.assertIn('no errors',(OUT/m['sysml']).with_name('validation.txt').read_text())
 def test_database_and_failure_claims(self):
  bycase={m['case']:m for m in self.models}
  locked=bycase['database_lock_failure_no_partial_write'];self.assertEqual(len(locked['states']),2)
  self.assertEqual(locked['states'][0]['snapshot']['value'],locked['states'][1]['snapshot']['value'])
  self.assertEqual(set(locked['states'][0]['snapshot']['value']),{'repository','issue','comment','label','issue_label','issue_index'})
  self.assertEqual(locked['steps'][0]['status'],500)
  dim=next(r for r in self.runs if r['system']=='smartfix')['non_http_checks'];self.assertEqual(dim[0]['observation']['case'],'wrong_dimension_preserves_real_collection')
 def test_contract_not_conflated_with_live_coverage(self):
  scale=json.loads((OUT/'evidence/repository-scale.json').read_text());g=next(s for s in scale['systems'] if s['system']=='gitea')
  run=next(r for r in self.runs if r['system']=='gitea')
  self.assertEqual(g['contracts'][0]['count'],run['result']['contract_operations'])
  self.assertEqual(g['contracts'][0]['count'],467)
  self.assertEqual(g['counts']['non_test_source'],284643)
  self.assertFalse(json.loads((OUT/'scope-and-progress.json').read_text())['all_ten_systems_retested_this_round'])
 def test_report_embeds_each_model_and_links_resolve(self):
  parser=Links();text=(OUT/'report.html').read_text();parser.feed(text)
  self.assertEqual(parser.articles,19);self.assertEqual(len(parser.ids),len(set(parser.ids)))
  for path in parser.links:
   if path.startswith(('http:','https:')):continue
   if path.startswith('#'):self.assertIn(path[1:],parser.ids)
   else:self.assertTrue((OUT/path).exists(),path)
  for m in self.models:self.assertIn(m['test_sha256_at_run'],text)
 def test_cleanup_and_sequential_runs(self):
  c=json.loads((OUT/'evidence/final-cleanup.json').read_text())
  self.assertFalse(any(c['ports_listening'].values()));self.assertFalse(c['registered_processes']);self.assertFalse(c['matching_processes'])
  self.assertEqual({r['name']:r['status'] for r in c['vms']},{'services-lab':'Stopped','travel-atlas':'Stopped'})
  sr=next(r for r in self.runs if r['system']=='smartfix');gr=next(r for r in self.runs if r['system']=='gitea')
  stopped=json.loads((OUT/sr['source']).with_name('cleanup.json').read_text())['time']
  first=json.loads((OUT/gr['source']).read_text())[0]['time'];self.assertLess(stopped,first)
if __name__=='__main__':unittest.main(verbosity=2)
