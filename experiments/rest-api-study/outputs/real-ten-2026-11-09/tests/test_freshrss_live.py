import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
FEED='<?xml version="1.0"?><rss version="2.0"><channel><title>Research feed</title><link>http://origin.test:8000/</link><description>Synthetic input</description><item><title>Inspection 739</title><link>http://origin.test:8000/item1</link><guid>coverage-1</guid><description>Service the amber valve.</description></item></channel></rss>'
with Lab('freshrss',46906) as l:
 volume=l.volume('data');origin(l,{'feed.xml':FEED,'recovery.xml':FEED.replace('Research feed','Recovery feed')})
 app=l.run('app','freshrss/freshrss:1.30.4',env={'INTERNAL_HOST_ALLOWLIST':'origin.test:8000','TZ':'UTC'},volumes={volume:{'bind':'/var/www/FreshRSS/data','mode':'rw'}},port=80)
 l.ready('/')
 pw=secrets.token_urlsafe(24)
 for args in [['cli/do-install.php','--default-user','coverage','--db-type','sqlite','--base-url',l.base,'--api-enabled'],['cli/create-user.php','--user','coverage','--password',pw,'--api-password',pw]]:
  r=app.exec_run(['php']+args,workdir='/var/www/FreshRSS',user='www-data');assert r.exit_code==0,'Official installation CLI failed (credential output not retained)'
 api='/api/greader.php';s,r=l.http('POST',api+'/accounts/ClientLogin',data={'Email':'coverage','Passwd':pw},sensitive_response=True);assert s==200 and 'Auth=' in r
 auth=next(x[5:] for x in r.splitlines() if x.startswith('Auth='));l.session.headers['Authorization']='GoogleLogin auth='+auth
 s,r=l.http('GET',api+'/reader/api/0/token',sensitive_response=True);assert s==200;token=r.strip();l.verified('official_install_and_api_login',note='CLI bootstrap and credentials are not business DB acceptance')
 queries={'category':'select id,name from category order by id','feed':'select id,url,name,category from feed order by id','entry':'select id,id_feed,guid,title,is_read,is_favorite from entry order by id'}
 def snap(label):return l.snapshot(label,l.sql(volume,'users/coverage/db.sqlite',queries))
 def post(path,data):return l.http('POST',api+'/reader/api/0/'+path,data={'T':token}|data)
 b=snap('subscribe_before');s,r=post('subscription/quickadd',{'quickadd':'http://origin.test:8000/feed.xml'});assert s==200 and r['numResults']==1,(s,r);fid=r['streamId'];a=snap('subscribe_after');assert len(a['feed'])==len(b['feed'])+1 and len(a['entry'])==len(b['entry'])+1;eid=str(a['entry'][0]['id']);l.verified('subscribe_and_fetch_article','subscribe_before','subscribe_after')
 s,r=post('subscription/edit',{'ac':'edit','s':fid,'a':'user/-/label/Research'});assert s==200 and r=='OK',(s,r);a=snap('category_after');assert any(c['name']=='Research' and c['id']==next(f for f in a['feed'] if f['url']=='http://origin.test:8000/feed.xml')['category'] for c in a['category']);l.verified('move_feed_to_category','subscribe_after','category_after')
 s,r=post('edit-tag',{'i':eid,'a':'user/-/state/com.google/read'});assert s==200 and r=='OK',(s,r)
 s,r=post('edit-tag',{'i':eid,'a':'user/-/state/com.google/starred'});assert s==200 and r=='OK',(s,r);a=snap('read_after');assert a['entry'][0]['is_read']==1 and a['entry'][0]['is_favorite']==1;l.verified('read_and_star_article','category_after','read_after')
 s,r=post('subscription/edit',{'ac':'unsupported-action','s':fid});assert s==400,(s,r);assert snap('invalid_after')==a;l.verified('invalid_subscription_action_no_write','read_after','invalid_after')
 lock=l.lock(volume,'users/coverage/db.sqlite')
 try:
  s,r=post('subscription/quickadd',{'quickadd':'http://origin.test:8000/recovery.xml'});assert s==200 and r['numResults']==0 and r.get('error'),(s,r);assert snap('locked_after')==a
 finally:l.unlock(lock)
 l.verified('database_lock_reports_business_error','invalid_after','locked_after',note='HTTP 200 with numResults=0 and error is business failure')
 s,r=post('subscription/quickadd',{'quickadd':'http://origin.test:8000/recovery.xml'});assert s==200 and r['numResults']==1,(s,r);a=snap('recovery_after');assert len(a['feed'])==len(b['feed'])+2 and len(a['entry'])==len(b['entry'])+2;l.verified('database_lock_recovery','locked_after','recovery_after')
 app.restart(timeout=15);l.ready('/');s,r=l.http('GET',api+'/reader/api/0/subscription/list?output=json');assert s==200 and len(r['subscriptions'])==len(a['feed']),(s,r);assert snap('restart_after')==a;l.verified('restart_persistence','recovery_after','restart_after')
 l.success(__file__,database='SQLite per-user persistent database',business='RSS subscription/category/article read/star; original Google Reader compatible API')
