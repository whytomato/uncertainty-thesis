import pathlib,urllib.request,concurrent.futures,os,hashlib,time
url='https://cloud-images.ubuntu.com/minimal/releases/resolute/release-20261002/ubuntu-26.04-minimal-cloudimg-arm64.img'
p=pathlib.Path('work/runtime/ubuntu-26.04-minimal-arm64.img');total=409075712;start=202702848
logs=list(pathlib.Path('work/evidence/travel-agent-continuation').glob('vm-download*.log'));done={int(line.split()[1]) for log in logs for line in log.read_text().splitlines() if line.startswith('finished ')}
fd=os.open(p,os.O_RDWR)
def one(a):
 b=min(a+4*1024*1024,total)-1
 for attempt in range(12):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'Range':f'bytes={a}-{b}'}),timeout=45) as r:
    assert r.status==206
    d=r.read();assert len(d)==b-a+1;os.pwrite(fd,d,a)
   print('finished',a,b,flush=True);return
  except Exception as e:
   print('retry',a,attempt,str(e),flush=True)
   if attempt==11:raise
   time.sleep(1+attempt)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(one,[a for a in range(start,total,4*1024*1024) if a not in done]))
os.close(fd);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h=='768d6339844cb8a86c7287e9ac7b9d71ddc391531ad2521b72d22f0833660b01';print('VERIFIED',h,flush=True)
