from pathlib import Path
import subprocess,json,os,time,hashlib,uuid,sys,requests,docker,re,copy,tarfile,io
O=Path(__file__).resolve().parents[2];ROOT=O.parents[1];LABEL={'research.workspace':'thesis-ten-screening-2026-11-09','research.phase':'ai-live'}
SOCKET=Path(os.environ.get('RESEARCH_DOCKER_SOCKET',str(ROOT/'work/lima/real-business-lab/sock/docker.sock')))
def client():return docker.DockerClient(base_url='unix://'+str(SOCKET),timeout=600)
def scrub(v):
 if isinstance(v,dict):return {k:('[REDACTED]' if re.search(r'(?i)(password|secret|token|api.?key|authorization|cookie)',k) else scrub(x)) for k,x in v.items()}
 if isinstance(v,list):return [scrub(x) for x in v]
 return v
class Deployment:
 def __init__(self,system,attach=False):
  self.system=system;self.c=client();self.pointer=O/'evidence'/system/'active-deployment.json';self.pointer.parent.mkdir(exist_ok=True)
  if attach:
   self.state=json.loads(self.pointer.read_text());self.dest=O/self.state['evidence_dir'];self.events=json.loads((self.dest/'deployment-events.json').read_text());return
  running=self.c.containers.list(filters={'label':'research.phase=ai-live'});assert not running,'Sequential run violation: '+','.join(x.name for x in running)
  self.run_id=time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:5];self.dest=self.pointer.parent/self.run_id;self.dest.mkdir();self.events=[];prefix='ai-'+system+'-'+self.run_id
  net=self.c.networks.create(prefix,labels=LABEL|{'research.system':system})
  self.state={'system':system,'prefix':prefix,'network':net.id,'roles':{},'volumes':[],'ports':[],'evidence_dir':str(self.dest.relative_to(O)),'started':time.time()};self.save()
 def save(self):self.pointer.write_text(json.dumps(self.state,indent=2));(self.dest/'deployment-events.json').write_text(json.dumps(self.events,ensure_ascii=False,indent=2))
 def record(self,kind,**fields):self.events.append({'kind':kind,'time':time.time(),**scrub(fields)});self.save()
 def image(self,ref):
  try:im=self.c.images.get(ref)
  except docker.errors.ImageNotFound:
   print('PULL',ref,flush=True);last=0
   for row in self.c.api.pull(ref,stream=True,decode=True):
    if row.get('error'):raise RuntimeError(row['error'])
    if time.time()-last>20:
     print(ref,row.get('status'),row.get('progressDetail',{}),flush=True);last=time.time()
   im=self.c.images.get(ref)
  self.record('image',ref=ref,id=im.id,digests=im.attrs.get('RepoDigests'),arch=im.attrs['Architecture'],labels=im.attrs.get('Config',{}).get('Labels'));return im
 def volume(self,name):
  v=self.c.volumes.create(self.state['prefix']+'-'+name,labels=LABEL|{'research.system':self.system});self.state['volumes']=list(dict.fromkeys(self.state['volumes']+[v.name]));self.save();return v.name
 def run(self,role,ref,env=None,command=None,port=None,volumes=None,aliases=None,files=None,**extra):
  im=self.image(ref);args=dict(image=im.id,name=self.state['prefix']+'-'+role,detach=True,environment=env or {},network=self.state['network'],labels=LABEL|{'research.system':self.system,'research.role':role},restart_policy={'Name':'no'},volumes=volumes or {})
  if command:args['command']=command
  if port:args['ports']={str(port[1])+'/tcp':('127.0.0.1',port[0])};self.state['ports'].append(port[0])
  args.update(extra);x=self.c.containers.create(**args);self.state['roles'][role]=x.id;self.save()
  if aliases:
   net=self.c.networks.get(self.state['network']);net.disconnect(x);net.connect(x,aliases=aliases)
  if files:
   for path,content in files.items():
    raw=content.encode() if isinstance(content,str) else content;buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w') as tar:
     info=tarfile.TarInfo(Path(path).name);info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
    x.put_archive(str(Path(path).parent),buf.getvalue());self.record('configuration_file',role=role,path=path,sha256=hashlib.sha256(raw).hexdigest())
  x.start();self.record('container',role=role,id=x.id,ref=ref,image_id=im.id,environment=env or {},command=command,port=port,volumes=volumes or {});return x
 def role(self,name):return self.c.containers.get(self.state['roles'][name])
 def ready(self,role,command,timeout=240,user=None):
  deadline=time.time()+timeout
  while time.time()<deadline:
   x=self.role(role);x.reload()
   if x.status in ['exited','dead']:raise RuntimeError(role+' exited; inspect retained logs')
   r=x.exec_run(command,**({'user':user} if user else {}))
   if r.exit_code==0:self.record('readiness',role=role,command=command);return
   time.sleep(2)
  raise RuntimeError(role+' did not become ready')
 def logs(self):
  for role,ident in self.state['roles'].items():
   try:
    raw=self.c.containers.get(ident).logs(tail=1200).decode(errors='replace');raw=re.sub(r'sk-[A-Za-z0-9_-]{12,}','[REDACTED]',raw)
    raw=re.sub(r'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}','[JWT REDACTED]',raw)
    (self.dest/(role+'.log')).write_text(raw)
   except Exception:pass
 def clean(self):
  self.logs();errors=[]
  from concurrent.futures import ThreadPoolExecutor
  def remove_owned(item):
   role,ident=item
   try:x=self.c.containers.get(ident);x.stop(timeout=20);x.remove()
   except docker.errors.NotFound:return None
   except Exception as e:return {'role':role,'error':type(e).__name__}
  with ThreadPoolExecutor(max_workers=4) as pool:
   errors=[x for x in pool.map(remove_owned,reversed(list(self.state['roles'].items()))) if x]
  try:
   if not self.state.get('preserve_network'):self.c.networks.get(self.state['network']).remove()
  except docker.errors.NotFound:pass
  self.record('cleanup',errors=errors,preserved_volumes=self.state['volumes']);assert not errors
