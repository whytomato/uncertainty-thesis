"""Transparent local model trace. It never substitutes model output."""
import http.server,urllib.request,urllib.error,json,time,threading,pathlib,argparse
class Proxy(http.server.BaseHTTPRequestHandler):
    lock=threading.Lock()
    def log_message(self,*args):pass
    def do_POST(self):
        if self.headers.get('Transfer-Encoding','').lower()=='chunked':
            chunks=[]
            while True:
                size=int(self.rfile.readline().split(b';')[0].strip(),16)
                if size==0:
                    while self.rfile.readline().strip():pass
                    break
                chunks.append(self.rfile.read(size))
                if self.rfile.read(2)!=b'\r\n':raise ValueError('Invalid chunk terminator')
            raw=b''.join(chunks)
        else:raw=self.rfile.read(int(self.headers.get('Content-Length',0)))
        start=time.time()
        req=urllib.request.Request(self.server.upstream+self.path,raw,{'Content-Type':'application/json'},method='POST')
        try:
            with urllib.request.urlopen(req,timeout=600) as r:status,data=r.status,r.read()
        except urllib.error.HTTPError as e:status,data=e.code,e.read()
        except Exception as e:status,data=502,json.dumps({'error':str(e)}).encode()
        record={'time':start,'seconds':time.time()-start,'path':self.path,'request':json.loads(raw),'status':status}
        try:record['response']=json.loads(data)
        except ValueError:record['response']=data.decode(errors='replace')
        with self.lock:
            with self.server.trace.open('a') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=11437);p.add_argument('--upstream',default='http://127.0.0.1:11435');p.add_argument('--trace',required=True);a=p.parse_args()
    s=http.server.ThreadingHTTPServer(('127.0.0.1',a.port),Proxy);s.upstream=a.upstream;s.trace=pathlib.Path(a.trace);s.serve_forever()
