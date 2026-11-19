from live_support import O,original
import json,time
p=sorted((O/'evidence/immich').glob('*/result.json'))[-1].parent;events=json.loads((p/'events.json').read_text());pg=next(e for e in events if e['kind']=='container_started' and e['role']=='database');c=original.client();x=None
try:
 x=c.containers.run(pg['image_id'],name='thesis-immich-final-readback',detach=True,volumes=pg['volumes'],network_mode='none',labels=original.LABEL)
 for _ in range(60):
  if x.exec_run(['pg_isready','-U','postgres','-d','immich']).exit_code==0:break
  time.sleep(1)
 queries={'vectors':'SELECT "assetId",vector_dims(embedding) AS dimensions FROM smart_search','album_memberships':'SELECT "albumId","assetId" FROM album_asset','counts':"SELECT (SELECT count(*) FROM asset) AS assets,(SELECT count(*) FROM album) AS albums,(SELECT count(*) FROM smart_search) AS vectors",'database':"SELECT current_database() AS name,version() AS version,pg_database_size(current_database()) AS bytes",'extensions':'SELECT extname,extversion FROM pg_extension ORDER BY extname','migrations':"SELECT count(*) AS total,min(timestamp) AS first_recorded,max(timestamp) AS last_recorded FROM kysely_migrations",'schema':"SELECT table_name,column_name,data_type FROM information_schema.columns WHERE table_schema='public' AND table_name IN ('asset','album','album_asset','smart_search') ORDER BY table_name,ordinal_position"}
 result={'time':time.time(),'run':str(p.relative_to(O)),'database_volume':list(pg['volumes'])[0],'network':'none','mode':'psql default_transaction_read_only=on; no rows changed','queries':{},'deployment':[e for e in events if e['kind'] in ['container_started','image']]}
 for name,q in queries.items():
  r=x.exec_run(['psql','-U','postgres','-d','immich','-t','-A','-q','-c','SELECT json_agg(r) FROM ('+q+')r'],environment={'PGOPTIONS':'-c default_transaction_read_only=on'},demux=True);stdout,stderr=r.output;assert r.exit_code==0,(stderr or b'').decode();result['queries'][name]={'sql':q,'rows':json.loads(stdout.decode()),'server_notices':(stderr or b'').decode()}
 assert result['queries']['vectors']['rows'][0]['dimensions']==512
 assert result['queries']['counts']['rows']==[{'assets':1,'albums':1,'vectors':1}]
 (p/'final-database-details.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('Final database: 1 asset, 1 album, 1 vector (512 dimensions); exact versions and schema retained.')
finally:
 if x:x.stop(timeout=15);x.remove()
