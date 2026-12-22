"""Build finite, evidence-backed views of a Boolean outcome before an action."""
from itertools import combinations
import json


def signature(before, fields):
    return tuple(before[field] for field in fields)


def partition(rows, fields):
    groups = {}
    for row in rows:
        key = signature(row["before"], fields)
        groups.setdefault(key, []).append(row)
    return groups


def analyze(rows, visible, additional):
    """Each row is one archived execution of the same action and proposition."""
    fields = [*visible, *additional]
    if not rows or len(set(fields)) != len(fields):
        raise ValueError("Need observations and distinct declared fields")
    seen = set()
    for row in rows:
        if type(row["outcome"]) is not bool or row["ref"] in seen:
            raise ValueError("Expected a Boolean outcome and a unique witness")
        seen.add(row["ref"])
        for field in fields:
            if type(row["before"].get(field)) not in (bool, str):
                raise ValueError(f"Missing or invalid pre-action field: {field}")

    groups = []
    for key, members in partition(rows, visible).items():
        witnesses = {}
        for row in members:
            witnesses.setdefault(str(row["outcome"]).lower(), row["ref"])
        refinements = []
        if len(witnesses) == 2:
            for size in range(1, len(additional) + 1):
                for subset in combinations(additional, size):
                    if any(set(previous).issubset(subset) for previous in refinements):
                        continue
                    cells = partition(members, subset).values()
                    if all(len({r["outcome"] for r in cell}) == 1 for cell in cells):
                        refinements.append(list(subset))
        groups.append(dict(before=dict(zip(visible, key)), witnesses=witnesses,
                           count=len(members), separating_fields=refinements))
    return groups


def predict(groups, before):
    matches = [g for g in groups if all(before.get(k) == v for k, v in g["before"].items())]
    if len(matches) > 1:
        raise ValueError("Overlapping observation groups")
    return sorted(matches[0]["witnesses"]) if matches else []


def evaluate(groups, new_rows):
    """Look up using before fields only, then compare with withheld outcomes."""
    results = []
    for row in new_rows:
        possible = predict(groups, row["before"])
        actual = str(row["outcome"]).lower()
        verdict = ("unseen" if not possible else "contradicted" if actual not in possible
                   else "both_possible" if len(possible) == 2 else "matched")
        results.append(dict(ref=row["ref"], possible=possible, actual=actual, verdict=verdict))
    return results


def render(views):
    lines = ["package ObservedDecisions {"]
    for name, view in views.items():
        lines.append(f"    package {name} {{")
        for index, group in enumerate(view["groups"], 1):
            # Only attribute epistemic uncertainty when additional pre-action
            # information separates the conflicting witnesses in this sample.
            stereotype = "«Uncertainty<ocr, epi, subj>» " if group["separating_fields"] else ""
            lines.append(f"        {stereotype}action {view['event']}{index} {{")
            if stereotype:
                lines.append("            u_reducibility = PartiallyReducible;")
            evidence = json.dumps(group, ensure_ascii=True, sort_keys=True).replace("*/", "* /")
            lines.extend([f"            doc /* {evidence} */", "        }"])
        lines.append("    }")
    return "\n".join([*lines, "}", ""])
