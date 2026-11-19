from common import *
d=Deployment('banking');names=['cosmos','redis','user-service','account-service','transaction-service','transfer-service','authority-service','event-processor','budget-service','ai-service','chatbot-service','account-opening-service','gateway','ui-app']
missing=[]
for name in names:
 try:d.c.containers.get('research-banking-'+name+'-1')
 except docker.errors.NotFound:missing.append(name)
if missing:
 config=json.loads((ROOT/'work/services-behavior-2026-11-04/config/banking-cosmos.compose.json').read_text())
 for role in names:config['services'][role]['restart']='no'
 env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')};cmd=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker','compose','-f','-','up','-d','--no-build','--no-deps']+names
 with (d.dest/'compose-recreate.log').open('w') as log:
  result=subprocess.run(cmd,input=json.dumps(config),text=True,env=env,stdout=log,stderr=subprocess.STDOUT)
 assert result.returncode==0,'Inspect compose-recreate.log'
 d.record('recreated_original_services',roles=names,source='original banking-cosmos.compose.json',scope='No Foundry worker/copilot started')
for name in names:
 x=d.c.containers.get('research-banking-'+name+'-1');assert x.labels.get('com.docker.compose.project')=='research-banking';x.update(restart_policy={'Name':'no'});x.start();d.state['roles'][name]=x.id;d.state['volumes'] += [m['Name'] for m in x.attrs.get('Mounts',[]) if m['Type']=='volume'];d.save();d.record('adopted_original_container',role=name,id=x.id,image_id=x.image.id)
 if name=='cosmos':
  deadline=time.time()+180
  while time.time()<deadline:
   x.reload();health=x.attrs['State'].get('Health',{}).get('Status')
   if health in ['healthy',None]:break
   if x.status=='exited':raise RuntimeError('Cosmos exited')
   time.sleep(3)
unused=d.c.networks.get(d.state['network']);d.state['network']=d.c.networks.get('research-banking-default').id;d.state['preserve_network']=True;unused.remove();d.save()
deadline=time.time()+180
while time.time()<deadline:
 try:
  r=requests.post('http://127.0.0.1:45600/api/auth/login',json={'username':'nonexistent-readiness','password':'not-a-user'},timeout=5)
  if r.status_code in [400,401,404]:break
 except requests.RequestException:pass
 time.sleep(3)
else:d.logs();raise RuntimeError('banking auth did not become ready')
d.record('deployed',scope='14 original core roles; Foundry worker/copilot intentionally remain unconfigured and not accepted. Real Cosmos + Redis and JWT/business APIs.')
print('Banking core ready',flush=True)

raw=(ROOT/'work/services-behavior-2026-11-04/certs/cosmos-ca-bundle.pem').read_bytes();buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w') as tar:
 info=tarfile.TarInfo('research-ca.pem');info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
d.role('account-opening-service').put_archive('/tmp',buf.getvalue());d.record('database_probe_ca',source='original deployed CA bundle',sha256=hashlib.sha256(raw).hexdigest(),path='/tmp/research-ca.pem')
