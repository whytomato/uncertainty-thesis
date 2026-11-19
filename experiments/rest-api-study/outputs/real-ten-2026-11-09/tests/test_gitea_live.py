"""Original Gitea binary, real Git and SQLite. Records before/after and rollback/restart.
Each invocation uses a new synthetic database. No secrets are written into evidence.
"""
import sys, os, json, sqlite3, subprocess, time, uuid, re, getpass
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from gitea_support import *
gate=json.loads((OUT/'evidence/repository-scale.json').read_text());gate=next(r for r in gate['systems'] if r['system']=='gitea');assert gate['counts']['non_test_source']>0
RUN_ID=time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]
DEST=OUT/'evidence'/'gitea'/RUN_ID;DEST.mkdir(parents=True)
(DEST/'run.json').write_text(json.dumps({'system':'gitea','start':time.time(),'port':46800,'run_id':RUN_ID}))
DATA=WORK/'data'/('gitea-'+RUN_ID);DATA.mkdir()
BINARY=WORK/'bin/gitea';CFG=DATA/'app.ini';DB=DATA/'gitea.db'
CFG.write_text(f'''APP_NAME = Coverage Gitea
RUN_MODE = prod
RUN_USER = {getpass.getuser()}
[server]
PROTOCOL = http
HTTP_ADDR = 127.0.0.1
HTTP_PORT = 46800
DOMAIN = 127.0.0.1
ROOT_URL = http://127.0.0.1:46800/
DISABLE_SSH = true
OFFLINE_MODE = true
APP_DATA_PATH = {DATA}/appdata
[database]
DB_TYPE = sqlite3
PATH = {DB}
SQLITE_TIMEOUT = 500
SQLITE_JOURNAL_MODE = WAL
[repository]
ROOT = {DATA}/repositories
[security]
INSTALL_LOCK = true
[service]
DISABLE_REGISTRATION = true
[mailer]
ENABLED = false
[actions]
ENABLED = false
[log]
MODE = console
LEVEL = Warn
''')
CFG.chmod(0o600)
base=[str(BINARY),'--work-path',str(DATA),'--config',str(CFG)]
e=LiveEvidence(DEST/'events.json');name='coverage-gitea';url='http://127.0.0.1:46800/api/v1';user='coverageuser';repo='database-recovery';auth=None
names=[name]
def cli(args):
 r=subprocess.run(base+args,text=True,capture_output=True,timeout=180)
 if r.returncode:raise RuntimeError('Gitea CLI failed: '+str(args[0])+'; '+r.stderr[-1500:])
 return r.stdout
def start():
 proc.start(name,base+['web'],46800,DATA)
 proc.ready(url+'/version',name,timeout=90)
def snap(label):
 with sqlite3.connect(DB) as c:
  c.row_factory=sqlite3.Row
  queries={'repository':'select id,owner_id,name,num_issues,num_closed_issues from repository order by id',
   'issue':'select id,repo_id,"index",name as title,content,is_closed,num_comments from issue order by id',
   'comment':'select id,type,poster_id,issue_id,content from comment order by id',
   'label':'select id,repo_id,name,color,num_issues,num_closed_issues from label order by id',
   'issue_label':'select * from issue_label order by id',
   'issue_index':'select group_id,max_index from issue_index order by group_id'}
  result={table:[dict(r) for r in c.execute(sql)] for table,sql in queries.items()}
 e.snapshot(label,result);return result
