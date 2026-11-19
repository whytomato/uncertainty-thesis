import sys,time,json,uuid,traceback,shutil,struct,zlib,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
from passive import learn_and_validate
from live_base import Recorder,ready_cmd
from worker_contract import ml_worker_ready,selected_smart_search_failure
import requests
ROOT=Path(__file__).resolve().parent
def png(tag):
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\0'+bytes([220,30,30])*256 for _ in range(256))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',256,256,8,2,0,0,0))+chunk(b'tEXt',b'research-id\0'+tag.encode())+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
class Stack(Runtime):
 def __init__(self,dest):super().__init__(dest,'immich',BASE/'work/lima/real-business-lab/sock/docker.sock')
 def start(self):
  self.start_network();pw='ResearchDatabase2026Local'
  self.run('db','ghcr.io/immich-app/postgres:14-vectorchord0.4.3-pgvectors0.2.0@sha256:bcf63357191b76a916ae5eb93464d65c07511da41e3bf7a8416db519b40b1c23',env={'POSTGRES_USER':'postgres','POSTGRES_PASSWORD':pw,'POSTGRES_DB':'immich','POSTGRES_INITDB_ARGS':'--data-checksums'},volume_paths=['/var/lib/postgresql/data'],aliases=['database']);ready_cmd(self,'db',['pg_isready','-U','postgres','-d','immich'])
  self.run('redis','valkey/valkey:9',aliases=['redis'],volume_paths=['/data'])
  source_volume='rt-immich-20261109-170339-6f9307-model-cache'
  source=self.c.volumes.get(source_volume)
  if source.attrs.get('Labels',{}).get('research.system')!='immich':raise ValueError('Historical model cache provenance mismatch')
  cache=self.c.volumes.create(self.tag+'-model-cache',labels=self.labels);self.volumes.append(cache.name)
  code='''import shutil,os,json,hashlib
shutil.copytree('/prior-models','/cache',dirs_exist_ok=True)
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
rows=[]
for folder,dirs,files in os.walk('/prior-models'):
 for name in files:
  src=os.path.join(folder,name);rel=os.path.relpath(src,'/prior-models');target=os.path.join('/cache',rel);a=digest(src);b=digest(target)
  if a!=b:raise ValueError('Model copy mismatch: '+rel)
  rows.append({'path':rel,'sha256':a,'bytes':os.path.getsize(src)})
print(json.dumps(rows))'''
  seed=self.c.containers.create('ghcr.io/immich-app/immich-machine-learning:v3.3.6',name=self.tag+'-model-cache-seed',entrypoint=['python','-c',code],network_mode='none',volumes={source_volume:{'bind':'/prior-models','mode':'ro'},cache.name:{'bind':'/cache','mode':'rw'}},labels=self.labels)
  self.roles['model-cache-seed']=seed;self.events.append({'model_cache_source':source_volume,'source_mount':'read-only','new_cache':cache.name,'business_database_reused':False});self.save();seed.start()
  if seed.wait(timeout=180)['StatusCode']!=0:raise ValueError('Verified model-cache copy failed')
  (self.dest/'model-cache-copy.json').write_bytes(seed.logs())
  self.run('ml','ghcr.io/immich-app/immich-machine-learning:v3.3.6',shared_volumes={cache.name:'/cache'},aliases=['immich-machine-learning'])
  self.run('app','ghcr.io/immich-app/immich-server:v3.3.6',env={'DB_HOSTNAME':'database','DB_USERNAME':'postgres','DB_PASSWORD':pw,'DB_DATABASE_NAME':'immich','REDIS_HOSTNAME':'redis','IMMICH_MACHINE_LEARNING_URL':'http://immich-machine-learning:3003'},volume_paths=['/data'],port=(48001,2283));self.ready_http('http://127.0.0.1:48001/api/server/ping',300)
  deadline=time.monotonic()+120
  while True:
   logs=self.roles['app'].logs(tail=1000).decode(errors='replace')
   if ml_worker_ready(logs):break
   if time.monotonic()>deadline:raise ValueError('Original media worker did not connect to real ML service')
   time.sleep(1)
