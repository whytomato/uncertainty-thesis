"""Regression checks on the real archived OTel runs (read-only)."""
import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import learn_otel_model as L  # noqa: E402

ALLOWED_INPUTS = ('add(', 'cart_read@', 'get_cart_tool', 'stop(', 'start(')


def accepts(start, edges, steps):
    cur = {start}
    for inp, out, _ in steps:
        cur = {t for (s, (i, o), t) in edges if s in cur and i == inp and o == out}
        if not cur:
            return False
    return True


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tr = {v: [L.symbolize(r, v) for r in L.RUNS] for v in (True, False)}
        cls.models = {v: L.learn(cls.tr[v], 2) for v in (True, False)}

    def test_sources_hash_match(self):
        for t in self.tr[True]:
            self.assertEqual(t['sha256'], hashlib.sha256(Path(t['source']).read_bytes()).hexdigest())

    def test_only_observable_symbols(self):
        for t in self.tr[True]:
            for inp, out, _ in t['steps']:
                self.assertTrue(inp.startswith(ALLOWED_INPUTS), inp)
                self.assertNotIn('verified', inp + out)

    def test_every_training_trace_is_accepted(self):
        for v in (True, False):
            start, _, edges, _ = self.models[v]
            for t in self.tr[v]:
                self.assertTrue(accepts(start, edges, t['steps']), t['run'])

    def test_late_write_branch_learned_not_drawn(self):
        _, _, edges, _ = self.models[False]
        pts = [u for u in L.uncertainty_points(edges)
               if u['kind'] == 'output_nondeterminism' and u['input'] == 'cart_read@[10,30)s']
        self.assertEqual(len(pts), 1)
        support = {a['output']: len(a['runs']) for a in pts[0]['alternatives']}
        self.assertEqual(support, {'q=3': 3, 'q=2': 1})

    def test_censored_run_is_not_called_no_write(self):
        notes = L.run_annotations(self.tr[True])
        n = notes['test-190220-38ca']['failed_add_effect']
        self.assertEqual(n['status'], 'not_observed_within_window')
        _, _, _, ended = self.models[True]
        self.assertTrue(any('test-190220-38ca' in r and len(r) == 1 for r in ended.values()))

    def test_arithmetic_attributions_are_marked_inferred(self):
        notes = L.run_annotations(self.tr[True])
        for run in ('test-185636-6989', 'test-191155-0ce5'):
            self.assertEqual(notes[run]['failed_add_effect']['status'], 'inferred_by_arithmetic_only')


if __name__ == '__main__':
    unittest.main()
