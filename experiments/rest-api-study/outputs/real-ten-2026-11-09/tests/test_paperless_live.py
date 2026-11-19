import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
def pdf(text):
 stream=('BT /F1 18 Tf 60 740 Td ('+text+') Tj ET').encode()
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
 raw=b'%PDF-1.4\n';offsets=[0]
 for i,obj in enumerate(objs,1):offsets.append(len(raw));raw+=str(i).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
 start=len(raw);raw+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{n:010d} 00000 n \n'.encode() for n in offsets[1:]);raw+=f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode();return raw
with Lab('paperless',46909) as l:
 pg=l.volume('postgres');redis=l.volume('valkey');password=secrets.token_urlsafe(24);adminpw=secrets.token_urlsafe(24)
 db=l.run('postgres','postgres:18-alpine',env={'POSTGRES_USER':'paperless','POSTGRES_PASSWORD':password,'POSTGRES_DB':'paperless'},volumes={pg:{'bind':'/var/lib/postgresql','mode':'rw'}},aliases=['db'])
 def dbready():
  for _ in range(90):
   if db.exec_run(['pg_isready','-U','paperless','-d','paperless']).exit_code==0:return
   time.sleep(1)
  raise RuntimeError('Postgres readiness failed')
 dbready();broker=l.run('broker','valkey/valkey:9-alpine',volumes={redis:{'bind':'/data','mode':'rw'}},aliases=['broker'])
 volumes={l.volume(role):{'bind':'/usr/src/paperless/'+role,'mode':'rw'} for role in ['data','media','consume','export']}
 app=l.run('app','ghcr.io/paperless-ngx/paperless-ngx:3.4.2',env={'PAPERLESS_REDIS':'redis://broker:6379','PAPERLESS_DBHOST':'db','PAPERLESS_DBENGINE':'postgresql','PAPERLESS_DBNAME':'paperless','PAPERLESS_DBUSER':'paperless','PAPERLESS_DBPASS':password,'PAPERLESS_ADMIN_USER':'coverage','PAPERLESS_ADMIN_PASSWORD':adminpw,'PAPERLESS_ADMIN_MAIL':'coverage@example.invalid','PAPERLESS_SECRET_KEY':secrets.token_urlsafe(40),'PAPERLESS_URL':l.base,'PAPERLESS_OCR_LANGUAGE':'eng','PAPERLESS_TIME_ZONE':'UTC','PAPERLESS_CONSUMER_DELETE_DUPLICATES':'true','PAPERLESS_TASK_WORKERS':'1','PAPERLESS_THREADS_PER_WORKER':'1'},volumes=volumes,port=8000)
 l.ready('/accounts/login/',timeout=360)
 s,r=l.http('POST','/api/token/',{'username':'coverage','password':adminpw});assert s==200,(s,r);l.session.headers['Authorization']='Token '+r['token'];l.session.headers['Accept']='application/json; version=9';l.verified('original_service_login')
 queries={'documents':'select id,title,content,checksum,correspondent_id from documents_document order by id','tags':'select id,name from documents_tag order by id','correspondents':'select id,name from documents_correspondent order by id','document_tags':'select id,document_id,tag_id from documents_document_tags order by id'}
 def state():
  rows={}
  for key,sql in queries.items():
   r=db.exec_run(['psql','-U','paperless','-d','paperless','-At','-c',"SELECT COALESCE(json_agg(row_to_json(t)),'[]'::json) FROM ("+sql+') t;']);assert r.exit_code==0,r.output.decode();rows[key]=json.loads(r.output)
  l.record('database_read',engine='PostgreSQL',queries=queries,volume=pg);return rows
 def snap(label):return l.snapshot(label,state())
 def taskwait(taskid,status):
  for _ in range(120):
   s,r=l.http('GET','/api/tasks/?task_id='+taskid);assert s==200,(s,r)
   tasks=r if isinstance(r,list) else r['results']
   found=[t for t in tasks if t['task_id']==taskid]
   if found and found[0]['status'] in ['SUCCESS','FAILURE']:
    assert found[0]['status']==status,found[0];uuid.UUID(taskid)
    sql="select task_id,status from documents_paperlesstask where task_id='"+taskid+"'"
    dbtask=db.exec_run(['psql','-U','paperless','-d','paperless','-At','-c',"SELECT json_agg(row_to_json(t)) FROM ("+sql+") t;"]);assert dbtask.exit_code==0;rows=json.loads(dbtask.output);assert rows[0]['status']==status.lower();l.record('task_database_snapshot',query=sql,rows=rows);return found[0]
   time.sleep(1)
  raise AssertionError('task did not reach terminal state')
 b=snap('metadata_before');s,r=l.http('POST','/api/tags/',{'name':'Research'});assert s==201,(s,r);tag=r['id'];s,r=l.http('POST','/api/correspondents/',{'name':'Synthetic Supplier'});assert s==201,(s,r);cor=r['id'];a=snap('metadata_after');assert len(a['tags'])==1 and len(a['correspondents'])==1;l.verified('create_tag_and_correspondent','metadata_before','metadata_after')
 document=pdf('Research invoice A739 amber pump 42 dollars')
 def upload(content,title):return l.http('POST','/api/documents/post_document/',data={'title':title,'tags':str(tag),'correspondent':str(cor)},files={'document':('research.pdf',content,'application/pdf')})
 s,r=upload(document,'Research invoice');assert s==200 and isinstance(r,str),(s,r);task=taskwait(r,'SUCCESS');docid=task['related_document'];s,r=l.http('GET',f'/api/documents/{docid}/');assert s==200 and 'A739' in r['content'];a=snap('consume_after');assert len(a['documents'])==1 and 'A739' in a['documents'][0]['content'] and a['documents'][0]['correspondent_id']==cor and a['document_tags'][0]['tag_id']==tag;l.verified('upload_queue_extract_and_persist_document','metadata_after','consume_after',task_id=task['task_id'],limit='PDF embedded text extraction; no claim of scanned-image OCR accuracy')
 s,r=upload(document,'Duplicate invoice');assert s==200,(s,r);taskwait(r,'FAILURE');assert snap('duplicate_after')==a;l.verified('duplicate_document_async_failure_no_duplicate','consume_after','duplicate_after')
 s,r=l.http('PATCH',f'/api/documents/{docid}/',{'tags':[99999999]});assert s==400,(s,r);assert snap('invalid_after')==a;l.verified('invalid_tag_no_write','duplicate_after','invalid_after')
 broker.stop(timeout=10);l.record('fault_injection',dependency='Valkey broker',action='stop actual broker')
 s,r=upload(pdf('Recovery invoice B941 blue valve 17 dollars'),'Recovery invoice');assert s==500,(s,r);assert snap('broker_failed_after')==a;l.verified('broker_outage_no_document_commit','invalid_after','broker_failed_after')
 broker.start()
 for _ in range(60):
  if broker.exec_run(['valkey-cli','ping']).output.strip()==b'PONG':break
  time.sleep(1)
 l.record('recovery',dependency='Valkey',action='broker restarted and PING verified');time.sleep(3)
 s,r=upload(pdf('Recovery invoice B941 blue valve 17 dollars'),'Recovery invoice');assert s==200,(s,r);taskwait(r,'SUCCESS');a=snap('broker_recovery_after');assert len(a['documents'])==2 and sum('B941' in d['content'] for d in a['documents'])==1;l.verified('broker_recovery_consumes_exactly_one','broker_failed_after','broker_recovery_after')
 db.stop(timeout=15);l.record('fault_injection',dependency='PostgreSQL',action='stop actual database');s,r=l.http('POST','/api/tags/',{'name':'After database recovery'});assert s==500,(s,r)
 db.start();dbready();assert snap('db_restarted_before_retry')==a;l.verified('database_outage_no_business_write','broker_recovery_after','db_restarted_before_retry')
 s,r=l.http('POST','/api/tags/',{'name':'After database recovery'});assert s==201,(s,r);a=snap('db_recovery_after');assert sum(t['name']=='After database recovery' for t in a['tags'])==1;l.verified('database_recovery','db_restarted_before_retry','db_recovery_after')
 app.restart(timeout=25);l.ready('/accounts/login/',timeout=240);s,r=l.http('GET',f'/api/documents/{docid}/');assert s==200 and 'A739' in r['content'];assert snap('restart_after')==a;l.verified('restart_persistence','db_recovery_after','restart_after')
 l.success(__file__,database='PostgreSQL 18',middleware='Valkey 9 actual broker plus original Celery worker and document parser',business='PDF upload/async extraction/tag/correspondent/duplicate detection',limits='Office converters, mail ingestion, cloud AI and image OCR accuracy not verified')
