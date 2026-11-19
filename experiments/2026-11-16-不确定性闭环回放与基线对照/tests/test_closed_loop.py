import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from closed_loop import DEFAULT_ROOT, RUNS, Monitor, read_episode, replay, prefix_tree


class RealEvidenceReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episodes = [read_episode(DEFAULT_ROOT / name) for name in RUNS]

    def test_unchanged_prefix_does_not_terminate_as_failure(self):
        ep = self.episodes[0];m = Monitor(ep['baseline']);m.update(ep['reads'][0])
        self.assertIsNone(m.witness)
        self.assertEqual(m.next_action()['action'], 'read_same_cart_at_next_scheduled_probe')

    def test_changed_read_updates_without_manual_edge(self):
        ep = self.episodes[0];m = Monitor(ep['baseline'])
        for row in ep['reads']:m.update(row)
        self.assertEqual(m.witness, '/16')
        self.assertEqual(m.next_action()['action'], 'stop_cart_probing')

    def test_nonreproduction_is_unresolved_at_budget(self):
        result = replay(self.episodes[-1])
        self.assertEqual(result['read_count'], 30)
        self.assertEqual(result['result'], 'no_witness_in_archive')
        self.assertIsNone(result['counterexample_pointer'])
        self.assertIsNone(result['unique_causal_attribution'])

    def test_every_tree_edge_has_real_witness(self):
        tree = prefix_tree(self.episodes)
        known = {(e['run'], r['pointer']) for e in self.episodes for r in e['reads']}
        for edge in tree['edges']:
            self.assertTrue(edge['witnesses'])
            self.assertTrue(all((w['run'],w['pointer']) in known for w in edge['witnesses']))
            self.assertNotEqual(edge['from'], edge['to'])

    def test_hidden_suffix_cannot_change_next_decision(self):
        ep = self.episodes[0]
        m = Monitor(ep['baseline']);m.update(copy.deepcopy(ep['reads'][0]))
        before = m.next_action()
        changed = copy.deepcopy(ep);changed['reads'][1]['values'] = {'irrelevant_hidden_future':999}
        n = Monitor(changed['baseline']);n.update(changed['reads'][0])
        self.assertEqual(before, n.next_action())

    def test_no_claimed_gain_over_existing_baseline(self):
        results = [replay(e) for e in self.episodes]
        self.assertEqual([r['read_count'] for r in results], [2,2,2,30])
        self.assertTrue(all(r['read_count']==r['existing_polling_baseline']['reads'] for r in results))
        self.assertTrue(all(not h['decision_before_read']['allowed_mutation'] for r in results for h in r['history']))


if __name__ == '__main__':unittest.main()
