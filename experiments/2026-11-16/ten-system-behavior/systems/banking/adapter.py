import json,sys,time,uuid,base64,re,hashlib,ast
from pathlib import Path
import requests
from aalpy.base import SUL
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
ROOT=Path(__file__).resolve().parent
ALPHABET=['a_to_b','b_to_a','self_transfer','read_balances']
class BankingRuntime(Runtime):
 def start(self):
  self.start_network();cfg=json.loads((BASE/'work/services-behavior-2026-11-04/config/banking-cosmos.compose.json').read_text())['services']
  ports={'cosmos':(48890,8081),'redis':None,'user-service':(48866,8080),'account-service':(48818,8080),'transaction-service':(48854,8080),'transfer-service':(48858,8080),'authority-service':(48826,8080),'event-processor':None}
  for name,port in ports.items():
   spec=cfg[name];files={};vols=[]
   for v in spec.get('volumes',[]):
    if isinstance(v,str):source,target,*mode=v.split(':');kind='bind' if source.startswith('/') else 'volume'
    else:source,target,kind=v['source'],v['target'],v['type']
    if kind=='volume':vols.append(target)
    else:
     p=Path(source)
     if p.is_dir():
      for f in p.rglob('*'):
       if f.is_file():files[target+'/'+str(f.relative_to(p))]=f.read_bytes()
     else:files[target]=p.read_bytes()
   env=spec.get('environment',{});env=dict(x.split('=',1) for x in env) if isinstance(env,list) else dict(env)
   if name=='cosmos':env['GATEWAY_PUBLIC_ENDPOINT']='cosmos'
   image=spec.get('image') or 'research-banking-'+name
   self.run(name,image,env=env,command=spec.get('command'),port=port,volume_paths=vols,aliases=[name],files=files)
   if name=='cosmos':
    deadline=time.monotonic()+180
    while True:
     x=self.roles[name];x.reload()
     if x.status=='exited':raise RuntimeError('Cosmos exited')
     try:
      r=requests.get('https://127.0.0.1:48890/',verify=str(BASE/'work/services-behavior-2026-11-04/certs/cosmos-ca-bundle.pem'),timeout=3)
      if r.status_code<500:break
     except requests.RequestException:pass
     if time.monotonic()>deadline:raise RuntimeError('Cosmos readiness timed out')
     time.sleep(2)
    self.run('database-observer','research-banking-account-opening-service',entrypoint=['python','-c','import time;time.sleep(86400)'],files={'/tmp/research-ca.pem':(BASE/'work/services-behavior-2026-11-04/certs/cosmos-ca-bundle.pem').read_bytes()})
    schema=BASE/'work/services-behavior-2026-11-04/repos/banking/infra/cloud/cosmos.tf'
    specs=[{'name':m.group(1),'partition':m.group(2)} for m in re.finditer(r'resource "azurerm_cosmosdb_sql_container" "[^"]+"\s*\{\s*name\s*=\s*"([^"]+)".*?partition_key_paths\s*=\s*\["([^"]+)"\]',schema.read_text(),re.S)]
    if len(specs)<8:raise ValueError('Could not extract original Cosmos schema')
    script=(BASE/'work/services-behavior-2026-11-04/provision_banking_cosmos.py').read_text().replace("'/research-ca.pem'","'/tmp/research-ca.pem'")
    assignments=[node for node in ast.parse(script).body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='specs' for t in node.targets)]
    if len(assignments)!=1 or ast.literal_eval(assignments[0].value)!=specs:raise ValueError('Provisioned schema differs from original Terraform; refuse startup')
    (self.dest/'executed-schema-provision.py').write_text(script)
    deadline=time.monotonic()+180
    while True:
     r=self.roles['database-observer'].exec_run(['python','-c',script],environment={'REQUESTS_CA_BUNDLE':'/tmp/research-ca.pem'})
     self.events.append({'schema_source':str(schema),'sha256':hashlib.sha256(schema.read_bytes()).hexdigest(),'exit_code':r.exit_code,'output':r.output.decode()});self.save()
     if r.exit_code==0:break
     if 'CERTIFICATE_VERIFY_FAILED' in r.output.decode():raise RuntimeError('Database schema TLS trust failed; do not retry permanent configuration errors')
     if time.monotonic()>deadline:raise RuntimeError('Fresh original Cosmos schema provisioning failed')
     time.sleep(2)

  deadline=time.monotonic()+180
  while time.monotonic()<deadline:
   try:
    r=requests.post('http://127.0.0.1:48866/api/auth/login',json={'username':'readiness-nonexistent','password':'not-a-user'},timeout=3)
    if r.status_code in [400,401,404]:return
   except requests.RequestException:pass
   time.sleep(2)
  raise RuntimeError('Banking authentication not ready')
