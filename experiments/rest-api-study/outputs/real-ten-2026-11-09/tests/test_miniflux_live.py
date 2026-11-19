import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
FEED='<?xml version="1.0"?><rss version="2.0"><channel><title>Coverage feed</title><link>http://origin.test:8000/</link><description>Synthetic research feed</description><item><title>Inspection A739</title><link>http://origin.test:8000/item1</link><guid>coverage-entry-1</guid><description>Inspect the pump safely.</description></item></channel></rss>'
with Lab('miniflux',46904) as l:
 volume=l.volume('postgres');password=secrets.token_urlsafe(24)
 db=l.run('postgres','postgres:18-alpine',env={'POSTGRES_USER':'coverage','POSTGRES_PASSWORD':password,'POSTGRES_DB':'miniflux'},volumes={volume:{'bind':'/var/lib/postgresql','mode':'rw'}},aliases=['db'])
 def dbready():
  for _ in range(90):
   if db.exec_run(['pg_isready','-U','coverage','-d','miniflux']).exit_code==0:return
   time.sleep(1)
  raise RuntimeError('PostgreSQL not ready')
 dbready();feed=origin(l,{'feed.xml':FEED});adminpw=secrets.token_urlsafe(24)
 app=l.run('app','miniflux/miniflux:2.3.5',env={'DATABASE_URL':'postgres://coverage:'+password+'@db:5432/miniflux?sslmode=disable','RUN_MIGRATIONS':'1','CREATE_ADMIN':'1','ADMIN_USERNAME':'coverage','ADMIN_PASSWORD':adminpw,'FETCHER_ALLOW_PRIVATE_NETWORKS':'1','HTTP_CLIENT_TIMEOUT':'5','POLLING_FREQUENCY':'1440','LISTEN_ADDR':'0.0.0.0:8080'},port=8080)
 l.session.auth=('coverage',adminpw);l.ready('/healthcheck')
 queries={'categories':'select id,user_id,title from categories order by id','feeds':'select id,category_id,title,feed_url,parsing_error_count from feeds order by id','entries':'select id,feed_id,title,status,starred from entries order by id'}
 def state():
  rows={}
  for key,sql in queries.items():
   result=db.exec_run(['psql','-U','coverage','-d','miniflux','-At','-c','SELECT COALESCE(json_agg(row_to_json(t)),\'[]\'::json) FROM ('+sql+') t;']);assert result.exit_code==0,result.output.decode();rows[key]=json.loads(result.output)
  return rows
 def snap(label):return l.snapshot(label,state())
 b=snap('category_before');s,r=l.http('POST','/v1/categories',{'title':'Research'});assert s==201,(s,r);cid=r['id'];a=snap('category_after');assert len(a['categories'])==len(b['categories'])+1;l.verified('create_category','category_before','category_after')
 s,r=l.http('POST','/v1/feeds',{'feed_url':'http://origin.test:8000/feed.xml','category_id':cid});assert s==201,(s,r);fid=r['feed_id'];a=snap('feed_after');assert len(a['feeds'])==1 and len(a['entries'])==1;eid=a['entries'][0]['id'];l.verified('fetch_feed_and_persist_entry','category_after','feed_after')
 s,r=l.http('PUT','/v1/entries',{'entry_ids':[eid],'status':'read'});assert s==204,(s,r)
 s,r=l.http('PUT',f'/v1/entries/{eid}/bookmark');assert s==204,(s,r);a=snap('read_after');assert a['entries'][0]['status']=='read' and a['entries'][0]['starred'];l.verified('read_and_bookmark_entry','feed_after','read_after')
 s,r=l.http('POST','/v1/categories',{'title':''});assert s==400,(s,r);assert snap('invalid_after')==a;l.verified('invalid_category_no_write','read_after','invalid_after')
 feed.stop(timeout=3);l.record('fault_injection',dependency='actual HTTP feed origin',action='stop input server')
 s,r=l.http('PUT',f'/v1/feeds/{fid}/refresh');assert s==500 and r.get('error_message'),(s,r)
 for _ in range(20):
  a=state()
  if a['feeds'][0]['parsing_error_count']>0:break
  time.sleep(1)
 assert a['feeds'][0]['parsing_error_count']>0 and len(a['entries'])==1;l.snapshot('origin_failed_after',a);l.verified('feed_origin_failure_retains_entries','invalid_after','origin_failed_after',note='refresh HTTP 500 plus persisted parsing_error_count confirms actual fetch failure')
 feed.start();time.sleep(1);s,r=l.http('PUT',f'/v1/feeds/{fid}/refresh');assert s==204,(s,r)
 for _ in range(20):
  a=state()
  if a['feeds'][0]['parsing_error_count']==0:break
  time.sleep(1)
 assert a['feeds'][0]['parsing_error_count']==0 and len(a['entries'])==1;l.snapshot('origin_recovered_after',a);l.verified('feed_origin_recovery_without_duplicate','origin_failed_after','origin_recovered_after')
 db.stop(timeout=15);l.record('fault_injection',dependency='PostgreSQL',action='stop real database')
 s,r=l.http('POST','/v1/categories',{'title':'After database recovery'});assert s==401 and r.get('error_message')=='access unauthorized',(s,r)
 db.start();dbready();assert snap('database_recovered_before_retry')==a;l.verified('database_outage_no_partial_business_write','origin_recovered_after','database_recovered_before_retry',limit='DB outage is surfaced as 401 by credential lookup; state checked after DB restarted, no read possible while stopped')
 s,r=l.http('POST','/v1/categories',{'title':'After database recovery'});assert s==201,(s,r);a=snap('database_retry_after');assert sum(x['title']=='After database recovery' for x in a['categories'])==1;l.verified('database_reconnect_and_retry','database_recovered_before_retry','database_retry_after')
 app.restart(timeout=15);l.ready('/healthcheck');s,r=l.http('GET',f'/v1/entries/{eid}');assert s==200 and r['status']=='read' and r['starred'],(s,r);assert snap('restart_after')==a;l.verified('restart_persistence','database_retry_after','restart_after')
 l.success(__file__,database='PostgreSQL 18, pgdata named volume',business='category/feed/article/read/bookmark plus origin and database outages')
