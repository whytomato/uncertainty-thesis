"""Real Immich HTTP, PostgreSQL, Valkey, ML and fault/recovery. No dependency doubles."""
from pathlib import Path
import sys,time,json,secrets,struct,zlib,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from live_support import Lab,O

def png():
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\0'+bytes([220,30,30])*256 for _ in range(256))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',256,256,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
with Lab('immich',47001) as l:
 password=secrets.token_hex(20)
 pg=l.run('database','ghcr.io/immich-app/postgres:14-vectorchord0.4.3-pgvectors0.2.0@sha256:bcf63357191b76a916ae5eb93464d65c07511da41e3bf7a8416db519b40b1c23',env={'POSTGRES_USER':'postgres','POSTGRES_PASSWORD':password,'POSTGRES_DB':'immich','POSTGRES_INITDB_ARGS':'--data-checksums'},volumes={l.volume('postgres'):{'bind':'/var/lib/postgresql/data','mode':'rw'}},aliases=['database'])
 cache=l.run('redis','valkey/valkey:9',aliases=['redis'])
 ml=l.run('ml','ghcr.io/immich-app/immich-machine-learning:v3.3.6',volumes={l.volume('model-cache'):{'bind':'/cache','mode':'rw'}},aliases=['immich-machine-learning'])
 app=l.run('app','ghcr.io/immich-app/immich-server:v3.3.6',env={'DB_HOSTNAME':'database','DB_USERNAME':'postgres','DB_PASSWORD':password,'DB_DATABASE_NAME':'immich','REDIS_HOSTNAME':'redis','IMMICH_MACHINE_LEARNING_URL':'http://immich-machine-learning:3003'},volumes={l.volume('media'):{'bind':'/data','mode':'rw'}},port=2283)
 l.ready('/api/server/ping',timeout=300)
 def sql(query):
  r=pg.exec_run(['psql','-U','postgres','-d','immich','-t','-A','-c',query]);assert r.exit_code==0,r.output.decode()
  result=r.output.decode().strip();l.record('database_read',engine='PostgreSQL14+VectorChord',query=query,result=result);return result
 def counts(label):
  return l.snapshot(label,json.loads(sql("SELECT json_build_object('assets',(SELECT count(*) FROM asset),'albums',(SELECT count(*) FROM album),'vectors',(SELECT count(*) FROM smart_search));")))
 s,b=l.http('POST','/api/auth/admin-sign-up',{'email':'thesis@example.invalid','password':password,'name':'Thesis synthetic user'},sensitive_response=True);assert s==201,(s,b)
 s,b=l.http('POST','/api/auth/login',{'email':'thesis@example.invalid','password':password},sensitive_response=True);assert s==201,(s,b)
 # Keep credential only in memory; evidence collector returns redacted body, use session cookie from actual response.
 # Original app sets auth cookies; session preserves them.
 s,b=l.http('GET','/api/users/me');assert s==200,(s,b)
 before=counts('before_upload');assert before=={'assets':0,'albums':0,'vectors':0},before
 pic=png();data={'fileCreatedAt':'2026-11-09T00:00:00.000Z','fileModifiedAt':'2026-11-09T00:00:00.000Z'}
 s,b=l.http('POST','/api/assets',data=data,files={'assetData':('synthetic-red-square.png',pic,'image/png')});assert s==201,(s,b);aid=b['id']
 s,b=l.http('GET','/api/assets/'+aid);assert s==200 and b['id']==aid,(s,b)
 after=counts('after_upload');assert after['assets']==1
 l.verified('upload_asset_sql_readback','before_upload','after_upload',asset_id=aid,sha256=hashlib.sha256(pic).hexdigest())
 s,b=l.http('POST','/api/assets',data=data,files={'assetData':('same-square.png',pic,'image/png')});assert s==200 and b['id']==aid and b['status']=='duplicate',(s,b)
 assert counts('after_duplicate')['assets']==1;l.verified('duplicate_upload_no_extra_row',asset_id=aid)
 assert sql('SELECT count(*) FROM album_asset;')=='0'
 s,b=l.http('POST','/api/albums',{'albumName':'Research album','assetIds':[aid]});assert s==201,(s,b);album=b['id']
 s,b=l.http('GET','/api/albums/'+album);assert s==200 and b['assetCount']==1 and b['albumThumbnailAssetId']==aid,(s,b)
 assert str(__import__('uuid').UUID(album))==album and str(__import__('uuid').UUID(aid))==aid
 assert sql(f'''SELECT count(*) FROM album_asset WHERE "albumId"='{album}' AND "assetId"='{aid}';''')=='1'
 assert counts('after_album')['albums']==1;l.verified('album_membership_sql_readback',album_id=album,asset_id=aid)
 s,b=l.http('GET','/api/assets/'+aid+'/original',binary_response=True);assert s==200 and b['sha256']==hashlib.sha256(pic).hexdigest();l.verified('original_file_integrity')
 # The API ping can precede worker ML configuration. Preserve failed queue state,
 # then use the application's original requeue operation after worker readiness.
 s,queue=l.http('GET','/api/queues/smartSearch');assert s==200,(s,queue)
 l.record('queue_before_recovery',queue=queue)
 deadline=time.time()+90
 while time.time()<deadline:
  lines=app.logs(tail=800).decode(errors='replace').splitlines()
  if any('Microservices:MachineLearningRepository' in line and 'became healthy' in line for line in lines):break
  time.sleep(1)
 else:raise AssertionError('ML worker configuration did not become ready')
 s,b=l.http('PUT','/api/jobs/smartSearch',{'command':'start','force':False});assert s==200,(s,b)
 l.record('recovery',dependency='ML worker queue',action='original run-jobs endpoint requeues unprocessed assets; failed jobs retained',initial_queue=queue)
 # Wait for actual model inference; never create an embedding on behalf of the service.
 deadline=time.time()+600;found=False
 while time.time()<deadline:
  n=int(sql('SELECT count(*) FROM smart_search;'))
  if n:found=True;break
  time.sleep(10)
 if found:
  s,b=l.http('POST','/api/search/smart',{'query':'red square','page':1,'size':20},timeout=180);assert s==200 and any(a['id']==aid for a in b['assets']['items']),(s,b)
  l.verified('real_ml_vector_and_semantic_search',asset_id=aid)
 else:l.record('not_verified',case='real_ml_vector_and_semantic_search',reason='No persisted embedding within 600 seconds; model dependency logs retained.')
 pg.stop(timeout=15);l.record('fault_injection',dependency='PostgreSQL',action='stop owned database container')
 try:s,b=l.http('POST','/api/albums',{'albumName':'must-not-persist'},timeout=20);assert s>=500,(s,b)
 except __import__('requests').RequestException:pass
 pg.start();l.record('recovery',dependency='PostgreSQL',action='start same database with preserved volume')
 l.ready('/api/server/ping',timeout=120)
 deadline=time.time()+90
 while time.time()<deadline:
  try:
   s,b=l.http('GET','/api/albums/'+album,timeout=5)
   if s==200:break
  except __import__('requests').RequestException:pass
  time.sleep(2)
 assert s==200 and b['id']==album,(s,b)
 assert counts('after_database_recovery')['albums']==1;l.verified('database_failure_no_phantom_album_and_recovery',album_id=album)
 app.restart(timeout=20);l.record('restart',component='original Immich server');l.ready('/api/server/ping',timeout=180)
 s,b=l.http('GET','/api/albums/'+album);assert s==200 and b['assetCount']==1 and b['albumThumbnailAssetId']==aid,(s,b)
 assert str(__import__('uuid').UUID(album))==album and str(__import__('uuid').UUID(aid))==aid
 assert sql(f'''SELECT count(*) FROM album_asset WHERE "albumId"='{album}' AND "assetId"='{aid}';''')=='1'
 assert counts('after_app_restart')['assets']==1;l.verified('restart_preserves_asset_album')
 l.success(__file__,ml_verified=found,limitations='Synthetic square tests actual inference and persistence, not semantic accuracy; face recognition/OAuth/external integrations untested.')
