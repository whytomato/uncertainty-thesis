"""Default collection includes actual whole-service eShop evidence."""
import importlib.util
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'systems/eshop/tests/test_live_chain.py'
spec=importlib.util.spec_from_file_location('eshop_chain_smoke',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
EShopLiveSmoke=module.EShopLiveSmoke
