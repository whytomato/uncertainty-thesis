"""Stop this experiment's runtime only; preserve all named data volumes."""
from lab_support import *
import platform
c=client();containers=c.containers.list(all=True,filters={'label':'research.workspace=real-ten-2026-11-09'});removed=[]
for x in containers:
 x.stop(timeout=20);x.remove();removed.append(x.name)
networks=c.networks.list(filters={'label':'research.workspace=real-ten-2026-11-09'})
for n in networks:n.remove()
remaining=c.containers.list(all=True,filters={'label':'research.workspace=real-ten-2026-11-09'});assert not remaining
cached_images=[{'id':im.id,'tags':im.tags,'size_bytes':im.attrs.get('Size')} for im in c.images.list()]
volumes=[{'name':v.name,'labels':v.attrs.get('Labels')} for v in c.volumes.list(filters={'label':'research.workspace=real-ten-2026-11-09'})]
# Gitea test has its own process registry and finally block.
registry=ROOT/'work/coverage-2026-11-09/processes/processes.json'
registered=json.loads(registry.read_text()) if registry.exists() else {};assert not registered,registered
ports={}
for p in [46800]+list(range(46901,46910)):
 with socket.socket() as s:ports[str(p)]=s.connect_ex(('127.0.0.1',p))==0
assert not any(ports.values()),ports
lime=ROOT/'work/runtime/lima/bin/limactl';env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
r=subprocess.run([str(lime),'stop','real-business-lab'],env=env,capture_output=True,text=True,timeout=90);assert r.returncode==0,r.stderr
r=subprocess.run([str(lime),'list','--json'],env=env,capture_output=True,text=True,check=True);vms=[json.loads(x) for x in r.stdout.splitlines() if x.strip()];vms=[{k:v.get(k) for k in ['name','status','arch','cpus','memory','disk']} for v in vms]
assert all(v['status']=='Stopped' for v in vms if v['name'] in ['real-business-lab','services-lab','travel-atlas']),vms
result={'time':time.time(),'removed_residual_owned_containers':removed,'removed_residual_owned_networks':[n.name for n in networks],'remaining_owned_containers':[],'ports_listening':ports,'native_process_registry':registered,'virtual_machines':vms,'preserved_named_volumes':volumes,'preserved_image_cache':cached_images,'limits':'Owned containers and networks removed, dedicated VM stopped. Source, named database volumes and synthetic files preserved; no global prune.'}
(OUT/'evidence/final-cleanup.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('cleaned, VM stopped, preserved volumes',len(volumes))
