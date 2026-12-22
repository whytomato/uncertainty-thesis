"""Compile archived original methods in their existing fixtures; write separate batches."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

from fit import HERE, OLD, digest
sys.path.insert(0, str(OLD))
from run import ARCHIVE, command, method


def execute(batch, h2):
    pet, = (ARCHIVE / "petclinic").rglob("PetResource.java")
    gateway, = (ARCHIVE / "petclinic").rglob("ApiGatewayController.java")
    fight, = (ARCHIVE / "heroes").rglob("FightService.java")
    schema, = (ARCHIVE / "petclinic").rglob("schema.sql")
    merge = method(gateway, "private Function<Visits, OwnerDetails> addVisitsToOwner(")
    methods = [method(pet, s) for s in ("public void processUpdateForm(", "private Pet save(", "private Pet findPetById(")]
    bridge = "OwnerDetails readProfile(OwnerDetails owner, Visits visits) { return addVisitsToOwner(owner).apply(visits); }"
    pet_src = (OLD / "PetRename.java.in").read_text("utf-8").replace(
        "/* ORIGINAL_METHODS */", "\n".join([*methods, merge, bridge]))
    fight_src = (OLD / "NativeChecks.java.in").read_text("utf-8").replace("/* MERGE_METHOD */", merge)
    fight_src = fight_src.replace("/* FIGHT_METHODS */", "\n".join(method(fight, s) for s in
                                  ("Uni<Fight> determineWinner(", "boolean shouldHeroWin(",
                                   "boolean shouldVillainWin(", "Fight getRandomWinner(")))
    frozen = digest(HERE / "frozen.json")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "PetRename.java").write_text(pet_src, encoding="utf-8")
        (path / "NativeChecks.java").write_text(fight_src, encoding="utf-8")
        command("javac", "--release", "17", "-encoding", "UTF-8", "-d", tmp, path / "PetRename.java",
                path / "NativeChecks.java", HERE / "TransferTrials.java")
        lines = command("java", "-cp", os.pathsep.join([tmp, str(h2.resolve())]),
                        "TransferTrials", batch, schema).splitlines()
    rows = [json.loads(s) for s in lines]
    if [sum(r["system"] == system for r in rows) for system in ("Petclinic", "Quarkus")] != [24, 162]:
        raise ValueError("Incomplete component run")
    if frozen != digest(HERE / "frozen.json"):
        raise ValueError("Model changed during the run")
    result = "\n".join(lines) + "\n"
    (HERE / f"{batch}.jsonl").write_text(result, encoding="utf-8")
    print(batch, len(rows), "frozen_sha256_lf", frozen)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("batch", choices=["challenge", "test"])
    cli.add_argument("--h2", type=Path, default=Path.home() / ".m2/repository/com/h2database/h2/2.2.224/h2-2.2.224.jar")
    args = cli.parse_args()
    execute(args.batch, args.h2)
