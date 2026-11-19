"""Offline evidence integrity, not a substitute for the recorded real-service tests."""
from pathlib import Path
import json,hashlib,unittest,urllib.parse
from html.parser import HTMLParser
O=Path(__file__).resolve().parents[1]
def read(p):return json.loads((O/p).read_text())
class Evidence(unittest.TestCase):
 def test_ten_fixed_product_sources(self):
  a=read('evidence/accepted-model-sources.json');self.assertEqual(len(a),10);self.assertEqual(len({x['system'] for x in a}),10)
  checkouts=read('evidence/source-checkouts.json');self.assertTrue(all(not x['product_source_changed'] for x in checkouts))
 def test_all_runtime_tests_hashes_and_cleanup(self):
  runs=read('evidence/accepted-model-sources.json')
  for r in runs:
   self.assertEqual(hashlib.sha256((O/r['source']).read_bytes()).hexdigest(),r['sha256'])
   self.assertEqual(hashlib.sha256((O/r['test']).read_bytes()).hexdigest(),r['result']['test_sha256'])
   self.assertFalse(r['cleanup']['errors']);self.assertFalse(r['cleanup'].get('remaining_running'))
   listening=r['cleanup']['listening'];self.assertFalse(any(listening.values()) if isinstance(listening,dict) else listening)
  ordered=sorted(runs,key=lambda x:x['run']['start'])
  for a,b in zip(ordered,ordered[1:]):self.assertLessEqual(a['cleanup']['time'],b['run']['start'])
 def test_model_pointer_state_and_interval(self):
  for m in read('evidence/model-correspondence.json'):
   ev=read(m['source']);vr=ev[int(m['verification_pointer'][1:])];self.assertEqual(vr['case'],m['case'])
   self.assertEqual(hashlib.sha256((O/m['source']).read_bytes()).hexdigest(),m['evidence_sha256'])
   self.assertTrue((O/m['sysml']).exists());self.assertTrue((O/m['sysml']).with_name('validation.txt').exists());previous=None
   for step in m['steps']:
    e=ev[int(step['evidence_pointer'][1:])];self.assertEqual(e['status'],step['status']);self.assertEqual(e['method'],step['method'])
    for k in ['request','response']:self.assertEqual(hashlib.sha256(json.dumps(e.get(k),sort_keys=True).encode()).hexdigest(),step[k+'_sha256'])
    if previous is not None:self.assertLessEqual(previous,step['start'])
    previous=step['end']
   for side in m['side_evidence']:self.assertEqual(ev[int(side['pointer'][1:])],side['observation'])
   for state in m['states']:self.assertEqual(ev[int(state['pointer'][1:])],state['snapshot'])
 def test_every_product_has_state_fault_recovery_restart(self):
  for r in read('evidence/accepted-model-sources.json'):
   ev=read(r['source']);self.assertTrue(any(x['kind']=='fault_injection' for x in ev),r['system']);self.assertTrue(any(x['kind']=='verified' and 'restart' in x['case'] for x in ev));self.assertTrue(any(x['kind']=='state_snapshot' for x in ev))
   recovery=[m for m in read('evidence/model-correspondence.json') if m['system']==r['system'] and any(k in m['case'] for k in ['recover','retry','reconnect'])]
   self.assertTrue(recovery,r['system'])
   for m in recovery:
    self.assertEqual(len(m['states']),2);self.assertNotEqual(m['states'][0]['snapshot']['value'],m['states'][1]['snapshot']['value']);self.assertTrue(any(200<=s['status']<300 for s in m['steps']))
 def test_report_local_links(self):
  links=[]
  class P(HTMLParser):
   def handle_starttag(self,tag,attrs):
    if tag=='a':links.extend(v for k,v in attrs if k=='href')
  P().feed((O/'report.html').read_text())
  for s in links:
   if not s.startswith(('http:','https:','#')):self.assertTrue((O/urllib.parse.unquote(s.split('#')[0])).exists(),s)
 def test_final_environment_stopped(self):
  c=read('evidence/final-cleanup.json');self.assertFalse(any(c['ports_listening'].values()));self.assertFalse(c['remaining_owned_containers']);self.assertFalse(c['native_process_registry']);self.assertTrue(all(v['status']=='Stopped' for v in c['virtual_machines'] if v['name'] in ['real-business-lab','services-lab','travel-atlas']))
if __name__=='__main__':unittest.main(verbosity=2)
