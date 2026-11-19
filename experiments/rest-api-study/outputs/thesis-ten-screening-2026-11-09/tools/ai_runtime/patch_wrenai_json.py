from common import *
import yaml,subprocess
d=Deployment('wrenai',attach=True);repo=ROOT/'work/thesis-ten-screening-2026-11-09/repos/wrenai';path=repo/'wren-ai-service/src/providers/llm/litellm.py';s=path.read_text()
if 'json_schema_compat' not in s:
 s=s.replace('import os\n','import os\nimport json\nfrom jsonschema import validate as validate_json_schema\n')
 needle='            allowed_openai_params = generation_kwargs.get('
 s=s.replace(needle,'''            # Explicit opt-in for providers supporting JSON objects but not strict schemas.
            schema = None
            if generation_kwargs.pop("json_schema_compat", False):
                response_format = generation_kwargs.get("response_format", {})
                if response_format.get("type") == "json_schema":
                    schema = response_format["json_schema"]["schema"]
                    generation_kwargs["response_format"] = {"type": "json_object"}
                    openai_formatted_messages.append({
                        "role": "user",
                        "content": "Return only JSON conforming to this JSON Schema: " + json.dumps(schema),
                    })

'''+needle)
 s=s.replace('            return {\n                "replies": [', '''            if schema is not None:
                for response in completions:
                    validate_json_schema(json.loads(extract_braces_content(response.content)), schema)

            return {
                "replies": [''')
 path.write_text(s)
patch=subprocess.check_output(['git','diff','--','wren-ai-service/src/providers/llm/litellm.py'],cwd=repo,text=True);(d.dest/'deepseek-json-schema-compat.patch').write_text(patch)
p=d.dest/'config.yaml';docs=list(yaml.safe_load_all(p.read_text()))
for doc in docs:
 if doc.get('type')=='llm':
  for model in doc['models']:model['kwargs'].pop('response_format',None);model['kwargs']['json_schema_compat']=True
config=yaml.safe_dump_all(docs,sort_keys=False);p.write_text(config);old=d.role('api');(d.dest/'api-json-object-global-failure.log').write_bytes(old.logs());env=dict(x.split('=',1) for x in old.attrs['Config']['Env']);old.stop(timeout=20);old.remove()
d.record('deployment_repair',reason='Global json_object breaks plain-text stages. Explicit per-schema compatibility patch preserves plain stages, appends original schema and locally validates returned JSON; no output substitution.',patch='deepseek-json-schema-compat.patch',source_sha256=hashlib.sha256(s.encode()).hexdigest(),docs='https://api-docs.deepseek.com/guides/json_mode/')
d.run('api','ghcr.io/canner/wren-ai-service:0.29.3',env=env,aliases=['wren-ai-service'],port=(47301,5555),files={'/app/config.yaml':config,'/src/providers/llm/litellm.py':s});d.ready('api',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:5555/health")'],timeout=180)
