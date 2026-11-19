"""Read-only live endpoints and Docker runtime inventory, without environment secrets."""
from pathlib import Path
import json,subprocess,os,datetime,urllib.request,urllib.error,concurrent.futures
root=Path(__file__).resolve().parents[3];out=root/'outputs/services-behavior-2026-11-04/evidence';out.mkdir(exist_ok=True)
urls={'petclinic':'http://127.0.0.1:41080','travel':'http://127.0.0.1:41580','quarkus':'http://127.0.0.1:42000','boutique':'http://127.0.0.1:45100','otel':'http://127.0.0.1:45200','aks-store':'http://127.0.0.1:45380','aks-admin':'http://127.0.0.1:45381','shopping':'http://127.0.0.1:45580','banking':'http://127.0.0.1:45680','smartfix':'http://127.0.0.1:45780','eshop':'http://localhost:5045','eshop-dashboard':'http://127.0.0.1:45800'}
def check(pair):
 name,url=pair
 try:
  with urllib.request.urlopen(url,timeout=6) as r:body=r.read();return dict(system=name,url=url,status=r.status,bytes=len(body))
 except Exception as e:return dict(system=name,url=url,error=type(e).__name__)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:endpoints=list(pool.map(check,urls.items()))
containers=[]
for vm in ['travel-atlas','services-lab']:
 cmd=[str(root/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp',vm,'docker']
 env=os.environ|{'LIMA_HOME':str(root/'work/lima')}
 ps=subprocess.run(cmd+['ps','-aq'],capture_output=True,text=True,env=env,timeout=30)
 ids=ps.stdout.split()
 if not ids:continue
 result=subprocess.run(cmd+['inspect',*ids],capture_output=True,text=True,env=env,timeout=30)
 if result.returncode:raise RuntimeError('inspect failed: '+vm)
 for x in json.loads(result.stdout):
  if not x.get('Name','').startswith(('/research-','/postgres-','/redis-','/eventbus-','/mobile-bff-','/tunnel-proxy-')):continue
  containers.append(dict(vm=vm,name=x['Name'],image=x['Config']['Image'],image_id=x['Image'],image_manifest=x.get('ImageManifestDescriptor'),state={k:x['State'].get(k) for k in ['Status','Running','ExitCode','StartedAt','OOMKilled']},health=x['State'].get('Health',{}).get('Status'),restart_count=x['RestartCount'],ports=x['NetworkSettings'].get('Ports'),mounts=[{k:m.get(k) for k in ['Type','Name','Source','Destination','RW']} for m in x['Mounts']]))
doc=dict(collected_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),endpoints=endpoints,containers=containers,limits=['HTTP page status is not a business acceptance result','Environment variables and credentials intentionally excluded'])
(out/'runtime-snapshot.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2));print('HTTP endpoints:',len(endpoints),'containers:',len(containers))
