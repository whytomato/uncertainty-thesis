from common import *
import signal,socket,urllib.parse
r={'time':time.time(),'actions':[]};c=client();running=c.containers.list();assert not running,'Refusing to stop VM with running workloads: '+','.join(x.name for x in running)
r['services_lab_running_containers']=[];r['services_lab_preserved_volume_count']=len(c.volumes.list());r['services_lab_stopped_containers']=[{'name':x.name,'restart_policy':x.attrs['HostConfig']['RestartPolicy']['Name']} for x in c.containers.list(all=True)]
# Dedicated SDK build workers left by this turn's Aspire launch.
for line in subprocess.check_output(['ps','-axo','pid=,command='],text=True).splitlines():
 bits=line.strip().split(None,1)
 if len(bits)!=2:continue
 pid=int(bits[0]);cmd=bits[1]
 if cmd.startswith(str(ROOT/'work/services-behavior-2026-11-04/dotnet/dotnet')+' ') and '/MSBuild.dll ' in cmd:
  os.kill(pid,signal.SIGTERM);r['actions'].append({'pid':pid,'kind':'owned SDK MSBuild worker','signal':'SIGTERM'})
env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')};lima=str(ROOT/'work/runtime/lima/bin/limactl')
raw=subprocess.check_output([lima,'list','--json'],env=env,text=True);vms=[json.loads(line) for line in raw.splitlines() if line.startswith('{')]
for vm in vms:
 if vm['name'] in ['real-business-lab','services-lab','travel-atlas'] and vm['status']=='Running':
  p=subprocess.run([lima,'stop',vm['name']],env=env,capture_output=True,text=True,timeout=60);r['actions'].append({'vm':vm['name'],'stop_exit':p.returncode});assert p.returncode==0,p.stderr[-300:]
raw=subprocess.check_output([lima,'list','--json'],env=env,text=True);r['vms']=[{k:v[k] for k in ['name','status','cpus','memory','disk','arch']} for line in raw.splitlines() if line.startswith('{') for v in [json.loads(line)]];assert all(x['status']=='Stopped' for x in r['vms'])
ports={47190,47191,47192,47001,47101,47102,47201,47202,47301,47302,47410,45200,45266,45327,45380,45381,45600,45622,45800,45801,45802,5221,5222,5223,5224,5226,18888,18761,28080,28081,28082,28083,28084,29001}
for p in (O/'evidence').glob('*/active-deployment.json'):
 state=json.loads(p.read_text());ports.update(state.get('ports',[]));rp=O/state['evidence_dir']/'native-resources.json'
 if rp.exists():
  for row in json.loads(rp.read_text()):
   for u in row.get('urls',[]):
    port=urllib.parse.urlsplit(u['url']).port
    if port:ports.add(port)
open_ports=[]
for port in sorted(ports):
 with socket.socket() as s:
  s.settimeout(.2)
  if s.connect_ex(('127.0.0.1',port))==0:open_ports.append(port)
r['checked_ports']=sorted(ports);r['open_experiment_ports']=open_ports;assert not open_ports,open_ports
r['model_process_cleanup']=json.loads((O/'evidence/ai-provider/process-cleanup.json').read_text());r['data_policy']='No volume/database/cache pruning; only owned runtime processes and containers stopped/removed. Sources, evidence, database volumes and downloaded model caches retained.';r['status']='cleaned_and_verified';r['finished']=time.time();(O/'evidence/final-cleanup.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps({'vms':[(v['name'],v['status']) for v in r['vms']],'open_ports':open_ports,'preserved_services_lab_volumes':r['services_lab_preserved_volume_count']},ensure_ascii=False))
