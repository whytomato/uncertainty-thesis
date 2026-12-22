"""Learn equality predicates on scalar response fields; check each proposed refinement separately."""
from collections import Counter

from src.observation_model import analyze, evaluate


def project(rows, field, value):
    items = []
    for row in rows:
        observed = row["output"][field]
        if type(observed) is not type(value):
            raise ValueError(f"Type changed for {field} at {row['ref']}")
        items.append(dict(before=row["before"], ref=row["ref"], outcome=observed == value))
    return items


def fit(rows, visible, additional):
    if not rows:
        raise ValueError("No training observations")
    fields = set(rows[0]["output"])
    if any(set(row["output"]) != fields for row in rows):
        raise ValueError("Response schema changed within an action")
    predicates = []
    for field in sorted(fields):
        values = [r["output"][field] for r in rows]
        if type(values[0]) not in (str, bool, int) or any(type(v) is not type(values[0]) for v in values):
            raise ValueError(f"Expected one scalar type for {field}")
        if len(set(values)) == 1:
            continue
        for value in sorted(set(values)):
            projected = project(rows, field, value)
            groups = analyze(projected, visible, additional)
            refinements = []
            for index, group in enumerate(groups):
                members = [r for r in projected if includes(r["before"], group["before"])]
                for subset in group["separating_fields"]:
                    refinements.append(dict(parent=index, fields=subset, cells=analyze(members, subset, [])))
            predicates.append(dict(field=field, equals=value, groups=groups, refinements=refinements))
    return predicates


def includes(before, condition):
    return all(k in before and type(before[k]) is type(v) and before[k] == v for k, v in condition.items())


def challenge(predicate, rows):
    projected = project(rows, predicate["field"], predicate["equals"])
    base = evaluate(predicate["groups"], projected)
    rules = []
    for rule in predicate["refinements"]:
        condition = predicate["groups"][rule["parent"]]["before"]
        checks = evaluate(rule["cells"], [r for r in projected if includes(r["before"], condition)])
        totals = dict(Counter(r["verdict"] for r in checks))
        matched_arms = {r["actual"] for r in checks if r["verdict"] == "matched"}
        status = "incomplete"
        if totals.get("contradicted"):
            status = "refuted"
        elif matched_arms == {"true", "false"}:
            status = "supported_on_seen_inputs"
        first = {}
        for check in checks:
            first.setdefault(check["verdict"], check)
        rules.append(dict(parent=rule["parent"], fields=rule["fields"], status=status,
                          totals=totals, first=first))
    return dict(base=dict(Counter(r["verdict"] for r in base)), rules=rules)
