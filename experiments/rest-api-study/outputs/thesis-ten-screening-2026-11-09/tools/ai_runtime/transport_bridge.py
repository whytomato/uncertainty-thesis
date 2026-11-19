"""HTTP framing bridge to the memory-only credential relay; body and responses unchanged."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import requests,json,os,time

def read_body(handler):
 if handler.headers.get('Transfer-Encoding','').lower()=='chunked':
  pieces=[]
  while True:
   line=handler.rfile.readline();size=int(line.split(b';',1)[0].strip(),16)
   if size==0:
    while handler.rfile.readline() not in [b'\r\n',b'\n',b'']:pass
    break
   part=handler.rfile.read(size)
   if len(part)!=size or handler.rfile.read(2)!=b'\r\n':raise ValueError('invalid chunk framing')
   pieces.append(part)
  return b''.join(pieces)
 return handler.rfile.read(int(handler.headers.get('Content-Length',0)))

class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):self.forward()
 def do_POST(self):self.forward()
 def forward(self):
  raw=read_body(self);auth=self.headers.get('Authorization','')
  # AKS original local-model client hardcodes EMPTY; translate only this local placeholder.
  if auth=='Bearer EMPTY':auth='Bearer research-runtime'
  r=requests.request(self.command,'http://127.0.0.1:47190'+self.path,data=raw or None,headers={'Authorization':auth,'Content-Type':'application/json'},timeout=240)
  self.send_response(r.status_code);self.send_header('Content-Type',r.headers.get('Content-Type','application/json'));self.send_header('Content-Length',str(len(r.content)));self.end_headers();self.wfile.write(r.content)
if __name__=='__main__':
 p=Path(__file__).resolve().parents[2]/'evidence/ai-provider/transport-process.json';p.write_text(json.dumps({'pid':os.getpid(),'port':47192,'started':time.time(),'credential_stored':False,'purpose':'HTTP chunk framing compatibility; only EMPTY local placeholder authentication translation'}));print('Transport bridge 47192 ready',flush=True);ThreadingHTTPServer(('127.0.0.1',47192),Handler).serve_forever()
