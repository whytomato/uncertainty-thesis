import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest


EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments/2026-11-25-stash-discovery"
RUN = runpy.run_path(str(EXPERIMENT / "run.py"))


class StashDiscovery(unittest.TestCase):
    def test_actual_same_failure_code_different_next_actions(self):
        protocol = RUN["load"](EXPERIMENT / "protocol.json")
        rows = []
        for scenario in ("unrelated", "overlap", "occupied-untracked"):
            with TemporaryDirectory(prefix="stash-smoke-") as tmp:
                rows.append(RUN["sample"](Path(tmp), scenario, "smoke", protocol))
        clear, conflict, occupied = rows
        self.assertEqual(clear["before"], conflict["before"])
        self.assertEqual(conflict["before"], occupied["before"])
        self.assertEqual(clear["steps"][0]["code"], 0)
        self.assertFalse(RUN["audit"](clear)["stashKept"])
        self.assertEqual(conflict["steps"][0]["code"], occupied["steps"][0]["code"])
        self.assertNotEqual(conflict["steps"][0]["code"], 0)
        self.assertFalse(RUN["audit"](conflict)["treeOK"])
        self.assertTrue(RUN["audit"](occupied)["treeOK"])
        self.assertTrue(RUN["audit"](occupied)["partial"])
        self.assertEqual(occupied["audit"]["stashAfter"], [occupied["audit"]["stashBefore"]])

    def test_freeze_and_hidden_state_boundary(self):
        frozen = RUN["load"](EXPERIMENT / "frozen.json")
        batch = RUN["load"](EXPERIMENT / "validation.json")
        projected = RUN["features"](batch[0])
        altered = dict(batch[0], audit={}, scenario="no-label")
        self.assertEqual(projected, RUN["features"](altered))
        self.assertEqual(RUN["assess"](frozen["predicates"], batch),
                         json.loads((EXPERIMENT / "evaluation.json").read_text(encoding="utf-8")))
        self.assertEqual(RUN["digest"](EXPERIMENT / "discovery.json"), frozen["discovery"])
