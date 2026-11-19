"""Regression checks against actual Petclinic records and generated model."""
import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from adapter import project,canonical,ALPHABET
from audit import latest,jsonl,audit
from runtime import ROOT,sha

class EvidenceSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dest=latest();cls.events={e['event_id']:e for e in jsonl(cls.dest/'http.jsonl')}
        cls.queries=jsonl(cls.dest/'queries.jsonl');cls.model=json.loads((cls.dest/'model.json').read_text())
    def test_model_predicts_all_real_training_and_heldout_traces(self):
        report=audit(self.dest)
        self.assertEqual(report['trace_replay_mismatches'],[])
        self.assertEqual(report['transitions_with_training_evidence'],report['transitions'])
    def test_holdout_is_new_and_model_was_not_changed(self):
        v=json.loads((self.dest/'validation.json').read_text())
        self.assertEqual(v['failed_sequences'],0);self.assertGreaterEqual(v['new_sequences'],100)
        self.assertEqual(sha(self.dest/'model.json'),v['model_sha256'])
        train={tuple(s['input'] for s in q['steps']) for q in self.queries if q['phase']!='heldout'}
        self.assertFalse(any(tuple(r['word']) in train for r in v['results']))
    def test_every_snapshot_recomputes_from_raw_http(self):
        for q in self.queries:
            for s in q['steps']:
                a,b=[self.events[i] for i in s['after']['events']]
                self.assertEqual(project(a,b,s['refs_after']['owner'],s['refs_after']['pet']),s['after']['value'])
    def test_missing_observation_cannot_become_empty(self):
        s=next(s for q in self.queries for s in q['steps'] if s['after']['value']['selected_pet_present'])
        a,b=[copy.deepcopy(self.events[i]) for i in s['after']['events']]
        for bad in (dict(a,status=503),dict(a,response={}),dict(a,response={'id':-1,'pets':[]})):
            with self.assertRaises(ValueError):project(bad,b,s['refs_after']['owner'],s['refs_after']['pet'])
        b['response'][0:]=[{'petId':-1}]
        with self.assertRaises(ValueError):project(a,b,s['refs_after']['owner'],s['refs_after']['pet'])
    def test_illegal_order_is_observed_not_manually_rejected(self):
        steps=[s for q in self.queries for s in q['steps']]
        orphan=[s for s in steps if s['input']=='add_visit' and not s['before']['value']['selected_pet_present']]
        self.assertTrue(orphan)
        self.assertTrue(all(self.events[s['action_event']]['status']==201 for s in orphan))
        failed_pet=[s for s in steps if s['input']=='add_pet' and not s['before']['value']['owner_present']]
        self.assertTrue(failed_pet);self.assertTrue(all(self.events[s['action_event']]['status']==404 for s in failed_pet))
    def test_repeated_creates_really_call_service_and_keep_distinct_ids(self):
        for q in self.queries:
            ids=[self.events[s['action_event']]['response']['id'] for s in q['steps'] if s['input']=='add_pet' and self.events[s['action_event']]['status']==201]
            self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(any(sum(s['input']=='add_pet' for s in q['steps'])>=5 for q in self.queries if q['phase']=='heldout'))
    def test_database_matches_all_successful_writes(self):
        d=json.loads((self.dest/'database-audit.json').read_text())
        for table in ('owners','pets','visits'):
            self.assertGreater(d[table]['expected_created_rows'],0)
            self.assertFalse(d[table]['mismatches']);self.assertFalse(d[table]['unexpected_ids'])
    def test_previous_archive_preserved_and_replayed(self):
        m=json.loads((ROOT/'historical/manifest.json').read_text())
        self.assertEqual(sha(ROOT/m['copy']),m['sha256'])
        self.assertTrue(json.loads((self.dest/'history-replay.json').read_text())['status_match'])
    def test_processes_stopped_and_ports_closed(self):
        c=json.loads((self.dest/'cleanup.json').read_text())
        self.assertFalse(c['listening_ports_after_cleanup'])
        self.assertTrue(all(p['exit_code'] is not None for p in c['processes']))
    def test_transition_table_has_learned_state_ids_and_full_alphabet(self):
        for state in self.model['states']:
            outgoing=[t for t in self.model['transitions'] if t['from']==state['id']]
            self.assertEqual({t['input'] for t in outgoing},set(ALPHABET))
        self.assertGreater(len(self.model['states']),1)
    def test_all_transitions_validated_in_a_second_fresh_environment(self):
        p=ROOT/(ROOT/'CONFORMANCE').read_text().strip()
        r=json.loads((p/'result.json').read_text())
        self.assertEqual(r['model_sha256'],sha(self.dest/'model.json'))
        self.assertTrue(r['frozen_model_unchanged'])
        self.assertEqual(r['mismatched_sequences'],0)
        self.assertEqual(r['covered_transitions'],len(self.model['transitions']))
        old={tuple(s['input'] for s in q['steps']) for q in self.queries}
        self.assertFalse(any(tuple(r['word']) in old for r in r['results']))
        self.assertFalse(json.loads((p/'cleanup.json').read_text())['listening_ports_after_cleanup'])
    def test_distinct_states_have_different_future_outputs(self):
        # Verify distinguishability in the hypothesis, not equivalence to all real behavior.
        from conformance import load_model
        model=load_model(self.model)
        for i,a in enumerate(model.states):
            for b in model.states[i+1:]:
                todo=[(a,b)];seen=set();distinguished=False
                while todo and not distinguished:
                    x,y=todo.pop()
                    if (x.state_id,y.state_id) in seen:continue
                    seen.add((x.state_id,y.state_id))
                    for letter in ALPHABET:
                        if x.output_fun[letter]!=y.output_fun[letter]:distinguished=True;break
                        todo.append((x.transitions[letter],y.transitions[letter]))
                self.assertTrue(distinguished,(a.state_id,b.state_id))

if __name__=='__main__':unittest.main()
