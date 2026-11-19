"""Prepare the additional native AKS order experiment on macOS / Apple Silicon.

Requires the pinned checkouts from prepare_lab.py, Node/npm, Go and Homebrew
RabbitMQ. Does not register background services or modify upstream code.
"""
import hashlib
import os
import pathlib
import platform
import shutil
import subprocess
import tarfile
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNTIME = ROOT / "work/runtime"
SRC = ROOT / "work/repos/aks-store/src"
if platform.system() != "Darwin" or platform.machine() != "arm64":
    raise SystemExit("This native runtime recipe is tested only on macOS arm64.")
for name in ["node", "npm", "go"]:
    if not shutil.which(name):
        raise SystemExit(f"Missing {name}; see reproduce.txt for measured versions.")
if not pathlib.Path("/opt/homebrew/opt/rabbitmq/sbin/rabbitmq-server").exists():
    raise SystemExit("Install RabbitMQ first; see reproduce.txt.")
for folder in ["order-service", "store-front", "store-admin"]:
    subprocess.run(["npm", "ci", "--no-audit", "--no-fund"], cwd=SRC / folder, check=True)
subprocess.run(["go", "build", "-o", str(RUNTIME / "makeline-service"), "."],
               cwd=SRC / "makeline-service", check=True,
               env=os.environ | {"GOPATH": str(RUNTIME / "go"), "GOCACHE": str(RUNTIME / "go-cache")})
archive = RUNTIME / "mongodb.tgz"
if not archive.exists():
    urllib.request.urlretrieve("https://fastdl.mongodb.org/osx/mongodb-macos-arm64-8.0.14.tgz", archive)
expected = "6a9726ce5f0721668ff08dce8d35f6573730c79aeeceda8f143ce82dff059f5e"
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
    raise SystemExit("MongoDB archive checksum differs from measured runtime.")
with tarfile.open(archive) as package:
    package.extractall(RUNTIME, filter="data")
print("Ready. Start the real model, then run outputs/tests/test_aks_orders_live.py.")
