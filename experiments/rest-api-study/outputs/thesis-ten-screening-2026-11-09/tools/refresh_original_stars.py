from pathlib import Path
import urllib.request,json,concurrent.futures,time,subprocess
O=Path(__file__).resolve().parents[1];rows=json.loads((O/'evidence/original-source-manifest.json').read_text())
def fetch(r):
 req=urllib.request.Request('https://api.github.com/repos/'+r['repo'],headers={'User-Agent':'thesis-source-screening'})
 d=json.loads(subprocess.check_output(['gh','api','repos/'+r['repo']],text=True,timeout=60))
 return {'system':r['system'],'repo':d['full_name'],'stars':d['stargazers_count'],'collected_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'api_url':'https://api.github.com/repos/'+r['repo'],'archived':d['archived'],'description':d['description'],'default_branch':d['default_branch'],'license':d.get('license')}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:out=list(ex.map(fetch,rows))
(O/'evidence/original-stars.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for r in out:print(r['system'],r['stars'],flush=True)
