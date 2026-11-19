"""Offline provenance checks. They do not re-execute business services."""
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

OUT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('mapper', OUT/'tools/map_behavior_evidence.py')
mapper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mapper)


class EvidenceCorrespondenceTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((OUT/'evidence/model-correspondence/behavior-evidence-map.json').read_text())['models']

    def test_every_indexed_model_and_rejection_is_accounted_for(self):
        original = json.loads((OUT/'models/index.json').read_text())
        self.assertEqual({(r['source'],r['case']) for r in original},
                         {(r['source'],r['case']) for r in self.rows})
        for row in self.rows:
            self.assertEqual(row['source_sha256'], mapper.digest(row['source']))
            if 'model' in row:
                self.assertEqual(row['model_sha256'], mapper.digest(row['model']))
                self.assertEqual(0,row['validator_exit'])

    def test_steps_and_state_values_are_derived_from_exact_raw_pointers(self):
        for row in self.rows:
            for step in row.get('steps',[]):
                with self.subTest(case=row['case'],step=step['id']):
                    event=mapper.resolve(mapper.load(step['source']),step['pointer'])
                    self.assertEqual(event['method'],step['method'])
                    self.assertEqual(event['status'],step['status'])
                    self.assertEqual(mapper.states(event.get('request')),step['request_states'])
                    self.assertEqual(mapper.states(event.get('response')),step['response_states'])

    def test_side_evidence_has_matching_hash_and_identifiers(self):
        for row in self.rows:
            for support in row.get('support',[]):
                with self.subTest(case=row['case'],pointer=support['pointer']):
                    self.assertEqual(mapper.digest(support['source']),support['source_sha256'])
                    event=mapper.resolve(mapper.load(support['source']),support['pointer'])
                    self.assertEqual(mapper.states(event),support['states'])
                    if support['linkage']=='exact_identifier_join':
                        self.assertTrue(support['shared_identifiers'])
                        self.assertLessEqual(set(support['shared_identifiers']),mapper.identifiers(event))

    def test_identifiers_do_not_join_unrelated_numeric_ids_or_scores(self):
        self.assertEqual(set(),mapper.identifiers({'id':1,'status':1,'balance':100,'message':'200'}))
        self.assertEqual({'TKT-1002'},mapper.identifiers({'ticket_id':'TKT-1002'}))

    def test_known_weak_evidence_is_explicit(self):
        rows={r['case']:r for r in self.rows}
        self.assertTrue(rows['aks_order_state_1']['warnings'])
        self.assertTrue(rows['otel_order_trace_correlated']['warnings'])
        self.assertTrue(rows['banking_reject_self_transfer']['warnings'])
        self.assertTrue(rows['smartfix_missing_safety_model']['tests'])
        self.assertTrue(rows['smartfix_missing_safety_model']['warnings'])

    def test_source_scale_sums_are_auditable(self):
        repos=mapper.load('evidence/model-correspondence/repository-scale.json')['repositories']
        self.assertEqual(10,len(repos))
        for repo in repos:
            for category,total in repo['source_nonblank'].items():
                self.assertEqual(total,sum(f['nonblank_lines'] for f in repo['source_files'] if f['category']==category))


if __name__=='__main__':
    unittest.main()
