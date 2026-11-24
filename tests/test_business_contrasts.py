import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest

from src.find_business_contrasts import discover, from_traces, index_step


ROOT=Path(__file__).resolve().parents[1]
EXPERIMENT=ROOT/"experiments/2026-11-23-business-interventions"


class BusinessContrastsTest(unittest.TestCase):
    def test_both_arms_and_disagreement(self):
        train={};held={}
        def example(index, ref, answer):
            index_step(index,"onyx",{"linked":ref},"delete",{"has_associations":answer},[ref,answer])
        example(train,False,False)
        example(train,True,True)
        example(held,False,False)
        self.assertEqual(discover(train,held)[0]["heldout"]["verdict"],"incomplete")
        example(held,True,True)
        self.assertEqual(discover(train,held)[0]["heldout"]["verdict"],"both_confirmed")
        example(held,False,True)
        self.assertEqual(discover(train,held)[0]["heldout"]["verdict"],"counterexample")

    def test_state_echo_and_covarying_fields_do_not_create_edges(self):
        index={}
        for n in [0,1]:
            index_step(index,"banking",{"a":n,"b":1-n},"read",{"observed":{"a":n}},[n])
            index_step(index,"banking",{"a":n,"b":1-n},"transfer",{"http_status":200+n},[n])
        self.assertFalse(discover(index,index))
        self.assertEqual(len(index),2)

    def test_duplicate_validation_word_excluded(self):
        steps=[{"input":"observe","output":{"observed":{"n":0}}},
               {"input":"ask","output":{"answer":True,"observed":{"n":1}}}]
        runs={"run":{"1":{"phase":"training","steps":steps},"2":{"phase":"heldout","steps":steps}}}
        train,held,_=from_traces("sample",runs)
        self.assertTrue(train)
        self.assertFalse(held)

    def test_reproduce_trace_results_and_challenge(self):
        with TemporaryDirectory() as d:
            folder=Path(d)
            out=folder/"contrasts.json"
            subprocess.run([sys.executable,ROOT/"src/find_business_contrasts.py","--output",out],check=True,capture_output=True)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")),
                             json.loads((EXPERIMENT/out.name).read_text(encoding="utf-8")))
            (folder/"results.json").write_bytes((EXPERIMENT/"results.json").read_bytes())
            subprocess.run([sys.executable,EXPERIMENT/"challenge.py","--directory",folder],check=True,capture_output=True)
            challenged=json.loads((folder/"challenge.json").read_text(encoding="utf-8"))
            self.assertEqual(challenged["archivedRuleMatches"],1)
            self.assertEqual(challenged["sourceGuardMatches"],5)
            self.assertTrue(any(r["projects"]==0 and r["assistants"]>0 and r["observed"] for r in challenged["cases"]))

