"""Export only reproduced controlled action effects, retaining one pair per dependency."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from run import HERE, digest
from src.downstream_actions import check_gates, compare, scan


def symbol(value):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", value):
        raise ValueError(f"Invalid SysML identifier: {value}")
    return value


def render(frozen, validation):
    fields = {(r["system"], r["stage"], r["field"]): r for r in validation["fields"]}
    original = {(r["system"], r["stage"], r["field"]): r for r in frozen["fields"]}
    lines = ["package DownstreamActionEvidence {"]
    edges = []
    for check in validation["checks"]:
        if check["status"] != "reproduced":
            continue
        identity = (check["system"], check["stage"], check["field"])
        row = fields[identity]
        for effect in row["effects"]:
            if ":" not in effect:
                raise ValueError("This exporter expects a named operation")
            call, mode = effect.split(":")
            proof = {}
            for batch, observations in (("discovery", original[identity]), ("validation", row)):
                proof[batch] = next(w["refs"] for w in observations["witnesses"]
                                    if w["direct"] and effect in w["changes"])
            edge = dict(system=row["system"], stage=row["stage"], field=row["field"], call=call,
                        change=mode, witnesses=proof)
            gates = [g["rule"] for g in validation["gate_checks"] if
                     (g["rule"]["system"], g["rule"]["stage"], g["rule"]["field"]) == identity
                     and g["rule"]["call"] == call and not g["totals"]["wrong"]
                     and g["totals"]["correct_called"] and g["totals"]["correct_skipped"]]
            edge["gates"] = gates
            package = symbol("_".join((*identity, call)))
            lines.extend([f"    package {package} {{", f"        attribute {symbol(row['field'])};",
                          f"        action {symbol(call)} {{",
                          "            doc /* " + json.dumps(edge, sort_keys=True) + " */",
                          "        }", f"        dependency from {call} to {row['field']};", "    }"])
            edges.append(edge)
    return "\n".join([*lines, "}", ""]), edges


def main(jar):
    frozen = json.loads((HERE / "frozen.json").read_text("utf-8"))
    result = json.loads((HERE / "validation.json").read_text("utf-8"))
    if result["frozen_sha256_lf"] != digest(HERE / "frozen.json"):
        raise ValueError("Validation does not reference the current frozen rules")
    for name, recorded in (("discovery", frozen), ("validation", result)):
        path = HERE / f"{name}.jsonl"
        rows = [json.loads(s) for s in path.read_text("utf-8").splitlines()]
        if digest(path) != recorded["traces_sha256_lf"] or scan(rows)["fields"] != recorded["fields"]:
            raise ValueError(f"Evidence replay mismatch for {name}")
    if compare(frozen, result) != result["checks"] or check_gates(frozen["gates"], rows) != result["gate_checks"]:
        raise ValueError("Frozen conclusions cannot be reproduced")
    text, edges = render(frozen, result)
    model = HERE / "action-links.sysml"
    model.write_text(text, encoding="utf-8")
    checker = HERE.parent / "2026-11-25-psum-decisions/CheckModel.java"
    load = subprocess.run(["java", "-Dfile.encoding=UTF-8", "-cp", str(jar.resolve()), str(checker), str(model)],
                          capture_output=True, encoding="utf-8", errors="replace", timeout=90)
    if load.returncode or "RESOLVED" not in load.stdout.splitlines() or "VALID 0" not in load.stdout.splitlines():
        raise ValueError(f"Upstream parser: {load.stdout[-500:]} {load.stderr[-1800:]}")
    record = dict(model_sha256_lf=digest(model), jar_sha256=hashlib.sha256(jar.read_bytes()).hexdigest(),
                  loader_output=load.stdout.splitlines(), verified_edges=edges)
    (HERE / "model-check.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("Accepted", len(edges), "action dependencies")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jar", type=Path)
    main(parser.parse_args().jar)
