"""Original Hero record must survive only its JVM restart; delete this test fixture afterward."""
import json,pathlib,subprocess,sys,urllib.request,urllib.error,urllib.parse,uuid
out=pathlib.Path(__file__).resolve().parents[1];events=[]
def request(path,method='GET',body=None):
 req=urllib.request.Request('http://127.0.0.1:42003'+path,method=method,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=30) as r:status,raw,headers=r.status,r.read().decode(),dict(r.headers)
 except urllib.error.HTTPError as r:status,raw,headers=r.code,r.read().decode(),dict(r.headers)
 try:parsed=json.loads(raw)
 except ValueError:parsed=raw
 events.append(dict(path=path,method=method,request=body,status=status,response=parsed,headers=headers));(out/'hero-restart-results.json').write_text(json.dumps(events,indent=2));return status,parsed,headers
fixture={'name':'Restart '+uuid.uuid4().hex[:10],'level':12,'powers':'Temporary persistence smoke record','picture':'https://example.test/restart.png'}
status,_,headers=request('/api/heroes','POST',fixture);assert status==201
path=urllib.parse.urlparse(next(v for k,v in headers.items() if k.lower()=='location')).path
try:
 status,before,_=request(path);assert status==200
 with (out/'hero-restart.log').open('w') as log:subprocess.run([sys.executable,str(out/'lifecycle.py'),'restart','rest-heroes'],stdout=log,stderr=subprocess.STDOUT,check=True)
 status,after,_=request(path);assert status==200 and before==after
 events.append({'kind':'restart_record_preserved','before':before,'after':after})
finally:
 status,_,_=request(path,'DELETE');assert status==204
status,_,_=request(path);assert status==404