class BankingSUL(SUL):
 def __init__(self,dest,rt):
  super().__init__();self.dest=dest;self.rt=rt;self.phase='learning';self.qid=0;self.event_id=0;self.completed=[];self.session=requests.Session()
 def record(self,kind,**data):
  self.event_id+=1
  with (self.dest/'events.jsonl').open('a') as f:f.write(json.dumps({'event_id':self.event_id,'query_id':self.qid,'phase':self.phase,'kind':kind,**data})+'\n')
  return self.event_id
 def call(self,role,method,path,body=None,sensitive=False):
  port={'user':48866,'account':48818,'transfer':48858}[role];r=self.session.request(method,f'http://127.0.0.1:{port}'+path,json=body,timeout=30)
  b=r.json();eid=self.record('http',role=role,method=method,path=path,request={'redacted':True} if sensitive else body,status=r.status_code,response={'authentication_fields_redacted':True} if sensitive else b)
  if r.status_code>=500:raise RuntimeError(f'Business service failed at event {eid}: {r.status_code}')
  return r.status_code,b,eid
 def database(self,specs):
  code="import json,base64\nfrom azure.cosmos import CosmosClient\nc=CosmosClient('https://cosmos:8081',credential=base64.b64encode(b'local-emulator-authentication-not-enforced').decode(),connection_verify=True)\ndb=c.get_database_client('BankingDemo')\n"+'specs='+repr(specs)+"\nrows=[]\nfor container,ident in specs:\n row=db.get_container_client(container).read_item(ident,partition_key=ident);rows.append({k:v for k,v in row.items() if k in ['id','balance','status','amount','accountId','fromAccountId','toAccountId']})\nprint(json.dumps(rows))"
  r=self.rt.roles['database-observer'].exec_run(['python','-c',code],environment={'REQUESTS_CA_BUNDLE':'/tmp/research-ca.pem'})
  if r.exit_code:raise RuntimeError('Cosmos readback failed: '+r.output.decode())
  rows=json.loads(r.output);self.record('database_read',specs=specs,rows=rows);return rows
 def snapshot(self):
  rows=self.database([('Accounts',x['id']) for x in self.accounts]);balances=[x['balance'] for x in rows]
  if len(rows)!=2 or any(row['id']!=a['id'] for row,a in zip(rows,self.accounts)):raise ValueError('Account identity mismatch')
  if sum(balances)!=25:raise ValueError('Observed balance conservation violation; retained raw evidence')
  return {'a_balance':balances[0],'b_balance':balances[1]}
 def pre(self):
  self.qid+=1;self.session.headers.pop('Authorization',None);name='uml_'+uuid.uuid4().hex;pw=uuid.uuid4().hex+'Aa1!'
  code,b,_=self.call('user','POST','/api/auth/register',dict(username=name,password=pw,email=name+'@example.com',firstName='UML',lastName='Test'),sensitive=True)
  if code!=201:raise ValueError('User registration failed')
  code,b,_=self.call('user','POST','/api/auth/login',dict(username=name,password=pw),sensitive=True)
  if code!=200:raise ValueError('Original authentication failed')
  self.session.headers['Authorization']='Bearer '+b['token'];self.accounts=[]
  for kind,balance in [('Checking',25),('Savings',0)]:
   code,b,_=self.call('account','POST','/api/accounts',dict(accountType=kind,initialBalance=balance,currency='USD'))
   if code!=200:raise ValueError('Account creation failed')
   self.accounts.append(b)
  obs=self.snapshot()
  if obs!={'a_balance':25,'b_balance':0}:raise ValueError('Reset did not produce measured initial balances')
  self.current={'id':self.qid,'phase':self.phase,'initial':obs,'steps':[]}
 def step(self,action):
  transfer_status=None;transfer_id=None
  if action=='read_balances':
   code,b,eid=self.call('account','GET','/api/accounts/'+self.accounts[0]['id'])
  else:
   a,b=self.accounts if action!='b_to_a' else self.accounts[::-1]
   if action=='self_transfer':b=a
   payload=dict(fromAccountId=a['id'],toAccountId=b['id'],fromAccountNumber=a['accountNumber'],toAccountNumber=b['accountNumber'],amount=25,description='UML bounded transfer')
   code,b,eid=self.call('transfer','POST','/api/transfers',payload)
   if code==201:
    transfer_id=b['id'];row=self.database([('Transfers',transfer_id)])[0];transfer_status=row['status']
    if b['status']!=transfer_status:raise ValueError('Transfer response differs from persisted status')
  obs=self.snapshot();output={'http_status':code,'transfer_status':transfer_status,'observed':obs}
  self.current['steps'].append({'input':action,'output':output,'action_event':eid,'account_ids':[x['id'] for x in self.accounts],'transfer_id':transfer_id})
  return json.dumps(output,sort_keys=True,separators=(',',':'))
 def post(self):
  self.completed.append(self.current)
  with (self.dest/'queries.jsonl').open('a') as f:f.write(json.dumps(self.current)+'\n')
 def drain_trace(self):
  r=self.rt.roles['redis'].exec_run(['redis-cli','--json','XRANGE','banking-events','-','+'])
  if r.exit_code:raise RuntimeError('Redis stream observation failed')
  rows=json.loads(r.output);self.record('redis_stream',key='banking-events',rows=rows);return len(rows)
 def close(self):self.session.close()
