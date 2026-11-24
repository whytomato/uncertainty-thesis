"""Generate observed Immich search workflows from the paired November evidence files."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path


PROBE = "immich-probe.jsonl"
EXCERPT = "immich-原始记录摘录.json"


def read_traces(directory):
    lines = (directory / PROBE).read_text(encoding="utf-8").splitlines()
    excerpts = json.loads((directory / EXCERPT).read_text(encoding="utf-8"))
    if not lines or not isinstance(excerpts, list) or len(lines) != len(excerpts):
        raise ValueError("expected one event excerpt per search attempt")
    traces = defaultdict(list)
    assets = {}
    last_event = 0
    for number, (line, excerpt) in enumerate(zip(lines, excerpts), 1):
        row = json.loads(line)
        query, attempt, asset = row["query"], row["attempt"], row["asset"]
        if type(query) is not int or query < 1 or type(attempt) is not int:
            raise ValueError(f"line {number}: invalid query or attempt number")
        previous = traces[query]
        if not isinstance(asset, str) or not asset or assets.setdefault(asset, query) != query:
            raise ValueError(f"line {number}: invalid or reused asset")
        if attempt != len(previous) or (previous and previous[-1][0]["asset"] != asset):
            raise ValueError(f"line {number}: broken attempt sequence")
        start, end = row["offset"], row["returned"]
        if not all(type(t) in (int, float) and math.isfinite(t) for t in (start, end)):
            raise ValueError(f"line {number}: invalid search time")
        if not 0 <= start <= end or (previous and previous[-1][0]["returned"] > start):
            raise ValueError(f"line {number}: inconsistent search intervals")
        ids = excerpt["ids"]
        if (len(ids) != 3 or any(type(i) is not int for i in ids)
                or not last_event < ids[0] < ids[1] < ids[2]):
            raise ValueError(f"line {number}: inconsistent event order")
        last_event = ids[2]
        values = (row["hit"], row["after_search"]["embedding_persisted"], row["album"])
        checks = (excerpt["hit"], excerpt["post_search_embedding"], excerpt["album"])
        if (asset != excerpt["target"] or any(type(v) is not bool for v in values + checks)
                or values != checks):
            raise ValueError(f"line {number}: probe and event excerpt disagree")
        previous.append((row, ids, number))
    return traces


def render(traces):
    # Merge only complete traces with the same sequence of observed business outcomes.
    patterns = defaultdict(list)
    for trace in traces.values():
        pattern = tuple((r["hit"], r["after_search"]["embedding_persisted"], r["album"])
                        for r, _, _ in trace)
        patterns[pattern].append(trace)

    lines = ["package ImmichSearchEvidence {",
             "    doc /* Observed workflows. Index commit order relative to search: unknown.",
             f"       L = {PROBE} line; E = {EXCERPT} event ID. */"]
    for pattern, witnesses in sorted(patterns.items()):
        name = "Workflow_" + "_".join(
            ("Hit" if hit else "Miss") + ("Vector" if vector else "NoVector")
            + ("Linked" if linked else "Unlinked") for hit, vector, linked in pattern)
        lines.extend([f"    action def {name} {{", "        first start;"])
        for attempt, (hit, vector, album) in enumerate(pattern):
            actions = ("searchHit" if hit else "searchMiss",
                       "readVectorPresent" if vector else "readVectorAbsent",
                       "readAlbumLinked" if album else "readAlbumUnlinked")
            for event, action in enumerate(actions):
                refs = ", ".join(f"L{line}/E{ids[event]}" for _, ids, line in
                                 (trace[attempt] for trace in witnesses))
                lines.extend([f"        then action {action}_{attempt} {{",
                              f"            doc /* {refs} */", "        }"])
        lines.extend(["        then done;", "    }"])
    return "\n".join(lines + ["}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        model = render(read_traces(args.evidence))
        with args.output.open("w", encoding="utf-8", newline="\n") as output:
            output.write(model)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Cannot generate model: {error}\n")


if __name__ == "__main__":
    main()