def call(method,path,body=None,authenticated=True):return e.call(method,url+path,body,auth=auth if authenticated else None)
def verified(case,before,after,**extra):e.verified(case,state_labels=[before,after],**extra)
try:
 e.event('source_gate',commit=gate['commit'],release=gate['release'],source_nonblank_lines=gate['counts']['non_test_source'],domain=gate['domain'],entities=gate['business_entities'])
 cli(['migrate'])
 output=cli(['admin','user','create','--username',user,'--email','coverage@example.invalid','--random-password','--must-change-password=false'])
 match=re.search(r"generated random password is '([^']+)'",output);assert match is not None
 auth=(user,match.group(1));del output,match
 with sqlite3.connect(DB) as c:
  e.event('setup',service='Gitea',version=subprocess.check_output([BINARY,'--version'],text=True).strip(),database=str(DB),sqlite_version=c.execute('select sqlite_version()').fetchone()[0],journal_mode=c.execute('pragma journal_mode').fetchone()[0],busy_timeout_ms=500,external_middleware='none; native Git + SQLite + local filesystem, built-in queues/cache/session',source_commit=subprocess.check_output(['git','-C',str(WORK/'repos/gitea'),'rev-parse','HEAD'],text=True).strip())
 start()
 b=snap('repository_before');s,r=call('POST','/user/repos',{'name':repo,'private':False,'auto_init':True,'description':'Synthetic persistence and recovery acceptance'});assert s==201,(s,r)
 a=snap('repository_after');assert len(a['repository'])==len(b['repository'])+1 and a['repository'][0]['name']==repo
 verified('create_repository','repository_before','repository_after')
 path=f'/repos/{user}/{repo}'
 b=snap('duplicate_repository_before');s,r=call('POST','/user/repos',{'name':repo});assert s==409,(s,r)
 assert snap('duplicate_repository_after')==b
 verified('duplicate_repository_no_change','duplicate_repository_before','duplicate_repository_after')
 b=snap('issue_before');s,r=call('POST',path+'/issues',{'title':'Persistent issue','body':'Acceptance payload'});assert s==201,(s,r)
 idx=r['number'];issueid=r['id'];ip=path+f'/issues/{idx}'
 a=snap('issue_after');assert len(a['issue'])==1 and a['issue'][0]['id']==issueid and a['repository'][0]['num_issues']==1
 verified('create_issue','issue_before','issue_after')
 b=snap('comment_before');s,r=call('POST',ip+'/comments',{'body':'Independent database witness'});assert s==201,(s,r)
 a=snap('comment_after');assert a['issue'][0]['num_comments']==1 and any(x['content']=='Independent database witness' for x in a['comment'])
 verified('create_comment','comment_before','comment_after')
 b=snap('label_before');s,r=call('POST',path+'/labels',{'name':'recovery','color':'0066cc'});assert s==201,(s,r)
 label=r['id'];s,r=call('POST',ip+'/labels',{'labels':[label]});assert s==200,(s,r)
 a=snap('label_after');assert len(a['label'])==1 and any(x['issue_id']==issueid and x['label_id']==label for x in a['issue_label'])
 verified('associate_issue_label','label_before','label_after')
 b=snap('invalid_before');s,r=call('POST',path+'/issues',{'title':''});assert s==422,(s,r)
 assert snap('invalid_after')==b
 verified('invalid_issue_no_change','invalid_before','invalid_after')
 b=snap('unauthorized_before');s,r=call('POST',path+'/issues',{'title':'Must not be written'},authenticated=False);assert s==401,(s,r)
 assert snap('unauthorized_after')==b
 verified('unauthorized_issue_no_change','unauthorized_before','unauthorized_after')
 b=snap('locked_before')
 payload={'title':'Recovered after real SQLite write lock','body':'Exactly one successful write after lock release'}
 lock=sqlite3.connect(DB);lock.execute('BEGIN IMMEDIATE')
 try:
  e.event('fault_injection',dependency='SQLite',sql='BEGIN IMMEDIATE',purpose='hold real write lock until HTTP call finishes')
  s,r=call('POST',path+'/issues',payload);assert s==500,(s,r)
  assert snap('locked_after')==b
 finally:lock.rollback();lock.close();e.event('recovery',dependency='SQLite',action='release external write lock')
 verified('database_lock_failure_no_partial_write','locked_before','locked_after')
 b=snap('retry_before');s,r=call('POST',path+'/issues',payload);assert s==201,(s,r)
 a=snap('retry_after');assert len(a['issue'])==2 and sum(x['title']==payload['title'] for x in a['issue'])==1 and a['repository'][0]['num_issues']==2
 verified('database_lock_recovery','retry_before','retry_after',limit='one failed attempt then one successful retry; does not establish general request idempotency')
 b=snap('close_before');s,r=call('PATCH',ip,{'state':'closed'});assert s==201,(s,r)
 a=snap('close_after');assert a['issue'][0]['is_closed']==1 and a['repository'][0]['num_closed_issues']==1 and a['label'][0]['num_closed_issues']==1
 verified('close_issue_updates_related_counts','close_before','close_after')
 proc.stop(name);start()
 assert snap('restart_after')==a
 s,r=call('GET',ip);assert s==200 and r['state']=='closed' and r['comments']==1 and r['labels'][0]['id']==label
 s,r=call('GET',ip+'/comments');assert s==200 and r[0]['body']=='Independent database witness'
 verified('restart_persists_issue_comment_label','close_after','restart_after')
 clone=DATA/'clone-readback'
 r=subprocess.run(['git','clone','--quiet',f'http://127.0.0.1:46800/{user}/{repo}.git',str(clone)],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stderr
 head=subprocess.check_output(['git','-C',str(clone),'rev-parse','HEAD'],text=True).strip()
 server_head=subprocess.check_output(['git','--git-dir',str(DATA/'repositories'/user/(repo+'.git')),'rev-parse','HEAD'],text=True).strip();assert head==server_head
 e.event('verified_non_http',case='real_git_http_clone_readback',commit=head,server_commit=server_head,readme=(clone/'README.md').read_text())
 # Retain deployed contract independently from observed operations.
 r=requests.get('http://127.0.0.1:46800/swagger.v1.json',timeout=10);r.raise_for_status();contract=r.json()
 (DEST/'swagger.json').write_text(json.dumps(contract,indent=2))
 (DEST/'result.json').write_text(json.dumps({'passed':True,'system':'gitea','test':str(Path(__file__).resolve()),'cases':[r['case'] for r in e.events if r['kind']=='verified'],'http_cases':11,'non_http_cases':1,'test_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'contract_operations':sum(m in {'get','post','put','patch','delete','head','options','trace'} for x in contract['paths'].values() for m in x)},indent=2))
 print('PASS',DEST,flush=True)
finally:
 auth=None
 cleanup(names,[46800],DEST/'cleanup.json')
