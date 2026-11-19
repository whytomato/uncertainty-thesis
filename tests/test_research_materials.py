"""Verify that source excerpts, figure inputs and papers can be read from a checkout."""
import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "experiments/rest-api-study/outputs"


class ResearchMaterials(unittest.TestCase):
    def check_file(self, folder, name, expected):
        path = (folder / name).resolve()
        self.assertTrue(path.is_relative_to(folder), name)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, name)

    def test_paper_files_match_the_recorded_versions(self):
        folder = ROOT / "papers/2026-11-10-modeling-testing"
        rows = json.loads((folder / "文献清单与校验.json").read_text())
        self.assertEqual({row["n"] for row in rows}, set(range(1, 13)))
        for row in rows:
            if row["file"]:
                self.check_file(folder, row["file"], row["sha256"])
            else:
                self.assertFalse(row["local_full_text_matches_requested_work"])
                self.assertTrue(row["doi"])

    def test_pinned_source_excerpts(self):
        rows = json.loads((OUTPUTS / "source-index.json").read_text())
        self.assertEqual(len(rows), 51)
        for row in rows:
            self.assertIn(row["sha"], row["url"])
            self.check_file(OUTPUTS, row["local"], row["sha256"])

    def test_figures_refer_to_archived_execution_records(self):
        folder = OUTPUTS / "thesis-ten-screening-2026-11-09"
        rows = json.loads((folder / "evidence/figure-index.json").read_text())
        self.assertEqual(len(rows), 133)
        for row in rows:
            _, separator, relative = row["source"].partition("/outputs/")
            self.assertEqual(separator, "/outputs/")
            self.check_file(OUTPUTS, relative, row["source_sha256"])
