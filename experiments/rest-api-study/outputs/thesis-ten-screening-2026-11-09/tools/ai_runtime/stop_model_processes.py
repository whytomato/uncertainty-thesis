from common import *
import signal,socket
records=[]
for filename,marker in [('process.json','provider_gateway.py'),('transport-process.json','transport_bridge.py')]:
 row=json.loads((O/'evidence/ai-provider'/filename).read_text());pid=row['pid'];p=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True);command=p.stdout.strip()
 if command:
  assert marker in command,(pid,'PID owner mismatch');os.kill(pid,signal.SIGTERM)
 records.append({'pid':pid,'purpose':marker,'signal':'SIGTERM','matched_owner':bool(command)})
# Only this turn's dedicated Ollama server and its descendant model runners.
pid=41264;p=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True);command=p.stdout.strip()
if command:
 assert 'ollama serve' in command,'Ollama PID owner mismatch';processes=[]
 for line in subprocess.check_output(['ps','-axo','pid=,ppid=,comm='],text=True).splitlines():
  bits=line.strip().split(None,2)
  if len(bits)==3:processes.append((int(bits[0]),int(bits[1]),bits[2]))
 owned={pid}
 while True:
  expanded=owned|{p for p,parent,cmd in processes if parent in owned}
  if expanded==owned:break
  owned=expanded
 for target in sorted(owned,reverse=True):
  try:os.kill(target,signal.SIGTERM)
  except ProcessLookupError:pass
 records.append({'pid':pid,'purpose':'dedicated Ollama server','descendants':sorted(owned),'signal':'SIGTERM'})
deadline=time.time()+20
while time.time()<deadline:
 open_ports=[]
 for port in [47190,47191,47192]:
  with socket.socket() as s:
   s.settimeout(.3)
   if s.connect_ex(('127.0.0.1',port))==0:open_ports.append(port)
 if not open_ports:break
 time.sleep(.3)
assert not open_ports,open_ports
(O/'evidence/ai-provider/process-cleanup.json').write_text(json.dumps({'time':time.time(),'processes':records,'ports_closed':[47190,47191,47192],'model_cache_preserved':True,'credential_process_terminated':True},indent=2));print('Model relay, transport bridge and dedicated Ollama stopped')
