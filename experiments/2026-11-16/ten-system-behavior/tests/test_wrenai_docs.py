"""Keep the real external-format regression in the default smoke collection."""
import importlib.util
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'systems/wrenai/tests/test_doc_index.py'
spec=importlib.util.spec_from_file_location('wrenai_doc_smoke',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
OfficialDocIndexSmoke=module.OfficialDocIndexSmoke
