import json
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from http_evidence import Evidence


class Response(BytesIO):
    status = 200


class SnapshotTest(unittest.TestCase):
    def test_mutating_next_order_update_does_not_rewrite_previous_observation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'events.json'
            evidence = Evidence(path)
            order = {'items': [{'status': 1}]}
            with patch('urllib.request.urlopen', return_value=Response(b'{"items":[{"status":1}]}')):
                _, reply = evidence.request('PUT', 'http://localhost/order', order)
            order['items'][0]['status'] = reply['items'][0]['status'] = 2
            evidence.save()
            event = json.loads(path.read_text())[0]
            self.assertEqual(1, event['request']['items'][0]['status'])
            self.assertEqual(1, event['response']['items'][0]['status'])


if __name__ == '__main__':
    unittest.main()
