"""Challenge the Onyx contrast learned on archived traces against the fresh endpoint runs."""
import argparse
import json
from pathlib import Path


def evaluate(candidates, executions):
    candidate, = [c for c in candidates["onyx"]["candidates"]
                  if c["action"]=="delete_file" and c["field"]=="selected_linked"]
    if candidate["heldout"]["verdict"]!="both_confirmed":
        raise ValueError("The expected historical contrast was not reproduced")
    results=[]
    for r in executions["cases"]:
        if r["system"]!="onyx":
            continue
        arm, = [arm for arm in candidate["arms"] if arm["before"]==r["before"]]
        # Candidate uses only the original three observed fields. The source guard also reads both associations.
        earlier=arm["output"]["has_associations"]
        from_source=(r["projects"]>0 or r["assistants"]>0)
        actual=r["hasAssociations"]
        results.append(dict(projects=r["projects"],assistants=r["assistants"],originalFields=r["before"],
                            learned=earlier,sourceGuard=from_source,observed=actual,
                            trainingWitness=arm["training"]["first"]))
    if not results:
        raise ValueError("No new Onyx runs to challenge the relation")
    return {"cases":results,"archivedRuleMatches":sum(r["learned"]==r["observed"] for r in results),
            "sourceGuardMatches":sum(r["sourceGuard"]==r["observed"] for r in results)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    load=lambda name:json.loads((args.directory/name).read_text(encoding="utf-8"))
    result=evaluate(load("contrasts.json"),load("results.json"))
    (args.directory/"challenge.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(result["archivedRuleMatches"], result["sourceGuardMatches"],len(result["cases"]))

