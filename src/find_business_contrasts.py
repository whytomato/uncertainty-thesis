"""Find training contrasts that change one observed field; test both arms on held-out traces."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

if __package__:
    from .compare_state_evidence import ARCHIVE, SYSTEMS, TRAIN, VALIDATE, canonical, read_lines, state
else:
    from compare_state_evidence import ARCHIVE, SYSTEMS, TRAIN, VALIDATE, canonical, read_lines, state


def index_step(index, system, previous, action, actual, witness):
    # Only an action's explicit response or event counts. Do not score copying a state to itself.
    result = {k:v for k,v in actual.items() if k != "observed" and not (system=="eshop" and k=="status")}
    if not result:
        return
    values = index.setdefault((action,canonical(previous)),{})
    outcome = values.setdefault(canonical(result),{"n":0,"first":witness})
    outcome["n"] += 1


def from_traces(system, runs):
    train, held = {}, {}
    words = {tuple(s["input"] for s in t["steps"]) for qs in runs.values() for t in qs.values()
             if t["phase"] in TRAIN}
    for run,qs in runs.items():
        for qid,t in qs.items():
            if t["phase"] not in TRAIN | VALIDATE:
                raise ValueError(t["phase"])
            learning = t["phase"] in TRAIN
            if not learning and tuple(s["input"] for s in t["steps"]) in words:
                continue
            for i in range(1,len(t["steps"])):
                prior, step = t["steps"][i-1:i+1]
                index_step(train if learning else held,system,state(prior["output"],system),
                           step["input"],step["output"],[run,qid,i+1])
    return train,held,words


def later_sequences(directory,system,train_words):
    probes=read_lines(directory,system+"-probe.jsonl")
    sequences=json.loads((directory/(system+"-原始记录摘录.json")).read_text(encoding="utf-8"))
    index={};start=0;used=0
    for seq in sequences:
        end=seq["last_probe_line"]
        parts=probes[start:end]
        word=tuple(r["action"] for r in parts)
        if word!=tuple(seq["word"]) or not parts or parts[0]["start"]!="s0":
            raise ValueError("Sequence boundary or action mismatch")
        if any(prev["end"]!=curr["start"] for prev,curr in zip(parts,parts[1:])):
            raise ValueError("Broken transition sequence")
        if word not in train_words:
            used+=1
            for i in range(1,len(parts)):
                index_step(index,system,state(parts[i-1]["actual"],system),parts[i]["action"],
                           parts[i]["actual"],[system+"-probe.jsonl",start+i+1])
        start=end
    if start!=len(probes):
        raise ValueError("Unaccounted probe rows")
    return index,used


def assess(arms, action, lookup):
    checks=[];missing=False;contradicted=False
    for arm in arms:
        outcomes=lookup.get((action,canonical(arm["before"])),{})
        expected=canonical(arm["output"])
        missing |= not outcomes
        contradicted |= bool(set(outcomes)-{expected})
        checks.append([{"output":json.loads(k),**v} for k,v in sorted(outcomes.items())])
    verdict="counterexample" if contradicted else "incomplete" if missing else "both_confirmed"
    return {"verdict":verdict,"observations":checks}


def discover(train,held,external=None):
    by_action=defaultdict(list)
    for (action,before),outputs in sorted(train.items()):
        if len(outputs)==1:
            out, = outputs
            by_action[action].append({"before":json.loads(before),"output":json.loads(out),"training":outputs[out]})
    candidates=[]
    for action, rows in by_action.items():
        for left,right in combinations(rows,2):
            a,b=left["before"],right["before"]
            if a.keys()!=b.keys() or left["output"]==right["output"]:
                continue
            differing=[k for k in a if a[k]!=b[k]]
            if len(differing)!=1:
                continue
            arms=[left,right]
            claim=dict(action=action,field=differing[0],arms=arms,heldout=assess(arms,action,held))
            if external is not None:
                claim["later"]=assess(arms,action,external)
            candidates.append(claim)
    return candidates


def run(directory=ARCHIVE):
    traces=json.loads((directory/"模型转移见证.json").read_text(encoding="utf-8"))
    if set(traces)!=SYSTEMS:
        raise ValueError("Ten systems required")
    output={}
    for system,runs in sorted(traces.items()):
        train,held,words=from_traces(system,runs)
        external=None;used=None
        if system in {"petclinic","eshop","banking"}:
            external,used=later_sequences(directory,system,words)
        cases=discover(train,held,external)
        output[system]={"candidates":cases,"number":len(cases),"later_sequences_used":used,
                        "heldout":dict(Counter(c["heldout"]["verdict"] for c in cases)),
                        "later":dict(Counter(c["later"]["verdict"] for c in cases)) if external is not None else None}
    return output


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=run()
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    for k,v in result.items():
        print(k,v["number"],v["heldout"],v["later"],v["later_sequences_used"])

