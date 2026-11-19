"""Real Petclinic services + transport-only fault injection. No fake business replies.
Run with RESEARCH_JAVA_HOME; optional WEEK_GATEWAY_JAR and WEEK_MODE=fixed.
The proxy forwards to Customers, records its real response, then deliberately
closes one response connection. This is an injected fault, not spontaneous loss.
"""
import http.client
import hashlib
import json
import os
import pathlib
import socket
import subprocess
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parents[3]
WORK = ROOT / 'work/week-2026-11-03'
REPO = pathlib.Path(os.environ.get('WEEK_REPO', WORK / 'petclinic'))
MODE = os.environ.get('WEEK_MODE', 'baseline')
OUT = WORK / os.environ.get('WEEK_RUN', 'live-' + MODE)
JAVA = pathlib.Path(os.environ['RESEARCH_JAVA_HOME']) / 'bin/java'
PORTS = [29180, 29181, 29182, 29183, 29188]

class Lab:
    def __init__(self):
        OUT.mkdir(parents=True, exist_ok=True)
        self.events, self.processes = [], {}
        self.lock = threading.Lock()
    def record(self, kind, **kw):
        with self.lock:
            self.events.append(dict(kind=kind, time=time.time(), **kw))
            (OUT/'events.json').write_text(json.dumps(self.events, ensure_ascii=False, indent=2))
    def request(self, method, path, data=None, port=29180):
        req=urllib.request.Request(f'http://127.0.0.1:{port}{path}', method=method,
            data=None if data is None else json.dumps(data).encode(),
            headers={'Content-Type':'application/json'})
        start=time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=40) as r: status, raw=r.status,r.read()
        except urllib.error.HTTPError as e:
            with e: status,raw=e.code,e.read()
        try: body=json.loads(raw)
        except ValueError: body=raw.decode()
        self.record('http',method=method,path=path,port=port,status=status,request=data,response=body,
                    seconds=round(time.monotonic()-start,3))
        return status,body
    def start(self,service,port,extra=()):
        module=REPO/('spring-petclinic-'+service)
        jars=list((module/'target').glob('*.jar'))
        if len(jars)!=1: raise RuntimeError(f'Expected one jar: {jars}')
        jar=os.environ.get('WEEK_GATEWAY_JAR',str(jars[0])) if service=='api-gateway' else str(jars[0])
        cmd=[str(JAVA),'-Xms64m','-Xmx320m','-jar',jar,f'--server.port={port}',
             '--server.address=127.0.0.1','--eureka.client.enabled=false',
             '--management.tracing.enabled=false',
             '--spring.config.import=optional:configserver:http://127.0.0.1:29188/',*extra]
        with (OUT/(service+'.log')).open('a') as log:
            p=subprocess.Popen(cmd,cwd=module,stdout=log,stderr=subprocess.STDOUT,
                env=os.environ | {"CONFIG_SERVER_URL":"http://127.0.0.1:29188/"})
        self.processes[service]=p; self.record('start',service=service,pid=p.pid,command=cmd,
            jar_sha256=hashlib.sha256(pathlib.Path(jar).read_bytes()).hexdigest())
        end=time.monotonic()+120
        while time.monotonic()<end:
            if p.poll() is not None: raise RuntimeError(f'{service} exited: {p.returncode}')
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{port}/actuator/health',timeout=2) as r:
                    if r.status==200:return
            except (OSError,TimeoutError):pass
            time.sleep(.5)
        raise TimeoutError(service)
    def stop(self,service):
        p=self.processes.get(service)
        if p and p.poll() is None:
            p.terminate()
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:p.kill();p.wait()
            self.record('stop',service=service,code=p.returncode)
    def close(self):
        for name in reversed(self.processes):self.stop(name)

