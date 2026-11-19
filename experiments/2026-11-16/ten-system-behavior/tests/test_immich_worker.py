"""Default collection preserves the observed API/worker readiness counterexample."""
import importlib.util
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'systems/immich/tests/test_worker_contract.py'
spec=importlib.util.spec_from_file_location('immich_worker_smoke',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
WorkerStartupSmoke=module.WorkerStartupSmoke
