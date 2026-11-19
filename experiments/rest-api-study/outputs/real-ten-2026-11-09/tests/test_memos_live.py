import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
with Lab('memos',46902) as l:
 volume=l.volume('data')
 app=l.run('app','neosmemo/memos:26.11.0',env={'MEMOS_MODE':'prod','MEMOS_PORT':'5230','MEMOS_DATA':'/var/opt/memos'},volumes={volume:{'bind':'/var/opt/memos','mode':'rw'}},port=5230)
 l.ready('/')
 pw=secrets.token_urlsafe(24);s,r=l.http('POST','/api/users',{'username':'coverage','password':pw,'role':'ADMIN'});assert s==200,(s,r)
 s,r=l.http('POST','/api/auth/signin',{'passwordCredentials':{'username':'coverage','password':pw}});assert s==200,(s,r);l.session.headers['Authorization']='Bearer '+r['accessToken'];l.verified('create_account_and_signin')
 queries={'space':'select id,uid,title from space order by id','space_member':'select space_id,user_id,status,role from space_member order by space_id,user_id','memo':'select id,uid,creator_id,row_status,content,visibility,space_id from memo order by id','memo_relation':'select * from memo_relation order by memo_id,related_memo_id','reaction':'select id,creator_id,memo_id,reaction_type from reaction order by id'}
 def snap(label):return l.snapshot(label,l.sql(volume,'memos_prod.db',queries))
 b=snap('space_before');s,r=l.http('POST','/api/spaces',{'title':'Coverage space'});assert s==200,(s,r);space=r['name'];a=snap('space_after');assert len(a['space'])==len(b['space'])+1 and len(a['space_member'])==len(b['space_member'])+1;l.verified('create_space_membership','space_before','space_after')
 s,r=l.http('POST','/api/memos',{'content':'Synthetic maintenance note #coverage','visibility':'SPACE','space':space});assert s==200,(s,r);memo=r['name'];a=snap('memo_after');assert len(a['memo'])==1 and a['memo'][0]['space_id']==a['space'][-1]['id'];l.verified('create_space_memo','space_after','memo_after')
 s,r=l.http('POST','/api/'+memo+'/comments',{'content':'Recorded inspection complete','visibility':'PRIVATE'});assert s==200,(s,r);comment=r['name'];a=snap('comment_after');assert len(a['memo'])==2 and len(a['memo_relation'])==1;l.verified('comment_and_relation','memo_after','comment_after')
 s,r=l.http('POST','/api/memos',{'content':'Missing required space','visibility':'SPACE'});assert s==400,(s,r);assert snap('invalid_after')==a;l.verified('space_visibility_requires_space','comment_after','invalid_after')
 lock=l.lock(volume,'memos_prod.db')
 try:
  s,r=l.http('POST','/api/memos',{'content':'After real lock','visibility':'PRIVATE'});assert s==500,(s,r);assert snap('locked_after')==a
 finally:l.unlock(lock)
 l.verified('write_lock_failure','invalid_after','locked_after')
 s,r=l.http('POST','/api/memos',{'content':'After real lock','visibility':'PRIVATE'});assert s==200,(s,r);a=snap('recovery_after');assert sum(x['content']=='After real lock' for x in a['memo'])==1;l.verified('write_lock_recovery','locked_after','recovery_after')
 s,r=l.http('PATCH','/api/'+memo+'?updateMask=state',{'state':'ARCHIVED'});assert s==200,(s,r);a=snap('archive_after');assert next(x for x in a['memo'] if x['uid']==memo.split('/')[-1])['row_status']=='ARCHIVED';l.verified('archive_memo','recovery_after','archive_after')
 app.restart(timeout=15);l.ready('/');s,r=l.http('GET','/api/'+memo);assert s==200 and r['state']=='ARCHIVED',(s,r);assert snap('restart_after')==a;l.verified('restart_persistence','archive_after','restart_after')
 s,r=l.http('DELETE','/api/'+memo);assert s==200,(s,r);a=snap('delete_after');assert len(a['memo'])==1 and len(a['memo_relation'])==0;l.verified('delete_memo_comment_subtree','restart_after','delete_after')
 l.success(__file__,database='SQLite WAL; original 10000ms busy timeout',business='space/membership/memo/comment/archive/delete')
