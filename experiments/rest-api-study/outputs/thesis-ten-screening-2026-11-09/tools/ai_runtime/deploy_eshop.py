from common import *
import runpy
os.environ['ConnectionStrings__chatModel']='Endpoint=http://127.0.0.1:47192/v1;Key=research-runtime;Model=deepseek-flash;IsAzure=false'
os.environ['ConnectionStrings__textEmbeddingModel']='Endpoint=http://127.0.0.1:47191/v1;Key=unused;Model=all-minilm;IsAzure=false'
d=Deployment('eshop',attach='--resume' in sys.argv);sys.path.insert(0,str(ROOT/'outputs/services-behavior-2026-11-04/tools'));runpy.run_path(str(ROOT/'outputs/services-behavior-2026-11-04/tools/start_eshop.py'))
w=ROOT/'work/services-behavior-2026-11-04';env=os.environ|{'DOTNET_ROOT':str(w/'dotnet'),'DOTNET_CLI_HOME':str(w/'dotnet-home')};args=[str(w/'dotnet/dotnet'),'dnx','--yes','aspire.cli@13.6.0','--','describe','--apphost',str(w/'repos/eshop/src/eShop.AppHost/eShop.AppHost.csproj'),'--format','Json','--non-interactive','--nologo'];deadline=time.time()+240
while time.time()<deadline:
 try:
  p=subprocess.run(args,capture_output=True,text=True,env=env,timeout=45);data=json.loads(p.stdout);rows=data['resources']
  if any(r.get('displayName')=='webapp' and r.get('state')=='Running' for r in rows) and all(r.get('state')=='Running' for r in rows if r.get('resourceType')=='Container'):break
 except (ValueError,KeyError,subprocess.TimeoutExpired):pass
 time.sleep(5)
else:raise RuntimeError('Aspire not ready')
safe=[{k:r.get(k) for k in ['name','displayName','resourceType','state','healthStatus','urls','volumes','relationships']} for r in rows];(d.dest/'native-resources.json').write_text(json.dumps(safe,indent=2));(d.dest/'native-process-registry.json').write_bytes((w/'processes/processes.json').read_bytes())
for r in rows:
 if r.get('resourceType','').lower()=='container':
  x=d.c.containers.get(r['name']);x.update(restart_policy={'Name':'no'});d.state['roles'][r['displayName']]=x.id;d.save();d.state['volumes'] += [m['Name'] for m in x.attrs.get('Mounts',[]) if m['Type']=='volume']
d.save();d.record('native_launch',model='deepseek-flash',embedding='all-minilm',credential_scope='local memory relay placeholder; actual key absent',model_env_inheritance_unverified=True)
print([(r['displayName'],r['state']) for r in safe])
