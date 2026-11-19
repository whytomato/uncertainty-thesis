"""Observation helpers. Every absent row and error is preserved, never defaulted."""
import json,time,uuid
from pathlib import Path
import requests
from passive import canonical
class Recorder:
 def __init__(self,dest,rt,base):
  self.dest=Path(dest);self.rt=rt;self.base=base;self.qid=0;self.eid=0;self.phase='training';self.http=requests.Session()
 def record(self,kind,**data):
  self.eid+=1
  with (self.dest/'events.jsonl').open('a') as f:f.write(json.dumps({'event_id':self.eid,'query_id':self.qid,'phase':self.phase,'kind':kind,'time':time.time(),**data},default=str)+'\n')
  return self.eid
 def call(self,method,path,body=None,expected=(200,201,204),sensitive=False,**kw):
  r=self.http.request(method,self.base+path,json=body,timeout=kw.pop('timeout',240),**kw)
  try:b=r.json()
  except ValueError:b=r.text
  self.record('http',method=method,url=r.url,request='[authentication omitted]' if sensitive else body,status=r.status_code,response='[authentication omitted]' if sensitive else b)
  if r.status_code not in expected:raise ValueError('Unexpected real HTTP status '+str(r.status_code)+' for '+path)
  return b
 def sql(self,q,db,user='postgres',role='db'):
  command='SELECT COALESCE(json_agg(t),\'[]\') FROM ('+q.rstrip(';')+')t'
  r=self.rt.roles[role].exec_run(['psql','-U',user,'-d',db,'-tAc',command]);text=r.output.decode()
  self.record('database_read',database=db,query=q,rows=text,returncode=r.exit_code)
  if r.exit_code:raise ValueError(text)
  return json.loads(text)
 def begin(self):
  self.qid+=1;self.current={'id':self.qid,'phase':self.phase,'steps':[]}
 def post(self):
  with (self.dest/'queries.jsonl').open('a') as f:f.write(json.dumps(self.current)+'\n')
 def output(self,action,observed,**facts):
  out={'observed':observed,**facts};self.current['steps'].append({'input':action,'output':out,'last_event':self.eid});return canonical(out)
 def close(self):self.http.close()
def ready_cmd(rt,role,cmd,timeout=180):
 deadline=time.monotonic()+timeout
 while True:
  r=rt.roles[role].exec_run(cmd)
  if r.exit_code==0:return
  if time.monotonic()>deadline:raise RuntimeError('Readiness failed '+role+': '+r.output.decode())
  time.sleep(2)
