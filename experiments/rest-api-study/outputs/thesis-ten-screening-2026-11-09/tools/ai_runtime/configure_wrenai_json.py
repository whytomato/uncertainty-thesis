from common import *
import yaml
d=Deployment('wrenai',attach=True);p=d.dest/'config.yaml';docs=list(yaml.safe_load_all(p.read_text()));(d.dest/'config-before-json-object.yaml').write_text(p.read_text())
for doc in docs:
 if doc.get('type')=='llm':
  for model in doc['models']:model['kwargs']['response_format']={'type':'json_object'}
config=yaml.safe_dump_all(docs,sort_keys=False);p.write_text(config);old=d.role('api');(d.dest/'api-json-schema-unsupported.log').write_bytes(old.logs());env=dict(x.split('=',1) for x in old.attrs['Config']['Env']);old.stop(timeout=20);old.remove()
d.record('deployment_repair',reason='DeepSeek rejects json_schema. Use native model kwargs response_format=json_object; keep original parsing, SQL planning and actual database execution validation.')
d.run('api','ghcr.io/canner/wren-ai-service:0.29.3',env=env,aliases=['wren-ai-service'],port=(47301,5555),files={'/app/config.yaml':config});d.ready('api',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:5555/health")'],timeout=180)
