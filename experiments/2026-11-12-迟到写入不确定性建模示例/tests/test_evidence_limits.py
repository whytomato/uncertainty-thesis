"""Regression checks against the real archived counterexample, no fake outcomes."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from extract_example import extract, events

SOURCE = Path('/Users/whytomato/Desktop/REST接口调研与实测/2026-11-09-十套样本筛选与实测复核/evidence/otel/20261109-185106-7402e/test-190338-8e1c/events.json')


class EvidenceLimits(unittest.TestCase):
    def test_early_snapshot_does_not_leak_later_change(self):
        x = extract(SOURCE, through=13)['uncertainty_annotations']
        self.assertEqual(x['cart_value_change_after_error']['status'], 'not_observed_in_visible_prefix')
        self.assertEqual(x['store_bytes_change_after_error']['status'], 'not_observed_in_visible_prefix')
        self.assertFalse(x['can_conclude_no_future_write'])

    def test_http_and_tool_status_do_not_hide_error_content(self):
        x = extract(SOURCE, through=13)
        self.assertEqual(x['uncertainty_annotations']['outer_http_status'], 200)
        self.assertTrue(x['uncertainty_annotations']['tool_content_error_observed'])
        tools = [m for n in x['ordinary_observation_model']['nodes'] for m in n.get('tool_messages', [])]
        self.assertTrue(any(m['status'] == 'success' and m['content'].startswith('Error') for m in tools))

    def test_later_observation_does_not_invent_cause_or_probability(self):
        x = extract(SOURCE)['uncertainty_annotations']
        self.assertEqual(x['cart_value_change_after_error']['evidence'], ['/16'])
        self.assertEqual(x['store_bytes_change_after_error']['evidence'], ['/17'])
        for k in ('underlying_exception_type', 'internal_retry_count', 'exact_commit_time',
                  'unique_causal_attribution_to_this_attempt', 'future_write_probability'):
            self.assertIsNone(x[k]['value'])

    def test_test_author_labels_cannot_change_result(self):
        original, _ = events(SOURCE)
        changed = copy.deepcopy(original)
        for e in changed:
            if e.get('kind') == 'verified':
                e['case'] = 'all_succeeded_no_uncertainty'
                e['facts'] = {'mutation_retry_count': 999, 'acceptance': 'success'}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'events.json';p.write_text(json.dumps(changed))
            a, b = extract(SOURCE), extract(p)
            self.assertEqual(a['ordinary_observation_model'], b['ordinary_observation_model'])
            self.assertEqual(a['uncertainty_annotations'], b['uncertainty_annotations'])


if __name__ == '__main__':
    unittest.main()
