"""Compare observed states on held-out, ordered business traces (standard library)."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "experiments/2026-11-19-十系统状态与不确定性/状态与不确定性/证据"
TRAIN = {"training", "learning"}
VALIDATE = {"validation", "validation-v1", "heldout", "independent_conformance",
            "read_transition_conformance"}
SYSTEMS = {"aks-store", "banking", "eshop", "immich", "onyx", "otel",
           "petclinic", "quarkus", "weknora", "wrenai"}


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def state(output, system):
    if system == "eshop":
        return {"status": output["status"]}
    return output["observed"]


def compare(system, runs, horizon, *, omit_field=None):
    training = [defaultdict(set), defaultdict(set)]
    held = []
    for run, queries in runs.items():
        for query, trace in queries.items():
            phase = trace["phase"]
            if phase not in TRAIN | VALIDATE:
                raise ValueError(f"Unknown phase: {phase}")
            steps = trace["steps"]
            for start in range(1, len(steps) - horizon + 1):
                window = steps[start:start + horizon]
                actions = tuple(step["input"] for step in window)
                before = state(steps[start - 1]["output"], system)
                if omit_field is not None:
                    before = {k: v for k, v in before.items() if k != omit_field}
                keys = (actions, (actions, canonical(before)))
                end = canonical(window[-1]["output"])
                if phase in TRAIN:
                    for table, key in zip(training, keys):
                        table[key].add(end)
                else:
                    held.append((keys, end, (run, query, start + 1), before))
    counts = [Counter(), Counter()]
    transitions = Counter()
    by_action = defaultdict(Counter)
    examples = {}
    for keys, end, location, before in held:
        labels = []
        for table, key, counter in zip(training, keys, counts):
            candidates = table.get(key, set())
            if not candidates:
                label = "unseen"
            elif end not in candidates:
                label = "incompatible"
            elif len(candidates) == 1:
                label = "unique_match"
            else:
                label = "ambiguous_match"
            counter[label] += 1
            labels.append(label)
        change = " -> ".join(labels)
        transitions[change] += 1
        by_action[" / ".join(keys[0])][change] += 1
        if change not in examples:
            examples[change] = dict(location=location, actions=keys[0], before=before,
                                    actual=json.loads(end))
    return dict(windows=len(held), training_action_patterns=len(training[0]), actions_only=dict(counts[0]),
                with_state=dict(counts[1]), paired_changes=dict(transitions),
                by_action=dict(by_action), examples=examples)


def read_lines(directory, name):
    return [json.loads(line) for line in (directory / name).read_text(encoding="utf-8").splitlines()]


def contrast(directory):
    """Count business outcomes by condition, preserving a traceable input line per cell."""
    cells = {}

    def add(system, condition, outcome, row):
        outcomes = cells.setdefault(system, {}).setdefault(str(condition), {})
        cell = outcomes.setdefault(str(outcome), {"count": 0, "example_line": row})
        cell["count"] += 1

    for system in sorted(SYSTEMS):
        stem = "onyx-first" if system == "onyx" else system
        rows = read_lines(directory, f"{stem}-probe.jsonl")
        if system in {"banking", "eshop", "petclinic"}:
            # A model node can occur repeatedly. Reject inconsistent business fields.
            by_node = {}
            for row in rows:
                obs = state(row["actual"], system)
                if by_node.setdefault(row["end"], obs) != obs:
                    raise ValueError(f"Inconsistent state for {system} {row['end']}")
        if system == "otel":
            raw = json.loads((directory / "otel-原始记录摘录.json").read_text(encoding="utf-8"))
            quantities = {item["order"]: item["quantity"] for item in raw}
            if len(quantities) != len(raw) or {r["order"] for r in rows} != set(quantities):
                raise ValueError("Order identities do not match database readback")
        scores = (0, 0)
        for line, r in enumerate(rows, 1):
            if system == "immich":
                add(system, (r["delay"], r["attempt"]), (r["hit"], r["album"]), line)
            elif system == "onyx":
                add(system, r["other_lists_file"], r["result"]["observed"]["selected_file_exists"], line)
            elif system == "banking" and r["action"] == "a_to_b":
                add(system, by_node[r["start"]]["a_balance"], r["actual"]["http_status"], line)
            elif system == "eshop" and r["action"] == "SetShippedStatus":
                add(system, by_node[r["start"]]["status"], (r["actual"]["status"], r["actual"]["events"], r["actual"]["exception"]), line)
            elif system == "petclinic" and r["action"] == "aggregate":
                add(system, by_node[r["start"]]["owner_present"], (r["actual"]["status"], r["actual"]["body_kind"]), line)
            elif system == "otel":
                add(system, (r["n"], r["clear_and_add"]), quantities[r["order"]], line)
            elif system == "aks-store":
                ids = [item["orderId"] for item in r["together"]]
                add(system, r["status"], (r["alone"] is None, r["target"] in ids, r["other"] in ids), line)
            elif system == "weknora":
                add(system, r["before"], r["hit"], line)
            elif system == "wrenai":
                add(system, (r["stage"], r["query"]), (r["value"], r["oracle"]), line)
            elif system == "quarkus":
                now = (r["scores"]["heroWins"], r["scores"]["villainWins"])
                add(system, (r["request_hash"], r["team"]), tuple(n-p for n,p in zip(now,scores)), line)
                scores = now
    if set(cells) != SYSTEMS:
        raise ValueError("Missing business contrast")
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=ARCHIVE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    traces = json.loads((args.evidence / "模型转移见证.json").read_text(encoding="utf-8"))
    if set(traces) != SYSTEMS:
        raise ValueError("Expected ten systems")
    results = {s: {str(h): compare(s, runs, h) for h in (1, 2)} for s, runs in traces.items()}
    output = dict(validation=results, business=contrast(args.evidence))
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
