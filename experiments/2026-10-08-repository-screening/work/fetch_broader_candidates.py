"""Read-only repository screening; no clone, installation, or runtime tests."""
from pathlib import Path
import concurrent.futures, hashlib, json, urllib.request, urllib.error

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/evidence/discovery'
repos=['infiniflow/ragflow','conductor-oss/conductor','edgexfoundry/edgex-go','langgenius/dify']
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'research-repository-screening','Accept':'application/vnd.github+json'})
    return urllib.request.urlopen(req,timeout=45).read()
def one(repo):
    info=json.loads(fetch('https://api.github.com/repos/'+repo))
    commit=json.loads(fetch('https://api.github.com/repos/'+repo+'/commits/'+info['default_branch']))
    sha=commit['sha'];d=OUT/repo.replace('/','--');d.mkdir(parents=True,exist_ok=True)
    sources=[]
    for path in ['README.md','LICENSE','LICENSE.txt']:
        url=f'https://raw.githubusercontent.com/{repo}/{sha}/{path}'
        try:data=fetch(url)
        except urllib.error.HTTPError as e:
            if e.code==404:continue
            raise
        (d/path).write_bytes(data)
        sources.append({'file':path,'url':f'https://github.com/{repo}/blob/{sha}/{path}','sha256':hashlib.sha256(data).hexdigest()})
    return {'repository':repo,'url':info['html_url'],'sha':sha,'commit_date':commit['commit']['committer']['date'],'default_branch':info['default_branch'],'archived':info['archived'],'github_license':(info.get('license') or {}).get('spdx_id'),'sources':sources,'verification':'官方仓库 README／许可文件初筛；未安装、未运行'}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(one,repos))
(ROOT/'work/evidence/broader-repository-snapshots.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
for r in results:print(r['repository'],r['sha'],r['github_license'])
