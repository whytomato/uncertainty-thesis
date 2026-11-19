from common import *
d=Deployment('banking',attach=True);r={'time':time.time(),'database':{'engine':'Azure Cosmos DB Linux emulator','scope':'original emulator with actual Accounts/Transfers documents; not cloud HA acceptance'}}
code="""from azure.cosmos import CosmosClient
import json,base64
c=CosmosClient('https://cosmos:8081',credential=base64.b64encode(b'local-emulator-authentication-not-enforced').decode(),connection_verify=True);db=c.get_database_client('BankingDemo');print(json.dumps([{'id':x['id'],'partitionKey':x.get('partitionKey')} for x in db.list_containers()]))"""
x=d.role('account-opening-service').exec_run(['python','-c',code],environment={'REQUESTS_CA_BUNDLE':'/tmp/research-ca.pem'});assert x.exit_code==0;r['database']['containers']=json.loads(x.output)
x=d.role('redis').exec_run(['redis-cli','INFO']);r['redis_info']=x.output.decode();(d.dest/'application-runtime-details.json').write_text(json.dumps(r,indent=2))