class Evidence:
 def __init__(self,dep,testfile):
  self.dep=dep;self.dest=dep.dest/('test-'+time.strftime('%H%M%S')+'-'+uuid.uuid4().hex[:4]);self.dest.mkdir();self.events=[];self.session=requests.Session();self.file=Path(testfile);(self.dest/'executed-test.py').write_bytes(self.file.read_bytes());self.sha=hashlib.sha256(self.file.read_bytes()).hexdigest()
 def save(self):
  (self.dest/'events.json').write_text(json.dumps(scrub(self.events),ensure_ascii=False,indent=2,default=str))
 def record(self,kind,**data):
  self.events.append({'kind':kind,'time':time.time(),**scrub(copy.deepcopy(data))});(self.dest/'events.json').write_text(json.dumps(self.events,ensure_ascii=False,indent=2,default=str))
 def http(self,method,url,body=None,**kwargs):
  start=time.time();sensitive=kwargs.pop('sensitive',False)
  try:r=self.session.request(method,url,json=body,timeout=kwargs.pop('timeout',180),**kwargs)
  except requests.RequestException as ex:self.record('transport_error',method=method,url=url,start=start,end=time.time(),error_type=type(ex).__name__);raise
  end=time.time()
  try:result=r.json()
  except ValueError:result=r.text
  request=body or kwargs.get('data')
  if kwargs.get('files'):request={'files':[{'field':k,'name':v[0],'sha256':hashlib.sha256(v[1] if isinstance(v[1],bytes) else v[1].encode()).hexdigest()} for k,v in kwargs['files'].items()]}
  self.record('http',method=method,url=url,start=start,end=end,seconds=end-start,status=r.status_code,request=request,response='[AUTH RESPONSE REDACTED]' if sensitive else result)
  return r.status_code,result
 def sql(self,query,db='postgres',role='db',label=None):
  r=self.dep.role(role).exec_run(['sh','-c','export PGPASSWORD="$POSTGRES_PASSWORD"; exec "$@"','--','psql','-U','postgres','-d',db,'-t','-A','-c','SELECT coalesce(json_agg(t),\'[]\'::json) FROM ('+query+')t'],environment={'PGOPTIONS':'-c default_transaction_read_only=on'},demux=True)
  out,err=r.output;assert r.exit_code==0,(err or b'').decode();rows=json.loads(out.decode());self.record('database_read',query=query,database=db,rows=rows,label=label);return rows
 def verified(self,case,**facts):self.record('verified',case=case,facts=facts);print(self.dep.system,'PASS',case,flush=True)
 def finish(self,**facts):
  assert self.sha==hashlib.sha256(self.file.read_bytes()).hexdigest()
  if self.dep.state['roles']:
   subprocess.run([sys.executable,str(O/'tools/ai_runtime/collect_details.py'),self.dep.system],check=True)
  (self.dest/'result.json').write_text(json.dumps({'passed':True,'test':str(self.file),'test_sha256_at_run':self.sha,'cases':[r['case'] for r in self.events if r['kind']=='verified'],**facts},ensure_ascii=False,indent=2));self.dep.logs()
