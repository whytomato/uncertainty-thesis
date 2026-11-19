from pathlib import Path
import json,subprocess,concurrent.futures,time
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];W=ROOT/'work/thesis-ten-screening-2026-11-09'
versions={'onyx':'v5.1.0','weknora':'v0.9.0','wrenai':'0.29.2','openhands':'v1.37.0','librechat':'v0.8.8','anythingllm':'v1.19.0','immich':'v3.3.6','maxun':'v0.1.0','twenty':'twenty/v2.56.1','paperless':'v3.4.2'}
metadata={r['system']:r for r in json.loads((O/'evidence/candidate-metadata.json').read_text())}
def checkout(pair):
 name,version=pair;r=metadata[name];dst=W/'repos'/name
 if name=='paperless':dst=ROOT/'work/real-ten-2026-11-09/repos/paperless'
 if not (dst/'.git').exists():
  print('CLONE',name,version,flush=True)
  run=subprocess.run(['git','clone','--depth','1','--branch',version,'https://github.com/'+r['repo']+'.git',str(dst)],capture_output=True,text=True,timeout=900)
  (O/'evidence'/(name+'-clone.log')).write_text(run.stdout+run.stderr)
  if run.returncode:raise RuntimeError(name+' clone failed; see evidence log')
 commit=subprocess.check_output(['git','-C',str(dst),'rev-parse','HEAD'],text=True).strip();dirty=subprocess.check_output(['git','-C',str(dst),'status','--porcelain'],text=True);assert not dirty
 result={'system':name,'repo':r['repo'],'version':version,'commit':commit,'source_path':str(dst),'source_url':'https://github.com/'+r['repo']+'/tree/'+commit,'stars':r['stars'],'stars_collected_at':r['collected_at_utc'],'source_acquired_at':time.time(),'runtime_verified_this_selection':False}
 (O/'evidence'/(name+'-source.json')).write_text(json.dumps(result,indent=2));print('PINNED',name,commit[:12],flush=True);return result
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:rows=list(ex.map(checkout,versions.items()))
(O/'evidence/source-manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
