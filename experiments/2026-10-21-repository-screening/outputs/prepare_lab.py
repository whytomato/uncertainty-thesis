"""Recreate pinned checkouts and build the two tested applications.

Requires: Python 3, git, uv, a JDK 21, Rust/Cargo 1.99.1.
Set RESEARCH_JAVA_HOME (or JAVA_HOME) and put cargo on PATH.
Does not install globally or start services.
"""
import json
import os
import pathlib
import shutil
import subprocess

OUT = pathlib.Path(__file__).resolve().parent
ROOT = OUT.parent
WORK = ROOT / "work"
RUNTIME = WORK / "runtime"
REPOS = WORK / "repos"
RUNTIME.mkdir(parents=True, exist_ok=True)
REPOS.mkdir(parents=True, exist_ok=True)


def run(args, **kwargs):
    print("+", " ".join(map(str, args)), flush=True)
    subprocess.run(list(map(str, args)), check=True, **kwargs)


for repo in json.loads((OUT / "repositories.json").read_text()):
    dest = REPOS / repo["id"]
    if not dest.exists():
        run(["git", "init", dest])
        run(["git", "-C", dest, "remote", "add", "origin", repo["remote"]])
        run(["git", "-C", dest, "fetch", "--depth", "1", "origin", repo["commit"]])
        run(["git", "-C", dest, "checkout", "--detach", "FETCH_HEAD"])
    head = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(["git", "-C", str(dest), "diff", "--name-only", "HEAD"], text=True)
    if head != repo["commit"] or dirty:
        raise SystemExit(f"Refusing to overwrite a different or modified checkout: {dest}")

java_home = os.environ.get("RESEARCH_JAVA_HOME") or os.environ.get("JAVA_HOME")
if not java_home or not (pathlib.Path(java_home) / "bin/java").exists():
    raise SystemExit("Set RESEARCH_JAVA_HOME to an existing JDK 21 first; see reproduce.txt")
env = os.environ | {
    "JAVA_HOME": java_home,
    "MAVEN_USER_HOME": str(RUNTIME / "maven-home"),
    "UV_CACHE_DIR": str(RUNTIME / "uv-cache"),
}
run(["bash", "./mvnw", "-B", "-DskipTests",
     "-Dmaven.repo.local=" + str(RUNTIME / "maven-repository"), "package"],
    cwd=REPOS / "petclinic", env=env)
if not (RUNTIME / "ai-venv/bin/python").exists():
    run(["uv", "venv", "--python", "3.12.14", RUNTIME / "ai-venv"], env=env)
run(["uv", "pip", "install", "--python", RUNTIME / "ai-venv/bin/python",
     "-r", OUT / "requirements-ai-lock.txt"], env=env)
cargo = shutil.which("cargo")
if not cargo:
    local_cargo = RUNTIME / "cargo/bin/cargo"
    if local_cargo.exists():
        cargo = str(local_cargo)
        env |= {"RUSTUP_HOME": str(RUNTIME / "rustup"), "CARGO_HOME": str(RUNTIME / "cargo")}
    else:
        raise SystemExit("Rust/Cargo required; see reproduce.txt")
run([cargo, "build", "--locked"], cwd=REPOS / "aks-store/src/product-service", env=env)
print("Build complete. For the order extension also run prepare_orders.py; see reproduce.txt.")
