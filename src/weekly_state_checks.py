"""Run one-field ablations on held-out traces and replay archived SQL on controlled data."""
import argparse
import json
import sqlite3
from itertools import permutations
from pathlib import Path

if __package__:
    from .compare_state_evidence import ARCHIVE, SYSTEMS, TRAIN, compare, read_lines, state
else:
    from compare_state_evidence import ARCHIVE, SYSTEMS, TRAIN, compare, read_lines, state


def field_checks(traces):
    if set(traces) != SYSTEMS:
        raise ValueError("Expected traces for all ten systems")
    results = {}
    for system, runs in sorted(traces.items()):
        full = compare(system, runs, 1)
        fields = sorted({field for queries in runs.values() for trace in queries.values()
                         if trace["phase"] in TRAIN for step in trace["steps"][:-1]
                         for field in state(step["output"], system)})
        masked = {}
        for field in fields:
            trial = compare(system, runs, 1, omit_field=field)
            masked[field] = trial["with_state"]
        results[system] = {"windows": full["windows"], "full": full["with_state"],
                           "without_field": masked}
    return results


def sql_checks(records):
    original = [r for r in records if r["stage"] == "original"]
    queries = {r["query"]: r["sql"] for r in original}
    if set(queries) != {"generated", "fixed_ids"} or len(original) != 2:
        raise ValueError("Expected exactly two original SQL statements")
    cases = []
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE public_orders(id INTEGER PRIMARY KEY, status TEXT, amount INTEGER)")
        for scenario, last_amount in [("distinct_sums", 80), ("equal_sums", 70)]:
            orders = (("P40", "paid", 40), ("P60", "paid", 60),
                      ("C30", "cancelled", 30), ("C" + str(last_amount), "cancelled", last_amount))
            for arrangement in permutations(orders):
                db.execute("DELETE FROM public_orders")
                db.executemany("INSERT INTO public_orders VALUES(?,?,?)",
                               [(i, status, value) for i, (_, status, value) in enumerate(arrangement, 1)])
                expected = sum(value for _, status, value in arrangement if status == "paid")
                values = {name: db.execute(sql).fetchone()[0] for name, sql in queries.items()}
                # Raise each row by one unit in isolation. A contributing row must raise the sum by one.
                contributors = {name: [] for name in queries}
                for i, (label, _, _) in enumerate(arrangement, 1):
                    db.execute("SAVEPOINT bump")
                    db.execute("UPDATE public_orders SET amount = amount + 1 WHERE id = ?", (i,))
                    for name, sql in queries.items():
                        delta = db.execute(sql).fetchone()[0] - values[name]
                        if delta not in (0, 1):
                            raise ValueError(f"Unexpected one-row effect: {delta}")
                        if delta == 1:
                            contributors[name].append(label)
                    db.execute("ROLLBACK TO bump")
                    db.execute("RELEASE bump")
                cases.append({"scenario": scenario, "by_id": [x[0] for x in arrangement],
                              "expected": expected, "values": values, "contributors": contributors})
    finally:
        db.close()
    return {"sql": queries, "sqlite_version": sqlite3.sqlite_version, "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=ARCHIVE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    traces = json.loads((args.evidence / "模型转移见证.json").read_text(encoding="utf-8"))
    results = {"field_checks": field_checks(traces),
               "sql_checks": sql_checks(read_lines(args.evidence, "wrenai-probe.jsonl"))}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
