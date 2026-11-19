"""Real isolated containers, immutable per-run observations, sequential ownership."""
from pathlib import Path
import os,sys,json,time,uuid,hashlib,socket,subprocess,copy,re,traceback
import requests,docker
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1];W=ROOT/'work/real-ten-2026-11-09'
SOCKET=ROOT/'work/lima/real-business-lab/sock/docker.sock'
LABEL={'research.workspace':'real-ten-2026-11-09'}
def client():return docker.DockerClient(base_url='unix://'+str(SOCKET),timeout=240)
def scrub(x):
 if isinstance(x,dict):return {k:('[REDACTED]' if re.search(r'(?i)(password|passwd|dbpass|token|secret|api.?key|authorization|cookie|^T$|^p$)',k) else scrub(v)) for k,v in x.items()}
 if isinstance(x,list):return [scrub(v) for v in x]
 if isinstance(x,str):return re.sub(r'([a-zA-Z][a-zA-Z0-9+.-]*://)[^/@\s]+:[^/@\s]+@',r'\1[REDACTED]@',x)
 return x
class Lab:
 def __init__(self,system,port):
  self.system=system;self.port=port;self.run_id=time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]
  self.dest=OUT/'evidence'/system/self.run_id;self.dest.mkdir(parents=True);self.events=[]
  self.c=client();self.containers=[];self.volumes=[];self.prefix='rt-'+system+'-'+self.run_id.lower();self.network=None;self.session=requests.Session();self.base='http://127.0.0.1:'+str(port)
 def __enter__(self):
  scale=json.loads((OUT/'evidence/repository-scale.json').read_text())
  candidate=next(r for r in scale['systems'] if r['system']==self.system)
  assert candidate['counts']['non_test_source']>0 and candidate['measured_at']<time.time()
  self.record('source_gate',commit=candidate['commit'],release=candidate['release'],source_nonblank_lines=candidate['counts']['non_test_source'],domain=candidate['domain'],entities=candidate['business_entities'])
  running=self.c.containers.list(filters={'label':'research.workspace=real-ten-2026-11-09'})
  if running:raise RuntimeError('Previous product still running: '+','.join(c.name for c in running))
  with socket.socket() as s:
   s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',self.port))
  self.network=self.c.networks.create(self.prefix,labels=LABEL)
  (self.dest/'run.json').write_text(json.dumps({'system':self.system,'start':time.time(),'port':self.port,'run_id':self.run_id,'support_sha256_at_start':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
  return self
 def record(self,kind,**fields):
  self.events.append(dict(kind=kind,time=time.time(),**fields));(self.dest/'events.json').write_text(json.dumps(self.events,ensure_ascii=False,indent=2,default=str))
 def http(self,method,path,body=None,*,session=None,**kwargs):
  sensitive_response=kwargs.pop('sensitive_response',False);binary_response=kwargs.pop('binary_response',False)
  url=path if path.startswith('http') else self.base+path;start=time.time()
  try:r=(session or self.session).request(method,url,json=body,timeout=kwargs.pop('timeout',180),**kwargs)
  except Exception as ex:
   self.record('transport_error',url=url,error=type(ex).__name__);raise
  end=time.time()
  if binary_response:response={'binary_summary':True,'length':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest(),'content_type':r.headers.get('Content-Type')}
  else:
   try:response=r.json()
   except ValueError:response=r.text[:12000]
  payload=body
  if 'data' in kwargs:payload=kwargs['data']
  if 'files' in kwargs:payload={'form':kwargs.get('data',{}),'files':{k:{'filename':v[0],'sha256':hashlib.sha256(v[1] if isinstance(v[1],bytes) else v[1].encode()).hexdigest()} for k,v in kwargs['files'].items()}}
  self.record('http',start=start,end=end,seconds=end-start,method=method,url=url,status=r.status_code,request=scrub(copy.deepcopy(payload)),response='[REDACTED_AUTH_RESPONSE]' if sensitive_response else scrub(copy.deepcopy(response)))
  return r.status_code,response
 def verified(self,case,before=None,after=None,**facts):
  if before is not None:facts['state_labels']=[before,after]
  self.record('verified',case=case,facts=facts);print(self.system,'PASS',case,flush=True)
 def snapshot(self,label,value):self.record('state_snapshot',label=label,value=value);return value
 def image(self,tag):
  try:im=self.c.images.get(tag)
  except docker.errors.ImageNotFound:
   print('PULL',tag,flush=True);im=self.c.images.pull(tag)
  md=im.attrs;self.record('image',reference=tag,id=im.id,repo_digests=md.get('RepoDigests',[]),architecture=md.get('Architecture'),labels=scrub(md.get('Config',{}).get('Labels')));return im.id
 def volume(self,role):
  v=self.c.volumes.create(self.prefix+'-'+role,labels=LABEL|{'research.system':self.system});self.volumes.append(v.name);return v.name
 def run(self,role,image,*,env=None,volumes=None,port=None,command=None,user=None,aliases=None):
  imageid=self.image(image)
  volumes=dict(volumes or {})
  bound={v['bind'].rstrip('/') for v in volumes.values()}
  for i,path in enumerate(self.c.images.get(imageid).attrs.get('Config',{}).get('Volumes') or {}):
   if path.rstrip('/') not in bound:volumes[self.volume(role+'-auto-'+str(i))]={'bind':path,'mode':'rw'}
  args=dict(image=imageid,name=self.prefix+'-'+role,detach=True,environment=env or {},volumes=volumes or {},labels=LABEL|{'research.system':self.system,'research.role':role},restart_policy={'Name':'no'},network=self.network.name)
  if port:args['ports']={str(port)+'/tcp':('127.0.0.1',self.port)}
  if command is not None:args['command']=command
  if user is not None:args['user']=user
  c=self.c.containers.run(**args);self.containers.append(c)
  if aliases:
   self.network.disconnect(c);self.network.connect(c,aliases=aliases)
  self.record('container_started',role=role,name=c.name,id=c.id,image_id=imageid,port=port,environment=scrub(env or {}),volumes=volumes or {})
  return c
 def ready(self,path='/',statuses=(200,),timeout=180):
  deadline=time.time()+timeout
  while time.time()<deadline:
   for container in self.containers:
    if container.name.endswith('-app'):
     container.reload()
     if container.status in {'exited','dead'}:raise RuntimeError(self.system+' application exited; see retained error logs')
   try:
    r=self.session.get(self.base+path,timeout=3)
    if r.status_code in statuses:return
   except requests.RequestException:pass
   time.sleep(1)
  raise RuntimeError(self.system+' not ready; retained container logs')
 def sql(self,volume,path,queries):
  code='import sqlite3,json; c=sqlite3.connect("file:/db/'+path+'?mode=ro",uri=True); c.row_factory=sqlite3.Row; q='+repr(queries)+'; print(json.dumps({k:[dict(r) for r in c.execute(v)] for k,v in q.items()}))'
  image=self.image_once('python:3.13-alpine')
  # SQLite's read-only connection may still create WAL shared-memory metadata.
  # Mount permits that metadata; URI mode=ro prevents database writes.
  self.record('database_read',engine='SQLite',volume=volume,file=path,queries=queries,connection_mode='ro',volume_mode='rw for WAL shared memory only')
  out=self.c.containers.run(image,['python','-c',code],volumes={volume:{'bind':'/db','mode':'rw'}},network_mode='none',remove=True,labels=LABEL)
  return json.loads(out)
 def image_once(self,tag):
  try:return self.c.images.get(tag).id
  except docker.errors.ImageNotFound:return self.image(tag)
 def lock(self,volume,path):
  code='import sqlite3,time; c=sqlite3.connect("/db/'+path+'"); c.execute("BEGIN IMMEDIATE"); print("LOCKED",flush=True); time.sleep(300)'
  c=self.run('db-lock','python:3.13-alpine',volumes={volume:{'bind':'/db','mode':'rw'}},command=['python','-c',code])
  for _ in range(60):
   if b'LOCKED' in c.logs():self.record('fault_injection',dependency='SQLite',action='BEGIN IMMEDIATE external write lock',container=c.id);return c
   time.sleep(.2)
  raise RuntimeError('Could not obtain SQLite write lock')
 def unlock(self,c):c.stop(timeout=2);self.record('recovery',dependency='SQLite',action='external lock process stopped; rollback releases lock')
 def success(self,testfile,**facts):
  cases=[r['case'] for r in self.events if r['kind']=='verified'];assert len(cases)==len(set(cases))
  (self.dest/'result.json').write_text(json.dumps(dict(passed=True,system=self.system,cases=cases,test=str(Path(testfile).resolve()),test_sha256=hashlib.sha256(Path(testfile).read_bytes()).hexdigest(),**facts),indent=2))
 def __exit__(self,typ,exc,tb):
  if exc:(self.dest/'failure.txt').write_text(''.join(traceback.format_exception(typ,exc,tb)))
  errors=[]
  for c in reversed(self.containers):
   try:
    c.stop(timeout=15)
    # Logs may contain environment/credentials, retain only known safe error summaries.
    raw=c.logs(tail=250).decode(errors='replace')
    safe=[line for line in raw.splitlines() if re.search(r'(?i)(error|fail|locked|exception|traceback)',line) and not re.search(r'(?i)(password|token|secret|authorization|cookie|env=)',line)]
    (self.dest/(c.name+'.log')).write_text('\n'.join(safe))
    c.remove()
   except Exception as x:errors.append(type(x).__name__+':'+c.name)
  if self.network:
   try:self.network.remove()
   except Exception as x:errors.append(type(x).__name__+':network')
  deadline=time.time()+20;listening=True
  while time.time()<deadline:
   with socket.socket() as s:listening=s.connect_ex(('127.0.0.1',self.port))==0
   if not listening:break
   time.sleep(.5)
  remaining=self.c.containers.list(filters={'label':'research.workspace=real-ten-2026-11-09'})
  (self.dest/'cleanup.json').write_text(json.dumps(dict(time=time.time(),errors=errors,port=self.port,listening=listening,remaining_running=[c.name for c in remaining],preserved_volumes=self.volumes),indent=2))
  print('CLEANUP',self.system,'listeners',listening,'errors',errors,flush=True)
  if not exc:assert not errors and not listening and not remaining

def origin(l,files):
 """Real HTTP origin serving declared synthetic user input, not application responses."""
 code='from pathlib import Path; import http.server,os; files='+repr(files)+'; Path("/site").mkdir(exist_ok=True); [(Path("/site")/k).write_text(v) for k,v in files.items()]; os.chdir("/site"); http.server.ThreadingHTTPServer(("0.0.0.0",8000),http.server.SimpleHTTPRequestHandler).serve_forever()'
 c=l.run('input-origin','python:3.13-alpine',command=['python','-u','-c',code],aliases=['origin.test'])
 l.record('synthetic_input_origin',hostname='origin.test',files={k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()},purpose='test-owned HTML/RSS input; original application fetches and persists it')
 return c
