"""Stop only recorded, ownership-checked model support processes; preserve evidence."""
import json,os,signal,socket,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
records=[(ROOT/'evidence/ai-provider/transport-process.json','transport_bridge.py'),(ROOT/'evidence/ai-provider/process.json','provider_gateway.py'),(ROOT/'evidence/embedding-process.json','ollama serve')]
def listening(port):
 with socket.socket() as s:s.settimeout(.3);return s.connect_ex(('127.0.0.1',port))==0
result=[]
for file,marker in records:
 r=json.loads(file.read_text());pid=r['pid'];port=r['port'];before=listening(port)
 if before:
  cmd=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True,check=True).stdout.strip()
  owners=subprocess.run(['lsof','-t','-iTCP:'+str(port),'-sTCP:LISTEN'],capture_output=True,text=True,check=True).stdout.split()
  if marker not in cmd or str(pid) not in owners:raise RuntimeError('Process ownership mismatch for port '+str(port))
  os.kill(pid,signal.SIGTERM)
  deadline=time.monotonic()+15
  while listening(port) and time.monotonic()<deadline:time.sleep(.2)
  if listening(port):raise RuntimeError('Owned support process did not close port '+str(port))
 result.append({'pid':pid,'port':port,'was_listening':before,'closed':not listening(port),'ownership_checked_before_signal':before})
(ROOT/'evidence/ai-support-cleanup.json').write_text(json.dumps({'time':time.time(),'processes':result,'credential_saved':False},indent=2));print('Support ports closed:',[r['port'] for r in result])
