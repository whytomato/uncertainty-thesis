"""Owned sequential runtime, real HTTP observations, independent state evidence."""
from pathlib import Path
import sys, json, time, hashlib, socket, platform, subprocess
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work/coverage-2026-11-09'
OLD=ROOT/'outputs/services-behavior-2026-11-04'
sys.path.insert(0,str(OLD/'tools'))
import processes as proc
proc.RUN=WORK/'processes';proc.RUN.mkdir(parents=True,exist_ok=True);proc.STATE=proc.RUN/'processes.json'
from http_evidence import Evidence
import requests
# A stopped HTTP listener can leave TIME_WAIT sockets. Match server reuse
# semantics while still refusing an actively bound listener.
def free_listener(port):
 with socket.socket() as s:
  s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
  s.bind(('127.0.0.1',port))
proc.free=free_listener
class LiveEvidence(Evidence):
 def call(self,method,url,body=None,auth=None,files=None):
  start=time.time()
  try:r=requests.request(method,url,json=body if files is None else None,files=files,auth=auth,timeout=240)
  except Exception as e:
   self.events.append(dict(kind='transport_error',time=time.time(),url=url,error=str(e)));self.save();raise
  end=time.time()
  try:response=r.json()
  except ValueError:response=r.text
  # Auth is never recorded. Multipart captures exact synthetic text, not boundary bytes.
  payload=body if files is None else {k:{'filename':v[0],'text':v[1]} for k,v in files.items()}
  self.events.append(dict(kind='http',start=start,end=end,time=end,seconds=end-start,method=method,url=url,status=r.status_code,request=payload,response=response));self.save()
  return r.status_code,response
 def snapshot(self,label,value):
  self.events.append(dict(kind='state_snapshot',label=label,time=time.time(),value=value));self.save()
 def event(self,kind,**value):
  self.events.append(dict(kind=kind,time=time.time(),**value));self.save()
def cleanup(names,ports,dest):
 errors=[]
 for name in reversed(names):
  try:proc.stop(name)
  except Exception as exc:errors.append(str(exc))
 listening={}
 for p in ports:
  with socket.socket() as s:listening[str(p)]=s.connect_ex(('127.0.0.1',p))==0
 result=dict(time=time.time(),errors=errors,listening=listening,registry=proc.read())
 dest.write_text(json.dumps(result,indent=2))
 assert not errors and not any(listening.values()),result
 return result
