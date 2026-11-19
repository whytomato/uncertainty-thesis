"""Supplement the earlier API-only restart case with direct, unchanged SQL state."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('weknora',attach=True);e=Evidence(d,__file__);base='http://127.0.0.1:47201/api/v1'
def snapshot(label):
 queries={'knowledge':"SELECT id,parse_status,file_hash FROM knowledges WHERE deleted_at IS NULL ORDER BY id",'chunks':"SELECT id,knowledge_id,md5(content) AS content_hash FROM chunks ORDER BY id",'vectors':"SELECT id,knowledge_id,dimension,md5(embedding::text) AS vector_hash FROM embeddings ORDER BY id",'messages':"SELECT id,session_id,role,md5(content) AS content_hash FROM messages ORDER BY id"}
 return {name:e.sql(q,db='weknora',label=label+' '+name) for name,q in queries.items()}
try:
 email=e.sql("SELECT email FROM users WHERE email LIKE 'research-%@example.com' ORDER BY created_at LIMIT 1",db='weknora')[0]['email'];s,r=e.http('POST',base+'/auth/login',{'email':email,'password':'ResearchPassword2026!'},sensitive=True);assert s==200;e.session.headers['Authorization']='Bearer '+r['data']['token'];before=snapshot('before restart');assert before['knowledge'] and before['vectors'] and before['messages']
 e.record('restart',service='api',action='restart original process; database, vectors and file volumes retained');d.role('api').restart(timeout=20);d.ready('api',['curl','-f','http://localhost:8080/health'])
 for k in before['knowledge']:
  s,r=e.http('GET',base+'/knowledge/'+k['id']);assert s==200 and r['data']['parse_status']==k['parse_status']
 after=snapshot('after restart');assert before==after
 e.verified('restart_direct_sql_hashes_unchanged',before=before,after=after);e.finish(real_dependencies=True)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
