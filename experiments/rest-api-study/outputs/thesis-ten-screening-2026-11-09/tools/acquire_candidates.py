from pathlib import Path
import urllib.request,urllib.error,json,time,concurrent.futures,subprocess,sys
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];W=ROOT/'work/thesis-ten-screening-2026-11-09'
repos={'onyx':'onyx-dot-app/onyx','weknora':'Tencent/WeKnora','wrenai':'Canner/WrenAI','openhands':'OpenHands/OpenHands','librechat':'LibreChat-AI/LibreChat','anythingllm':'Mintplex-Labs/anything-llm','immich':'immich-app/immich','maxun':'getmaxun/maxun','twenty':'twentyhq/twenty','posthog':'PostHog/posthog','khoj':'khoj-ai/khoj','paperless':'paperless-ngx/paperless-ngx'}
def api(path):
 req=urllib.request.Request('https://api.github.com/'+path,headers={'User-Agent':'thesis-source-screening','Accept':'application/vnd.github+json'})
 with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
def meta(pair):
 name,repo=pair;p=O/'evidence'/(name+'-metadata.json')
 if p.exists():return json.loads(p.read_text())
 d=api('repos/'+repo)
 releases=api('repos/'+repo+'/releases?per_page=8')
 row={'system':name,'repo':d['full_name'],'github_url':d['html_url'],'api_url':'https://api.github.com/repos/'+d['full_name'],'collected_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'stars':d['stargazers_count'],'forks':d['forks_count'],'archived':d['archived'],'description':d['description'],'default_branch':d['default_branch'],'license':d.get('license'),'releases':[{k:r.get(k) for k in ['tag_name','published_at','prerelease','draft','html_url','name']} for r in releases]}
 p.write_text(json.dumps(row,ensure_ascii=False,indent=2));return row
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 results=list(ex.map(meta,repos.items()))
(O/'evidence/candidate-metadata.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
for r in results:print(r['system'],r['stars'],[(x['tag_name'],x['prerelease']) for x in r['releases'][:4]],flush=True)
