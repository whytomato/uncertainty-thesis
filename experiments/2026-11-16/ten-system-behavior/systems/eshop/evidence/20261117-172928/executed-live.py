"""Fresh eShop service chain; original built binaries, new PostgreSQL/RabbitMQ/Redis."""
import sys,os,time,json,uuid,subprocess,shutil,socket,traceback,hashlib,re,base64
from pathlib import Path
from urllib.parse import urlencode,urljoin,urlsplit,parse_qs
import requests
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
sys.path.insert(0,str(BASE/'outputs/services-behavior-2026-11-04/tools'))
from eshop_live_auth import Form
ROOT=Path(__file__).resolve().parent;REPO=BASE/'work/services-behavior-2026-11-04/repos/eshop';DOTNET=BASE/'work/services-behavior-2026-11-04/dotnet/dotnet'
class EShopRuntime(Runtime):
 def __init__(self,dest):super().__init__(dest,'eshop');self.processes={};self.handles=[]
 def sql(self,db,query):
  r=self.roles['postgres'].exec_run(['psql','-U','postgres','-d',db,'-At','-c',query]);self.events.append({'sql':query,'database':db,'exit_code':r.exit_code,'output':r.output.decode()});self.save()
  if r.exit_code:raise RuntimeError('SQL failed, see runtime.json')
  return r.output.decode().strip()
 def start(self):
  self.start_network();self.run('postgres','ankane/pgvector:latest',env={'POSTGRES_PASSWORD':'UmlLocalOnly2026'},port=(49232,5432),volume_paths=['/var/lib/postgresql/data'])
  deadline=time.monotonic()+90
  while self.roles['postgres'].exec_run(['pg_isready','-U','postgres']).exit_code:
   if time.monotonic()>deadline:raise RuntimeError('PostgreSQL readiness failed')
   time.sleep(1)
  for db in ['identitydb','catalogdb','orderingdb']:self.sql('postgres','CREATE DATABASE '+db)
  self.run('rabbitmq','rabbitmq:4.3.2-management-alpine',env={'RABBITMQ_DEFAULT_USER':'uml','RABBITMQ_DEFAULT_PASS':'UmlLocalOnly2026'},port=(49272,5672),additional_ports=[(49273,15672)],volume_paths=['/var/lib/rabbitmq'])
  deadline=time.monotonic()+90
  while self.roles['rabbitmq'].exec_run(['rabbitmq-diagnostics','-q','ping'],user='rabbitmq').exit_code:
   if time.monotonic()>deadline:raise RuntimeError('RabbitMQ readiness failed')
   time.sleep(1)
  self.run('redis','redis:8.6',port=(49279,6379),volume_paths=['/data'])
  for svc,port in [('Identity.API',49223),('Catalog.API',49222),('Basket.API',49221),('Ordering.API',49224),('PaymentProcessor',49226)]:self.native(svc,port)
  for url in ['http://127.0.0.1:49223/.well-known/openid-configuration','http://127.0.0.1:49222/api/catalog/items?api-version=1.0','http://127.0.0.1:49224/health']:self.ready_http(url)
 def ready_http(self,url,timeout=90):
  deadline=time.monotonic()+timeout
  while time.monotonic()<deadline:
   for svc,p in self.processes.items():
    if p.poll() is not None:raise RuntimeError(f'{svc} exited with {p.returncode}; original log retained')
   try:
    if requests.get(url,timeout=3).status_code==200:return
   except requests.RequestException:pass
   time.sleep(1)
  raise RuntimeError('Native service readiness timeout: '+url)
 def native(self,svc,port,extra=None):
  s=socket.socket();s.bind(('127.0.0.1',port));s.close();self.ports.append(port)
  folder=self.dest/'native'/svc
  if not folder.exists():shutil.copytree(REPO/'artifacts/bin'/svc/'debug',folder)
  env=os.environ|{'DOTNET_ROOT':str(DOTNET.parent),'DOTNET_CLI_TELEMETRY_OPTOUT':'1','ASPNETCORE_ENVIRONMENT':'Development','DOTNET_ENVIRONMENT':'Development','ASPNETCORE_URLS':f'http://127.0.0.1:{port}','ConnectionStrings__eventbus':'amqp://uml:UmlLocalOnly2026@127.0.0.1:49272','ConnectionStrings__redis':'127.0.0.1:49279','ConnectionStrings__basket':'127.0.0.1:49279','ConnectionStrings__textEmbeddingModel':'','OllamaEnabled':'false','Identity__Url':'http://127.0.0.1:49223','Identity__Audience':'basket' if svc=='Basket.API' else 'ordering','OrderingApiClient':'http://127.0.0.1:49224','BasketApiClient':'http://127.0.0.1:49221','WebAppClient':'http://127.0.0.1:49280','WebhooksWebClient':'http://127.0.0.1:49281','WebhooksApiClient':'http://127.0.0.1:49282','BackgroundTaskOptions__GracePeriodTime':'0','BackgroundTaskOptions__CheckUpdateTime':'1','PaymentOptions__PaymentSucceeded':'true','OTEL_SDK_DISABLED':'true'}
  for db in ['identitydb','catalogdb','orderingdb']:env['ConnectionStrings__'+db]=f'Host=127.0.0.1;Port=49232;Database={db};Username=postgres;Password=UmlLocalOnly2026'
  if svc not in ['Ordering.API','Basket.API']:
   env.pop('Identity__Url');env.pop('Identity__Audience')
  env.update(extra or {});log=(self.dest/(svc+'.log')).open('a');self.handles.append(log)
  p=subprocess.Popen([str(DOTNET),str(folder/(svc+'.dll'))],cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);self.processes[svc]=p
  self.events.append({'native':svc,'pid':p.pid,'port':port,'dll_sha256':hashlib.sha256((folder/(svc+'.dll')).read_bytes()).hexdigest(),'profile':'new DBs; grace 0, poll 1 second; payment simulator','overrides':extra or {}});self.save()
 def close(self):
  for svc,p in reversed(list(self.processes.items())):
   if p.poll() is None:p.terminate();p.wait(timeout=30)
  for h in self.handles:h.close()
  (self.dest/'native-cleanup.json').write_text(json.dumps({svc:{'pid':p.pid,'returncode':p.returncode} for svc,p in self.processes.items()},indent=2))
  super().close()
