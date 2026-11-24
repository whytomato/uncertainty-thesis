import runpy
import unittest
from pathlib import Path

analyze = runpy.run_path(str(Path(__file__).resolve().parents[1] /
    "experiments/2026-11-23-business-interventions/follow_outcome.py"))["analyze"]


def trace(phase, prefix, upper, lower):
    return {"phase":phase, "steps":[
        {"input":prefix, "output":{"observed":{"ready":True}}},
        {"input":"select", "output":{"found":upper, "observed":{"ready":True}}},
        {"input":"read", "output":{"member":lower, "observed":{"ready":True}}}]}


class OutcomeComparison(unittest.TestCase):
    def test_independent_words_and_counterexample(self):
        runs = {"r":{"1":trace("learning","a",True,True), "2":trace("learning","b",False,False),
                     "3":trace("heldout","c",True,True), "4":trace("heldout","d",False,False),
                     "5":trace("heldout","a",True,False)}}
        output = analyze("immich",runs)
        self.assertEqual(output["eligibleWindows"], {"training":2,"heldout":2})
        self.assertEqual([c["verdict"] for c in output["pairs"]],["confirmed","confirmed"])
        runs["r"]["5"]["steps"][0]["input"] = "independent"
        self.assertTrue(all(c["verdict"]=="counterexample" for c in analyze("immich",runs)["pairs"]))

    def test_same_downstream_and_missing_arm(self):
        runs = {"r":{"1":trace("learning","a",True,True), "2":trace("learning","b",False,True),
                     "3":trace("heldout","c",True,True)}}
        claim = analyze("immich",runs)["pairs"][0]
        self.assertEqual((claim["relation"],claim["verdict"]),("same_next_output","missing_arm"))

