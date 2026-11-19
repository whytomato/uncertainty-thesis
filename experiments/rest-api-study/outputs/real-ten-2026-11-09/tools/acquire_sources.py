"""Pin official product source releases before eligibility and live execution."""
from pathlib import Path
import urllib.request,json,subprocess,time
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1];W=ROOT/'work/real-ten-2026-11-09'
repos={'vikunja':'go-vikunja/vikunja','memos':'usememos/memos','linkding':'sissbruecker/linkding','miniflux':'miniflux/v2','kanboard':'kanboard/kanboard','freshrss':'FreshRSS/FreshRSS','navidrome':'navidrome/navidrome','mealie':'mealie-recipes/mealie','paperless':'paperless-ngx/paperless-ngx'}
manifest=[]
for name,repo in repos.items():
 dst=W/'repos'/name;metadata=OUT/'evidence'/(name+'-release.json')
 if metadata.exists():release=json.loads(metadata.read_text())
 else:
  request=urllib.request.Request('https://api.github.com/repos/'+repo+'/releases/latest',headers={'User-Agent':'local-research-evidence'})
  with urllib.request.urlopen(request,timeout=45) as r:d=json.load(r)
  release={k:d[k] for k in ['tag_name','published_at','html_url','target_commitish']};release['assets']=[{k:a.get(k) for k in ['name','size','browser_download_url','digest']} for a in d['assets']]
  metadata.write_text(json.dumps(release,indent=2))
 print(name,release['tag_name'],flush=True)
 if not (dst/'.git').exists():subprocess.run(['git','clone','--depth','1','--branch',release['tag_name'],'https://github.com/'+repo+'.git',str(dst)],check=True)
 sha=subprocess.check_output(['git','-C',str(dst),'rev-parse','HEAD'],text=True).strip()
 manifest.append(dict(system=name,repo=repo,release=release['tag_name'],source_path=str(dst),commit=sha,release_url=release['html_url']))
 (OUT/'evidence/source-manifest.json').write_text(json.dumps(manifest,indent=2))
print('source releases pinned',len(manifest),flush=True)
