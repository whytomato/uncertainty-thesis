"""Persistent local browser demo. Uses real repository JARs and original frontends."""
from pathlib import Path
import argparse,json,os,signal,socket,subprocess,sys,time,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[3]
RUN=ROOT/'work/services-behavior-2026-11-04/processes';RUN.mkdir(parents=True,exist_ok=True)
STATE=RUN/'processes.json'
J21=ROOT/'work/runtime/jdk21/Contents/Home/bin/java'
J25=ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java'
def read():return json.loads(STATE.read_text()) if STATE.exists() else {}
def stamp(pid):
 r=subprocess.run(['ps','-p',str(pid),'-o','lstart=','-o','command='],capture_output=True,text=True)
 return r.stdout.strip()
def live(row):return bool(row.get('stamp')) and stamp(row['pid'])==row['stamp']
def stop(name):
 state=read();row=state.get(name)
 if row and live(row):
  if os.getpgid(row['pid'])!=row['pid']:raise RuntimeError('Refusing to stop an unowned process group')
  os.killpg(row['pid'],signal.SIGINT)
  deadline=time.monotonic()+30
  while live(row) and time.monotonic()<deadline:time.sleep(.2)
  if live(row):raise RuntimeError(name+' did not stop gracefully')
 state.pop(name,None);STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2))
def free(port):
 with socket.socket() as s:s.bind(('127.0.0.1',port))
def start(name,cmd,port,cwd=None,env=None):
 state=read()
 if name in state and live(state[name]):print(name,'已经运行',flush=True);return
 free(port)
 with (RUN/(name+'.log')).open('a') as log:
  p=subprocess.Popen(list(map(str,cmd)),cwd=cwd or ROOT,env=os.environ|(env or {}),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
 time.sleep(.1)
 row=dict(pid=p.pid,port=port,command=list(map(str,cmd)),stamp=stamp(p.pid))
 if not row['stamp']:raise RuntimeError(name+' 启动失败，请查看日志')
 state[name]=row;STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2));print(name,'PID',p.pid,flush=True)
def ready(url,name,accepted=(200,),timeout=150):
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  state=read()
  if not live(state[name]):raise RuntimeError(name+' 已退出，请查看 '+str(RUN/(name+'.log')))
  try:
   with urllib.request.urlopen(url,timeout=3) as r:
    if r.status in accepted:return
  except urllib.error.HTTPError as e:
   if e.code in accepted:return
  except (OSError,TimeoutError):pass
  time.sleep(1)
 raise RuntimeError(name+' 未就绪，请查看日志')
def jar(module):
 jars=list((module/'target').glob('*.jar'))
 if len(jars)!=1:raise RuntimeError('需要一个JAR: '+str(module))
 return jars[0]
