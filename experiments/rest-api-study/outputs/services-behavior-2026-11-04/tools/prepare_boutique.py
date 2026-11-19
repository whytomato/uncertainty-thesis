"""Translate the pinned upstream Deployments to a local Compose network.
Keep original images, environment and internal DNS. No replacement handlers.
"""
import json
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[3]
WORK=ROOT/'work/services-behavior-2026-11-04'
source=WORK/'repos/boutique/release/kubernetes-manifests.yaml'
services={}
for doc in yaml.safe_load_all(source.read_text()):
 if not doc or doc.get('kind')!='Deployment':continue
 name=doc['metadata']['name'];containers=doc['spec']['template']['spec']['containers']
 assert len(containers)==1,name
 c=containers[0]
 env={e['name']:e['value'] for e in c.get('env',[]) if 'value' in e}
 assert len(env)==len(c.get('env',[])),name
 service={'image':c['image'],'environment':env,'restart':'unless-stopped','labels':{'research.system':'boutique'}}
 if 'command' in c:service['entrypoint']=c['command']
 if 'args' in c:service['command']=c['args']
 if name=='frontend':service['ports']=['127.0.0.1:45100:8080']
 if name=='loadgenerator':service['profiles']=['load-test']
 if name=='redis-cart':service['volumes']=['cart-data:/data']
 services[name]=service
out=WORK/'config/boutique.compose.json'
out.write_text(json.dumps({'name':'research-boutique','services':services,'volumes':{'cart-data':{}}},indent=2))
print(out)
print('Services:',', '.join(services))
