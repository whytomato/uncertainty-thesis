import sys,json,time,uuid,traceback,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
from passive import learn_and_validate,canonical
import requests
ROOT=Path(__file__).resolve().parent
class OTEL(Runtime):
 def start(self):
  self.start_network();cfg=json.loads((BASE/'work/services-behavior-2026-11-04/config/otel.compose.json').read_text())['services']
  roles=['astronomy-db','valkey-cart','kafka','flagd','jaeger','otel-collector','product-catalog','cart','currency','payment','quote','shipping','email','checkout','accounting','ad','recommendation','frontend']
  for role in roles:
   s=cfg[role];files={};volumes=[]
   for v in s.get('volumes',[]):
    if v['type']=='bind':
     p=Path(v['source'])
     if p.is_dir():
      for f in p.rglob('*'):
       if f.is_file():files[v['target']+'/'+str(f.relative_to(p))]=f.read_bytes()
     else:files[v['target']]=p.read_bytes()
    else:volumes.append(v['target'])
   if role=='astronomy-db':volumes=['/var/lib/postgresql']
   if role=='valkey-cart':volumes=['/data']
   if role=='kafka':volumes=['/tmp/kraft-combined-logs']
   cmd=s.get('command');env={k:v for k,v in s.get('environment',{}).items() if v is not None}
   if role=='otel-collector':
    files={'/etc/model-collector.yaml':b'receivers:\n  otlp:\n    protocols:\n      grpc:\n        endpoint: 0.0.0.0:4317\n      http:\n        endpoint: 0.0.0.0:4318\nexporters:\n  otlp/jaeger:\n    endpoint: jaeger:4317\n    tls:\n      insecure: true\n  debug:\n    verbosity: basic\nservice:\n  pipelines:\n    traces:\n      receivers: [otlp]\n      exporters: [otlp/jaeger]\n    metrics:\n      receivers: [otlp]\n      exporters: [debug]\n    logs:\n      receivers: [otlp]\n      exporters: [debug]\n'};cmd=['--config=/etc/model-collector.yaml']
   port={'frontend':(49650,8080),'jaeger':(49666,16686)}.get(role)
   x=self.run(role,s['image'],env=env,command=cmd,port=port,aliases=[role],files=files,volume_paths=volumes)
   if role=='kafka':
    deadline=time.monotonic()+120
    while x.exec_run(['sh','-c','nc -z kafka 9092']).exit_code:
     if time.monotonic()>deadline:raise RuntimeError('Kafka not listening before checkout starts')
     time.sleep(1)
   if role=='astronomy-db':
    deadline=time.monotonic()+90
    while x.exec_run(['pg_isready','-U','postgres']).exit_code:
     if time.monotonic()>deadline:raise RuntimeError('Postgres readiness timeout')
     time.sleep(1)
  for role in roles:
   test=cfg[role].get('healthcheck',{}).get('test')
   if not test:continue
   cmd=['sh','-c',test[1]] if test[0]=='CMD-SHELL' else test[1:]
   deadline=time.monotonic()+120
   while True:
    r=self.roles[role].exec_run(cmd)
    if r.exit_code==0:break
    if time.monotonic()>deadline:raise RuntimeError('Original readiness failed '+role+': '+r.output.decode())
    time.sleep(2)
  self.ready_http('http://127.0.0.1:49650/api/products?currencyCode=USD',180)
  self.ready_http('http://127.0.0.1:49650/api/cart?sessionId=readiness&currencyCode=USD',120)
