"""Find effects on instrumented calls in completed, single-intervention replay pairs."""
from collections import defaultdict
from itertools import combinations
import json


def key(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def differences(left, right):
    if left.keys() != right.keys():
        return None
    return [name for name in left if key(left[name]) != key(right[name])]


def action_changes(events_a, events_b):
    def calls(events):
        return [(e["call"], key(e["args"])) for e in events if "call" in e]
    left, right = calls(events_a), calls(events_b)
    changed = []
    for name in sorted({op for op, _ in left + right}):
        a = [args for op, args in left if op == name]
        b = [args for op, args in right if op == name]
        if len(a) != len(b):
            changed.append(name + ":count")
        elif a != b:
            changed.append(name + ":arguments")
    if not changed and left != right:
        changed.append("call_order")
    return changed


def copies(row, value):
    return {f"{side}.{name}" for side in ("input", "terminal") for name, item in row[side].items()
            if key(item) == key(value)}


def scan(rows):
    """Context identifies reset-equivalent objects. Events start at the intervention boundary."""
    panels = defaultdict(list)
    candidates = {}
    ignored = defaultdict(int)
    ids = set()
    for row in rows:
        if row["id"] in ids:
            raise ValueError(f"Duplicate observation {row['id']}")
        ids.add(row["id"])
        if type(row["complete"]) is not bool:
            raise ValueError("Expected a completion flag")
        for event in row["events"]:
            if set(event) == {"result", "fields"} and isinstance(event["fields"], dict):
                for field in event["fields"]:
                    item = (row["system"], event["result"], field)
                    candidates.setdefault(item, [])
            elif set(event) != {"call", "args"} or not isinstance(event["args"], dict):
                raise ValueError(f"Invalid event in {row['id']}")
        panels[row["system"], key(row["context"])].append(row)
    for (system, _), panel in panels.items():
        settings = [key(row["controls"]) for row in panel]
        if len(set(settings)) != len(settings):
            raise ValueError("Duplicate intervention setting within a reset block")
        for a, b in combinations(panel, 2):
            controls = differences(a["controls"], b["controls"])
            if controls is None or len(controls) != 1:
                continue
            if not (a["complete"] and b["complete"]):
                ignored["incomplete"] += 1
                continue
            ea, eb = a["events"], b["events"]
            idx = next((i for i, (x, y) in enumerate(zip(ea, eb)) if key(x) != key(y)), None)
            if idx is None or "result" not in ea[idx] or ea[idx].get("result") != eb[idx].get("result"):
                ignored["no_isolated_result"] += 1
                continue
            fields = differences(ea[idx]["fields"], eb[idx]["fields"])
            if fields is None or len(fields) != 1:
                ignored["multiple_or_missing_fields"] += 1
                continue
            field, = fields
            stage = ea[idx]["result"]
            ca = copies(a, ea[idx]["fields"][field])
            cb = copies(b, eb[idx]["fields"][field])
            direct = (a["interventions"].get(controls[0]) == stage == b["interventions"].get(controls[0])
                      and key(a["input"]) == key(b["input"]))
            candidates[system, stage, field].append(dict(direct=direct,
                refs=[a["id"], b["id"]], control=controls[0],
                changes=action_changes(ea[idx + 1:], eb[idx + 1:]), copies=sorted(ca & cb)))
    results = []
    for (system, stage, field), pairs in sorted(candidates.items()):
        effects = sorted({change for p in pairs if p["direct"] for change in p["changes"]})
        echoed = sorted(set.intersection(*(set(p["copies"]) for p in pairs))) if pairs else []
        verdict = ("action_effect" if effects else "unresolved" if not pairs or any(p["changes"] for p in pairs) else
                   "copy_only_in_window" if echoed else "no_action_effect_seen")
        examples = {}
        for pair in pairs:
            examples.setdefault(tuple(pair["changes"]), pair)
        results.append(dict(system=system, stage=stage, field=field, verdict=verdict, effects=effects,
                            copies=echoed, pairs=len(pairs), changed=sum(bool(p["changes"]) for p in pairs),
                            witnesses=list(examples.values())))
    return dict(fields=results, ignored=dict(ignored))


def compare(frozen, fresh):
    def index(result):
        return {(r["system"], r["stage"], r["field"]): r for r in result["fields"]}
    train, test = index(frozen), index(fresh)
    checks = []
    for name in sorted(train.keys() | test.keys()):
        old, new = train.get(name), test.get(name)
        if not old or not new or "unresolved" in (old["verdict"], new["verdict"]):
            status = "insufficient"
        elif (old["effects"] != new["effects"] or old["verdict"] != new["verdict"] or
              (old["verdict"] == "copy_only_in_window" and not set(old["copies"]).intersection(new["copies"]))):
            status = "different"
        else:
            status = "reproduced"
        checks.append(dict(system=name[0], stage=name[1], field=name[2], status=status))
    return checks


def observation(row, stage, field, op):
    """Resolve one source occurrence and calls strictly later in this trace."""
    items = [(i, e["fields"]) for i, e in enumerate(row["events"]) if e.get("result") == stage]
    if len(items) != 1 or field not in items[0][1]:
        return None
    i, fields = items[0]
    calls = [e["args"] for e in row["events"][i + 1:] if e.get("call") == op]
    return fields[field], calls


def gate_value(rule, value, inputs):
    if rule["test"] == "boolean":
        return value if type(value) is bool else None
    name = rule["input_field"]
    if not isinstance(value, list) or name not in inputs:
        return None
    return any(key(v) == key(inputs[name]) for v in value)


def fit_gates(fields, rows):
    """For witnessed call-count effects, try Boolean results and membership of a request value."""
    gates = []
    for field in fields:
        for effect in field["effects"]:
            if not effect.endswith(":count"):
                continue
            op = effect.rsplit(":", 1)[0]
            samples = []
            for row in rows:
                if row["system"] == field["system"] and row["complete"]:
                    obs = observation(row, field["stage"], field["field"], op)
                    if obs is not None:
                        samples.append((row["input"], *obs))
            options = [dict(test="boolean")]
            names = sorted({name for inputs, _, _ in samples for name in inputs})
            options.extend(dict(test="contains_input", input_field=n) for n in names)
            for rule in options:
                flags = [gate_value(rule, value, inputs) for inputs, value, _ in samples]
                if set(flags) != {True, False}:
                    continue
                invoked = [bool(calls) for _, _, calls in samples]
                for when in (True, False):
                    if [flag == when for flag in flags] == invoked:
                        gates.append(dict(system=field["system"], stage=field["stage"], field=field["field"],
                                          call=op, when=when, **rule))
    return gates


def check_gates(gates, rows):
    results = []
    for rule in gates:
        totals = dict(correct_called=0, correct_skipped=0, wrong=0, unavailable=0)
        examples = {}
        for row in rows:
            if row["system"] != rule["system"]:
                continue
            obs = observation(row, rule["stage"], rule["field"], rule["call"])
            flag = gate_value(rule, obs[0], row["input"]) if obs and row["complete"] else None
            if flag is None:
                outcome = "unavailable"
            elif (flag == rule["when"]) != bool(obs[1]):
                outcome = "wrong"
            else:
                outcome = "correct_called" if obs[1] else "correct_skipped"
            totals[outcome] += 1
            examples.setdefault(outcome, row["id"])
        results.append(dict(rule=rule, totals=totals, witnesses=examples))
    return results
