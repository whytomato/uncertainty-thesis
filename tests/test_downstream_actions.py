import copy
import json
from pathlib import Path
import unittest

from src.downstream_actions import check_gates, compare, fit_gates, scan

DIR = Path(__file__).resolve().parents[1] / "experiments/2026-11-25-action-effects"


def read_batch(name):
    return [json.loads(s) for s in (DIR / f"{name}.jsonl").read_text("utf-8").splitlines()]


class DownstreamActions(unittest.TestCase):
    def test_replay_frozen_rules_and_filtered_predicates(self):
        train, fresh = read_batch("discovery"), read_batch("validation")
        frozen = json.loads((DIR / "frozen.json").read_text("utf-8"))
        validation = json.loads((DIR / "validation.json").read_text("utf-8"))
        self.assertEqual(scan(train)["fields"], frozen["fields"])
        self.assertEqual(fit_gates(frozen["fields"], train), frozen["gates"])
        checked = scan(fresh)
        self.assertEqual(checked["fields"], validation["fields"])
        self.assertEqual(compare(frozen, checked), validation["checks"])
        self.assertEqual(check_gates(frozen["gates"], fresh), validation["gate_checks"])
        excluded = [(p["field"], p["equals"]) for p in validation["previous_predicates"]
                    if p["decision"] == "exclude_from_action_links"]
        self.assertEqual(excluded, [("readVisits", 0), ("readVisits", 1), ("readVisits", 3)])
        model = (DIR / "action-links.sysml").read_text("utf-8")
        for edge in ("from addToAlbum to itemIds", "from savePet to present", "from getProduct to productId"):
            self.assertIn(edge, model)
        self.assertEqual(model.count("dependency from"), 3)
        self.assertNotIn("readVisits", model)

    def test_new_executions_against_actual_operation_arguments_and_readbacks(self):
        rows = read_batch("validation")
        self.assertEqual(len(rows), 54)
        self.assertEqual(sum(not r["complete"] for r in rows), 2)
        for r in rows:
            calls = [e for e in r["events"] if "call" in e]
            if r["system"] == "Immich":
                asset = r["input"]["asset"]
                hit = asset in r["controls"]["items"]
                self.assertEqual(r["terminal"]["member"], hit)
                adds = [e["args"] for e in calls if e["call"] == "addToAlbum"]
                self.assertEqual(adds, [{"album": r["input"]["album"], "ids": [asset]}] if hit else [])
            elif r["system"] == "Petclinic":
                target = r["input"]["target"]
                writes = [e["args"] for e in calls if e["call"] == "savePet"]
                self.assertEqual(writes, [{"id": target, "name": "Edited"}] if r["controls"]["visible"] else [])
                self.assertEqual(r["terminal"]["readVisits"], r["input"]["seedVisits"])
                self.assertEqual(r["terminal"]["readName"], "Edited" if writes else "Before")
            else:
                self.assertEqual(r["system"], "OTel")
                self.assertEqual(calls[0]["args"]["id"], r["controls"]["product"])
                self.assertTrue(calls[1]["args"]["id"].startswith("fixed-"))
                if r["complete"]:
                    self.assertEqual(r["terminal"]["quantity"], r["controls"]["quantity"])
                    self.assertEqual(r["terminal"]["cost"], r["controls"]["cost"])
                else:
                    self.assertEqual(r["terminal"], {})

    def test_confounding_incomplete_and_changed_holdout_are_not_confirmations(self):
        a = dict(system="sample", id="a", input={}, context={}, controls={"x": 1},
                 interventions={"x": "reply"}, complete=True,
                 events=[{"result": "reply", "fields": {"value": 1}}], terminal={"copy": 1})
        b = copy.deepcopy(a)
        b.update(id="b", controls={"x": 2}, events=[{"result": "reply", "fields": {"value": 2}}],
                 terminal={"copy": 2})
        frozen = scan([a, b])
        self.assertEqual(frozen["fields"][0]["verdict"], "copy_only_in_window")
        b["events"].append({"call": "use", "args": {"x": 2}})
        self.assertEqual(compare(frozen, scan([a, b]))[0]["status"], "different")
        b["input"] = {"other": True}
        self.assertEqual(scan([a, b])["fields"][0]["verdict"], "unresolved")
        b["complete"] = False
        self.assertEqual(scan([a, b])["ignored"], {"incomplete": 1})
        b["complete"] = True
        b["events"][0]["fields"]["extra"] = "mixed change"
        self.assertEqual(scan([a, b])["ignored"], {"multiple_or_missing_fields": 1})
        b["events"].insert(0, {"call": "earlier", "args": {}})
        self.assertEqual(scan([a, b])["ignored"], {"no_isolated_result": 1})
