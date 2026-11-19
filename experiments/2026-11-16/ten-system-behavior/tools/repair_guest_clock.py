"""Transient correction of the experimentally confirmed isolated-VM clock issue."""
import os,subprocess,json,time,sys
from pathlib import Path
import docker
BASE=Path('/Users/whytomato/Documents/Codex/2026-10-28/zai');OUT=Path(__file__).resolve().parents[1]/'evidence/guest-clock';OUT.mkdir(exist_ok=True)
prefix=[str(BASE/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','real-business-lab','--'];env=os.environ|{'LIMA_HOME':str(BASE/'work/lima')}
def run(args,check=True):return subprocess.run(prefix+args,env=env,capture_output=True,text=True,check=check)
if '--restore' in sys.argv:
 state=json.loads((OUT/'repair.json').read_text())
 if state['chrony_before']=='active':run(['sudo','systemctl','start','chrony'])
 state.update(chrony_restored=run(['systemctl','is-active','chrony'],False).stdout.strip(),restored_at=time.time());(OUT/'repair.json').write_text(json.dumps(state,indent=2));print('Guest chrony state restored');raise SystemExit
latest=sorted(OUT.glob('20*.json'))[-1];proof=json.loads(latest.read_text())
if proof['backward_count']<=0:raise RuntimeError('No observed clock reversal; refuse unnecessary clock change')
c=docker.DockerClient(base_url='unix://'+str(BASE/'work/lima/real-business-lab/sock/docker.sock'));running=c.containers.list();c.close()
if running:raise RuntimeError('Clock repair requires no running business containers')
state={'proof':str(latest),'chrony_before':run(['systemctl','is-active','chrony'],False).stdout.strip(),'before_adjtimex':run(['sudo','adjtimex','--print']).stdout,'host_clock_changed':False,'started':time.time()};(OUT/'repair.json').write_text(json.dumps(state,indent=2))
if run(['getconf','CLK_TCK']).stdout.strip()!='100':raise RuntimeError('Unexpected guest tick frequency')
run(['sudo','systemctl','stop','chrony']);run(['sudo','adjtimex','--frequency','0','--tick','10000']);state['after_adjtimex']=run(['sudo','adjtimex','--print']).stdout;state['restoration']='Run this script --restore before stopping this dedicated VM';(OUT/'repair.json').write_text(json.dumps(state,indent=2));print('Guest-only clock discipline corrected; no persistent service disable')
