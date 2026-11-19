"""Read-only clock check before Immich migrations; never modifies host clock."""
import os,subprocess,json,time
from pathlib import Path
BASE=Path('/Users/whytomato/Documents/Codex/2026-10-28/zai');OUT=Path(__file__).resolve().parents[1]/'evidence/guest-clock';OUT.mkdir(exist_ok=True)
code='''import time,json
samples=[]
for _ in range(501):
 samples.append([time.time_ns(),time.monotonic_ns()]);time.sleep(.05)
deltas=[samples[i][0]-samples[i-1][0] for i in range(1,len(samples))]
print(json.dumps({'samples':samples,'backward_count':sum(x<0 for x in deltas),'min_delta_ns':min(deltas),'max_delta_ns':max(deltas)}))'''
prefix=[str(BASE/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','real-business-lab','--'];env=os.environ|{'LIMA_HOME':str(BASE/'work/lima')}
r=subprocess.run(prefix+['python3','-c',code],env=env,capture_output=True,text=True,check=True);result=json.loads(r.stdout);result.update(checked_at=time.time(),host_clock_changed=False,guest_clock_changed=False);(OUT/(time.strftime('%Y%m%d-%H%M%S')+'.json')).write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='samples'}));raise SystemExit(1 if result['backward_count'] else 0)
