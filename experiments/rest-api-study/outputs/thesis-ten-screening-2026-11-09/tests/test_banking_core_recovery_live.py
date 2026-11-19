"""Actual JWT, Cosmos before/after balances, Redis transfer event and outage recovery."""
import sys,traceback,base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('banking',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:45600'
def request(method,path,body=None,**kw):return e.http(method,base+path,body,**kw)
def cosmos(accounts,label):
 code="""import json,base64
from azure.cosmos import CosmosClient
c=CosmosClient('https://cosmos:8081',credential=base64.b64encode(b'local-emulator-authentication-not-enforced').decode(),connection_verify=True)
db=c.get_database_client('BankingDemo')
"""+'specs='+repr(accounts)+"\nresult=[]\nfor container,ident in specs:\n d=db.get_container_client(container).read_item(ident,partition_key=ident);result.append({k:v for k,v in d.items() if k in ['id','balance','status','amount','accountId','fromAccountId','toAccountId']})\nprint(json.dumps(result))"
 x=d.role('account-opening-service');r=x.exec_run(['python','-c',code],environment={'REQUESTS_CA_BUNDLE':'/tmp/research-ca.pem'});assert r.exit_code==0,r.output.decode();rows=json.loads(r.output);e.record('database_read',database='Cosmos BankingDemo',query=accounts,rows=rows,label=label);return rows
try:
 username='week_'+uuid.uuid4().hex[:12];password=uuid.uuid4().hex+'Aa1!';s,user=request('POST','/api/auth/register',dict(username=username,password=password,email=username+'@example.com',firstName='Research',lastName='Acceptance'),sensitive=True);assert s==201
 s,auth=request('POST','/api/auth/login',dict(username=username,password=password),sensitive=True);assert s==200;e.session.headers['Authorization']='Bearer '+auth['token'];password=None
 accounts=[]
 for kind,balance in [('Checking',1000),('Savings',100)]:
  s,account=request('POST','/api/accounts',dict(accountType=kind,initialBalance=balance,currency='USD'));assert s==200;accounts.append(account)
 a,b=accounts;specs=[('Accounts',a['id']),('Accounts',b['id'])];before=cosmos(specs,'before transfer');assert [x['balance'] for x in before]==[1000,100]
 payload=dict(fromAccountId=a['id'],toAccountId=b['id'],fromAccountNumber=a['accountNumber'],toAccountNumber=b['accountNumber'],amount=25,description='Sequential real dependency verification');s,transfer=request('POST','/api/transfers',payload);assert s==201 and transfer['status']=='Completed';after=cosmos(specs+[('Transfers',transfer['id'])],'after transfer');assert [x['balance'] for x in after[:2]]==[975,125] and after[2]['status']=='Completed'
 r=d.role('redis').exec_run(['redis-cli','--scan']);keys=r.output.decode().splitlines();matched=[]
 for key in keys:
  r=d.role('redis').exec_run(['redis-cli','TYPE',key])
  if r.output.strip()!=b'stream':continue
  r=d.role('redis').exec_run(['redis-cli','--raw','XRANGE',key,'-','+'])
  for line in r.output.decode().splitlines():
   try:event=json.loads(line)
   except ValueError:continue
   if isinstance(event,dict) and event.get('eventType')=='TransferInitiated' and event.get('data',{}).get('fromAccountId')==a['id']:matched.append({'stream':key,'event':event})
 assert matched;e.record('middleware_read',store='Redis Streams',matching_events=matched);e.verified('transfer_cosmos_balances_and_redis',before=before,after=after,transfer_id=transfer['id'],matching_events=matched)
 before=cosmos(specs,'before rejected self-transfer');s,error=request('POST','/api/transfers',payload|{'toAccountId':a['id'],'toAccountNumber':a['accountNumber']});assert s==400;after=cosmos(specs,'after rejected self-transfer');assert before==after;e.verified('invalid_transfer_no_balance_change',before=before,after=after,response=error)
 before=cosmos(specs,'before account service outage');d.role('account-service').stop(timeout=15);e.record('fault_injection',service='account-service',action='stop')
 try:s,error=request('GET','/api/accounts/'+a['id']);assert s>=500,(s,error)
 finally:d.role('account-service').start();e.record('recovery',service='account-service',action='start')
 deadline=time.time()+60
 while time.time()<deadline:
  s,account=request('GET','/api/accounts/'+a['id'])
  if s==200:break
  time.sleep(2)
 assert s==200 and account['balance']==975;after=cosmos(specs,'after account service recovery');assert before==after;e.verified('account_outage_recovery_cosmos_unchanged',before=before,after=after,api_readback=account)
 before=cosmos(specs,'before unavailable Foundry risk call');s,risk=e.http('POST','http://127.0.0.1:45622/detect',dict(transactionId='research-risk-'+uuid.uuid4().hex,accountId=a['id'],amount=25,type='Transfer',category='Transfer',description='Provider availability test'));assert s==503 and 'riskScore' not in risk;after=cosmos(specs,'after unavailable Foundry risk call');assert before==after;e.verified('foundry_missing_is_503_not_zero_risk',before=before,after=after,response=risk)
 e.finish(real_deepseek=False,foundry_accepted=False,core_dependencies=True)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
