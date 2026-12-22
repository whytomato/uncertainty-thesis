"""Resolve every emitted witness and load the model using the previously verified WSE build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from fit import HERE, OLD, digest


def verify_witnesses(text):
    pet = json.loads((OLD / "pet-rename.json").read_text("utf-8"))["cases"]
    fights = json.loads((OLD / "results.json").read_text("utf-8"))["cases"]
    challenge = [json.loads(s) for s in (HERE / "challenge.jsonl").read_text("utf-8").splitlines()]
    count = 0
    for line in text.splitlines():
        if "doc /* " not in line:
            continue
        group = json.loads(line.split("doc /* ", 1)[1].removesuffix(" */"))
        prop = group["predicate"]
        for arm, ref in group["witnesses"].items():
            if ref.startswith("pet-rename.json#/cases/"):
                index = int(ref.split("/")[-1])
                if index < 0:
                    raise ValueError(f"Invalid index at {ref}")
                values, before = pet[index], {}
            elif ref.startswith("results.json#/cases/"):
                index = int(ref.split("/")[-1])
                if index < 0:
                    raise ValueError(f"Invalid index at {ref}")
                values = fights[index]
                if values["system"] != "quarkus":
                    raise ValueError(f"Wrong system at {ref}")
                before = {"levelGap": str(values["levelGap"])}
            elif ref.startswith("challenge.jsonl:"):
                index = int(ref.split(":")[-1]) - 1
                if index < 0:
                    raise ValueError(f"Invalid line at {ref}")
                row = challenge[index]
                if row["system"] != "Petclinic":
                    raise ValueError(f"Wrong system at {ref}")
                before, values = row["before"], row["output"]
            else:
                raise ValueError(f"Unknown witness {ref}")
            value = values[prop["field"]]
            truth = type(value) is type(prop["equals"]) and value == prop["equals"]
            if arm != str(truth).lower() or any(before.get(k) != v for k, v in group["before"].items()):
                raise ValueError(f"Evidence mismatch at {ref}")
            count += 1
    if count == 0:
        raise ValueError("Empty evidence")
    return count


def verify(jar):
    prior = HERE.parent / "2026-11-25-psum-decisions"
    pin = json.loads((prior / "validation.json").read_text("utf-8"))
    model = HERE / "transfer.sysml"
    result = subprocess.run(["java", "-Dfile.encoding=UTF-8", "-cp", str(jar), str(prior / "CheckModel.java"),
                             str(model)], capture_output=True, encoding="utf-8", errors="replace", timeout=90, check=True)
    text = model.read_text("utf-8")
    lines = result.stdout.splitlines()
    annotated = [s for s in lines if s.startswith("UNCERTAINTY ")]
    expected = [s.split(" action ", 1)[1].split()[0] for s in text.splitlines() if "«Uncertainty" in s]
    if (sorted(annotated) != sorted(f"UNCERTAINTY {name} Epistemic PartiallyReducible" for name in expected)
            or not expected or "RESOLVED" not in lines or f"VALID {len(expected)}" not in lines):
        raise ValueError("Loaded annotations differ from the generated file")
    jar_hash = hashlib.sha256(jar.read_bytes()).hexdigest()
    return dict(previously_verified_commit=pin["upstream_commit"], jar_sha256=jar_hash,
                same_binary_as_previous=jar_hash == pin["jar_sha256"], model_sha256_lf=digest(model),
                verified_witnesses=verify_witnesses(text), annotations=annotated)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("jar", type=Path)
    record = verify(cli.parse_args().jar.resolve())
    (HERE / "validation.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("Resolved annotations:", len(record["annotations"]), "verified witnesses:", record["verified_witnesses"])
