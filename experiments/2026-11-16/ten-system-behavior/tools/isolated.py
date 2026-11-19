"""Owned-container lifecycle. Never attach an old application or business volume."""
import json,os,socket,time,uuid,io,tarfile
from pathlib import Path
import docker,requests
from urllib.parse import urlsplit
BASE=Path('/Users/whytomato/Documents/Codex/2026-10-28/zai')
SOCKET=BASE/'work/lima/services-lab/sock/docker.sock'
class Runtime:
 def __init__(self,dest,system,socket_path=None):
  self.dest=Path(dest);self.dest.mkdir(parents=True,exist_ok=True);self.system=system
  self.c=docker.DockerClient(base_url='unix://'+str(socket_path or SOCKET),timeout=180)
  self.tag='uml-'+system+'-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:5]
  self.labels={'research.task':'ten-system-uml-20261117','research.run':self.tag}
  self.roles={};self.volumes=[];self.ports=[];self.net=None;self.events=[]
 def save(self):
  (self.dest/'runtime.json').write_text(json.dumps({'run':self.tag,'system':self.system,'roles':{k:v.id for k,v in self.roles.items()},'volumes':self.volumes,'ports':self.ports,'network':self.net.id if self.net else None,'events':self.events},indent=2))
 def start_network(self):
  self.net=self.c.networks.create(self.tag,labels=self.labels);self.save()
 def run(self,role,image,env=None,command=None,port=None,volume_paths=(),aliases=(),additional_ports=(),files=None,shared_volumes=None,**kw):
  all_ports=([port] if port else [])+list(additional_ports)
  for pp in all_ports:
   with socket.socket() as probe:
    probe.settimeout(.3)
    if probe.connect_ex(('127.0.0.1',pp[0]))==0:raise RuntimeError('Port already has a listener: '+str(pp[0]))
   with socket.socket() as probe:
    probe.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);probe.bind(('127.0.0.1',pp[0]))
   self.ports.append(pp[0])
  vols={}
  for i,path in enumerate(volume_paths):
   v=self.c.volumes.create(self.tag+'-'+role+'-'+str(i),labels=self.labels);self.volumes.append(v.name);vols[v.name]={'bind':path,'mode':'rw'}
  for name,path in (shared_volumes or {}).items():
   if name not in self.volumes:raise ValueError('Only this run owns shared volumes')
   vols[name]={'bind':path,'mode':'rw'}
  im=self.c.images.get(image)
  self.events.append({'role':role,'image':image,'image_id':im.id,'ports':port})
  x=self.c.containers.create(image=im.id,name=self.tag+'-'+role,environment=env or {},command=command,network=self.net.id,labels=self.labels,volumes=vols,ports={str(pp[1])+'/tcp':('127.0.0.1',pp[0]) for pp in all_ports},restart_policy={'Name':'no'},**kw)
  self.roles[role]=x;self.save()
  if aliases:self.net.disconnect(x);self.net.connect(x,aliases=list(aliases))
  if files:
   buf=io.BytesIO()
   with tarfile.open(fileobj=buf,mode='w') as tar:
    for target,raw in files.items():
     info=tarfile.TarInfo(target.lstrip('/'));info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
   x.put_archive('/',buf.getvalue())
  x.start();return x
 def ready_http(self,url,timeout=180):
  deadline=time.monotonic()+timeout;last=None
  owners=[e['role'] for e in self.events if e.get('ports') and e['ports'][0]==urlsplit(url).port]
  while time.monotonic()<deadline:
   for role in owners:
    self.roles[role].reload()
    if self.roles[role].status=='exited':raise RuntimeError('Readiness target exited: '+role)
   try:
    r=requests.get(url,timeout=3)
    if r.status_code==200:return
    last=r.status_code
   except requests.RequestException as e:last=type(e).__name__
   time.sleep(1)
  raise RuntimeError(f'Readiness failed {url}: {last}')
 def close(self):
  errors=[]
  for name,x in reversed(list(self.roles.items())):
   try:
    (self.dest/(name+'.log')).write_bytes(x.logs())
    x.stop(timeout=15);x.reload()
    if x.status!='exited':raise RuntimeError('Container did not exit')
    x.remove()
   except Exception as e:errors.append({'role':name,'error':str(e)})
  if self.net:
   try:self.net.remove()
   except Exception as e:errors.append({'network':str(e)})
  closed=[]
  for port in self.ports:
   s=socket.socket();s.settimeout(.3);closed.append({'port':port,'closed':s.connect_ex(('127.0.0.1',port))!=0});s.close()
  (self.dest/'cleanup.json').write_text(json.dumps({'errors':errors,'ports':closed,'volumes_preserved':self.volumes,'running_owned_containers':[x.id for x in self.c.containers.list(filters={'label':'research.run='+self.tag})]},indent=2))
  self.c.close()
  if errors or not all(x['closed'] for x in closed):raise RuntimeError('Cleanup incomplete, see cleanup.json')
