"""Upload original manual; real Ollama embedding, SQLite and Chroma readback."""
import sys,time,json,hashlib,sqlite3
from pathlib import Path
import requests
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 root=Path(__file__).resolve().parents[3];w=root/'work/services-behavior-2026-11-04'
 e=Evidence(root/'outputs/services-behavior-2026-11-04/evidence/smartfix/rag-events.json')
 manual=w/'repos/smartfix/data/documents/uploads/real_electrolux_washing_machine_manual.txt'
 start=time.time()
 with manual.open('rb') as f:r=requests.post('http://127.0.0.1:45701/documents/upload',files={'file':(manual.name,f,'text/plain')},timeout=600)
 end=time.time();body=r.json()
 e.events.append(dict(kind='http',start=start,end=end,seconds=end-start,method='POST',url=r.url,status=r.status_code,request={'filename':manual.name,'sha256':hashlib.sha256(manual.read_bytes()).hexdigest()},response=body));e.save()
 assert r.status_code==200,body
 s,docs=e.request('GET','http://127.0.0.1:45701/documents');doc=next(x for x in docs if x['filename']==manual.name)
 conn=sqlite3.connect('file:'+str(w/'smartfix-data/knowledge-base.db')+'?mode=ro',uri=True)
 rows=conn.execute('select embedding_model,embedding_dimensions,vector_id from chunks where document_id=?',(doc['id'],)).fetchall();conn.close()
 assert rows and all(x[0]=='nomic-embed-text' and x[1]==768 and x[2] for x in rows),rows[:2]
 e.events.append(dict(kind='database_read',database='SQLite',document_id=doc['id'],chunk_count=len(rows),embedding_models=sorted(set(x[0] for x in rows)),dimensions=sorted(set(x[1] for x in rows))));e.save()
 s,rag=e.request('POST','http://127.0.0.1:45701/rag/retrieve',{'query':'washing machine cleaning the drain pump filter','top_k':3})
 assert s==200 and rag['retrieved_count']==3 and all(x['document_id']==doc['id'] for x in rag['retrieved_chunks']),rag
 assert rag['query_embedding_metadata']['model']=='nomic-embed-text'
 e.verified('smartfix_real_manual_embedding_retrieval',document_id=doc['id'],sqlite_chunks=len(rows),retrieved_chunks=rag['retrieved_count'],source_manual_sha256=hashlib.sha256(manual.read_bytes()).hexdigest())
 print('Real manual upload, embeddings, SQLite and Chroma retrieval passed:',len(rows),'chunks')
if __name__=='__main__':main()
