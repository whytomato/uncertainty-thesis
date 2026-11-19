"""Real original AKS store HTTP + RabbitMQ trace + DocumentDB observations."""
import json,sys,time,uuid,base64
from pathlib import Path
import requests
from pymongo import MongoClient
from aalpy.base import SUL
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
ALPHABET=['submit_order','read_order','status_pending','status_processing','status_completed','status_unknown']
ROOT=Path(__file__).resolve().parent
class AKSRuntime(Runtime):
 def start(self):
  self.start_network();cfg=json.loads((BASE/'work/services-behavior-2026-11-04/config/aks.compose.json').read_text())['services']
  ports={'documentdb':(48300,10260),'rabbitmq':(48303,15672),'order-service':(48306,3000),'makeline-service':(48309,3001),'product-service':(48312,3002),'store-front':(48380,8080)}
  for name in ports:
   spec=cfg[name];env=spec.get('environment',{})
   if isinstance(env,list):env=dict(x.split('=',1) for x in env)
   cmd=spec.get('command')
   if name=='documentdb':cmd=cmd+['--skip-init-data']
   x=self.run(name,spec.get('image') or 'research-aks-'+name,env=env,command=cmd,port=ports[name],volume_paths=[v.split(':')[1] for v in spec.get('volumes',[])],aliases=[name])
   if name=='rabbitmq':
    deadline=time.monotonic()+120
    while x.exec_run(['rabbitmq-diagnostics','-q','ping'],user='rabbitmq').exit_code:
     if time.monotonic()>deadline:raise RuntimeError('RabbitMQ readiness timeout')
     time.sleep(2)
  self.ready_http('http://127.0.0.1:48380/api/products');self.ready_http('http://127.0.0.1:48309/health')
  x=self.roles['rabbitmq'];r=x.exec_run(['rabbitmqctl','trace_on'],user='rabbitmq')
  if r.exit_code:raise RuntimeError('Cannot enable real RabbitMQ trace: '+r.output.decode())
  mg=requests.Session();mg.auth=('username','password')
  for path,body,method in [('/queues/%2F/model-trace',{'durable':True,'auto_delete':False,'arguments':{}},'PUT'),('/bindings/%2F/e/amq.rabbitmq.trace/q/model-trace',{'routing_key':'#','arguments':{}},'POST')]:
   r=mg.request(method,'http://127.0.0.1:48303/api'+path,json=body,timeout=10);self.events.append({'trace_setup_path':path,'status':r.status_code,'body':r.text});self.save();r.raise_for_status()
class AKSSUL(SUL):
 def __init__(self,dest):
  super().__init__();self.dest=dest;self.phase='learning';self.qid=0;self.completed=[];self.event_id=0
  self.http=requests.Session();self.mongo=MongoClient('mongodb://127.0.0.1:48300',username='username',password='password',tls=True,tlsAllowInvalidCertificates=True,serverSelectionTimeoutMS=10000)
  self.mongo.admin.command('ping');self.col=self.mongo.orderdb.orders
  self.management=requests.Session();self.management.auth=('username','password')
  products=self.call('GET','http://127.0.0.1:48380/api/products')[1]
  if not isinstance(products,list) or not products:raise ValueError('Missing original product catalog')
  self.product=products[0]
 def record(self,kind,**data):
  self.event_id+=1;entry={'event_id':self.event_id,'query_id':self.qid,'phase':self.phase,'time':time.time(),'kind':kind,**data}
  with (self.dest/'events.jsonl').open('a') as f:f.write(json.dumps(entry,default=str)+'\n')
  return self.event_id
 def call(self,method,url,body=None):
  r=self.http.request(method,url,json=body,timeout=20)
  try:b=r.json()
  except ValueError:b=r.text
  eid=self.record('http',method=method,url=url,request=body,status=r.status_code,response=b)
  if r.status_code>=500:raise RuntimeError(f'Service error at HTTP evidence {eid}: {r.status_code}')
  return r.status_code,b,eid
 def snapshot(self):
  rows=list(self.col.find({'customerid':self.customer},{'_id':0}))
  self.record('database_read',database='DocumentDB',collection='orderdb.orders',query={'customerid':self.customer},rows=rows)
  selected=[x for x in rows if x['orderid']==self.ident]
  if len(selected)>1:raise ValueError('Duplicate business identity')
  status=selected[0]['status'] if selected else None
  if selected and (selected[0]['customerid']!=self.customer or not selected[0]['items']):raise ValueError('Invalid business object association')
  return {'selected_exists':bool(selected),'status':status}
 def pre(self):
  self.qid+=1;self.customer='uml-'+uuid.uuid4().hex;self.ident=str(1700000000+self.qid);self.order=None
  before=self.snapshot()
  if before['selected_exists']:raise ValueError('Reset namespace already exists')
  self.current={'id':self.qid,'phase':self.phase,'initial':before,'steps':[]}
 def post(self):
  self.completed.append(self.current)
  with (self.dest/'queries.jsonl').open('a') as f:f.write(json.dumps(self.current)+'\n')
 def step(self,action):
  if action=='submit_order':
   body={'customerId':self.customer,'items':[{'productId':self.product['id'],'quantity':2,'price':self.product['price']}]}
   previous={r['orderid'] for r in self.col.find({'customerid':self.customer})}
   status,response,eid=self.call('POST','http://127.0.0.1:48380/api/orders',body)
   if status!=201:raise ValueError('Submit was not accepted')
   deadline=time.monotonic()+25
   while True:
    rows=list(self.col.find({'customerid':self.customer},{'_id':0}));new=[r for r in rows if r['orderid'] not in previous]
    if len(new)==1:break
    if len(new)>1 or time.monotonic()>deadline:raise ValueError('Queued order did not produce exactly one new document')
    time.sleep(.05)
   self.ident=new[0]['orderid']
   code,self.order,_=self.call('GET','http://127.0.0.1:48309/order/'+self.ident)
   if code!=200 or self.order['orderId']!=self.ident:raise ValueError('Order HTTP/database association mismatch')
  elif action=='read_order':
   # Fetch pending list is a genuine read even before a selected order exists.
   status,response,eid=self.call('GET','http://127.0.0.1:48309/order/fetch')
  else:
   value={'status_pending':0,'status_processing':1,'status_completed':2,'status_unknown':99}[action]
   body={'orderId':self.ident,'customerId':self.customer,'items':[{'productId':self.product['id'],'quantity':2,'price':self.product['price']}],'status':value}
   status,response,eid=self.call('PUT','http://127.0.0.1:48309/order',body)
  obs=self.snapshot()
  output={'http_status':status,'observed':obs}
  self.current['steps'].append({'input':action,'output':output,'action_event':eid,'selected_id':self.ident,'customer_id':self.customer})
  return json.dumps(output,sort_keys=True,separators=(',',':'))
 def drain_trace(self):
  count=0
  while True:
   r=self.management.post('http://127.0.0.1:48303/api/queues/%2F/model-trace/get',json={'count':1000,'ackmode':'ack_requeue_false','encoding':'base64','truncate':100000},timeout=30);r.raise_for_status();rows=r.json()
   for row in rows:
    row['decoded_payload']=base64.b64decode(row['payload']).decode();self.record('rabbitmq_trace',trace=row);count+=1
   if not rows:break
  return count
 def close(self):self.mongo.close();self.http.close();self.management.close()
