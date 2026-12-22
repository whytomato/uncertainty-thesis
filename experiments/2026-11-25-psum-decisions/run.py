"""Replay archived component records. No services or external model answers."""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from src.observation_model import analyze, evaluate, render


def read(directory, name):
    return json.loads((HERE.parent / directory / name).read_text(encoding="utf-8"))


def onyx(case, ref):
    before = dict(case["before"])
    for field in ("projects", "assistants"):
        count = case[field]
        if type(count) is not int or count < 0:
            raise ValueError(f"Invalid pre-delete count at {ref}")
        before[field] = count > 0
    return dict(ref=ref, before=before, outcome=case["hasAssociations"])


def eshop(before, output, ref):
    return dict(ref=ref, before={"status": before},
                outcome="OrderShippedDomainEvent" in output["events"])


def build():
    training = read("2026-11-23-business-interventions", "guard-probe.json")
    replays = read("2026-11-25-record-localization", "results.json")["replays"]
    review = read("2026-11-25-review", "review.json")["systems"]
    files = [onyx(case, f"guard-probe.json#/cases/{i}") for i, case in enumerate(training["cases"])]
    orders = [eshop(r["input"]["before"], r["output"], f"results.json#/replays/{i}")
              for i, r in enumerate(replays) if r["system"] == "eshop" and r["input"]["action"] == "SetShippedStatus"]
    file_checks, order_checks = [], []
    for i, candidate in enumerate(review["onyx"]):
        for j, arm in enumerate(candidate["arms"]):
            for k, case in enumerate(arm["executions"]):
                file_checks.append(onyx(case, f"review.json#/systems/onyx/{i}/arms/{j}/executions/{k}"))
    for i, candidate in enumerate(review["eshop"]):
        if candidate["action"] == "SetShippedStatus":
            for j, arm in enumerate(candidate["arms"]):
                case = arm["execution"]
                order_checks.append(eshop(case["before"], case["output"],
                                          f"review.json#/systems/eshop/{i}/arms/{j}/execution"))
    local = list(training["cases"][0]["before"])
    references = [term["name"] for term in training["guard"]["anyOf"]]
    configs = [
        ("CurrentProject", "reportAssociations", files, file_checks, local, references),
        ("AllReferences", "reportAssociations", files, file_checks, local + references, []),
        ("OrderStatusKnown", "emitShippedEvent", orders, order_checks, ["status"], []),
        ("OrderStatusHidden", "emitShippedEvent", orders, order_checks, [], ["status"]),
    ]
    views = {}
    for name, event, examples, checks, visible, extra in configs:
        groups = analyze(examples, visible, extra)
        evaluations = evaluate(groups, checks)
        views[name] = dict(event=event, visible=visible, groups=groups, checks=evaluations,
                           totals=dict(Counter(r["verdict"] for r in evaluations)))
    return views


if __name__ == "__main__":
    views = build()
    model = render(views)
    (HERE / "decisions.sysml").write_text(model, encoding="utf-8")
    (HERE / "decisions.json").write_text(json.dumps(views, indent=2) + "\n", encoding="utf-8")
    for name, view in views.items():
        print(name, len(view["groups"]), view["totals"])
