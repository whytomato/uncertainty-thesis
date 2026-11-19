"""Compare the restored Immich rows with the original fixtures and recorded results."""
from datetime import datetime
from hashlib import sha1, sha256
import json
import math
from pathlib import Path
import struct
import unittest


RUN = (Path(__file__).resolve().parents[1] / "experiments/2026-11-16"
       / "ten-system-behavior/systems/immich/evidence/20261117-184204")


class ImmichVolumeProjection(unittest.TestCase):
    def test_snapshot_agrees_with_independent_http_and_database_records(self):
        folder = RUN / "offline-db"
        rows = json.loads((folder / "business-rows.json").read_text())
        events = [json.loads(line) for line in (RUN / "events.jsonl").read_text().splitlines()]
        by_id = {event["event_id"]: event for event in events}
        uploads = {e["response"]["id"] for e in events if e.get("method") == "POST"
                   and e["url"].endswith("/assets") and "id" in e["response"]}
        self.assertEqual(len(uploads), 11)
        self.assertEqual(uploads, {asset["asset_id"] for asset in rows["assets"]})
        for asset in rows["assets"]:
            with self.subTest(asset=asset["asset_id"]):
                self.assertEqual(by_id[asset["upload_event_id"]]["response"]["id"], asset["asset_id"])
                evidence = by_id[asset["last_asset_read_event_id"]]
                recorded, = json.loads(evidence["rows"])
                self.assertEqual((asset["asset_id"], asset["status"]),
                                 (recorded["id"], recorded["status"]))
                if recorded["deletedAt"] is None:
                    self.assertIsNone(asset["deleted_at"])
                else:
                    self.assertEqual(datetime.fromisoformat(asset["deleted_at"]),
                                     datetime.fromisoformat(recorded["deletedAt"]))
                image = (RUN / asset["fixture"]).read_bytes()
                self.assertEqual(asset["fixture_sha256"], sha256(image).hexdigest())
                self.assertIn(asset["checksum_hex"], (sha1(image).hexdigest(), sha256(image).hexdigest()))
                vector = (folder / asset["embedding"]).read_bytes()
                self.assertEqual(sha256(vector).hexdigest(), asset["vector_sha256"])
                self.assertEqual(asset["vector_dimensions"], 512)
                self.assertTrue(all(math.isfinite(x) for x in struct.unpack("<512f", vector)))
        searches = [e for e in events if e.get("url", "").endswith("/search/smart")]
        self.assertEqual([e["event_id"] for e in searches], [r["event_id"] for r in rows["search_events"]])
        for e, r in zip(searches, rows["search_events"]):
            self.assertEqual(e["request"]["query"], r["query"])
            self.assertEqual([item["id"] for item in e["response"]["assets"]["items"]], r["asset_ids"])
