import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "experiments/2026-11-19-十系统状态与不确定性/状态与不确定性/证据"
RESULT = ROOT / "experiments/2026-11-23-immich-search"


class ImmichSearchEvidence(unittest.TestCase):
    def generate(self, directory, output):
        return subprocess.run([sys.executable, str(ROOT / "src/immich_search_model.py"),
                               str(directory), str(output)], capture_output=True)

    def test_archived_workflows_and_every_event_reference(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "result.sysml"
            run = self.generate(EVIDENCE, output)
            self.assertEqual(run.returncode, 0, run.stderr)
            model = output.read_text(encoding="utf-8")
            self.assertEqual(model, (RESULT / "search.sysml").read_text(encoding="utf-8"))
            self.assertEqual(model.count("action def "), 2)
            miss = model.split("action def Workflow_MissVectorUnlinked_HitVectorLinked {")[1].split("then done;")[0]
            self.assertLess(miss.index("readAlbumUnlinked_0"), miss.index("searchHit_1"))
            self.assertLess(miss.index("searchHit_1"), miss.index("readAlbumLinked_1"))
            self.assertIn("Index commit order relative to search: unknown", model)
            rows = json.loads((EVIDENCE / "immich-原始记录摘录.json").read_text(encoding="utf-8"))
            for line, row in enumerate(rows, 1):
                for event in row["ids"]:
                    self.assertRegex(model, rf"L{line}/E{event}\b")

    def test_conflicting_readback_preserves_previous_output(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            probe = "immich-probe.jsonl"
            excerpt = "immich-原始记录摘录.json"
            (directory / probe).write_bytes((EVIDENCE / probe).read_bytes())
            rows = json.loads((EVIDENCE / excerpt).read_text(encoding="utf-8"))
            rows[1]["album"] = True
            (directory / excerpt).write_text(json.dumps(rows), encoding="utf-8")
            output = directory / "saved.sysml"
            output.write_bytes(b"previous")
            run = self.generate(directory, output)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"line 2", run.stderr)
            self.assertEqual(output.read_bytes(), b"previous")

    def test_probe_orders_reads_and_only_links_a_returned_target(self):
        observe = run_path(str(RESULT / "probe.py"))["observe"]
        asset = "00000000-0000-4000-8000-000000000001"
        for paired, hit in [(True, False), (False, True)]:
            with self.subTest(paired=paired, hit=hit):
                sul = Mock(qid=1, eid=0, album="test", pic=b"a", meta={})
                operations = []
                def call(method, path, *args, **kwargs):
                    operations.append(path)
                    sul.eid += 1
                    if path == "/assets":
                        return {"id": asset, "status": "created"}
                    if path == "/search/smart":
                        return {"assets": {"items": [{"id": asset if hit else "other"}]}}
                    self.assertEqual(args[0], {"ids": [asset]})
                def sql(statement, database):
                    self.assertIn(asset, statement)
                    operations.append("sql")
                    sul.eid += 1
                    return [{"assetId": asset}] if "/search/smart" in operations else []
                sul.call.side_effect = call
                sul.sql.side_effect = sql
                sul.snapshot.return_value = {"album_linked": hit}
                row = observe(sul, paired)
                expected = ["/assets"] + (["sql"] if paired else []) + ["/search/smart", "sql"]
                self.assertEqual(operations, expected + (["/albums/test/assets"] if hit else []))
                self.assertEqual(row["album_linked"], hit)
                self.assertLessEqual(row["search"]["end"], row["after"]["start"])
                self.assertTrue(row["after"]["present"])
                if paired:
                    self.assertFalse(row["before"]["present"])
                    self.assertLessEqual(row["before"]["end"], row["search"]["start"])
                else:
                    self.assertIsNone(row["before"])
