"""Validate claims against frozen evidence, source snapshots and packaged links."""
import hashlib,json,pathlib,sys,unittest,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
O=pathlib.Path(__file__).resolve().parents[1];E=O/'evidence'
sys.path.insert(0,str(O/'tools'))
from compare_mappings import compare
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:
   if a['id'] in self.ids:raise ValueError('Duplicate id '+a['id'])
   self.ids.add(a['id'])
  if 'href' in a:self.links.append(a['href'])
class WeeklyReportTests(unittest.TestCase):
 def test_all_local_links_and_navigation_resolve(self):
  parser=Parser();parser.feed((O/'report.html').read_text())
  for link in parser.links:
   u=urlsplit(link)
   if u.scheme:continue
   if u.path:self.assertTrue((O/unquote(u.path)).is_file(),link)
   if not u.path and u.fragment:self.assertIn(u.fragment,parser.ids)
 def test_source_snapshot_hashes_and_parse_errors(self):
  total=0
  for repo in ['petclinic','travel','heroes']:
   d=json.loads((E/f'{repo}-source-facts.json').read_text());self.assertEqual(d['parse_errors'],[])
   self.assertEqual(d['tracked_changes'],'')
   for f in d['files']:
    raw=(E/'sources'/repo/f['file']).read_bytes()
    self.assertEqual(hashlib.sha256(raw).hexdigest(),f['sha256']);total+=1
  self.assertEqual(total,206)
 def test_runtime_mappings_and_missing_mapping_detection(self):
  d=json.loads((E/'petclinic-source-facts.json').read_text());r=json.loads((E/'live-baseline-final/runtime-mappings.json').read_text())
  result=compare(d,r);self.assertTrue(result['passed']);self.assertEqual(result['matched_count'],14)
  self.assertEqual(len(result['excluded_functional_routes']),1)
  d['facts']=[f for f in d['facts'] if not (f['kind']=='http_mapping' and f['method']=='getOwnerDetails(int)')]
  changed=compare(d,r);self.assertFalse(changed['passed']);self.assertEqual(len(changed['missing_in_source']),1)
 def test_live_outcomes_and_test_totals(self):
  s=json.loads((E/'summary.json').read_text())
  for version,count,status in [('baseline',2,201),('fixed',1,503)]:
   x=next(x for x in s['observations'][version] if x['case']=='lost_response_after_committed_write')
   self.assertEqual(x['backend_writes'],count);self.assertEqual(len(x['persisted_ids']),count)
   self.assertEqual(x['client_status'],status)
   log=(E/s[version+'_log']).read_text();self.assertIn('Ran 4 tests',log);self.assertTrue(log.strip().endswith('OK'))
  self.assertIn('outcome is unknown',s['observations']['fixed'][1]['client_body'])
  roots=[ET.parse(p).getroot() for p in (E/'gateway-surefire').glob('TEST-*.xml')]
  self.assertEqual(sum(int(x.get('tests')) for x in roots),10)
  for key in ['failures','errors','skipped']:self.assertEqual(sum(int(x.get(key)) for x in roots),0)
  self.assertFalse(s['probability_estimated']);self.assertFalse(s['sysml_model_generated'])
 def test_manifest_and_research_sources(self):
  entries=json.loads((O/'manifest-sha256.json').read_text())
  actual={str(p.relative_to(O)) for p in O.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='manifest-sha256.json'}
  self.assertEqual(actual,set(entries))
  for path,digest in entries.items():self.assertEqual(hashlib.sha256((O/path).read_bytes()).hexdigest(),digest,path)
  for p in E.glob('research-*.json'):
   d=json.loads(p.read_text());self.assertEqual(d['fetched_status'],200);self.assertTrue(d['url'].startswith('https://'))
 def test_extension_real_outcomes(self):
  e=E/'extension';s=json.loads((e/'summary.json').read_text())
  for version in ['baseline','fixed']:
   log=(e/f'travel-{version}-test.log').read_text();self.assertIn('Ran 3 tests',log);self.assertTrue(log.strip().endswith('OK'))
   c=next(x for x in s[version] if x.get('case')=='concurrency_characterization')
   self.assertEqual(sum(r['requests'] for r in c['rounds']),160)
   self.assertEqual(c['duplicate_rounds'],7 if version=='baseline' else 0)
   if version=='fixed':
    for r in c['rounds']:self.assertEqual(sorted(r['statuses']),[201]+[409]*15);self.assertEqual(len(r['confirmed_refs']),1)
   restart=next(x for x in s[version] if x.get('case')=='same_mcp_session_after_downstream_restart')
   self.assertEqual(restart['http_after_restart'],404)
   if version=='fixed':self.assertTrue(restart['transport_outage_result']['result']['isError'])
   else:self.assertEqual(restart['transport_outage_result']['error']['message'],'text must not be null')
  roots=[ET.parse(p).getroot() for p in (e/'travel-surefire').rglob('TEST-*.xml')]
  self.assertEqual(sum(int(r.get('tests')) for r in roots),118)
  for key in ['failures','errors','skipped']:self.assertEqual(sum(int(r.get(key)) for r in roots),0)
  self.assertIn('PASS 8',(e/'mcp-regression.log').read_text())
 def test_extension_source_provenance(self):
  e=E/'extension'
  for repo in ['travel','heroes']:
   facts=json.loads((e/f'{repo}-facts-v2.json').read_text());self.assertEqual(facts['parse_errors'],[])
   for row in facts['files']:self.assertEqual(hashlib.sha256((e/'sources'/repo/row['file']).read_bytes()).hexdigest(),row['sha256'])
  self.assertEqual(len(json.loads((e/'heroes-bindings.json').read_text())['bindings']),15)
  self.assertTrue(json.loads((e/'quarkus-generated-provenance.json').read_text())['all_selected_inputs_equal'])
  from compare_travel_bindings import compare as compare_travel
  result=compare_travel(json.loads((e/'travel-bindings.json').read_text()),json.loads((e/'travel-baseline/runtime-mappings.json').read_text()))
  self.assertTrue(result['passed']);self.assertEqual(result['matched_count'],27)
 def test_extension_cleanup_and_failure_preservation(self):
  e=E/'extension';self.assertIn('FAILED (failures=2)',(e/'first-fixed-test.log').read_text())
  self.assertIn('FAILED (errors=1)',(e/'first-baseline-test.log').read_text())
  cleanup=json.loads((e/'cleanup.json').read_text());self.assertTrue(all(not x['listening'] for x in cleanup['ports']))
 def test_report_scope_and_teacher_address(self):
  t=(O/'report.html').read_text()
  for phrase in ['老师您好','14 个注解式 HTTP','本周没有重跑','没有填入默认概率','尚未生成或通过解析器验证','3 个生产文件','10/10','6/6']:
   self.assertIn(phrase,t)
  self.assertTrue((O/'teacher-update.txt').read_text().startswith('老师您好'))
if __name__=='__main__':unittest.main(verbosity=2)
