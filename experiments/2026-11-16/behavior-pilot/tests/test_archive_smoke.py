"""Real archive replay plus explicit evidence corruption regressions; no live SUT."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class ArchiveSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build.build()
        cls.raw, cls.prefix = build.read_events(build.ROOT/'fixtures/otel-test-190338-8e1c.json')

    def extract(self, events):
        return build.otel_episodes(events, self.prefix, 'mutation')[0]

    def test_all_real_sources_have_verified_hashes_and_are_accounted_for(self):
        self.assertEqual(len(self.result['inventory']), 11)
        for item in self.result['inventory']:
            self.assertEqual(hashlib.sha256((build.ROOT/item['file']).read_bytes()).hexdigest(), item['sha256'])
        self.assertEqual(len(self.result['episodes']['otel']), 7)
        self.assertEqual(len(self.result['episodes']['petclinic']), 4)

    def test_every_real_trace_replays_and_every_edge_has_a_source(self):
        for system, model in self.result['models'].items():
            episodes = {e['id']:e for e in self.result['episodes'][system]}
            for episode in episodes.values():
                self.assertTrue(build.replay(model, episode['steps']))
            for edge in model['transitions']:
                self.assertTrue(edge['evidence'])
                for evidence in edge['evidence']:
                    source = episodes[evidence['episode']]
                    self.assertTrue(any(s['pointer']==evidence['pointer'] and s['input']==edge['input'] and s['output']==edge['output'] for s in source['steps']))

    def test_failed_and_unclassified_runs_are_not_filtered(self):
        episodes=self.result['episodes']['otel']
        self.assertEqual(sum(e['source_run_passed'] is False for e in episodes),3)
        self.assertEqual(sum(e['source_run_passed'] is None for e in episodes),3)

    def test_outer_200_and_tool_success_do_not_hide_error(self):
        episode=self.extract(self.raw)
        output=next(s['output'] for s in episode['steps'] if s['pointer']=='/12')
        self.assertEqual(output['http_status'],200)
        self.assertEqual(output['tool_messages'][0]['status'],'success')
        self.assertTrue(output['tool_messages'][0]['error_prefix_observed'])

    def test_unobserved_future_does_not_change_early_prefix(self):
        early=self.extract(self.raw[:16])
        full=self.extract(self.raw)
        self.assertEqual(early['steps'],[s for s in full['steps'] if int(s['pointer'].split('/')[-1])<16])
        self.assertFalse(any(s['output'].get('cart_values')=={'0PUK6V6EV0':3} for s in early['steps']))

    def test_future_baseline_change_does_not_rewrite_earlier_read(self):
        changed=copy.deepcopy(self.raw)
        changed[10]['protobuf_hex']='ff'
        original=self.extract(self.raw); mutated=self.extract(changed)
        self.assertEqual([s for s in original['steps'] if int(s['pointer'][1:])<10],
                         [s for s in mutated['steps'] if int(s['pointer'][1:])<10])

    def test_acceptance_and_retry_claims_are_not_model_features(self):
        changed=copy.deepcopy(self.raw)
        for event in changed:
            event['verified']=False;event['source_run_passed']=True;event['mutation_retry_count']=999
            if event.get('kind')=='verified':event['case']='fabricated-success'
        self.assertEqual(self.extract(self.raw)['steps'],self.extract(changed)['steps'])

    def test_missing_db_read_is_unavailable_not_unchanged(self):
        changed=copy.deepcopy(self.raw);changed[13].pop('protobuf_hex')
        output=next(s['output'] for s in self.extract(changed)['steps'] if s['pointer']=='/13')
        self.assertEqual(output['bytes_vs_pre_fault'],'unavailable')
        self.assertIsNone(output['quantity'])

    def test_failed_or_wrong_target_cart_read_is_not_state_two(self):
        for mutation in ('status','identity','items'):
            changed=copy.deepcopy(self.raw)
            if mutation=='status':changed[15]['status']=503
            elif mutation=='identity':changed[15]['response']['userId']='unrelated-user'
            else:changed[15]['response'].pop('items')
            output=next(s['output'] for s in self.extract(changed)['steps'] if s['pointer']=='/15')
            self.assertIsNone(output['cart_values']);self.assertFalse(output['observation_available'])

    def test_real_cart_branch_preserves_two_and_three_and_times(self):
        model=self.result['models']['otel']
        branches=[b for b in model['observed_output_branches'] if b['input'].get('read')=='cart']
        self.assertEqual(len(branches),1)
        outputs=[e['output']['cart_values'] for e in model['transitions'] if e['from']==branches[0]['state'] and e['to'] in branches[0]['targets']]
        self.assertEqual({v['0PUK6V6EV0'] for v in outputs},{2,3})
        negative=next(e for e in self.result['episodes']['otel'] if '190909' in e['id'])
        self.assertGreater(negative['steps'][-1]['seconds_relative_to_response'][1],92)
        self.assertNotIn('terminal',model['states'][-1])

    def test_second_writes_are_present_and_not_called_no_retry(self):
        for ep in self.result['episodes']['otel']:
            if '185636' in ep['id'] or '191155' in ep['id']:
                additions=[s for s in ep['steps'] if any(t['name']=='add_to_cart' for t in s['output'].get('tool_messages',[]))]
                self.assertEqual(len(additions),2)

    def test_petclinic_uses_target_row_presence_not_total_row_count(self):
        episodes=self.result['episodes']['petclinic']
        final_counts=[next(s['output']['matching_owner_rows'] for s in reversed(e['steps']) if 'matching_owner_rows' in s['output']) for e in episodes]
        self.assertEqual(final_counts,[0,1,0,1])
        # The recovery request concerns a different owner, not late completion of failed request.
        failed=next(e for e in episodes if e['id'].endswith('request-7'))
        recovered=next(e for e in episodes if e['id'].endswith('request-11'))
        self.assertNotEqual(failed['id'],recovered['id'])

    def test_overlap_is_rejected(self):
        changed=copy.deepcopy(self.raw);changed[12]['start']=changed[11]['time']-1
        with self.assertRaises(ValueError):build.validate_order(changed)

    def test_unseen_path_is_not_completed(self):
        episode=self.result['episodes']['otel'][0]
        changed=copy.deepcopy(episode['steps'])
        changed[-1]['output']={'invented':'state'}
        self.assertFalse(build.replay(self.result['models']['otel'],changed))


if __name__=='__main__':unittest.main()
