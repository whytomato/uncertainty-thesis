"""Read original and derived test attachments using only the archive checkout."""
import hashlib
import io
import json
from pathlib import Path
import unittest
import wave


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'experiments/persistent-volumes/test-attachments/files.json'


class VolumeAttachments(unittest.TestCase):
    def test_files_and_evidence_survive_checkout(self):
        records = json.loads(INDEX.read_text())['attachments']
        self.assertEqual(len(records), 100)
        self.assertEqual(len({r['guest_path'] for r in records}), len(records))
        for rec in records:
            with self.subTest(guest=rec['guest_path']):
                data = (ROOT / rec['archive_path']).read_bytes()
                self.assertEqual(len(data), rec['bytes'])
                self.assertEqual(hashlib.sha256(data).hexdigest(), rec['sha256'])
                self.assertTrue((ROOT / rec['test_script']).is_file())
                if 'events' in rec:
                    self.assertTrue((ROOT / rec['events']).is_file())
        tone = next(r for r in records if r['guest_path'].endswith('/research-tone.wav'))
        with wave.open(io.BytesIO((ROOT / tone['archive_path']).read_bytes())) as wav:
            self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()),
                             (1, 2, 8000, 8000))
