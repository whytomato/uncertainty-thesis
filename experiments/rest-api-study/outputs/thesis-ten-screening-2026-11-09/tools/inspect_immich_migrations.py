from live_support import O,original
import json,time
p=O/'evidence/immich/20261109-165307-d3f782';ev=json.loads((p/'events.json').read_text());pg=next(e for e in ev if e['kind']=='container_started' and e['role']=='database')
c=original.client();x=None
try:
 x=c.containers.run(pg['image_id'],name='thesis-immich-migration-readback',detach=True,volumes=pg['volumes'],network_mode='none',labels=original.LABEL)
 for _ in range(60):
  r=x.exec_run(['pg_isready','-U','postgres','-d','immich'])
  if r.exit_code==0:break
  time.sleep(1)
 result={}
 for key,sql in {'by_time':'SELECT name,timestamp FROM kysely_migrations ORDER BY timestamp,name LIMIT 20','by_name':'SELECT name,timestamp FROM kysely_migrations ORDER BY name LIMIT 20','ties':'SELECT timestamp,count(*) FROM kysely_migrations GROUP BY timestamp HAVING count(*)>1 ORDER BY timestamp LIMIT 10'}.items():
  r=x.exec_run(['psql','-U','postgres','-d','immich','-t','-A','-c','SELECT json_agg(r) FROM ('+sql+')r']);assert r.exit_code==0,r.output.decode();result[key]=json.loads(r.output.decode())
 (p/'migration-order-readback.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2)[:4000])
finally:
 if x:x.stop(timeout=15);x.remove()
