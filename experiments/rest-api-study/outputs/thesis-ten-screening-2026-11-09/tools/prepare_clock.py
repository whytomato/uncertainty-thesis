"""Correct time discipline only in the dedicated VM; never bypass migration checks."""
from pathlib import Path
import subprocess,os,json,time
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')};prefix=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','real-business-lab','--']
def run(*args):return subprocess.run(prefix+list(args),env=env,capture_output=True,text=True,check=True).stdout
before=run('sudo','adjtimex','--print');chrony=subprocess.run(prefix+['systemctl','is-active','chrony'],env=env,capture_output=True,text=True).stdout.strip();ticks=int(run('getconf','CLK_TCK'));assert ticks==100,ticks
run('sudo','systemctl','stop','chrony');run('sudo','systemctl','disable','adjtimex');run('sudo','adjtimex','--frequency','0','--tick','10000');after=run('sudo','adjtimex','--print')
# Allow one normal host sync to settle before observing time monotonicity.
code='''import time,json
 time.sleep(12)
 samples=[]
 for i in range(501):
  samples.append((time.time_ns(),time.monotonic_ns()));time.sleep(.05)
 deltas=[samples[i][0]-samples[i-1][0] for i in range(1,len(samples))]
 print(json.dumps({'samples':samples,'wall_min_delta_ns':min(deltas),'wall_max_delta_ns':max(deltas),'backward_count':sum(x<0 for x in deltas)}))
'''
code='\n'.join(line[1:] if line.startswith(' ') else line for line in code.splitlines())
observed=json.loads(run('python3','-c',code));record={'time':time.time(),'guest':'real-business-lab','chrony_before':chrony,'before_adjtimex':before,'after_adjtimex':after,'host_clock_changed':False,'restoration':'tools/close_selection_lab.py restarts chrony before stopping the VM','observation':observed}
d=O/'evidence/immich-clock-finding';d.mkdir(exist_ok=True);(d/'remediation.json').write_text(json.dumps(record,indent=2));assert observed['backward_count']==0,observed
print('VM clock corrected; 25-second monotonicity sample: no backwards steps',flush=True)
