import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.compare_state_evidence import SYSTEMS, compare


ROOT = Path(__file__).resolve().parents[1]


class StateComparisonTest(unittest.TestCase):
    def test_recompute_all_systems_and_readback_contrasts(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "result.json"
            subprocess.run([sys.executable, str(ROOT / "src/compare_state_evidence.py"),
                            "--output", str(dest)], check=True)
            result = json.loads(dest.read_text(encoding="utf-8"))
        saved = ROOT / "experiments/2026-11-23-ten-system-comparison/results.json"
        self.assertEqual(result, json.loads(saved.read_text(encoding="utf-8")))
        self.assertEqual(set(result["business"]), SYSTEMS)
        self.assertEqual(result["business"]["onyx"]["True"]["True"]["count"], 2)
        self.assertEqual(result["business"]["immich"]["(0, 0)"]["(False, False)"]["count"], 4)
        self.assertEqual(result["business"]["otel"]["(5, True)"]["1"]["count"], 1)
        self.assertEqual(result["validation"]["banking"]["2"]["with_state"], {"unseen": 10})

    def test_validation_does_not_train_or_cross_trace_boundaries(self):
        def trace(phase, values):
            return {"phase": phase, "steps": [
                {"input": "read", "output": {"observed": {"value": v}}} for v in values]}

        runs = {"run": {"1": trace("training", [0, 1]), "2": trace("validation", [0, 2, 3]),
                        "3": trace("validation", [0, 2])}}
        one = compare("sample", runs, 1)
        self.assertEqual(one["with_state"], {"incompatible": 2, "unseen": 1})
        self.assertEqual(compare("sample", runs, 2)["with_state"], {"unseen": 1})
        with self.assertRaisesRegex(ValueError, "Unknown phase"):
            compare("sample", {"bad": {"1": trace("other", [0, 1])}}, 1)
