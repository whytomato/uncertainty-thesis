import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from locate_record_branch import build_index, compare_branch_runs


class RecordLocatorSmoke(unittest.TestCase):
    def test_cli_keeps_ambiguity_and_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/"unit.ts"
            source.write_text("""
function work(a, b) {
  // if (misleading) { return Job.Skip; }
  const example = 'return Job.Skip;';
  if (a && call(b)) {
    return Job.Skip;
  } else {
    if (b) { return Job.Skip; }
  }
  return Job.Done;
}""",encoding="utf-8")
            inputs = root/"rows.jsonl"
            inputs.write_text('{"r":"skip"}\n{"r":"done"}\n{"trace":"skip"}\n{"r":"other"}\n')
            output = root/"output.json"
            subprocess.run([sys.executable,ROOT/"src/locate_record_branch.py","--source",root,
                            "--records",inputs,"--field","r","--kind","return","--output",output],check=True)
            doc = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual([r["state"] for r in doc["rows"]],
                             ["multiple_sites","site_only","missing_field","no_site"])
            sites = doc["rows"][0]["candidates"]
            self.assertEqual([s["line"] for s in sites],[6,8])
            self.assertEqual([(g["condition"],g["arm"]) for g in sites[1]["guards"]],
                             [("a && call(b)",False),("b",True)])

    def test_return_value_and_exception_are_distinct_from_comments_or_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source=root/"route.py"
            source.write_text("def act(flag):\n    if flag:\n        return Reply(has_links=True)\n"
                              "    return Reply(has_links=False)\n",encoding="utf-8")
            ix=build_index([root],root)
            yes=ix.query("field",True,"hasLinks")
            self.assertEqual(yes["candidates"][0]["guards"][0]["condition"],"flag")
            self.assertEqual(ix.query("field",False,"has_links")["state"],"site_only")
            self.assertEqual(ix.query("field",1,"has_links")["state"],"no_site")
            self.assertEqual(ix.query("message","True")["state"],"no_site")

    def test_unreached_or_mixed_branches_supply_no_false_arm(self):
        runs = [{"id":n,"output":out,"guards":[{"line":10,"arm":arm} for arm in arms]}
                for n,(out,arms) in enumerate([("ok",[True]),("error",[False]),("error",[]),
                                               ("ok",[True,False])])]
        contrast, = compare_branch_runs(runs)
        self.assertEqual(contrast["unclassified"],[2,3])
        self.assertEqual(contrast["false_runs"],[1])
        self.assertEqual(compare_branch_runs(runs[::2]),[])
        runs[1]["output"]="ok"
        self.assertEqual(compare_branch_runs(runs),[])

    def test_unsupported_delimiters_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.js"
            path.write_text("if (x) { return R.Ok;")
            ix = build_index([path],path.parent)
            self.assertIn("bad.js",ix.skipped)
            self.assertEqual(ix.query("return","ok")["state"],"no_site")

    def test_archived_observation_and_execution_disagree_with_first_candidate(self):
        data = json.loads((ROOT/"experiments/2026-11-25-record-localization/results.json").read_text(encoding="utf-8"))
        scopes = data["sources"]["immich"]["sha256_lf"]
        ix = build_index([ROOT/p for p in scopes],ROOT)
        group, = [g for g in data["groups"] if g["system"]=="immich" and g["value"]=="skipped"]
        witness = group["witnesses"][0]
        raw = json.loads((ROOT/witness["file"]).read_text(encoding="utf-8"))["cases"][witness["row"]-1]
        sites = ix.query("return",raw[witness["field"]])["candidates"]
        cases = [r for r in data["replays"] if r["system"]=="immich" and r["observation"]=="skipped"]
        actual = {(r["source"],r["returns"][-1]) for r in cases}
        self.assertEqual(len(actual),3)
        self.assertTrue(actual <= {(s["file"],s["line"]) for s in sites})
        self.assertNotIn((sites[0]["file"],sites[0]["line"]),actual)
        cohort = [r for r in data["replays"] if r["system"]=="onyx"]
        def found(key):
            runs = [{"id":r["id"],"guards":r[key],"output":r["observation"]} for r in cohort]
            return {r["line"] for r in compare_branch_runs(runs)}
        self.assertEqual(len(found("guards")),1)
        self.assertEqual(len(found("guards_including_readback") - found("guards")),1)
