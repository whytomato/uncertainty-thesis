import pathlib,json,urllib.request,concurrent.futures,os,hashlib,time
root=pathlib.Path(__file__).resolve().parent.parent;e=root/'work/evidence/travel-agent-continuation'
manifest=json.loads((e/'instruct-registry-manifest.json').read_text());layer=next(x for x in manifest['layers'] if x['mediaType'].endswith('.projector'))
digest=layer['digest'].split(':')[1];size=layer['size'];out=root/'work/runtime'/('sha256-'+digest+'.gguf')
fd=os.open(out,os.O_RDWR|os.O_CREAT,0o644);os.ftruncate(fd,size)
url='https://registry.ollama.ai/v2/library/qwen3-vl/blobs/'+layer['digest']
chunks=[(a,min(size,a+16*1024*1024)) for a in range(0,size,16*1024*1024)]
def get(bounds):
 a,b=bounds
 for attempt in range(5):
  try:
   req=urllib.request.Request(url,headers={'Range':f'bytes={a}-{b-1}'})
   with urllib.request.urlopen(req,timeout=90) as r:
    assert r.status==206
    assert r.headers['Content-Range']==f'bytes {a}-{b-1}/{size}'
    data=r.read()
   assert len(data)==b-a
   assert os.pwrite(fd,data,a)==len(data)
   print('Finished',a,b,flush=True);return
  except Exception as ex:
   if attempt==4:raise
   print('Retry',a,type(ex).__name__,flush=True);time.sleep(1)
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:list(pool.map(get,chunks))
finally:os.close(fd)
h=hashlib.file_digest(out.open('rb'),'sha256').hexdigest();assert h==digest,h
(e/'projector-download-verification.json').write_text(json.dumps({'file':str(out),'sha256':h,'bytes':size,'source':url,'official_digest_verified':True},indent=2))
print('VERIFIED',h,flush=True)
