"""Offline provenance regressions, not business acceptance tests."""
from pathlib import Path
import unittest,json,sys,hashlib,re
O=Path(__file__).resolve().parents[1];sys.path.insert(0,str(O/'tools'))
from measure_all import effective_category,graphql_root_fields
class ScreeningIntegrity(unittest.TestCase):
 def test_java_sample_package_is_application(self):
  self.assertEqual(effective_category('service/src/main/java/org/samples/petclinic/web/Owner.java','public class Owner {}'),'non_test_source')
 def test_kotlin_sample_package_is_application(self):
  self.assertEqual(effective_category('service/src/main/kotlin/io/sample/Location.kt','class Location'),'non_test_source')
 def test_web_scripts_are_application(self):
  self.assertEqual(effective_category('gateway/src/main/resources/static/scripts/pages/Main.js','const main=1'),'non_test_source')
 def test_real_example_directory_stays_separate(self):
  self.assertEqual(effective_category('examples/client.py','print(1)'),'example_or_documentation_code')
 def test_original_tests_are_not_implementation(self):
  self.assertEqual(effective_category('service/src/test/java/org/samples/FooTest.java','class FooTest {}'),'test')
 def test_graphql_argument_lines_are_not_operations(self):
  schema='type Query {\n  search(\n    filter: Filter\n    page: Int!\n  ): Results!\n  status: String!\n}'
  self.assertEqual([f['name'] for f in graphql_root_fields(schema)],['search','status'])
 def test_ten_unique_and_original_priority(self):
  s=json.loads((O/'selection.json').read_text())['selected'];self.assertEqual(len({x['system'] for x in s}),10);self.assertEqual(sum(x['original'] for x in s),6)
  self.assertFalse(any(x['full_dependency_acceptance'] for x in s))
 def test_trace_bytes_and_no_overlap(self):
  for f in json.loads((O/'evidence/figure-index.json').read_text()):
   source = O.parent / f['source'].split('/outputs/', 1)[1]
   self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),f['source_sha256'])
   for a,b in zip(f['steps'],f['steps'][1:]):self.assertLessEqual(a['end'],b['start'])
 def test_figures_are_observed_not_invented(self):
  for f in json.loads((O/'evidence/figure-index.json').read_text()):
   spec=json.loads((O/f['spec']).read_text());self.assertEqual(len(spec['nodes']),len(f['steps']));self.assertEqual(len(spec['edges']),max(0,len(f['steps'])-1))
   for node,step in zip(spec['nodes'],f['steps']):self.assertEqual(node['tag'],step['pointer']);self.assertEqual(node['label'],step['method']+' → '+str(step['status']))
 def test_figures_have_nine_checks_and_no_warnings(self):
  for r in json.loads((O/'evidence/figure-receipts.json').read_text()):
   self.assertEqual(r.get('spec_sha256'),hashlib.sha256((O/r['spec']).read_bytes()).hexdigest())
   self.assertEqual(r['validation_exit'],0);self.assertEqual(r['delivery_exit'],0);self.assertEqual(len(r['validation']['checks']),9);self.assertEqual(r['validation']['composition']['summary'],{'errors':0,'warnings':0})
 def test_new_runtime_acceptance_requires_real_ml(self):
  summary=O/'evidence/run-summary.json'
  if not summary.exists():self.skipTest('live phase not finalized')
  accepted=[r for r in json.loads(summary.read_text()) if r['strict_business_and_ml_pass']]
  self.assertTrue(accepted)
  for row in accepted:
   self.assertTrue(row['result']['ml_verified']);self.assertIn('real_ml_vector_and_semantic_search',row['verified_cases'])
   self.assertEqual(row['execution_test_sha256'],row['result']['test_sha256'])
 def test_ai_models_match_execution_and_database_evidence(self):
  for model in json.loads((O/'evidence/live-model-correspondence.json').read_text()):
   if not model.get('ai_live'):continue
   source=O/model['source'];events=json.loads(source.read_text());self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),model['source_sha256'])
   self.assertEqual(hashlib.sha256((O/model['test']).read_bytes()).hexdigest(),model['test_sha256_at_run'])
   verification=events[int(model['verification_pointer'].strip('/'))];self.assertEqual(verification['kind'],'verified');self.assertEqual(verification['facts'],model['facts'])
   self.assertEqual(model['database_snapshot_count'],sum(x['event']['kind']=='database_read' for x in model['side_evidence']))
   if model['database_snapshot_count']==0:self.assertIn('API readback only',model['database_evidence_scope'])
 def test_stars_have_time_and_fixed_commit(self):
  for s in json.loads((O/'selection.json').read_text())['selected']:
   self.assertIsInstance(s['stars']['stars'],int);self.assertRegex(s['stars']['collected_at_utc'],r'^2026-11-09T');self.assertRegex(s['source']['commit'],r'^[a-f0-9]{40}$')
 def test_report_relative_links_exist(self):
  from html.parser import HTMLParser
  class Links(HTMLParser):
   links=[]
   def handle_starttag(self,tag,attrs):
    for key,v in attrs:
     if key in ['href','src']:self.links.append(v)
  p=Links();p.feed((O/'report.html').read_text())
  for rel in p.links:
   if not rel.startswith(('http://','https://','#','/')):self.assertTrue((O/rel).exists(),rel)
if __name__=='__main__':unittest.main()