class SUL:
 def __init__(self,dest,rt):
  self.dest=dest;self.rt=rt;self.phase='training';self.qid=0;self.eid=0;self.http=requests.Session()
  p=self.call('GET','/api/products?currencyCode=USD')[1]
  self.product=p[0]['id'] if isinstance(p,list) else p['products'][0]['id']
 def record(self,kind,**data):
  self.eid+=1
  with (self.dest/'events.jsonl').open('a') as f:f.write(json.dumps({'event_id':self.eid,'query_id':self.qid,'phase':self.phase,'kind':kind,'time':time.time(),**data})+'\n')
  return self.eid
 def call(self,method,path,body=None):
  r=self.http.request(method,'http://127.0.0.1:49650'+path,json=body,timeout=90)
  try:b=r.json()
  except ValueError:b=r.text
  eid=self.record('http',method=method,url=r.url,request=body,status=r.status_code,response=b)
  if r.status_code>=500:raise RuntimeError('Original service error '+str(r.status_code)+' at '+str(eid))
  return r.status_code,b,eid
 def sql(self,q):
  r=self.rt.roles['astronomy-db'].exec_run(['psql','-U','postgres','-d','astronomy_db','-At','-v','ON_ERROR_STOP=1','-c',q])
  text=r.output.decode();self.record('database_read',database='PostgreSQL',query=q,rows=text,returncode=r.exit_code)
  if r.exit_code:raise RuntimeError(text)
  return text.strip()
 def snapshot(self):
  status,cart,_=self.call('GET','/api/cart?sessionId='+self.user+'&currencyCode=USD')
  if status!=200 or not isinstance(cart.get('items'),list) or cart['userId'] not in [self.user,'']:raise ValueError('Cart identity/read failure')
  items=cart['items'];quantity=sum(i['quantity'] for i in items)
  if any(i['productId']!=self.product for i in items):raise ValueError('Unexpected selected product')
  raw=self.rt.roles['valkey-cart'].exec_run(['valkey-cli','--raw','HGET',self.user,'cart'])
  self.record('database_read',database='Valkey',key=self.user,raw_hex=raw.output.hex(),returncode=raw.exit_code)
  if raw.exit_code or (quantity and self.product.encode() not in raw.output):raise ValueError('Cart not independently present in Valkey')
  if self.orders:
   ids=','.join("'"+v+"'" for v in self.orders)
   n=int(self.sql('SELECT count(*) FROM accounting."order" WHERE order_id IN ('+ids+');'))
   if n!=len(self.orders):raise ValueError('Missing accounting order')
  return {'cart_user_id':'selected' if cart['userId']==self.user else 'empty','cart_quantity':str(quantity) if quantity<2 else '2+','completed_orders':str(len(self.orders)) if len(self.orders)<2 else '2+'}
 def pre(self):
  self.qid+=1;self.user='uml-'+uuid.uuid4().hex;self.orders=[];self.current={'id':self.qid,'phase':self.phase,'steps':[]}
 def post(self):
  with (self.dest/'queries.jsonl').open('a') as f:f.write(json.dumps(self.current)+'\n')
 def step(self,action):
  code=200;eid=None
  if action=='add_one':code,body,eid=self.call('POST','/api/cart',{'userId':self.user,'item':{'productId':self.product,'quantity':1}})
  elif action=='clear_cart':code,body,eid=self.call('DELETE','/api/cart',{'userId':self.user})
  elif action=='checkout':
   before=self.call('GET','/api/cart?sessionId='+self.user+'&currencyCode=USD')[1]
   code,body,eid=self.call('POST','/api/checkout?currencyCode=USD',{'userId':self.user,'userCurrency':'USD','address':{'streetAddress':'123 Research Street','city':'Mountain View','state':'CA','country':'United States','zipCode':'94043'},'email':'research@example.com','creditCard':{'creditCardNumber':'4242424242424242','creditCardCvv':123,'creditCardExpirationYear':2030,'creditCardExpirationMonth':12}})
   if code!=200 or not body.get('orderId'):raise ValueError('Checkout response missing order')
   ident=body['orderId'];uuid.UUID(ident);deadline=time.monotonic()+40
   while self.sql('SELECT count(*) FROM accounting."order" WHERE order_id=\''+ident+'\';')!='1':
    if time.monotonic()>deadline:raise ValueError('Accounting did not persist checkout')
    time.sleep(.2)
   count=int(self.sql('SELECT COALESCE(sum(quantity),0) FROM accounting.orderitem WHERE order_id=\''+ident+'\';'))
   if count!=sum(x['quantity'] for x in before['items']):raise ValueError('Order quantities mismatch')
   self.orders.append(ident)
  elif action!='observe':raise ValueError(action)
  output={'http_status':code,'observed':self.snapshot()};self.current['steps'].append({'input':action,'output':output,'action_event':eid,'user_id':self.user,'order_ids':list(self.orders)})
  return canonical(output)
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=OTEL(dest,'otel')
 shutil.copy2(__file__,dest/'executed-run.py')
 try:
  rt.start();sul=SUL(dest,rt)
  words=[['add_one','checkout'],['add_one','add_one','clear_cart'],['add_one','checkout','add_one','checkout'],['clear_cart','add_one','checkout'],['add_one','clear_cart','add_one','checkout']]
  model,result=learn_and_validate(sul,dest,words)
  r=requests.get('http://127.0.0.1:49666/jaeger/ui/api/v3/traces',params={'query.service_name':'checkout','query.search_depth':1000,'query.start_time_min':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-3600)),'query.start_time_max':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},timeout=30);(dest/'jaeger-traces.json').write_text(r.text);r.raise_for_status()
  if not r.text.strip() or 'resourceSpans' not in r.text:raise ValueError('Missing actual checkout spans')
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:rt.close()
if __name__=='__main__':main()
