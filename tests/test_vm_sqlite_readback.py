"""Check VM readback rows against the original business experiment observations."""
import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'experiments/rest-api-study/vm-sqlite-readback'


class VmSqliteReadback(unittest.TestCase):
    def test_rows_have_matching_trace_and_fields(self):
        inventory = json.loads((DATA / 'inventory.json').read_text())
        self.assertEqual(len(inventory['files']), 20)
        traces = {}
        matched = 0
        exports = 0
        for item in inventory['files']:
            if 'export' not in item:
                self.assertTrue(item['local_reason'])
                continue
            exports += 1
            readback = json.loads((DATA / item['export']).read_text())
            self.assertEqual(item['sha256'], readback['main_sha256'])
            for rel, digest in readback['trace_sha256'].items():
                path = ROOT / rel
                self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest(), rel)
            for table in readback['tables']:
                for match in table['matched_rows']:
                    ref = match['historical_observation']
                    path = ROOT / ref['trace']
                    if path not in traces:
                        traces[path] = ([json.loads(line) for line in path.read_text().splitlines()]
                                        if path.suffix == '.jsonl' else json.loads(path.read_text()))
                    event = traces[path][ref['record_index']]
                    if event['kind'] == 'state_snapshot':
                        candidates = [r for rows in event['value'].values() for r in rows]
                    else:
                        self.assertEqual(event['kind'], 'database_read')
                        rows = event['rows']
                        candidates = json.loads(rows) if isinstance(rows, str) else rows
                    self.assertEqual(set(match['row']), set(table['columns']))
                    self.assertIn(match['row'], candidates)
                    matched += 1
        self.assertEqual(exports, 16)
        self.assertEqual(matched, 109)
