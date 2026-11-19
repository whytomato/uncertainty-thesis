import importlib.util,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('worker_contract',ROOT/'worker_contract.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class WorkerStartupSmoke(unittest.TestCase):
 def test_real_api_ready_upload_failure_and_later_worker_ready(self):
  logs=(ROOT/'evidence/20261117-183402/app.log').read_text();boundary=logs.index('Unable to run job handler (SmartSearch)')
  self.assertFalse(m.ml_worker_ready(logs[:boundary]));self.assertTrue(m.ml_worker_ready(logs));self.assertIsNotNone(m.selected_smart_search_failure(logs,'3ff6f092-e4de-4f7e-97f3-60464f084e61'))
if __name__=='__main__':unittest.main()
