"""Live original gateway, JWT, Cosmos and Redis transfer acceptance. Synthetic data only."""
import json, os, secrets, subprocess, time, uuid
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[3]
W=ROOT/'work/services-behavior-2026-11-04'
OUT=ROOT/'outputs/services-behavior-2026-11-04/evidence/banking'
BASE='http://127.0.0.1:45600'

def main():
 OUT.mkdir(exist_ok=True); events=[]; session=requests.Session()
 def save(): (OUT/'events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2))
 def request(method,path,body=None):
  start=time.time();r=session.request(method,BASE+path,json=body,timeout=120,allow_redirects=False);end=time.time()
  try: data=r.json()
  except ValueError: data=r.text
  redacted_body=dict(body) if body else None
  if redacted_body and 'password' in redacted_body:redacted_body['password']='[redacted ephemeral password]'
  redacted_data=dict(data) if isinstance(data,dict) else data
  if isinstance(redacted_data,dict):
   for key in ['token','accessToken']: 
    if key in redacted_data:redacted_data[key]='[redacted bearer token]'
  events.append(dict(kind='http',start=start,end=end,time=end,seconds=end-start,method=method,url=BASE+path,status=r.status_code,request=redacted_body,response=redacted_data));save()
  return r.status_code,data
 def verified(case,**facts):events.append(dict(kind='verified',case=case,time=time.time(),facts=facts));save()
 username='research_'+uuid.uuid4().hex[:12];password=secrets.token_urlsafe(24)
 status,user=request('POST','/api/auth/register',dict(username=username,password=password,email=username+'@example.com',firstName='Research',lastName='Acceptance'))
 assert status==201,(status,user)
 status,auth=request('POST','/api/auth/login',dict(username=username,password=password));assert status==200,(status,auth)
 session.headers['Authorization']='Bearer '+auth['token'];password=None
 accounts=[]
 for kind,balance in [('Checking',1000),('Savings',100)]:
  status,account=request('POST','/api/accounts',dict(accountType=kind,initialBalance=balance,currency='USD'));assert status==200,(status,account);accounts.append(account)
 a,b=accounts
 payload=dict(fromAccountId=a['id'],toAccountId=b['id'],fromAccountNumber=a['accountNumber'],toAccountNumber=b['accountNumber'],amount=25,description='Research live dependency verification')
 status,transfer=request('POST','/api/transfers',payload);assert status==201 and transfer['status']=='Completed',(status,transfer)
 status,read=request('GET','/api/transfers/'+transfer['id']);assert status==200 and read['status']=='Completed'
 for account,balance in [(a,975),(b,125)]:
  status,read=request('GET','/api/accounts/'+account['id']);assert status==200 and read['balance']==balance,(status,read)
  status,transactions=request('GET','/api/transactions/account/'+account['id']);assert status==200,(status,transactions)
  assert any(t.get('relatedTransactionId')==transfer['id'] for t in transactions),transactions
 verified('banking_transfer_http_readback',transfer_id=transfer['id'],account_ids=[a['id'],b['id']],expected_balances=[975,125])
 negative=payload|{'toAccountId':a['id'],'toAccountNumber':a['accountNumber']}
 status,error=request('POST','/api/transfers',negative);assert status==400,(status,error)
 verified('banking_reject_self_transfer',status=400)
 # Read documents through the independent Python Cosmos SDK, not the service repositories.
 script="""import json,base64
from azure.cosmos import CosmosClient
c=CosmosClient('https://cosmos:8081',credential=base64.b64encode(b'local-emulator-authentication-not-enforced').decode())
db=c.get_database_client('BankingDemo')
"""
 script+='specs='+repr([(a['id'],975),(b['id'],125)])+'\n'
 script+="""for ident,balance in specs:
 d=db.get_container_client('Accounts').read_item(ident,partition_key=ident)
 assert d['balance']==balance,d
 print(json.dumps({'container':'Accounts','id':ident,'balance':d['balance']}))
"""
 script+='ident='+repr(transfer['id'])+'\n'
 script+="""d=db.get_container_client('Transfers').read_item(ident,partition_key=ident)
assert d['status']=='Completed',d
print(json.dumps({'container':'Transfers','id':ident,'status':d['status']}))
"""
 docker=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker'];env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
 result=subprocess.run(docker+['run','--rm','-i','--network','research-banking-default','-e','REQUESTS_CA_BUNDLE=/research-ca.pem','-v',str(W/'certs/cosmos-ca-bundle.pem')+':/research-ca.pem:ro','--entrypoint','python','research-banking-account-opening-service','-'],input=script,text=True,capture_output=True,env=env,timeout=90)
 assert result.returncode==0,result.stderr
 docs=[json.loads(l) for l in result.stdout.splitlines() if l.startswith('{')];assert len(docs)==3
 events.append(dict(kind='database_read',time=time.time(),store='Cosmos',documents=docs));save()
 redis=subprocess.check_output(docker+['exec','research-banking-redis-1','redis-cli','--scan'],text=True,env=env)
 streams=[]
 for key in redis.splitlines():
  kind=subprocess.check_output(docker+['exec','research-banking-redis-1','redis-cli','TYPE',key],text=True,env=env).strip()
  if kind=='stream':
   raw=subprocess.check_output(docker+['exec','research-banking-redis-1','redis-cli','--raw','XRANGE',key,'-','+'],text=True,env=env)
   matching=[]
   for line in raw.splitlines():
    try: event=json.loads(line)
    except ValueError: continue
    if isinstance(event,dict) and event.get('eventType')=='TransferInitiated':
     data=event.get('data',{})
     if data.get('fromAccountId')==a['id'] and data.get('toAccountId')==b['id'] and data.get('amount')==25:matching.append(event)
   if matching:streams.append(dict(key=key,events=matching))
 assert streams,'No Redis TransferInitiated event matches the tested account pair and amount'
 events.append(dict(kind='middleware_read',time=time.time(),store='Redis Streams',streams=streams));save()
 verified('banking_cosmos_and_redis_readback',documents=docs,streams=streams,transfer_id=transfer['id'])
 print('PASS: original JWT + transfer + Cosmos balances + Redis stream:',transfer['id'])

if __name__=='__main__':main()
