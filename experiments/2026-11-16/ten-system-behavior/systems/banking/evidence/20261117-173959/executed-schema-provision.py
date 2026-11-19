from azure.cosmos import CosmosClient,PartitionKey
import json,base64
client=CosmosClient('https://cosmos:8081',credential=base64.b64encode(b'local-emulator-authentication-not-enforced').decode(),connection_verify='/tmp/research-ca.pem')
db=client.create_database_if_not_exists('BankingDemo')
specs=[{'name': 'Users', 'partition': '/id'}, {'name': 'Accounts', 'partition': '/id'}, {'name': 'Transactions', 'partition': '/accountId'}, {'name': 'Transfers', 'partition': '/id'}, {'name': 'login-audits', 'partition': '/id'}, {'name': 'ChatSessions', 'partition': '/userId'}, {'name': 'account-applications', 'partition': '/id'}, {'name': 'copilot-approvals', 'partition': '/requesterId'}, {'name': 'authority-policy', 'partition': '/id'}, {'name': 'copilot-sessions', 'partition': '/sessionId'}, {'name': 'copilot-artifacts', 'partition': '/sessionId'}, {'name': 'copilot-traces', 'partition': '/runId'}]
for s in specs:
 c=db.create_container_if_not_exists(id=s['name'],partition_key=PartitionKey(path=s['partition']))
 actual=c.read();assert actual['partitionKey']['paths']==[s['partition']]
 print(json.dumps({'container':s['name'],'partition':actual['partitionKey']['paths'],'created_or_read':True}),flush=True)
