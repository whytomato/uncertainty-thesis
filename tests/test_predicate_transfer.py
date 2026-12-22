import json
from pathlib import Path
import subprocess
import sys
import unittest

from src.discover_outcome_predicates import challenge, fit

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiments/2026-11-25-predicate-transfer"


class PredicateTransfer(unittest.TestCase):
    def test_original_records_reproduce_model_and_witnesses(self):
        script = """
from fit import HERE, build, digest
from assess import load
from verify import verify_witnesses
assert build() == load('frozen.json')
assert digest(HERE / 'screened.json') == load('evaluation.json')['screened_sha256_lf']
model = (HERE / 'transfer.sysml').read_text('utf-8')
assert digest(HERE / 'transfer.sysml') == load('validation.json')['model_sha256_lf']
assert verify_witnesses(model) == 40
wrong = model.replace('"true": "challenge.jsonl:1"', '"true": "challenge.jsonl:2"', 1)
try:
    verify_witnesses(wrong)
except ValueError as exc:
    assert 'Evidence mismatch' in str(exc)
else:
    raise AssertionError('wrong downstream observation accepted')
"""
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", script], cwd=EXPERIMENT,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_separate_target_and_prior_name_in_actual_readbacks(self):
        rows = [json.loads(s) for s in (EXPERIMENT / "test.jsonl").read_text().splitlines()]
        clinic = [r for r in rows if r["system"] == "Petclinic"]
        self.assertEqual(len({r["target"] for r in clinic}), 24)
        for r in clinic:
            offset = r["request"] - r["target"]
            self.assertEqual(r["output"]["update"], "not-found" if offset == 2 else "returned")
            self.assertEqual(r["output"]["readName"], "EditedPet" if offset == 0 else r["initial"])
            self.assertEqual(r["otherNameAfter"], "EditedPet" if offset == 1 else "OtherPet")
            self.assertEqual(r["output"]["readVisits"], int(r["before"]["inputVisits"]))
        fights = [r for r in rows if r["system"] == "Quarkus"]
        self.assertEqual(len(fights), 162)
        self.assertEqual({r["output"]["winner"] for r in fights if r["before"]["levelGap"] == "0"},
                         {"hero", "villain"})
        self.assertTrue(all(set(r["before"]) == {"levelGap"} for r in fights))
        evaluation = json.loads((EXPERIMENT / "evaluation.json").read_text())
        self.assertTrue(all(r["result"]["totals"] == {"matched": 24} for r in evaluation["name_repairs"]))
        self.assertEqual(evaluation["petclinic_paired"]["other_vs_missing"]["changed"],
                         dict(readName=0, readVisits=0, update=8))

    def test_a_training_separator_can_be_false_or_unverified(self):
        def row(ref, left, right, out):
            return {"ref": ref, "before": {"left": left, "right": right}, "output": {"answer": out}}

        train = [row("a", True, True, "yes"), row("b", False, False, "no")]
        p = next(p for p in fit(train, [], ["left", "right"]) if p["equals"] == "yes")
        result = challenge(p, [row("c", True, False, "no")])
        self.assertEqual([r["status"] for r in result["rules"]], ["refuted", "incomplete"])
        with self.assertRaises(ValueError):
            fit([*train, {"ref": "x", "before": {}, "output": {}}], [], [])
