"""Exercise real remote PDF parser failure, native reparse, and PostgreSQL vectors."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('weknora',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:47201/api/v1'
def call(method,path,body=None,**kw):
 s,r=e.http(method,base+path,body,**kw);assert s in (200,201),(s,r);return r.get('data',r) if isinstance(r,dict) else r
def sql(q,label):return e.sql(q,db='weknora',label=label)
def pdf(lines):
 text='BT /F1 12 Tf 50 750 Td 18 TL '+ ' '.join(('('+s+') Tj T*') for s in lines)+' ET'
 objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>','<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>','<< /Length '+str(len(text))+' >>\nstream\n'+text+'\nendstream'];raw=b'%PDF-1.4\n';offset=[0]
 for i,obj in enumerate(objs,1):offset.append(len(raw));raw+=(str(i)+' 0 obj\n'+obj+'\nendobj\n').encode()
 xref=len(raw);raw+=('xref\n0 6\n0000000000 65535 f \n'+''.join(f'{n:010d} 00000 n \n' for n in offset[1:])+'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref)+'\n%%EOF\n').encode();return raw
try:
 email=sql("SELECT email FROM users WHERE email LIKE 'research-%@example.com' ORDER BY created_at LIMIT 1",'synthetic account')[0]['email'];login=call('POST','/auth/login',{'email':email,'password':'ResearchPassword2026!'},sensitive=True);e.session.headers['Authorization']='Bearer '+login['token']
 prior=next(json.loads(p.read_text()) for p in d.dest.glob('test-*/result.json') if json.loads(p.read_text()).get('knowledge_base_id'));kid=prior['knowledge_base_id'];tag=uuid.uuid4().hex[:10];fact='PDF-'+uuid.uuid4().hex[:12]
 raw=pdf(['Research parser recovery '+tag,'The dispatch code is '+fact,'This document contains synthetic test data.']);before=sql("SELECT id,parse_status FROM knowledges WHERE knowledge_base_id='"+kid+"'",'before PDF upload')
 e.record('fault_injection',service='docreader gRPC',action='stop');d.role('docreader').stop(timeout=10)
 try:
  row=call('POST','/knowledge-bases/'+kid+'/knowledge/file',files={'file':('recovery-'+tag+'.pdf',raw,'application/pdf')});fid=row['id'];deadline=time.time()+180
  while time.time()<deadline:
   state=call('GET','/knowledge/'+fid)
   if state['parse_status'] in ['failed','completed']:break
   time.sleep(3)
  assert state['parse_status']=='failed',state
  failed=sql("SELECT id,parse_status,error_message FROM knowledges WHERE id='"+fid+"'",'parser failure persists');e.verified('docreader_outage_is_visible',before=before,after=failed)
 finally:d.role('docreader').start();e.record('recovery',service='docreader gRPC',action='start')
 time.sleep(5);call('POST','/knowledge/'+fid+'/reparse',{});deadline=time.time()+240
 while time.time()<deadline:
  state=call('GET','/knowledge/'+fid)
  if state['parse_status'] in ['failed','completed']:break
  time.sleep(3)
 assert state['parse_status']=='completed',state
 rows=sql("SELECT id,parse_status,error_message FROM knowledges WHERE id='"+fid+"'",'reparse persisted');chunks=sql("SELECT id,content FROM chunks WHERE knowledge_id='"+fid+"'",'parsed PDF chunks');assert any(fact in x['content'] for x in chunks)
 vectors=sql("SELECT id,dimension,vector_dims(embedding::vector) AS actual_dimension FROM embeddings WHERE knowledge_id='"+fid+"'",'real vector dimensions');assert vectors and all(x['actual_dimension']==768 for x in vectors)
 retrieved=call('POST','/knowledge-search',{'query':'dispatch code research parser recovery '+tag,'knowledge_base_ids':[kid],'disable_keywords_match':True});assert fact in json.dumps(retrieved)
 e.verified('docreader_reparse_vectors_and_retrieval',after=rows,chunks=chunks,vectors=vectors,retrieval=retrieved)
 e.finish(real_embeddings=True,docreader_grpc_verified=True)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
