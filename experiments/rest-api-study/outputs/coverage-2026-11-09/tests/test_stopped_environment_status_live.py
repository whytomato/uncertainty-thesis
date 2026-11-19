"""Real status command with research services stopped; no fabricated Aspire inventory."""
import sys, json, subprocess, hashlib, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from support import *
p=subprocess.run([sys.executable,OLD/'tools/lab.py','status'],capture_output=True,text=True,timeout=120)
(OUT/'evidence/stopped-status.txt').write_text(p.stdout+p.stderr)
assert p.returncode==0 and 'Traceback' not in p.stderr,p.stderr
status=json.loads((OLD/'evidence/eshop/collection-status.json').read_text())
assert status['available'] is False and status['historical_resources_are_current'] is False
(OUT/'evidence/stopped-status-result.json').write_text(json.dumps({'passed':True,'time':time.time(),'aspire':status,'test_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
print('PASS stopped environment status; Aspire explicitly unavailable')
