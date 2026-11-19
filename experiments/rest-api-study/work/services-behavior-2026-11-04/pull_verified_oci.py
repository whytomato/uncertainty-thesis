"""Fetch a public official image on the host; verify every digest before Docker import.
This bypasses a stalled guest download transport, not registry verification.
"""
import argparse,hashlib,json,urllib.request,urllib.parse,urllib.error,pathlib,tarfile,gzip,shutil,time
p=argparse.ArgumentParser();p.add_argument('image');p.add_argument('out');a=p.parse_args()
registry,ref=a.image.split('/',1);repo,tag=ref.split('@',1) if '@' in ref else ref.rsplit(':',1)
out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True);token=None
accept='application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.list.v2+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json'
def open_url(url,headers=None):
 global token
 headers=dict(headers or {})
 if token and url.startswith('https://'+registry+'/'):headers['Authorization']='Bearer '+token
 try:return urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60)
 except urllib.error.HTTPError as e:
  if e.code!=401:raise
  import re
  params=dict(re.findall(r'(\w+)="([^"]+)"',e.headers.get('WWW-Authenticate','')))
  auth=params.pop('realm');auth+='?'+urllib.parse.urlencode(params)
  with urllib.request.urlopen(auth,timeout=30) as r:payload=json.load(r);token=payload.get('token') or payload['access_token']
  headers['Authorization']='Bearer '+token
  return urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60)
def manifest(ref):
 with open_url(f'https://{registry}/v2/{repo}/manifests/{ref}',{'Accept':accept}) as r:raw=r.read()
 digest='sha256:'+hashlib.sha256(raw).hexdigest()
 if ref.startswith('sha256:'):assert digest==ref
 (out/(digest.split(':')[1]+'.manifest.json')).write_bytes(raw)
 return json.loads(raw),digest
m,parent=manifest(tag)
if 'manifests' in m:
 candidates=[x for x in m['manifests'] if x.get('platform',{}).get('os')=='linux' and x.get('platform',{}).get('architecture')=='arm64']
 assert len(candidates)==1,candidates
 m,selected=manifest(candidates[0]['digest'])
else:selected=parent
print('manifest verified',selected,flush=True)
def blob(desc):
 digest=desc['digest'];path=out/digest.split(':')[1]
 if path.exists() and hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==digest.split(':')[1]:return path
 for attempt in range(4):
  partial=path.with_suffix('.partial');offset=partial.stat().st_size if partial.exists() else 0
  try:
   with open_url(f'https://{registry}/v2/{repo}/blobs/{digest}',{'Range':f'bytes={offset}-'} if offset else {}) as r:
    append=offset>0 and r.status==206
    with partial.open('ab' if append else 'wb') as f:shutil.copyfileobj(r,f,1024*1024)
   assert hashlib.file_digest(partial.open('rb'),'sha256').hexdigest()==digest.split(':')[1], 'digest mismatch'
   partial.rename(path);print('blob verified',digest[:20],path.stat().st_size,flush=True);return path
  except Exception as e:
   print('blob retry',attempt,type(e).__name__,flush=True)
   if attempt==3:raise
   time.sleep(2)
config=blob(m['config']);layers=[]
for desc in m['layers']:layers.append(blob(desc))
archive=out/'image.tar';entries=[]
with tarfile.open(archive,'w') as tar:
 tar.add(config,arcname='config.json')
 for i,path in enumerate(layers):
  layer=out/f'layer-{i}.tar'
  with path.open('rb') as f:magic=f.read(2)
  if magic==b'\x1f\x8b':
   with gzip.open(path,'rb') as src,layer.open('wb') as dest:shutil.copyfileobj(src,dest,1024*1024)
  else:shutil.copyfile(path,layer)
  expected=json.loads(config.read_text())['rootfs']['diff_ids'][i]
  assert 'sha256:'+hashlib.file_digest(layer.open('rb'),'sha256').hexdigest()==expected
  tar.add(layer,arcname=layer.name);entries.append(layer.name)
 manifestpath=out/'manifest.json';manifestpath.write_text(json.dumps([{'Config':'config.json','RepoTags':[a.image if '@' not in a.image else registry+'/'+repo+':research-verified'],'Layers':entries}]))
 tar.add(manifestpath,arcname='manifest.json')
(out/'provenance.json').write_text(json.dumps(dict(reference=a.image,index_digest=parent,platform_digest=selected,config_digest=m['config']['digest'],layers=[x['digest'] for x in m['layers']]),indent=2))
print('Verified archive:',archive,flush=True)
