"""Exercise the real pinned AALpy algorithm on archived I/O evidence."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build
import learn


class LearningSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=build.build()
        cls.result=learn.run()

    def test_real_learner_replays_all_sources_without_input_completion(self):
        self.assertEqual(self.result['aalpy_version'],'2.0.0')
        self.assertIsNone(self.result['input_completeness'])
        for system,models in self.result['models'].items():
            for model in models.values():
                self.assertEqual(model['source_trace_replay_count'],len(self.source['episodes'][system]))
                self.assertTrue(all(e['observed_occurrences'] for e in model['transitions']))

    def test_unobserved_path_is_labelled_as_hypothesis_not_evidence(self):
        for system,models in self.result['models'].items():
            for model in models.values():
                witness=model['unobserved_path_witness']
                self.assertIsNotNone(witness)
                self.assertFalse(build.replay(self.source['models'][system],witness))
                current={model['initial_state']}
                for step in witness:
                    current={e['to'] for e in model['transitions'] if e['from'] in current and e['input']==step['input'] and e['output']==step['output']}
                    self.assertTrue(current)

    def test_prefix_closure_retains_conflicting_outputs(self):
        traces=learn.encode(self.source['episodes']['otel'])
        all_traces={tuple(t) for t in traces}
        for trace in traces:
            for length in range(1,len(trace)+1):self.assertIn(tuple(trace[:length]),all_traces)
        from collections import defaultdict
        outputs=defaultdict(set)
        for trace in traces:
            outputs[tuple(pair[0] for pair in trace)].add(trace[-1][1])
        self.assertTrue(any(any('"cart_values":{"0PUK6V6EV0":2}' in out for out in values) and any('"cart_values":{"0PUK6V6EV0":3}' in out for out in values) for values in outputs.values()))


if __name__=='__main__':unittest.main()
