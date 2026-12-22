import json
from pathlib import Path
import runpy
import unittest

from src.observation_model import analyze, evaluate, render

DIR = Path(__file__).resolve().parents[1] / "experiments" / "2026-11-25-psum-decisions"


class ObservationModels(unittest.TestCase):
    def test_generated_views_and_witnesses_from_archives(self):
        views = runpy.run_path(str(DIR / "run.py"))["build"]()
        self.assertEqual(render(views), (DIR / "decisions.sysml").read_text(encoding="utf-8"))
        self.assertEqual(views, json.loads((DIR / "decisions.json").read_text(encoding="utf-8")))
        narrow, = views["CurrentProject"]["groups"]
        self.assertEqual(narrow["separating_fields"], [["projects", "assistants"]])
        cases = json.loads((DIR.parent / "2026-11-23-business-interventions" /
                            "guard-probe.json").read_text(encoding="utf-8"))["cases"]
        for value, ref in narrow["witnesses"].items():
            row = cases[int(ref.rsplit("/", 1)[1])]
            self.assertEqual(row["before"], narrow["before"])
            self.assertEqual(row["hasAssociations"], value == "true")
        self.assertEqual(views["CurrentProject"]["totals"], {"both_possible": 3, "unseen": 2})
        self.assertEqual(views["AllReferences"]["totals"], {"matched": 3, "unseen": 2})
        self.assertEqual(views["OrderStatusKnown"]["totals"], {"matched": 9, "unseen": 1})
        self.assertEqual(views["OrderStatusHidden"]["totals"], {"both_possible": 10})
        self.assertTrue(all(not g["separating_fields"] for g in views["OrderStatusKnown"]["groups"]))

    def test_unseen_contradiction_and_missing_fields(self):
        row = dict(before={"ready": True}, outcome=True, ref="r1")
        groups = analyze([row], ["ready"], [])
        checks = [dict(row, outcome=False), dict(row, before={})]
        self.assertEqual([r["verdict"] for r in evaluate(groups, checks)], ["contradicted", "unseen"])
        with self.assertRaises(ValueError):
            analyze([dict(row, before={})], ["ready"], [])
        mixed = analyze([row, dict(row, outcome=False, ref="r2")], [], ["ready"])
        self.assertEqual(set(mixed[0]["witnesses"]), {"true", "false"})
        self.assertEqual(mixed[0]["separating_fields"], [])
        self.assertNotIn("«Uncertainty", render({"SameEvidence": dict(event="result", groups=mixed)}))

    def test_generated_file_points_to_the_right_observations(self):
        verify = runpy.run_path(str(DIR / "validate.py"))["check_witnesses"]
        source = (DIR / "decisions.sysml").read_text(encoding="utf-8")
        self.assertEqual(verify(source), 13)
        wrong = source.replace('"false": "guard-probe.json#/cases/0"',
                               '"false": "guard-probe.json#/cases/1"', 1)
        with self.assertRaisesRegex(ValueError, "Conflicting evidence"):
            verify(wrong)
