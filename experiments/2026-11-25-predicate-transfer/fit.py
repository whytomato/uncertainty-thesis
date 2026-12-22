"""Fit using only previously archived batches. JSON pointers index the original arrays."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from src.discover_outcome_predicates import fit

OLD = HERE.parent / "2026-11-23-business-interventions"


def digest(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def inputs():
    pet = []
    for i, row in enumerate(json.loads((OLD / "pet-rename.json").read_text("utf-8"))["cases"]):
        # The original H2 seed always created 11; pet 22 only in the two-pet condition.
        pet_ids = [11, 22] if row["pets"] == 2 else [11]
        pet.append(dict(ref=f"pet-rename.json#/cases/{i}",
                        before=dict(samePet=row["readPet"] == row["requestPet"],
                                    requestExists=row["requestPet"] in pet_ids, inputVisits=str(row["inputVisits"])),
                        output={k: row[k] for k in ("readName", "readVisits", "update")}))
    fights = []
    for i, row in enumerate(json.loads((OLD / "results.json").read_text("utf-8"))["cases"]):
        if row["system"] == "quarkus":
            fights.append(dict(ref=f"results.json#/cases/{i}", before={"levelGap": str(row["levelGap"])},
                               output={"winner": row["winner"]}))
    return {"Petclinic": pet, "Quarkus": fights}


def build():
    rows = inputs()
    return dict(source_sha256_lf={p.name: digest(p) for p in (
        OLD / "pet-rename.json", OLD / "results.json", ROOT / "src/observation_model.py",
        ROOT / "src/discover_outcome_predicates.py")},
        systems={"Petclinic": fit(rows["Petclinic"], [], ["samePet", "requestExists", "inputVisits"]),
                 "Quarkus": fit(rows["Quarkus"], ["levelGap"], [])})


if __name__ == "__main__":
    fitted = build()
    (HERE / "frozen.json").write_text(json.dumps(fitted, indent=2) + "\n", encoding="utf-8")
    for name, predicates in fitted["systems"].items():
        print(name, [(p["field"], p["equals"], len(p["refinements"])) for p in predicates])
