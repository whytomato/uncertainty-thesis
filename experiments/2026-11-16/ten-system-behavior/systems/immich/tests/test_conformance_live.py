"""Explicit real-service supplementary run, preserving the existing learned model."""
import os,subprocess,sys,unittest
from pathlib import Path
class ReadConformanceLive(unittest.TestCase):
 @unittest.skipUnless(os.environ.get('RUN_IMMICH_READ_CONFORMANCE')=='1','Requires the dedicated VM and real cached ML models')
 def test_two_missing_read_edges_on_fresh_database(self):
  subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'conformance.py')],check=True)
if __name__=='__main__':unittest.main()
