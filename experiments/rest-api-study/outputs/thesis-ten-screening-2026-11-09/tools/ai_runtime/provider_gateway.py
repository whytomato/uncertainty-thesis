"""Memory-only credential relay to the real DeepSeek API. No response generation or mocks."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from transport_bridge import read_body
import getpass,requests,json,time,os,hashlib,threading
O=Path(__file__).resolve().parents[2];D=O/'evidence/ai-provider';D.mkdir(parents=True,exist_ok=True)
key=getpass.getpass('DeepSeek key (not echoed or saved): ')
headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'}
r=requests.get('https://api.deepseek.com/models',headers=headers,timeout=40)
probe={'time':time.time(),'status':r.status_code,'model_ids':[x['id'] for x in r.json().get('data',[])] if r.ok else [],'error_type':r.json().get('error',{}).get('type') if not r.ok else None}
(D/'provider-probe.json').write_text(json.dumps(probe,indent=2));print(json.dumps(probe),flush=True)
if not r.ok:raise SystemExit('Provider authentication/model discovery failed; credential not saved')
records=[];lock=threading.Lock()
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):self.forward()
 def do_POST(self):self.forward()
 def forward(self):
  path=self.path.removeprefix('/v1')
  if path=='/health':self.send_response(200);self.end_headers();self.wfile.write(b'{"relay":"real DeepSeek","credential":"memory only"}');return
  if path not in ['/models','/chat/completions']:
   self.send_error(404);return
  if self.headers.get('Authorization')!='Bearer research-runtime':self.send_error(401);return
  raw=read_body(self)
  start=time.time()
  try:
   upstream=requests.request(self.command,'https://api.deepseek.com'+path,headers=headers,data=raw or None,timeout=240,stream=True)
   self.send_response(upstream.status_code);self.send_header('Content-Type',upstream.headers.get('Content-Type','application/json'));self.end_headers()
   response_hash=hashlib.sha256();size=0;tail=b''
   for chunk in upstream.iter_content(4096):
    if chunk:
     response_hash.update(chunk);size+=len(chunk);tail=(tail+chunk)[-16384:];self.wfile.write(chunk);self.wfile.flush()
   row={'start':start,'end':time.time(),'method':self.command,'path':path,'status':upstream.status_code,'request_sha256':hashlib.sha256(raw).hexdigest(),'response_sha256':response_hash.hexdigest(),'response_bytes':size,'request_model':json.loads(raw).get('model') if raw else None}
   if not upstream.headers.get('Content-Type','').startswith('text/event-stream'):
    try:body=json.loads(tail);row['response_model']=body.get('model');row['usage']=body.get('usage');row['error_code']=(body.get('error') or {}).get('code')
    except Exception:pass
  except Exception as e:
   row={'start':start,'end':time.time(),'path':path,'error_type':type(e).__name__}
   try:self.send_error(502,'upstream request failed')
   except Exception:pass
  with lock:
   records.append(row);(D/'requests.json').write_text(json.dumps(records,indent=2))
(D/'process.json').write_text(json.dumps({'pid':os.getpid(),'port':47190,'credential_stored':False,'upstream':'https://api.deepseek.com','started':time.time()}))
print('Credential relay listening on loopback 47190',flush=True)
try:ThreadingHTTPServer(('127.0.0.1',47190),Handler).serve_forever()
finally:key='';headers.clear()
