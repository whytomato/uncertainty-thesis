"""Configure the original Cosmos repositories, using official local DB gateway mode.
The vNext local database does not enforce account-key authentication; this value
is a non-secret SDK compatibility marker, not a credential or cloud configuration.
"""
from pathlib import Path
import json,base64,re,hashlib
root=Path(__file__).resolve().parents[3];w=root/'work/services-behavior-2026-11-04'
p=w/'config/banking-cosmos.compose.json';d=json.loads(p.read_text())
marker=base64.b64encode(b'local-emulator-authentication-not-enforced').decode()
for name in ['account-service','user-service','transaction-service','transfer-service','authority-service']:
 s=d['services'][name];s['environment'].update({'UseInMemoryDatabase':'false','CosmosDb__UseGateway':'true','CosmosDb__Endpoint':'','CosmosDb__ConnectionString':'AccountEndpoint=https://cosmos:8081/;AccountKey='+marker+';','SSL_CERT_FILE':'/research-ca.pem'})
 s.setdefault('volumes',[]).append(str(w/'certs/cosmos-ca-bundle.pem')+':/research-ca.pem:ro') if not any('/research-ca.pem' in str(v) for v in s.get('volumes',[])) else None
 s.setdefault('depends_on',{})['cosmos']={'condition':'service_started'}
p.write_text(json.dumps(d,indent=2))
tf=w/'repos/banking/infra/cloud/cosmos.tf';text=tf.read_text()
specs=[{'name':m.group(1),'partition':m.group(2)} for m in re.finditer(r'resource "azurerm_cosmosdb_sql_container" "[^"]+"\s*\{\s*name\s*=\s*"([^"]+)".*?partition_key_paths\s*=\s*\["([^"]+)"\]',text,re.S)]
assert len(specs)>=8
script='''from azure.cosmos import CosmosClient,PartitionKey
import json,base64
client=CosmosClient('https://cosmos:8081',credential=base64.b64encode(b'local-emulator-authentication-not-enforced').decode(),connection_verify='/research-ca.pem')
db=client.create_database_if_not_exists('BankingDemo')
specs='''+repr(specs)+'''
for s in specs:
 c=db.create_container_if_not_exists(id=s['name'],partition_key=PartitionKey(path=s['partition']))
 actual=c.read();assert actual['partitionKey']['paths']==[s['partition']]
 print(json.dumps({'container':s['name'],'partition':actual['partitionKey']['paths'],'created_or_read':True}),flush=True)
'''
(w/'provision_banking_cosmos.py').write_text(script)
(root/'outputs/services-behavior-2026-11-04/evidence/banking').mkdir(exist_ok=True)
(root/'outputs/services-behavior-2026-11-04/evidence/banking/cosmos-schema-source.json').write_text(json.dumps({'source':str(tf),'sha256':hashlib.sha256(tf.read_bytes()).hexdigest(),'containers':specs},indent=2))
print(len(specs),'original Terraform container definitions prepared')
