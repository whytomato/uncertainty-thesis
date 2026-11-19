"""Check evidence integrity and portable report links without changing services."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit

OUT = Path(__file__).resolve().parents[1]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.ids.update([attrs['id']] if 'id' in attrs else [])
        self.links.extend(attrs[k] for k in ('href', 'src') if k in attrs)


class DeliveryIntegrityTests(unittest.TestCase):
    def test_models_match_raw_events_and_cover_ten_systems(self):
        index = json.loads((OUT / 'models/index.json').read_text())
        systems = set()
        for row in index:
            if 'rejected' in row:
                self.assertNotIn('model', row)
                continue
            with self.subTest(case=row['case']):
                self.assertEqual(0, row['validator_exit'])
                path = OUT / row['model']
                self.assertTrue(path.is_file())
                model = json.loads(path.with_name('behavior.json').read_text())
                raw = (OUT / row['source']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), model['evidence_sha256'])
                self.assertEqual(row['case'], model['scenario'])
                self.assertEqual(row['steps'], len(model['steps']))
                self.assertGreater(row['steps'], 0)
                source = json.loads(raw)
                previous_end = None
                for step in model['steps']:
                    event = source
                    for key in step['evidence_pointer'].strip('/').split('/'):
                        event = event[int(key)] if isinstance(event, list) else event[key]
                    self.assertEqual('http', event['kind'])
                    self.assertEqual(event['status'], step['status'])
                    self.assertEqual(event['method'], step['method'])
                    self.assertEqual(digest(event.get('request')), step['request_sha256'])
                    self.assertEqual(digest(event.get('response')), step['response_sha256'])
                    if previous_end is not None:
                        self.assertGreaterEqual(step['start'], previous_end)
                    previous_end = step['end']
                systems.add(Path(row['source']).parts[1] if row['source'].startswith('evidence/') else 'quarkus')
        self.assertEqual({'petclinic', 'travel', 'quarkus', 'banking', 'shopping',
                          'smartfix', 'eshop', 'boutique', 'aks-store', 'otel'}, systems)

    def test_report_links_resolve_and_scope_is_honest(self):
        page = Links()
        page.feed((OUT / 'report.html').read_text())
        for href in page.links:
            target = urlsplit(href)
            if target.scheme or target.netloc:
                continue
            with self.subTest(link=href):
                if target.path:
                    self.assertTrue((OUT / unquote(target.path)).is_file())
                elif target.fragment:
                    self.assertIn(target.fragment, page.ids)
        progress = json.loads((OUT / 'scope-and-progress.json').read_text())
        self.assertEqual(10, len(progress['systems']))
        # Missing cloud dependencies and recorded failures must remain visible.
        if progress['external_blockers'] or progress['known_failed_contracts']:
            self.assertFalse(progress['all_features_and_dependencies_accepted'])
        index = json.loads((OUT / 'models/index.json').read_text())
        self.assertEqual(sum(r.get('validator_exit') == 0 for r in index),
                         progress['behavior_models_validated'])

    def test_audit_patches_and_live_image_resolution(self):
        rows = json.loads((OUT / 'patches/index.json').read_text())
        self.assertEqual(10, len(rows))
        for row in rows:
            with self.subTest(repo=row['system']):
                raw = (OUT / 'patches' / row['patch']).read_bytes()
                self.assertEqual(row['diff_sha256'], hashlib.sha256(raw).hexdigest())
                for path in row['included_added_files']:
                    self.assertTrue((OUT / path).is_file())
        for vm in ['services-lab', 'travel-atlas']:
            data = json.loads((OUT / 'evidence' / f'image-resolution-{vm}.json').read_text())
            self.assertEqual([], data['unresolved'])


if __name__ == '__main__':
    unittest.main()