class Forwarder(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    drop_next=False
    lab=None
    def log_message(self,*args):pass
    def do_GET(self):self.forward()
    def do_POST(self):self.forward()
    def forward(self):
        n=int(self.headers.get('Content-Length','0'))
        data=self.rfile.read(n) if n else None
        if self.headers.get('Transfer-Encoding','').lower()=='chunked':
            chunks=[]
            while True:
                n=int(self.rfile.readline().split(b';')[0],16)
                if n==0:
                    while self.rfile.readline().strip():pass
                    break
                chunks.append(self.rfile.read(n));self.rfile.read(2)
            data=b''.join(chunks)
        conn=http.client.HTTPConnection('127.0.0.1',29182,timeout=20)
        try:
            conn.request(self.command,self.path,body=data,headers={'Content-Type':'application/json'})
            r=conn.getresponse();raw=r.read();status=r.status
            if self.command=='POST':
                self.lab.record('backend_response',method=self.command,path=self.path,status=status,
                                request=json.loads(data),response=json.loads(raw))
            if self.command=='POST' and type(self).drop_next:
                type(self).drop_next=False
                self.lab.record('injected_response_loss',upstream_status=status,upstream_body=raw.decode())
                self.close_connection=True
                self.connection.shutdown(socket.SHUT_RDWR);self.connection.close();return
            self.send_response(status)
            self.send_header('Content-Type',r.getheader('Content-Type','application/json'))
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers();self.wfile.write(raw)
        finally:conn.close()

class WeekLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab=Lab();cls.addClassCleanup(cls.lab.close)
        for port in PORTS:
            with socket.socket() as s:s.bind(('127.0.0.1',port))
        Forwarder.lab=cls.lab
        cls.proxy=ThreadingHTTPServer(('127.0.0.1',29181),Forwarder)
        cls.addClassCleanup(cls.proxy.server_close)
        cls.addClassCleanup(cls.proxy.shutdown)
        threading.Thread(target=cls.proxy.serve_forever,daemon=True).start()
        cls.lab.start('config-server',29188,['--spring.profiles.active=native',
            '--spring.cloud.config.server.native.search-locations=file:'+str(ROOT/'work/repos/petclinic-config')+'/'])
        cls.lab.start('customers-service',29182)
        cls.lab.start('visits-service',29183)
        args=['--spring.cloud.discovery.client.simple.instances.customers-service[0].uri=http://127.0.0.1:29181',
              '--spring.cloud.discovery.client.simple.instances.visits-service[0].uri=http://127.0.0.1:29183']
        cls.lab.start('api-gateway',29180,args)
        cls.lab.record('environment',mode=MODE,commit=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),
                       discovery='simple static instances; Eureka disabled',model='not involved')
    def test_01_real_empty_and_saved_visit(self):
        l=self.lab
        status,owner=l.request('POST','/api/customer/owners',dict(firstName='WeekEmpty',lastName='Research',address='1 Test Road',city='Testville',telephone='1234567890'))
        self.assertEqual(status,201)
        status,pet=l.request('POST',f"/api/customer/owners/{owner['id']}/pets",dict(id=0,name='WeekProbe',birthDate='2024-01-01',typeId=2))
        self.assertEqual(status,201)
        status,empty=l.request('GET',f"/api/gateway/owners/{owner['id']}")
        self.assertEqual(status,200);self.assertEqual(empty['pets'][0]['visits'],[])
        status,visit=l.request('POST',f"/api/visit/owners/{owner['id']}/pets/{pet['id']}/visits",dict(date='2026-11-03',description='weekly factual control'))
        self.assertEqual(status,201)
        status,filled=l.request('GET',f"/api/gateway/owners/{owner['id']}")
        self.assertEqual(status,200);self.assertEqual([v['id'] for v in filled['pets'][0]['visits']],[visit['id']])
        l.record('verified',case='legitimate_empty_then_saved_visit',empty=empty,filled=filled)
    def test_02_post_response_loss(self):
        l=self.lab
        payload=dict(firstName='WeekRetry'+str(time.time_ns()),lastName='Research',address='2 Test Road',city='Testville',telephone='1234567890')
        start=len(l.events);Forwarder.drop_next=True
        status,body=l.request('POST','/api/customer/owners',payload)
        _,owners=l.request('GET','/owners',port=29182)
        matches=[x for x in owners if x['firstName']==payload['firstName']]
        receipts=[e for e in l.events[start:] if e['kind']=='backend_response' and e['request']==payload]
        losses=[e for e in l.events[start:] if e['kind']=='injected_response_loss']
        self.assertEqual(len(losses),1)
        self.assertTrue(all(e['status']==201 for e in receipts))
        self.assertEqual(len(matches),2 if MODE=='baseline' else 1)
        self.assertEqual(len(receipts),len(matches))
        self.assertEqual(status,201 if MODE=='baseline' else 503)
        if MODE=='fixed':self.assertIn('outcome is unknown',body)
        l.record('verified',case='lost_response_after_committed_write',mode=MODE,client_status=status,
                 client_body=body,backend_writes=len(receipts),persisted_ids=[x['id'] for x in matches],
                 meaning='reproduced duplicate' if MODE=='baseline' else 'no automatic duplicate; outcome still uncertain to caller')
    def test_03_outage_and_recovery(self):
        l=self.lab;url='/api/gateway/owners/6'
        status,before=l.request('GET',url)
        self.assertEqual(status,200)
        count=sum(len(p['visits']) for p in before['pets']);self.assertGreater(count,0)
        l.stop('visits-service')
        observed=[]
        for _ in range(3):
            status,body=l.request('GET',url);observed.append(dict(status=status,body=body))
            self.assertEqual(status,200 if MODE=='baseline' else 503)
            if MODE=='baseline':self.assertEqual(sum(len(p['visits']) for p in body['pets']),0)
            else:self.assertNotIn('pets',body)
        l.start('visits-service',29183)
        status,after=l.request('GET',url)
        self.assertEqual(status,200);self.assertEqual(sum(len(p['visits']) for p in after['pets']),count)
        l.record('verified',case='outage_and_recovery',mode=MODE,visit_count_before=count,observations=observed,recovered=after)

    def test_04_runtime_endpoint_inventory(self):
        inventory={}
        for service,port in [('api-gateway',29180),('customers-service',29182),('visits-service',29183)]:
            status,data=self.lab.request('GET','/actuator/mappings',port=port)
            self.assertEqual(status,200)
            inventory[service]=data
        (OUT/'runtime-mappings.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2))
        self.lab.record('verified',case='runtime_endpoint_inventory',services=list(inventory))

if __name__=='__main__':unittest.main(verbosity=2)
