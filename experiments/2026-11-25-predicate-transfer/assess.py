"""Screen rules on the challenge batch; evaluate frozen selections on a second batch."""
import argparse
from collections import Counter
import json
import re

from fit import HERE, digest
from src.discover_outcome_predicates import challenge, includes, project
from src.observation_model import analyze, predict, render


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def batch(name):
    rows = {}
    for i, line in enumerate((HERE / f"{name}.jsonl").read_text(encoding="utf-8").splitlines(), 1):
        row = json.loads(line)
        rows.setdefault(row["system"], []).append(dict(row, ref=f"{name}.jsonl:{i}"))
    return rows


def write(name, obj):
    (HERE / name).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def name_rows(rows, value):
    # The fixture knows the target's name before the request and reads it back by ID.
    return [dict(row, before=dict(row["before"], priorValueEquals=row["initial"] == value)) for row in rows]


def repair_name(predicate, rows):
    samples = project(name_rows(rows, predicate["equals"]), "readName", predicate["equals"])
    groups = analyze(samples, [], ["samePet", "requestExists", "inputVisits", "priorValueEquals"])
    refinements = [dict(parent=0, fields=subset, cells=analyze(samples, subset, []))
                   for subset in groups[0]["separating_fields"]]
    return dict(field="readName", equals=predicate["equals"], groups=groups, refinements=refinements)


def screen():
    records = batch("challenge")
    frozen = load("frozen.json")
    audit, views, repairs = {}, {}, []
    for system, predicates in frozen["systems"].items():
        audit[system] = []
        for index, predicate in enumerate(predicates, 1):
            verdicts = challenge(predicate, records[system])
            audit[system].append(verdicts)
            groups = []
            for i, group in enumerate(predicate["groups"]):
                accepted = [r["fields"] for r in verdicts["rules"] if r["parent"] == i
                            and r["status"] == "supported_on_seen_inputs"]
                groups.append(dict(group, separating_fields=accepted,
                                   predicate={"field": predicate["field"], "equals": predicate["equals"]}))
            event = re.sub(r"[^a-zA-Z0-9_]", "_", f"{predicate['field']}Is{predicate['equals']}Group")
            views[f"{system}Predicate{index}"] = dict(event=event, groups=groups)
            if system == "Petclinic" and predicate["field"] == "readName" and not any(
                group["separating_fields"] for group in groups
            ):
                repaired = repair_name(predicate, records[system])
                repairs.append(repaired)
                groups = [dict(g, predicate={"field": "readName", "equals": predicate["equals"]},
                               fitted_on="challenge") for g in repaired["groups"]]
                views[f"NameReadbackRepair{index}"] = dict(event=f"afterRepair{event}", groups=groups)
    result = dict(frozen_sha256_lf=digest(HERE / "frozen.json"),
                  challenge_sha256_lf=digest(HERE / "challenge.jsonl"), systems=audit, name_repairs=repairs)
    write("screened.json", result)
    (HERE / "transfer.sysml").write_text(render(views), encoding="utf-8")
    return result


def lookup(predicate, rules, before):
    parents = [(i, g) for i, g in enumerate(predicate["groups"]) if includes(before, g["before"])]
    if not parents:
        return []
    index, group = parents[0]
    applicable = [r for r in rules if r["parent"] == index]
    if not applicable:
        return sorted(group["witnesses"])
    possible = {"true", "false"}
    covered = False
    for rule in applicable:
        values = predict(rule["cells"], before)
        if values:
            possible.intersection_update(values)
            covered = True
    return sorted(possible) if covered else []


def score(predicate, rules, rows):
    totals, first = Counter(), {}
    for row in project(rows, predicate["field"], predicate["equals"]):
        options = lookup(predicate, rules, row["before"])
        actual = str(row["outcome"]).lower()
        verdict = ("unseen_or_conflict" if not options else "contradicted" if actual not in options
                   else "matched" if len(options) == 1 else "both_possible")
        totals[verdict] += 1
        first.setdefault(verdict, dict(ref=row["ref"], before=row["before"], possible=options, actual=actual))
    return dict(totals=dict(totals), first=first)


def paired_effects(rows):
    blocks = {}
    for row in rows:
        key = (row["initial"], row["before"]["inputVisits"])
        offset = row["request"] - row["target"]
        block = blocks.setdefault(key, {})
        if offset in block:
            raise ValueError("Duplicate paired condition")
        block[offset] = row
    if any(set(block) != {0, 1, 2} for block in blocks.values()):
        raise ValueError("Incomplete paired conditions")
    out = {}
    for label, (a, b) in {"target_vs_other": (0, 1), "other_vs_missing": (1, 2)}.items():
        changed = Counter()
        for block in blocks.values():
            left, right = block[a], block[b]
            for field in ("readName", "readVisits", "update"):
                changed[field] += int(left["output"][field] != right["output"][field])
        out[label] = dict(pairs=len(blocks), changed=dict(changed))
    return out


def test():
    selected = load("screened.json")
    if selected["frozen_sha256_lf"] != digest(HERE / "frozen.json"):
        raise ValueError("Screening results do not match the frozen model")
    records = batch("test")
    output = {}
    for system, predicates in load("frozen.json")["systems"].items():
        output[system] = []
        for p, audit in zip(predicates, selected["systems"][system], strict=True):
            if len(p["refinements"]) != len(audit["rules"]):
                raise ValueError("Incomplete rule screening")
            kept = []
            for rule, decision in zip(p["refinements"], audit["rules"], strict=True):
                if rule["fields"] != decision["fields"] or rule["parent"] != decision["parent"]:
                    raise ValueError("Screened rule identity mismatch")
                if decision["status"] == "supported_on_seen_inputs":
                    kept.append(rule)
            first_by_parent = {}
            for rule in p["refinements"]:
                first_by_parent.setdefault(rule["parent"], rule)
            output[system].append(dict(field=p["field"], equals=p["equals"],
                base=score(p, [], records[system]),
                first_separator=score(p, list(first_by_parent.values()), records[system]),
                screened=score(p, kept, records[system])))
    repairs = [dict(equals=p["equals"], fields=[r["fields"] for r in p["refinements"]],
                    result=score(p, p["refinements"], name_rows(records["Petclinic"], p["equals"])))
               for p in selected["name_repairs"]]
    result = dict(screened_sha256_lf=digest(HERE / "screened.json"), name_repairs=repairs,
                  petclinic_paired=paired_effects(records["Petclinic"]),
                  test_sha256_lf=digest(HERE / "test.jsonl"), systems=output)
    write("evaluation.json", result)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=["screen", "test"])
    stage = cli.parse_args().stage
    if stage == "screen":
        for system, ps in screen()["systems"].items():
            print(system, Counter(r["status"] for p in ps for r in p["rules"]))
    else:
        for system, ps in test()["systems"].items():
            for p in ps:
                print(system, p["field"], p["equals"], p["first_separator"]["totals"], p["screened"]["totals"])
