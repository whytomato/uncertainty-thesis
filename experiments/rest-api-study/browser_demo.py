"""Persistent local browser demo. Uses real repository JARs and original frontends."""
from pathlib import Path
import argparse,json,os,signal,socket,subprocess,sys,time,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parent
RUN=ROOT/'work/browser-demo';RUN.mkdir(parents=True,exist_ok=True)
STATE=RUN/'processes.json'
J21=ROOT/'work/runtime/jdk21/Contents/Home/bin/java'
J25=ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java'
def read():return json.loads(STATE.read_text()) if STATE.exists() else {}
def stamp(pid):
 r=subprocess.run(['ps','-p',str(pid),'-o','lstart=','-o','command='],capture_output=True,text=True)
 return r.stdout.strip()
def live(row):return bool(row.get('stamp')) and stamp(row['pid'])==row['stamp']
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
def petclinic():
 subprocess.run([sys.executable, '/Users/whytomato/Documents/Codex/2026-10-28/zai/outputs/services-behavior-2026-11-04/tools/start_petclinic_fixed_visits.py'],check=True)
 repo=ROOT/'work/week-2026-11-03/petclinic-fixed'
 for module,port in [('config-server',41088),('customers-service',41082),('visits-service',41083),('vets-service',41084),('api-gateway',41080)]:
  if module=='visits-service':continue  # Fixed service on 41093; old process retained for data recovery.
  folder=repo/('spring-petclinic-'+module)
  extra=[]
  if module=='config-server':extra=['--spring.profiles.active=native','--spring.cloud.config.server.native.search-locations=file:'+str(ROOT/'work/repos/petclinic-config')+'/']
  if module=='api-gateway':extra=[f'--spring.cloud.discovery.client.simple.instances.{n}-service[0].uri=http://127.0.0.1:{p}' for n,p in [('customers',41082),('visits',41093),('vets',41084)]]
  cmd=[J21,'-Xmx320m','-jar',jar(folder),f'--server.port={port}','--server.address=127.0.0.1','--eureka.client.enabled=false','--management.tracing.enabled=false','--spring.config.import=optional:configserver:http://127.0.0.1:41088/',*extra]
  name='petclinic-'+module;start(name,cmd,port,folder,{'CONFIG_SERVER_URL':'http://127.0.0.1:41088/'})
  ready(f'http://127.0.0.1:{port}/actuator/health',name)
 print('Petclinic: http://127.0.0.1:41080',flush=True)
def travel():
 start('ollama',['/opt/homebrew/bin/ollama','serve'],11435,env={'OLLAMA_HOST':'127.0.0.1:11435','OLLAMA_NUM_PARALLEL':'1'})
 ready('http://127.0.0.1:11435/api/tags','ollama')
 repo=ROOT/'work/week-2026-11-03/travel-fixed'
 for domain,port in [('cars',41200),('hotels',41300),('flights',41400)]:
  for suffix,ownport in [('microservice',port),('mcp-server',port+1)]:
   folder=repo/domain/(domain+'-'+suffix);name='travel-'+domain+'-'+suffix
   start(name,[J25,'-Xmx256m','-jar',jar(folder),f'--server.port={ownport}','--server.address=127.0.0.1','--spring.lifecycle.timeout-per-shutdown-phase=2s'],ownport,folder,{domain.upper()+'_API_BASE_URI':f'http://127.0.0.1:{port}'})
   ready(f'http://127.0.0.1:{ownport}/'+('actuator/health' if suffix=='microservice' else 'mcp'),name,(200,) if suffix=='microservice' else (200,400,405,406))
 folder=ROOT/'work/repos/travel/agent'
 start('travel-agent',[J25,'-Xmx512m','-jar',jar(folder),'--spring.profiles.active=local-research','--server.port=41500','--server.address=127.0.0.1'],41500,folder,{'OLLAMA_BASE_URL':'http://127.0.0.1:11435','MONGO_DB_URI':'mongodb://127.0.0.1:37017/?directConnection=true','MONGO_DB_NAME':'research_browser_demo','CARS_MCP_URL':'http://127.0.0.1:41201','HOTELS_MCP_URL':'http://127.0.0.1:41301','FLIGHTS_MCP_URL':'http://127.0.0.1:41401'})
 ready('http://127.0.0.1:41500/api/v1/agent','travel-agent',(400,))
 build=ROOT/'work/repos/travel/agent-chat-ui/build'
 if not (build/'index.html').is_file():raise RuntimeError('聊天页尚未构建')
 start('travel-web',[sys.executable,ROOT/'browser_demo_web.py'],41580)
 ready('http://127.0.0.1:41580','travel-web')
 print('Travel: http://127.0.0.1:41580',flush=True)
def stop():
 state=read()
 for name,row in reversed(list(state.items())):
  if live(row):
   os.kill(row['pid'],signal.SIGTERM)
   end=time.monotonic()+20
   while live(row) and time.monotonic()<end:time.sleep(.2)
   if live(row):os.kill(row['pid'],signal.SIGKILL)
  print('已停止或已退出',name)
 STATE.write_text('{}')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['petclinic','travel','all','stop','status']);a=p.parse_args()
 if a.action=='stop':stop()
 elif a.action=='status':
  for name,row in read().items():print(name,row['port'],'运行中' if live(row) else '已停止')
 else:
  if a.action in ['petclinic','all']:petclinic()
  if a.action in ['travel','all']:travel()