class SUL(Recorder):
 def __init__(self,dest,rt):
  super().__init__(dest,rt,'http://127.0.0.1:48001/api');self.pw='ResearchPassword2026!'
  self.call('POST','/auth/admin-sign-up',{'email':'admin@example.invalid','password':self.pw,'name':'Model admin'},sensitive=True);self.call('POST','/auth/login',{'email':'admin@example.invalid','password':self.pw},sensitive=True);self.admin=self.http
 def pre(self):
  self.begin();self.http=self.admin;self.tag=uuid.uuid4().hex;email='model-'+self.tag+'@example.invalid'
  self.call('POST','/admin/users',{'email':email,'password':self.pw,'name':'Model '+self.tag},sensitive=True)
  self.http=requests.Session();self.call('POST','/auth/login',{'email':email,'password':self.pw},sensitive=True)
  self.album=self.call('POST','/albums',{'albumName':'Model '+self.tag})['id'];self.aid=None;self.pic=png(self.tag);self.meta={'fileCreatedAt':'2026-11-17T00:00:00.000Z','fileModifiedAt':'2026-11-17T00:00:00.000Z'}
  (self.dest/('fixture-'+self.tag+'.png')).write_bytes(self.pic)
 def snapshot(self):
  rows=self.sql('SELECT id,"deletedAt",status FROM asset WHERE id=\''+self.aid+'\'','immich') if self.aid else []
  links=self.sql('SELECT "assetId" FROM album_asset WHERE "albumId"=\''+self.album+'\'','immich')
  vectors=self.sql('SELECT "assetId" FROM smart_search WHERE "assetId"=\''+self.aid+'\'','immich') if self.aid else []
  if len(rows)>1 or len(vectors)>1:raise ValueError('Duplicate selected identity')
  return {'selected_asset_exists':bool(rows),'trashed':bool(rows and rows[0]['deletedAt']),'asset_status':rows[0]['status'] if rows else None,'album_linked':any(r['assetId']==self.aid for r in links),'embedding_persisted':bool(vectors)}
 def step(self,action):
  facts={}
  if action in ['upload','duplicate_upload']:
   old=self.aid;r=self.call('POST','/assets',data=self.meta,files={'assetData':('square-'+self.tag+'.png',self.pic,'image/png')});self.aid=r['id'];facts={'upload_status':r['status']}
   if action=='duplicate_upload' and old!=self.aid:raise ValueError('Duplicate upload created another identity')
   deadline=time.monotonic()+600
   while not self.snapshot()['embedding_persisted']:
    failed=selected_smart_search_failure(self.rt.roles['app'].logs(tail=1000).decode(errors='replace'),self.aid)
    if failed:
     self.record('failed_media_task',asset_id=self.aid,raw_log=failed);raise ValueError('Original SmartSearch task failed; do not silently requeue or synthesize a vector')
    if time.monotonic()>deadline:raise ValueError('Real ML did not persist an embedding')
    time.sleep(3)
  elif action=='link_album':self.call('PUT','/albums/'+self.album+'/assets',{'ids':[self.aid]})
  elif action=='unlink_album':self.call('DELETE','/albums/'+self.album+'/assets',{'ids':[self.aid]})
  elif action=='trash':self.call('DELETE','/assets',{'ids':[self.aid],'force':False})
  elif action=='restore':self.call('POST','/trash/restore/assets',{'ids':[self.aid]})
  elif action=='search':
   r=self.call('POST','/search/smart',{'query':'red square','page':1,'size':20});facts={'selected_in_results':any(x['id']==self.aid for x in r['assets']['items'])}
  elif action=='read_original':
   r=self.http.get(self.base+'/assets/'+self.aid+'/original',timeout=30);self.record('http',method='GET',url=r.url,status=r.status_code,response={'sha256':hashlib.sha256(r.content).hexdigest(),'bytes':len(r.content)});facts={'original_bytes_match':r.status_code==200 and r.content==self.pic}
   if not all(facts.values()):raise ValueError('Original bytes mismatch')
  elif action!='observe':raise ValueError(action)
  return self.output(action,self.snapshot(),**facts)
 def post(self):super().post();self.http.close()
 def close(self):self.admin.close();super().close()
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=Stack(dest);shutil.copy2(__file__,dest/'executed-run.py');sul=None
 try:
  rt.start();sul=SUL(dest,rt)
  model,result=learn_and_validate(sul,dest,[['upload','duplicate_upload','link_album','search','trash','restore','read_original'],['upload','link_album','unlink_album','link_album','trash','restore'],['upload','search','trash','search','restore','search']],validation_count=8)
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if sul:sul.close()
  rt.close()
if __name__=='__main__':main()
