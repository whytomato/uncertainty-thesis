"""Check whether two different upstream responses remain distinguishable at the next fixed action."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from compare_state_evidence import ARCHIVE, SYSTEMS, TRAIN, VALIDATE, canonical, read_lines, state


def business(output, system):
    return {k:v for k,v in output.items() if k != "observed" and not (system == "eshop" and k == "status")}


def check_later(directory, system, targets, excluded):
    rows = read_lines(directory, system+"-probe.jsonl")
    seqs = json.loads((directory/(system+"-原始记录摘录.json")).read_text(encoding="utf-8"))
    index = defaultdict(dict)
    start = used = 0
    for seq in seqs:
        end = seq["last_probe_line"]
        block = rows[start:end]
        word = tuple(r["action"] for r in block)
        if not block or block[0]["start"] != "s0" or word != tuple(seq["word"]):
            raise ValueError("Incorrect action sequence")
        if any(a["end"] != b["start"] for a,b in zip(block,block[1:])):
            raise ValueError("Broken trace")
        if word not in excluded:
            used += 1
            for i in range(1, len(block)-1):
                a,b = block[i:i+2]
                first,second = business(a["actual"],system),business(b["actual"],system)
                if first and second:
                    idx = index[(word[i:i+2],canonical(first))]
                    idx.setdefault(canonical(second),start+i+1)
        start = end
    if start != len(rows):
        raise ValueError("Unaccounted evidence")
    for t in targets:
        unseen = missing = False
        for arm in t["arms"]:
            expected = {canonical(o["output"]) for o in arm["next"]}
            actual = index.get((tuple(t["actions"]),canonical(arm["first"])),{})
            unseen |= bool(set(actual) - expected)
            missing |= not actual
            arm["later"] = [{"output":json.loads(k),"firstProbeLine":v} for k,v in actual.items()]
        t["laterVerdict"] = "new_next_output" if unseen else "missing_arm" if missing else "all_arms_seen_within_set"
    return {"totalSequences":len(seqs),"eligibleSequences":used,
            "targetVerdicts":dict(Counter(t["laterVerdict"] for t in targets))}


def analyze(system, runs, later_directory=None):
    traces = [(rid, qid, t) for rid, qs in runs.items() for qid,t in qs.items()]
    def word(t):
        return tuple(s["input"] for s in t["steps"])
    learned = {word(t) for _,_,t in traces if t["phase"] in TRAIN}
    train, held = defaultdict(dict), defaultdict(dict)
    windows = Counter()
    for rid, qid, t in traces:
        learning = t["phase"] in TRAIN
        if not learning and t["phase"] not in VALIDATE:
            raise ValueError(t["phase"])
        if not learning and word(t) in learned:
            continue
        for i in range(1, len(t["steps"]) - 1):
            previous, first, second = t["steps"][i-1:i+2]
            a, b = business(first["output"],system), business(second["output"],system)
            if not a or not b:
                continue
            windows["training" if learning else "heldout"] += 1
            for control in ("actions", "actions_and_initial_state"):
                initial = state(previous["output"],system) if control.endswith("state") else None
                key = (control,first["input"],second["input"],canonical(initial))
                outcomes = (train if learning else held)[key].setdefault(canonical(a),{})
                outcomes.setdefault(canonical(b),[rid,qid,i+1,i+2])

    claims = []
    for key, arms in sorted(train.items()):
        for left,right in combinations(sorted(arms),2):
            if len(arms[left]) != 1 or len(arms[right]) != 1:
                continue
            l, = arms[left]
            r, = arms[right]
            seen = held.get(key,{})
            verdict = "confirmed"
            if set(seen.get(left,{})) - {l} or set(seen.get(right,{})) - {r}:
                verdict = "counterexample"
            elif not seen.get(left) or not seen.get(right):
                verdict = "missing_arm"
            claims.append({"control":key[0],"actions":key[1:3],"initial":json.loads(key[3]),
                           "relation":"same_next_output" if l == r else "different_next_output",
                           "verdict":verdict,
                           "arms":[{"first":json.loads(v),"next":json.loads(n),"training":arms[v][n],
                                    "heldout":[{"next":json.loads(k),"witness":w} for k,w in seen.get(v,{}).items()]}
                                   for v,n in ((left,l),(right,r))]})
    counts = {c:dict(Counter(x["relation"]+"/"+x["verdict"] for x in claims if x["control"]==c))
              for c in ("actions","actions_and_initial_state")}
    coverage = {}
    for split, groups in (("training", train), ("heldout", held)):
        arms = [values for key,values in groups.items() if key[0] == "actions"]
        coverage[split] = {"actionPairs":len(arms), "multipleFirstOutputs":sum(len(v)>1 for v in arms)}
    targets = []
    for (control, first, second, _), arms in sorted(held.items()):
        if control != "actions" or len(arms) < 2:
            continue
        targets.append({"actions":[first,second], "arms":[
            {"first":json.loads(a),"next":[{"output":json.loads(b),"witness":w} for b,w in outcomes.items()]}
            for a,outcomes in sorted(arms.items())]})
    later = check_later(later_directory, system, targets, {word(t) for _,_,t in traces}) if targets and later_directory else None
    return {"eligibleWindows":dict(windows),"coverage":coverage,"counts":counts,"pairs":claims,"later":later,
            "heldoutDesignTargets":targets}


def main():
    traces = json.loads((ARCHIVE / "模型转移见证.json").read_text(encoding="utf-8"))
    if set(traces) != SYSTEMS:
        raise ValueError("Ten systems required")
    data = {s:analyze(s, runs, ARCHIVE if s in {"banking","eshop","petclinic"} else None)
            for s,runs in sorted(traces.items())}
    (HERE/"follow-outcome.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    for s, result in data.items():
        print(s, result["eligibleWindows"], result["counts"])


if __name__ == "__main__":
    main()

