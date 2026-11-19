"""Isolated real Petclinic processes. Never starts or resets historical databases."""
from pathlib import Path
import hashlib, json, os, socket, subprocess, time, urllib.request, urllib.error

ROOT = Path(__file__).resolve().parent
HIST = Path(os.environ.get('PETCLINIC_HISTORY', '/Users/whytomato/Documents/Codex/2026-10-28/zai'))
REPO = HIST/'work/services-behavior-2026-11-04/repos/petclinic'
JAVA = HIST/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java'
HSQL = Path.home()/'.m2/repository/org/hsqldb/hsqldb/2.7.3/hsqldb-2.7.3.jar'
PORTS = {'config-server':38888,'discovery-server':38761,'customers-service':38081,'visits-service':38082,'api-gateway':38080}
BASE = 'http://127.0.0.1:38080'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def http(method, url, body=None):
    start=time.time_ns()
    req=urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                               method=method,headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: status, raw=r.status,r.read().decode()
    except urllib.error.HTTPError as e:
        with e: status,raw=e.code,e.read().decode()
    try: content=json.loads(raw)
    except json.JSONDecodeError: content=raw
    return {'method':method,'url':url,'request':body,'status':status,'response':content,
            'start_ns':start,'end_ns':time.time_ns()}

class Runtime:
    def __init__(self, dest):
        self.dest=Path(dest); self.dest.mkdir(parents=True,exist_ok=False)
        self.procs={};self.manifest={'processes':[], 'artifacts':[], 'scope':'Customers + Visits + Gateway + Config + Eureka; no AI/Vets workload'}
    def spawn(self,name,args):
        f=(self.dest/(name+'.log')).open('w')
        p=subprocess.Popen(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,cwd=self.dest,start_new_session=True)
        f.close();self.procs[name]=p
        self.manifest['processes'].append({'name':name,'pid':p.pid,'command':list(map(str,args))})
        self.save()
    def save(self): (self.dest/'runtime.json').write_text(json.dumps(self.manifest,indent=2))
    def ready(self,url,timeout=150):
        until=time.monotonic()+timeout;last=None
        while time.monotonic()<until:
            dead=[n for n,p in self.procs.items() if p.poll() is not None]
            if dead: raise RuntimeError('Service exited: '+str(dead))
            try:
                r=http('GET',url);last=r
                if r['status']==200:return r
            except (OSError,TimeoutError) as e:last=str(e)
            time.sleep(1)
        raise RuntimeError('Readiness timeout '+url+' '+str(last))
    def start(self):
        for port in list(PORTS.values())+[39001]:
            with socket.socket() as s:s.bind(('127.0.0.1',port))
        self.manifest['source_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
        diff=subprocess.check_output(['git','diff','HEAD'],cwd=REPO)
        (self.dest/'source.patch').write_bytes(diff)
        self.manifest['source_patch_sha256']=hashlib.sha256(diff).hexdigest()
        self.manifest['artifacts'].append({'path':str(HSQL),'sha256':sha(HSQL)})
        (self.dest/'database').mkdir()
        self.spawn('hsql',[JAVA,'-Xmx192m','-cp',HSQL,'org.hsqldb.server.Server','--address','127.0.0.1','--port','39001',
                           '--database.0','file:'+str(self.dest/'database/customers'),'--dbname.0','customers',
                           '--database.1','file:'+str(self.dest/'database/visits'),'--dbname.1','visits'])
        for service,port in PORTS.items():
            jar=REPO/f'spring-petclinic-{service}'/'target'/f'spring-petclinic-{service}-4.0.1.jar'
            self.manifest['artifacts'].append({'path':str(jar),'sha256':sha(jar)})
            args=[JAVA,'-Xms32m','-Xmx256m','-jar',jar,f'--server.port={port}','--server.address=127.0.0.1',
                  '--spring.config.import=optional:configserver:http://127.0.0.1:38888/',
                  '--eureka.client.service-url.defaultZone=http://127.0.0.1:38761/eureka/',
                  '--eureka.instance.prefer-ip-address=true','--eureka.instance.ip-address=127.0.0.1',
                  '--eureka.instance.lease-renewal-interval-in-seconds=1','--eureka.client.registry-fetch-interval-seconds=1',
                  '--eureka.client.initial-instance-info-replication-interval-seconds=1','--management.tracing.enabled=false']
            if service=='config-server':args+=['--spring.profiles.active=native','--spring.cloud.config.server.native.search-locations=file:'+str(HIST/'work/repos/petclinic-config')+'/']
            if service in ('customers-service','visits-service'):
                db=service.split('-')[0]
                args += [f'--spring.datasource.url=jdbc:hsqldb:hsql://127.0.0.1:39001/{db}', '--spring.datasource.username=sa',
                         '--spring.datasource.password=', '--spring.sql.init.mode=always']
            self.spawn(service,args);self.ready(f'http://127.0.0.1:{port}/actuator/health')
            print('ready',service,flush=True)
        self.ready(BASE+'/api/customer/owners',90)
        self.ready(BASE+'/api/visit/owners/1/pets/1/visits',90)
        self.ready(BASE+'/api/gateway/owners/1',90)
        self.save()
    def close(self):
        stopped=[]
        for name,p in reversed(list(self.procs.items())):
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=15)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            stopped.append({'name':name,'pid':p.pid,'exit_code':p.returncode})
        busy=[]
        for port in list(PORTS.values())+[39001]:
            with socket.socket() as s:
                if s.connect_ex(('127.0.0.1',port))==0:busy.append(port)
        (self.dest/'cleanup.json').write_text(json.dumps({'processes':stopped,'listening_ports_after_cleanup':busy},indent=2))
        if busy:raise RuntimeError('Ports still busy: '+str(busy))
