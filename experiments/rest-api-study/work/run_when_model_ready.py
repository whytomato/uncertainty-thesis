import urllib.request,json,time,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent.parent
e=root/'work/evidence/travel-agent-continuation'
deadline=time.monotonic()+1200
while True:
 with urllib.request.urlopen('http://127.0.0.1:11435/api/tags',timeout=10) as r:tags=json.load(r)
 if any(m['name']=='qwen3-vl:8b-instruct' for m in tags['models']):break
 if time.monotonic()>deadline:raise TimeoutError('Instruct model download did not complete')
 time.sleep(10)
(e/'final-model-inventory.json').write_text(json.dumps(tags,indent=2))
for model,name in [('qwen3-vl:8b-instruct','instruct-model-show.json'),('nomic-embed-text','embedding-model-show.json')]:
 req=urllib.request.Request('http://127.0.0.1:11435/api/show',json.dumps({'model':model}).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=30) as r:obj=json.load(r)
 (e/name).write_text(json.dumps(obj,indent=2))
with (e/'central-baseline-tests.log').open('w') as f:
 run=subprocess.run([root/'work/runtime/research-venv/bin/python','-m','unittest','discover','-s','outputs/tests','-p','test_travel_agent_live.py','-v'],cwd=root,stdout=f,stderr=subprocess.STDOUT)
print('Travel original memory baseline suite exit:',run.returncode,flush=True)
sys.exit(run.returncode)
