import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'tools' / 'trace_to_behavior.py'
spec = importlib.util.spec_from_file_location('trace_to_behavior', MODULE)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class ObservedBehaviorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_trace(self, events, case='checked'):
        source = self.root / 'events.json'
        source.write_text(json.dumps(events))
        before = source.read_bytes()
        result = generator.generate(source, self.root / 'model', case)
        self.assertEqual(before, source.read_bytes())
        self.assertEqual(hashlib.sha256(before).hexdigest(), result['evidence_sha256'])
        return result

    def http(self, time=10, seconds=1, status=200):
        return dict(kind='http', time=time, seconds=seconds, status=status,
                    method='POST', url='http://localhost:1234/orders',
                    request={'item': 1}, response={'error': 'unavailable'})

    def test_failure_response_and_provenance_preserved(self):
        result = self.run_trace([self.http(status=503), {'kind': 'verified', 'case': 'checked'}])
        self.assertEqual(503, result['steps'][0]['status'])
        self.assertEqual('/0', result['steps'][0]['evidence_pointer'])
        self.assertIn('observed HTTP 503', (self.root / 'model/behavior.sysml').read_text())

    def test_concurrent_requests_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            self.run_trace([self.http(), self.http(time=10.5), {'kind': 'verified', 'case': 'checked'}])
        self.assertFalse((self.root / 'model').exists())

    def test_missing_duration_rejected(self):
        event = self.http()
        del event['seconds']
        with self.assertRaisesRegex(ValueError, 'duration'):
            self.run_trace([event, {'kind': 'verified', 'case': 'checked'}])

    def test_submillisecond_overlap_not_silently_tolerated(self):
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            self.run_trace([self.http(), self.http(time=10.9999), {'kind': 'verified', 'case': 'checked'}])

    def test_nonfinite_duration_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duration'):
            self.run_trace([self.http(seconds=float('nan')), {'kind': 'verified', 'case': 'checked'}])

    def test_ambiguous_case_rejected(self):
        events = [self.http(), {'kind': 'verified', 'case': 'checked'}] * 2
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            self.run_trace(events)

    def test_unverified_tail_not_claimed(self):
        events = [self.http(), {'kind': 'verified', 'case': 'checked'}, self.http(time=20)]
        self.assertEqual(1, len(self.run_trace(events)['steps']))

    def test_changed_response_changes_provenance(self):
        events = [self.http(), {'kind': 'verified', 'case': 'checked'}]
        first = self.run_trace(events)
        events[0]['response'] = {'id': 27}
        second = self.run_trace(events)
        self.assertNotEqual(first['evidence_sha256'], second['evidence_sha256'])
        self.assertNotEqual(first['steps'][0]['response_sha256'], second['steps'][0]['response_sha256'])

    def test_explicit_case_mapping_preserves_raw_interval(self):
        event = self.http()
        event.update(start=9, end=10, case_id='checked')
        document = {'events': [event], 'cases': [{'case_id': 'checked', 'verified': True, 'event_indexes': [0]}]}
        result = self.run_trace(document)
        self.assertEqual('/events/0', result['steps'][0]['evidence_pointer'])
        self.assertEqual(9, result['steps'][0]['start'])
        document['cases'][0]['case_id'] = 'different'
        with self.assertRaisesRegex(ValueError, 'unrelated'):
            self.run_trace(document, 'different')

    def test_conflicting_explicit_interval_rejected(self):
        event = self.http()
        event.update(start=8, end=10)
        with self.assertRaisesRegex(ValueError, 'disagrees'):
            self.run_trace([event, {'kind': 'verified', 'case': 'checked'}])


if __name__ == '__main__':
    unittest.main()