class Evidence:
 def __init__(self,dest):self.dest=dest;self.events=[];self.session=requests.Session()
 def save(self):(self.dest/'events.json').write_text(json.dumps(self.events,indent=2))
 def request(self,method,path,body=None,requestid=None):
  headers={'x-requestid':requestid or str(uuid.uuid4())};r=self.session.request(method,'http://127.0.0.1:49224/api/orders'+path,json=body,headers=headers,timeout=30)
  try:b=r.json()
  except ValueError:b=r.text
  self.events.append({'kind':'http','method':method,'path':path,'request':body,'status':r.status_code,'response':b});self.save();return r.status_code,b
 def auth(self):
  source=(REPO/'src/Identity.API/UsersSeed.cs').read_text();secret=re.search(r'CreateAsync\(alice,\s*"([^\"]+)"\)',source).group(1)
  url='http://127.0.0.1:49223/connect/authorize?'+urlencode({'client_id':'orderingswaggerui','redirect_uri':'http://127.0.0.1:49224/swagger/oauth2-redirect.html','response_type':'token','scope':'orders','state':uuid.uuid4().hex});method='GET';data=None
  for _ in range(12):
   r=self.session.request(method,url,data=data,allow_redirects=False,timeout=30);self.events.append({'kind':'auth_http','path':urlsplit(url).path,'status':r.status_code});self.save();loc=r.headers.get('Location')
   if loc:
    fragment=parse_qs(urlsplit(loc).fragment)
    if 'access_token' in fragment:
     access=fragment['access_token'][0];self.session.headers['Authorization']='Bearer '+access;return json.loads(base64.urlsafe_b64decode(access.split('.')[1]+'==='))['sub']
    url=urljoin(url,loc);method='GET';data=None;continue
   form=Form();form.feed(r.text)
   if r.status_code==200 and 'name="Password"' in r.text:data=form.fields|{'Username':'alice','Password':secret,'button':'login'};url=urljoin(url,form.action or url);method='POST';continue
   raise RuntimeError('Original OAuth failed, see redacted events')
  raise RuntimeError('OAuth redirect limit')
 def wait(self,number,target):
  end=time.monotonic()+120;seen=[]
  while time.monotonic()<end:
   code,body=self.request('GET',f'/{number}?api-version=1.0');assert code==200
   status=body['status'];seen.append(status)
   if status==target:return seen
   time.sleep(.2)
  raise AssertionError('Order did not reach '+target+': '+str(seen[-10:]))
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=EShopRuntime(dest);ev=Evidence(dest)
 frozen_dir=ROOT.parents[2]/'eshop-uml-behavior';frozen=frozen_dir/(frozen_dir/'LATEST').read_text().strip()/'model.json';digest=hashlib.sha256(frozen.read_bytes()).hexdigest()
 (dest/'validation-plan.json').write_text(json.dumps({'domain_model_sha256':digest,'scenarios':['submit-cancel-read','submit-confirm-stock-pay-ship-read','submit-stock-reject-read','submit-payment-fail-read'],'independent_of_domain_learning':True},indent=2))
 try:
  shutil.copyfile(__file__,dest/'executed-live.py')
  rt.start();user=ev.auth();catalog=requests.get('http://127.0.0.1:49222/api/catalog/items?api-version=1.0',timeout=20).json()['data'];item=catalog[0]
  def create(qty):
   code,old=ev.request('GET','/?api-version=1.0');assert code==200;ids={o['orderNumber'] for o in old}
   body=dict(userId=user,userName='alice',city='UML City',street='1 UML Road',state='Test',country='Test',zipCode='00000',cardNumber='XXXXXXXXXXXX0005',cardHolderName='Synthetic User',cardExpiration='2029-12-31T00:00:00Z',cardSecurityNumber='000',cardTypeId=1,buyer=user,items=[dict(id=str(uuid.uuid4()),productId=item['id'],productName=item['name'],unitPrice=item['price'],oldUnitPrice=0,quantity=qty,pictureUrl='')])
   code,b=ev.request('POST','/?api-version=1.0',body);assert code==200,(code,b)
   code,rows=ev.request('GET','/?api-version=1.0');new=[o for o in rows if o['orderNumber'] not in ids];assert len(new)==1;return new[0]['orderNumber']
  outcomes=[]
  first=create(1);code,b=ev.request('PUT','/cancel?api-version=1.0',{'orderNumber':first});assert code==200,(code,b);outcomes.append({'scenario':'cancel','id':first,'observed':ev.wait(first,'Cancelled')})
  rt.native('OrderProcessor',49225)
  normal=create(2);seen=ev.wait(normal,'Paid');code,b=ev.request('PUT','/ship?api-version=1.0',{'orderNumber':normal});assert code==200,(code,b);outcomes.append({'scenario':'ship','id':normal,'observed':seen+ev.wait(normal,'Shipped')})
  rejected=create(1000000);outcomes.append({'scenario':'stock_rejected','id':rejected,'observed':ev.wait(rejected,'Cancelled')})
  p=rt.processes['PaymentProcessor'];p.terminate();p.wait(timeout=30);time.sleep(.3);rt.native('PaymentProcessor',49226,{'PaymentOptions__PaymentSucceeded':'false'})
  failed=create(1);outcomes.append({'scenario':'payment_failed','id':failed,'observed':ev.wait(failed,'Cancelled')})
  sql=rt.sql('orderingdb','SELECT row_to_json(t) FROM (SELECT "Id","OrderStatus" FROM ordering.orders ORDER BY "Id") t');stored=[json.loads(x) for x in sql.splitlines()]
  expected={first:'Cancelled',normal:'Shipped',rejected:'Cancelled',failed:'Cancelled'}
  for n,status in expected.items():assert next(x['OrderStatus'] for x in stored if x['Id']==n)==status
  assert hashlib.sha256(frozen.read_bytes()).hexdigest()==digest
  result={'passed':True,'domain_model_sha256':digest,'scenarios':outcomes,'database_rows':stored,'original_authentication':True,'new_databases':True,'payment':'original simulator','limits':'No claim of real charge; domain validation and API-chain validation kept separate.'}
  (dest/'result.json').write_text(json.dumps(result,indent=2));(ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:ev.session.close();rt.close()
if __name__=='__main__':main()
