import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
with Lab('linkding',46903) as l:
 volume=l.volume('data');source=origin(l,{'article.html':'<html><head><title>Coverage article</title><meta name="description" content="Synthetic inspection article"></head><body>Maintenance record ALPHA-739.</body></html>'})
 app=l.run('app','sissbruecker/linkding:1.47.0',env={'LD_ALLOWED_INTERNAL_HOSTS':'origin.test','LD_SUPERUSER_NAME':'coverage','LD_SUPERUSER_PASSWORD':secrets.token_urlsafe(24)},volumes={volume:{'bind':'/etc/linkding/data','mode':'rw'}},port=9090)
 l.ready('/login/')
 result=app.exec_run(['python','manage.py','shell','-c','from bookmarks.models import ApiToken,User; t=ApiToken.objects.create(user=User.objects.get(username="coverage"),name="coverage"); print(t.key)'])
 assert result.exit_code==0,'API token bootstrap failed';token=result.output.decode().strip().splitlines()[-1];assert len(token)==40;l.session.headers['Authorization']='Token '+token
 l.record('bootstrap',method='original Django management shell; administrator and API credential only, business writes use API',credentials='not retained')
 queries={'bookmark':'select id,url,title,description,unread,is_archived,shared,owner_id from bookmarks_bookmark order by id','tag':'select id,name,owner_id from bookmarks_tag order by id','bookmark_tag':'select id,bookmark_id,tag_id from bookmarks_bookmark_tags order by id'}
 def snap(label):return l.snapshot(label,l.sql(volume,'db.sqlite3',queries))
 b=snap('create_before');payload={'url':'http://origin.test:8000/article.html','tag_names':['research','maintenance'],'unread':True}
 s,r=l.http('POST','/api/bookmarks/',payload);assert s==201 and r['title']=='Coverage article',(s,r);bid=r['id'];a=snap('create_after');assert len(a['bookmark'])==1 and len(a['tag'])==2 and len(a['bookmark_tag'])==2;l.verified('fetch_and_create_tagged_bookmark','create_before','create_after')
 s,r=l.http('POST','/api/bookmarks/',{'url':'not-a-url'});assert s==400,(s,r);assert snap('invalid_after')==a;l.verified('invalid_url_no_state_change','create_after','invalid_after')
 s,r=l.http('PATCH',f'/api/bookmarks/{bid}/',{'notes':'Read and verified','tag_names':['research','reviewed'],'unread':False});assert s==200,(s,r);a=snap('update_after');assert a['bookmark'][0]['unread']==0 and len(a['bookmark_tag'])==2;l.verified('update_tags_and_read_state','invalid_after','update_after')
 lock=l.lock(volume,'db.sqlite3')
 try:
  s,r=l.http('PATCH',f'/api/bookmarks/{bid}/',{'title':'Recovered title'});assert s==500,(s,r);assert snap('locked_after')==a
 finally:l.unlock(lock)
 l.verified('database_write_lock_failure','update_after','locked_after')
 s,r=l.http('PATCH',f'/api/bookmarks/{bid}/',{'title':'Recovered title'});assert s==200,(s,r);a=snap('recovery_after');assert a['bookmark'][0]['title']=='Recovered title';l.verified('database_write_lock_recovery','locked_after','recovery_after')
 s,r=l.http('POST',f'/api/bookmarks/{bid}/archive/');assert s==204,(s,r);a=snap('archive_after');assert a['bookmark'][0]['is_archived']==1;l.verified('archive_bookmark','recovery_after','archive_after')
 app.restart(timeout=15);l.ready('/login/');s,r=l.http('GET',f'/api/bookmarks/{bid}/');assert s==200 and r['is_archived'] and r['title']=='Recovered title',(s,r);assert snap('restart_after')==a;l.verified('restart_persistence','archive_after','restart_after')
 s,r=l.http('DELETE',f'/api/bookmarks/{bid}/');assert s==204,(s,r);a=snap('delete_after');assert not a['bookmark'] and not a['bookmark_tag'];l.verified('delete_bookmark_clears_associations','restart_after','delete_after',retained_tags=len(a['tag']))
 l.success(__file__,database='SQLite file, original Django settings',business='bookmark metadata fetch/tags/read/archive/delete',limit='archive here is bookmark flag; not proof of Internet Archive or HTML snapshot success')
