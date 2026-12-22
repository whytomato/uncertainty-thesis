"""Reset each component, intervene on replies, freeze the discovery before the fresh batch."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "2026-11-23-business-interventions"
PROBE = HERE.parent / "2026-11-23-immich-search/probe.py"
ARCHIVE = HERE.parent / "2026-10-21-repository-screening/outputs/evidence/sources"
sys.path.insert(0, str(ROOT))
from src.downstream_actions import check_gates, compare, fit_gates, scan


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def command(*args):
    result = subprocess.run([str(a) for a in args], capture_output=True, timeout=90)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-3000:])
    return result.stdout.decode("utf-8-sig").splitlines()


class AlbumBoundary:
    def __init__(self, asset, album, ids, vector):
        self.asset, self.album, self.ids, self.vector = asset, album, ids, vector
        self.events, self.members = [], set()
        self.eid, self.qid, self.meta, self.pic = 0, 1, {}, b"controlled"

    def call(self, method, path, body=None, **kwargs):
        self.eid += 1
        if (method, path) == ("POST", "/assets"):
            return {"status": "created", "id": self.asset}
        if (method, path) == ("POST", "/search/smart"):
            result = {"assets": {"items": [{"id": value} for value in self.ids]}}
            self.events.append({"result": "searchReply", "fields": {"itemIds": list(self.ids)}})
            return result
        if (method, path) != ("PUT", f"/albums/{self.album}/assets"):
            raise ValueError(f"Unexpected call {method} {path}")
        self.events.append({"call": "addToAlbum", "args": {"album": self.album, "ids": body["ids"]}})
        self.members.update(body["ids"])
        return {}

    def sql(self, statement, database):
        if database != "immich" or self.asset not in statement:
            raise ValueError("Wrong database or vector target")
        self.eid += 1
        self.events.append({"call": "readVector", "args": {"asset": self.asset}})
        self.events.append({"result": "vectorRead", "fields": {"present": self.vector}})
        return [{"assetId": self.asset}] if self.vector else []

    def snapshot(self):
        return {"album_linked": self.asset in self.members}


def immich(batch):
    observe = runpy.run_path(str(PROBE))["observe"]
    for panel in range(2):
        asset, other, more = [str(uuid5(NAMESPACE_URL, f"{batch}/{panel}/{i}")) for i in range(3)]
        context = dict(asset=asset, album=f"{batch}-album-{panel}")
        lists = [[other], [asset]] if batch == "discovery" else [[], [more, other], [other, asset], [asset, more]]
        for ids in lists:
            for vector in (False, True):
                boundary = AlbumBoundary(asset, context["album"], ids, vector)
                result = observe(boundary, False)
                yield dict(system="Immich", context=context, input=context,
                           controls=dict(items=ids, vector=vector),
                           interventions=dict(items="searchReply", vector="vectorRead"), events=boundary.events,
                           terminal=dict(member=result["album_linked"]), complete=True)


def petclinic(batch, h2):
    if not h2.is_file():
        raise FileNotFoundError(h2)
    # Reuse the archived method extractor without importing the historical run.py as this script.
    sys.path.insert(0, str(OLD))
    method = runpy.run_path(str(OLD / "run.py"))["method"]
    pet, = (ARCHIVE / "petclinic").rglob("PetResource.java")
    api, = (ARCHIVE / "petclinic").rglob("ApiGatewayController.java")
    ddl, = (ARCHIVE / "petclinic").rglob("schema.sql")
    methods = [method(pet, name) for name in ("public void processUpdateForm(", "private Pet save(", "private Pet findPetById(")]
    methods.append(method(api, "private Function<Visits, OwnerDetails> addVisitsToOwner("))
    methods.append("OwnerDetails readProfile(OwnerDetails o, Visits v){return addVisitsToOwner(o).apply(v);}")
    source = (OLD / "PetRename.java.in").read_text("utf-8").replace("/* ORIGINAL_METHODS */", "\n".join(methods))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "PetRename.java"
        path.write_text(source, encoding="utf-8")
        command("javac", "--release", "17", "-encoding", "UTF-8", "-d", tmp, path, HERE / "ProfileEffects.java")
        return [json.loads(line) for line in command("java", "-cp", os.pathsep.join([tmp, str(h2.resolve())]),
                                                      "ProfileEffects", batch, ddl)]


def apply_to_predicates(fields):
    previous = HERE.parent / "2026-11-25-predicate-transfer/frozen.json"
    observed = {(r["system"], r["stage"], r["field"]): r for r in fields}
    decisions = []
    for system, predicates in json.loads(previous.read_text("utf-8"))["systems"].items():
        for p in predicates:
            # Only the Petclinic target profile is instrumented at the old observation point.
            row = observed.get((system, "profile", p["field"]))
            disposition = "unassessed"
            if row and row["verdict"] == "copy_only_in_window":
                disposition = "exclude_from_action_links"
            elif row:
                disposition = row["verdict"]
            decisions.append(dict(system=system, field=p["field"], equals=p["equals"], decision=disposition))
    return decisions


def run(batch, h2):
    frozen = HERE / "frozen.json"
    if batch == "validation":
        prior = json.loads(frozen.read_text("utf-8"))
        if prior["rule_sha256_lf"] != digest(ROOT / "src/downstream_actions.py"):
            raise ValueError("Decision rule differs from discovery")
    checkout = ARCHIVE / "otel/src/frontend/pages/api/checkout.ts"
    rows = [*immich(batch), *petclinic(batch, h2)]
    rows.extend(json.loads(s) for s in command("node", HERE / "catalog.cjs", checkout, batch))
    for i, row in enumerate(rows, 1):
        row["id"] = f"{batch}.jsonl:{i}"
    result = scan(rows)
    traces = HERE / f"{batch}.jsonl"
    traces.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows), encoding="utf-8")
    result.update(rule_sha256_lf=digest(ROOT / "src/downstream_actions.py"), traces_sha256_lf=digest(traces))
    if batch == "discovery":
        result["gates"] = fit_gates(result["fields"], rows)
        save(frozen, result)
    else:
        checks = compare(prior, result)
        reproduced = {(c["system"], c["stage"], c["field"]) for c in checks if c["status"] == "reproduced"}
        dispositions = apply_to_predicates([r for r in result["fields"]
                                            if (r["system"], r["stage"], r["field"]) in reproduced])
        result.update(frozen_sha256_lf=digest(frozen), checks=checks, previous_predicates=dispositions,
                      gate_checks=check_gates(prior["gates"], rows))
        save(HERE / "validation.json", result)
    print(batch, len(rows), result["ignored"])
    for r in result["fields"]:
        print(r["system"], r["field"], r["verdict"], r["changed"], "/", r["pairs"], r["effects"], r["copies"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("batch", choices=["discovery", "validation"])
    cli.add_argument("--h2", type=Path, default=Path.home() / ".m2/repository/com/h2database/h2/2.2.224/h2-2.2.224.jar")
    args = cli.parse_args()
    run(args.batch, args.h2)
