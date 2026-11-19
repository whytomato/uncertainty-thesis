"""Read-only ownership/port/VM check after sequential runs. No killing unrelated services."""
from support import *
import os
ports=[11435,45701,45703,45707,46800,41080,41580,42000,45100,45200,45380,45381,45580,45680,45780,5045,45800]
historical=json.loads((OLD/'evidence/closeout-2026-11-05/verified-final.json').read_text())
ports=sorted(set(ports+historical['checked_tcp_ports']))
listening={}
for p in ports:
 with socket.socket() as s:listening[str(p)]=s.connect_ex(('127.0.0.1',p))==0
lima=ROOT/'work/runtime/lima/bin/limactl'
r=subprocess.run([lima,'list','--json'],capture_output=True,text=True,env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')},timeout=30);assert r.returncode==0
vms=[{k:row.get(k) for k in ['name','status']} for row in map(json.loads,r.stdout.splitlines())]
# Inspect only research command signatures; don't retain the global process list.
raw=subprocess.check_output(['ps','-axo','pid=,ppid=,pgid=,command='],text=True)
owned=[]
for line in raw.splitlines():
 fields=line.split(None,3)
 if len(fields)<4:continue
 cmd=fields[3]
 if ('gitea' in cmd and str(WORK) in cmd) or ('uvicorn services.' in cmd and any(str(p) in cmd for p in [45701,45703,45707])) or ('ollama' in cmd and (' runner ' in cmd or cmd.endswith(' serve'))):
  owned.append({'pid':int(fields[0]),'ppid':int(fields[1]),'pgid':int(fields[2]),'signature':'Gitea/SmartFix/Ollama candidate'})
result={'time':time.time(),'registered_processes':proc.read(),'ports_listening':listening,'vms':vms,'matching_processes':owned,'data_and_source_preserved':True}
(OUT/'evidence/final-cleanup.json').write_text(json.dumps(result,indent=2))
assert not any(listening.values()) and not proc.read() and not owned,result
assert all(row['status']=='Stopped' for row in vms if row['name'] in {'travel-atlas','services-lab'})
print('PASS: no research listeners or process matches; both VMs stopped')
