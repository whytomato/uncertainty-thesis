import pathlib,urllib.request,concurrent.futures,os,hashlib,time
url='https://cloud-images.ubuntu.com/minimal/releases/resolute/release-20261002/ubuntu-26.04-minimal-cloudimg-arm64.img'
p=pathlib.Path('work/runtime/ubuntu-26.04-minimal-arm64.img');total=409075712
old=pathlib.Path('/Users/whytomato/Library/Caches/lima/download/by-url-sha256/d2bc33618fdb28194149b72e025ba864222cda8d09f0eb158a837d2de6ff9aa6/data.tmp.63411.1')
start=0
with p.open('wb') as f:
 if old.exists():
  data=old.read_bytes();f.write(data);start=len(data)
 f.truncate(total)
print('resume',start,'of',total,flush=True)
fd=os.open(p,os.O_RDWR)
def one(a):
 b=min(a+4*1024*1024,total)-1
 for attempt in range(4):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'Range':f'bytes={a}-{b}'}),timeout=60) as r:
    assert r.status==206
    d=r.read();assert len(d)==b-a+1;os.pwrite(fd,d,a)
   print('finished',a,b,flush=True);return
  except Exception:
   if attempt==3:raise
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:list(ex.map(one,range(start,total,4*1024*1024)))
os.close(fd);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h=='768d6339844cb8a86c7287e9ac7b9d71ddc391531ad2521b72d22f0833660b01';print('VERIFIED',h,flush=True)
