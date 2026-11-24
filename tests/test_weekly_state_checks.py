import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.weekly_state_checks import sql_checks


ROOT = Path(__file__).resolve().parents[1]


class WeeklyChecksTest(unittest.TestCase):
    def test_archives_to_results_and_coincidental_correct_amount(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "result.json"
            subprocess.run([sys.executable, str(ROOT / "src/weekly_state_checks.py"),
                            "--output", str(out)], check=True)
            result = json.loads(out.read_text(encoding="utf-8"))
        fields = result["field_checks"]
        self.assertEqual(len(fields), 10)
        self.assertEqual(sum(s["windows"] for s in fields.values()), 1142)
        self.assertEqual(fields["eshop"]["without_field"]["status"].get("unique_match", 0), 0)
        for s in fields.values():
            for counts in s["without_field"].values():
                self.assertEqual(sum(counts.values()), s["windows"])
        cases = result["sql_checks"]["cases"]
        self.assertEqual(len({(r["scenario"], tuple(r["by_id"])) for r in cases}), 48)
        for row in cases:
            self.assertEqual(row["values"]["generated"], row["expected"])
            self.assertEqual(set(row["contributors"]["generated"]), {"P40", "P60"})
            self.assertEqual(row["contributors"]["fixed_ids"], row["by_id"][:2])
        coincidental = [r for r in cases if r["values"]["fixed_ids"] == r["expected"]
                        and set(r["contributors"]["fixed_ids"]) != {"P40", "P60"}]
        self.assertEqual(len(coincidental), 4)
        self.assertTrue(all(r["scenario"] == "equal_sums" for r in coincidental))

    def test_missing_control_rejected(self):
        with self.assertRaisesRegex(ValueError, "two original"):
            sql_checks([{"stage": "original", "query": "generated", "sql": "SELECT 100"}])
