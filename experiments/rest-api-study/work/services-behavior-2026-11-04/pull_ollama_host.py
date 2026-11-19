"""Install official Ollama model artifacts after SHA-256 verification, without model rewriting."""
from pathlib import Path
import urllib.request,urllib.error,json,hashlib,os,shutil,time,sys
name,tag=sys.argv[1].split(':');base='https://registry.ollama.ai/v2/library/'+name
work=Path(__file__).resolve().parent/'models'/name;work.mkdir(parents=True,exist_ok=True)
for attempt in range(4):
 try:
  with urllib.request.urlopen(base+'/manifests/'+tag,timeout=45) as r:raw=r.read()
  break
 except (urllib.error.URLError, TimeoutError):
  if attempt==3:raise
  time.sleep(2)
manifest=json.loads(raw);(work/'official-manifest.json').write_bytes(raw)
store=(work/'verified-store') if '--download-only' in sys.argv else Path.home()/'.ollama/models';(store/'blobs').mkdir(parents=True,exist_ok=True)
for desc in [manifest['config'],*manifest['layers']]:
 sha=desc['digest'].split(':')[1];dest=store/'blobs'/('sha256-'+sha)
 if dest.exists() and hashlib.file_digest(dest.open('rb'),'sha256').hexdigest()==sha:print('cached',sha[:12],flush=True);continue
 final=work/sha;partial=work/(sha+'.partial')
 for attempt in range(8):
  try:
   offset=partial.stat().st_size if partial.exists() else 0
   req=urllib.request.Request(base+'/blobs/sha256:'+sha,headers={'Range':f'bytes={offset}-'} if offset else {})
   with urllib.request.urlopen(req,timeout=60) as r:
    with partial.open('ab' if offset and r.status==206 else 'wb') as f:
     while chunk:=r.read(1024*1024):f.write(chunk)
   assert partial.stat().st_size==desc['size'],'size mismatch'
   assert hashlib.file_digest(partial.open('rb'),'sha256').hexdigest()==sha,'digest mismatch'
   partial.rename(final);break
  except Exception as e:
   print('retry',sha[:12],attempt,type(e).__name__,'received',partial.stat().st_size if partial.exists() else 0,flush=True)
   if attempt==7:raise
   time.sleep(2)
 tmp=dest.with_suffix('.research-tmp');shutil.copyfile(final,tmp);os.replace(tmp,dest);print('verified',sha,desc['size'],flush=True)
folder=store/'manifests/registry.ollama.ai/library'/name;folder.mkdir(parents=True,exist_ok=True)
tmp=folder/(tag+'.research-tmp');tmp.write_bytes(raw);os.replace(tmp,folder/tag)
(work/'provenance.json').write_text(json.dumps({'reference':name+':'+tag,'manifest_sha256':hashlib.sha256(raw).hexdigest(),'verified_layers':[x['digest'] for x in manifest['layers']]},indent=2))
print('official model installed',name+':'+tag,flush=True)
