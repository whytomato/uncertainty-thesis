"""Serve original Shopping production UI; transparently forward its Agent endpoint."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[3]
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/'work/services-behavior-2026-11-04/repos/shopping/agent-chat-ui/build'),**kw)
 def do_GET(self):
  if not self.path.startswith('/api/v1/agent'):
   return super().do_GET()
  try:
   with urllib.request.urlopen('http://127.0.0.1:45500'+self.path,timeout=600) as r:status,body,ctype=r.status,r.read(),r.headers.get('Content-Type','text/plain')
  except urllib.error.HTTPError as e:status,body,ctype=e.code,e.read(),e.headers.get('Content-Type','text/plain')
  except (OSError,TimeoutError) as e:status,body,ctype=502,str(e).encode(),'text/plain; charset=utf-8'
  self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
ThreadingHTTPServer(('127.0.0.1',45580),Handler).serve_forever()
