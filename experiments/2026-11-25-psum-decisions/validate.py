"""Run the upstream parser and constraint class on the actual model and mutations."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
COMMIT = "b320beaea63a8b9ad9833e71b2c3ae602663152f"


def check_witnesses(model):
    """Read the emitted witness pointers back against the two original archives."""
    archives = {"guard-probe.json": "2026-11-23-business-interventions",
                "results.json": "2026-11-25-record-localization"}
    data = {name: json.loads((HERE.parent / folder / name).read_text(encoding="utf-8"))
            for name, folder in archives.items()}
    count = 0
    for line in model.splitlines():
        if "doc /* " not in line:
            continue
        group = json.loads(line.split("doc /* ", 1)[1].removesuffix(" */"))
        for expected, ref in group["witnesses"].items():
            filename, location = ref.split("#/")
            table, index = location.split("/")
            row = data[filename][table][int(index)]
            if filename == "guard-probe.json":
                actual = row["hasAssociations"]
                before = dict(row["before"], projects=row["projects"] > 0, assistants=row["assistants"] > 0)
            else:
                if row["system"] != "eshop" or row["input"]["action"] != "SetShippedStatus":
                    raise ValueError(f"Wrong action at {ref}")
                actual = "OrderShippedDomainEvent" in row["output"]["events"]
                before = {"status": row["input"]["before"]}
            if str(actual).lower() != expected or any(before[k] != v for k, v in group["before"].items()):
                raise ValueError(f"Conflicting evidence at {ref}")
            count += 1
    if not count:
        raise ValueError("Missing witnesses")
    return count


def validate(jar):
    source = (HERE / "decisions.sysml").read_text(encoding="utf-8")
    cases = {
        "generated": (source, None),
        "wrong_witness": (source.replace('"false": "guard-probe.json#/cases/0"',
                                         '"false": "guard-probe.json#/cases/1"', 1), None),
        "broken_syntax": (source.rstrip()[:-1], "syntax"),
        "incompatible_reducibility": (source.replace("PartiallyReducible", "Irreducible", 1),
                                      "Epistemic uncertainty should be reducible"),
    }
    results = {}
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run(["javac", "-encoding", "UTF-8", "-cp", jar, "-d", directory,
                        str(HERE / "CheckModel.java")], check=True)
        classpath = os.pathsep.join([directory, str(jar)])
        for name, (model, error) in cases.items():
            path = Path(directory) / f"{name}.sysml"
            path.write_text(model, encoding="utf-8")
            run = subprocess.run(["java", "-Dfile.encoding=UTF-8", "-cp", classpath,
                                  "CheckModel", str(path)], capture_output=True,
                                 encoding="utf-8", errors="replace", timeout=90)
            lines = run.stdout.splitlines()
            if error is None:
                if run.returncode or "VALID 2" not in lines or not all(
                    f"UNCERTAINTY {event} Epistemic PartiallyReducible" in lines
                    for event in ("reportAssociations1", "emitShippedEvent1")
                ):
                    raise RuntimeError(f"{name}: {lines[-12:]} {run.stderr[-2400:]}")
            elif not run.returncode or error not in run.stderr:
                raise RuntimeError(f"{name}: expected rejection: {lines[-12:]} {run.stderr[-2400:]}")
            results[name] = dict(accepted=not run.returncode,
                                 resolved="RESOLVED" in lines,
                                 annotations=[s for s in lines if s.startswith("UNCERTAINTY ")],
                                 diagnostic=next((s for s in run.stderr.splitlines() if error and error in s), None))
            if not run.returncode:
                try:
                    results[name]["verified_witnesses"] = check_witnesses(model)
                except ValueError as exc:
                    if name != "wrong_witness":
                        raise
                    results[name]["evidence_error"] = str(exc)
                if name == "wrong_witness" and "evidence_error" not in results[name]:
                    raise RuntimeError("Mutated witness was accepted")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jar", type=Path, help="Assembled text2model-parser JAR from the pinned branch")
    args = parser.parse_args()
    results = validate(args.jar.resolve())
    record = dict(upstream_commit=COMMIT, jar_sha256=hashlib.sha256(args.jar.read_bytes()).hexdigest(),
                  model_sha256=hashlib.sha256((HERE / "decisions.sysml").read_bytes()).hexdigest(),
                  cases=results)
    (HERE / "validation.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
