from pathlib import Path
import sys,json,time,os,subprocess,socket
sys.path.insert(0,str(Path(__file__).resolve().parent))
from live_support import O,ROOT,original
c=original.client();label='research.workspace=thesis-ten-screening-2026-11-09';owned=c.containers.list(all=True,filters={'label':label});removed=[]
for x in owned:x.stop(timeout=20);x.remove();removed.append(x.name)
for n in c.networks.list(filters={'label':label}):n.remove()
assert not c.containers.list(all=True,filters={'label':label})
vols=[v.name for v in c.volumes.list(filters={'label':label})]
with socket.socket() as sk:opened=sk.connect_ex(('127.0.0.1',47001))==0
assert not opened
lime=ROOT/'work/runtime/lima/bin/limactl';env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
restore=subprocess.run([str(lime),'shell','real-business-lab','--','sudo','systemctl','start','chrony'],env=env,capture_output=True,text=True,timeout=30);assert restore.returncode==0,restore.stderr
r=subprocess.run([str(lime),'stop','real-business-lab'],env=env,capture_output=True,text=True,timeout=90);assert r.returncode==0,r.stderr
r=subprocess.run([str(lime),'list','--json'],env=env,capture_output=True,text=True,check=True)
vms=[{k:row.get(k) for k in ['name','status','arch','cpus','memory']} for row in [json.loads(line) for line in r.stdout.splitlines() if line.strip()]]
assert all(v['status']=='Stopped' for v in vms if v['name'] in ['real-business-lab','services-lab','travel-atlas'])
(O/'evidence/final-cleanup.json').write_text(json.dumps({'time':time.time(),'removed_residual_owned_containers':removed,'remaining_owned_containers':[],'chrony_restored_before_stop':True,'port_47001_listening':opened,'preserved_named_volumes':vols,'virtual_machines':vms,'note':'仅关闭本次实验环境；保留所有新旧数据卷、镜像缓存、源码和证据。'},ensure_ascii=False,indent=2));print('cleaned, dedicated VM stopped; preserved',len(vols),'volumes')
