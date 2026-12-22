"""Exercise installed Git in disposable repositories; reuse the frozen field learner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from src.discover_outcome_predicates import fit
from src.observation_model import evaluate
from src.discover_outcome_predicates import project


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def execute(directory, *args, must=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, LC_ALL="C",
               GIT_AUTHOR_DATE="2026-01-01T00:00:00+00:00", GIT_COMMITTER_DATE="2026-01-01T00:00:00+00:00")
    result = subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                             "-c", "core.autocrlf=false", "-c", "gc.auto=0",
                             *args], cwd=directory, env=env, capture_output=True, text=True,
                            encoding="utf-8", errors="strict", timeout=30, check=must)
    return dict(code=result.returncode, out=result.stdout, err=result.stderr)


def sample(repo, scenario, token, protocol):
    def git(*args, must=True):
        return execute(repo, *args, must=must)

    def write(name, value):
        (repo / name).write_bytes(value.encode("utf-8"))

    tracked, note = f"plan-{token}.txt", f"note-{token}.txt"
    base = [f"{token} line {i}\n" for i in range(12)]
    wanted = base.copy()
    wanted[1] = f"saved {token}\n"
    draft = f"draft {token}\n"
    git("init", "-q", "--initial-branch=main")
    write(tracked, "".join(base))
    git("add", "--", tracked)
    git("commit", "-qm", "base")
    write(tracked, "".join(wanted))
    write(note, draft)
    git("stash", "push", "-qu", "-m", "work")
    original = git("rev-parse", "refs/stash")["out"].strip()

    current = base.copy()
    if scenario in ("overlap", "overlap-and-occupied"):
        current[1] = f"upstream {token}\n"
    elif scenario == "already-applied":
        current[1] = wanted[1]
    elif scenario == "same-file-disjoint":
        current[10] = f"other end {token}\n"
    write(tracked, "".join(current))
    write("release.txt", f"release {token}\n")
    if scenario in ("occupied-untracked", "overlap-and-occupied"):
        write(note, f"upstream owns {token}\n")
    git("add", ".")
    git("commit", "-qm", "advance")
    before = {"status": git("status", "--porcelain=v1")["out"],
              "stash": git("stash", "list", "--format=%gd")["out"]}
    if before != {"status": "", "stash": "stash@{0}\n"}:
        raise RuntimeError(f"Unexpected observer view: {before!r}")
    steps = [git(*args, must=False) for args in protocol["workflow"]]
    if steps[-1]["code"] != 0:
        raise RuntimeError("Could not read stash list after pop")
    contents = (repo / tracked).read_text(encoding="utf-8")
    restored = (repo / note).read_text(encoding="utf-8") if (repo / note).exists() else None
    unresolved = git("ls-files", "-u")["out"]
    remaining = git("stash", "list", "--format=%H")["out"].splitlines()
    return dict(ref=token, scenario=scenario, before=before, steps=steps,
                audit=dict(tracked=contents, intendedLine=wanted[1].strip(), note=restored,
                           intendedNote=draft, unmerged=unresolved, stashBefore=original, stashAfter=remaining))


def features(row):
    output = {}
    for index, step in enumerate(row["steps"]):
        output[f"{index}.exit"] = step["code"]
        output[f"{index}.stdout"] = bool(step["out"])
        output[f"{index}.stderr"] = bool(step["err"])
    return dict(ref=row["ref"], before=row["before"], output=output)


def audit(row):
    pop, tree, _ = row["steps"]
    state = row["audit"]
    partial = (pop["code"] != 0 and not state["unmerged"] and
               state["intendedLine"] in state["tracked"].splitlines() and state["note"] != state["intendedNote"])
    return dict(popOK=pop["code"] == 0, treeOK=tree["code"] == 0,
                stashKept=state["stashBefore"] in state["stashAfter"], partial=partial)


def assess(predicates, rows):
    observations = [features(row) for row in rows]
    candidates = []
    for pred in predicates:
        checks = evaluate(pred["groups"], project(observations, pred["field"], pred["equals"]))
        sides = {r["actual"]: r["ref"] for r in checks if r["verdict"] == "both_possible"}
        candidates.append(dict(field=pred["field"], equals=pred["equals"], witnessed=sides,
                               bothReproduced=set(sides) == {"true", "false"}))
    return dict(candidates=candidates, audited={r["ref"]: audit(r) for r in rows})


def main(phase):
    protocol = load(HERE / "protocol.json")
    locked_files = [HERE / "protocol.json", Path(__file__), ROOT / "src/observation_model.py",
                    ROOT / "src/discover_outcome_predicates.py"]
    fingerprint = {p.name: digest(p) for p in locked_files}
    if phase == "validation":
        frozen = load(HERE / "frozen.json")
        if fingerprint != frozen["inputs"] or digest(HERE / "discovery.json") != frozen["discovery"]:
            raise ValueError("Protocol, implementation or discovery data changed since freeze")
    batch = []
    for i, scenario in enumerate(protocol[phase]):
        for j in range(protocol["replicas"][phase]):
            token = f"{phase[0]}{i+1}{j+1}"
            with TemporaryDirectory(prefix="stash-study-") as directory:
                batch.append(sample(Path(directory), scenario, token, protocol))
    path = HERE / f"{phase}.json"
    save(path, batch)
    if phase == "discovery":
        observations = [features(r) for r in batch]
        predicates = fit(observations, list(observations[0]["before"]), [])
        save(HERE / "frozen.json", dict(inputs=fingerprint, discovery=digest(path),
                                        git=subprocess.check_output(["git", "--version"], text=True).strip(),
                                        predicates=predicates))
        print(f"Froze {len(predicates)} predicates from {len(batch)} fresh repositories.")
    else:
        result = assess(frozen["predicates"], batch)
        save(HERE / "evaluation.json", result)
        print(f"Validated {len(result['candidates'])} predicates in {len(batch)} fresh repositories.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["discovery", "validation"])
    main(parser.parse_args().phase)
