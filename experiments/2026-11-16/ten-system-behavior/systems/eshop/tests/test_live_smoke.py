"""Opt-in actual service smoke. No dependency doubles."""
import os,sys,subprocess,unittest
from pathlib import Path
@unittest.skipUnless(os.environ.get('RUN_LIVE_SMOKE')=='1','Set RUN_LIVE_SMOKE=1 after starting the documented isolated VM')
class ActualBusinessSmoke(unittest.TestCase):
 def test_real_business_learning_and_frozen_validation(self):
  root=Path(__file__).resolve().parents[1]
  subprocess.run([sys.executable,str(root/'live.py')],check=True)
if __name__=='__main__':unittest.main()
