import pathlib,json,shutil,urllib.request,concurrent.futures,os,hashlib,time
root=pathlib.Path(__file__).resolve().parent.parent
digest='a0c1f7c1356ebc4135b6d12f726c18487669f1a7099156323d0f7b4ca91aca99'
base=pathlib.Path.home()/'.ollama/models/blobs'/('sha256-'+digest)
out=root/'work/runtime'/('sha256-'+digest+'.gguf')
parts=[json.loads(p.read_text()) for p in base.parent.glob(base.name+'-partial-*')]
assert sum(p['Size'] for p in parts)==5028391520
(root/'work/evidence/travel-agent-continuation/model-download-parts.json').write_text(json.dumps(parts,indent=2))
shutil.copyfile(str(base)+'-partial',out)
chunks=[]
for p in parts:
 start=p['Offset']+p['Completed'];end=p['Offset']+p['Size']
 while start<end:
  stop=min(start+16*1024*1024,end);chunks.append((start,stop));start=stop
print('Remaining bytes',sum(b-a for a,b in chunks),'chunks',len(chunks),flush=True)
url='https://registry.ollama.ai/v2/library/qwen3-vl/blobs/sha256:'+digest
fd=os.open(out,os.O_RDWR)
def get(bounds):
 a,b=bounds
 for attempt in range(4):
  try:
   req=urllib.request.Request(url,headers={'Range':f'bytes={a}-{b-1}'})
   with urllib.request.urlopen(req,timeout=90) as r:
    assert r.status==206,(r.status,r.headers)
    assert r.headers['Content-Range']==f'bytes {a}-{b-1}/5028391520',r.headers['Content-Range']
    data=r.read()
   assert len(data)==b-a
   assert os.pwrite(fd,data,a)==len(data)
   print('Finished',a,b,flush=True);return
  except Exception as ex:
   if attempt==3:raise
   print('Retry',a,type(ex).__name__,flush=True);time.sleep(1)
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:list(pool.map(get,chunks))
finally:os.close(fd)
h=hashlib.file_digest(out.open('rb'),'sha256').hexdigest();assert h==digest,h
(root/'work/evidence/travel-agent-continuation/model-download-verification.json').write_text(json.dumps({'file':str(out),'sha256':h,'bytes':out.stat().st_size,'source':url,'official_digest_verified':True,'resumed_ranges':len(chunks)},indent=2))
print('VERIFIED',h,flush=True)
