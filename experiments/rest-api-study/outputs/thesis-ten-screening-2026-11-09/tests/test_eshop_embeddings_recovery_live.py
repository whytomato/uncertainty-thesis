"""Original Catalog REST creates real 384-dimensional vectors; PG outage and recovery."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('eshop',attach=True);e=Evidence(d,__file__);base='http://localhost:5222/api/catalog'
def rows(label):return e.sql('SELECT "Id","Name",vector_dims("Embedding") dimensions,md5("Embedding"::text) vector_hash FROM "Catalog" WHERE "Name" LIKE \'ResearchVector-%\' ORDER BY "Id"',db='catalogdb',role='postgres',label=label)
try:
 s,c=e.http('GET',base+'/items?api-version=1.0');assert s==200;template=c['data'][0];before=rows('before creating products');names=[]
 for desc in ['A waterproof mountain trekking jacket for heavy rain and cold wind.','A lightweight cycling helmet with reflective safety strips.']:
  name='ResearchVector-'+uuid.uuid4().hex[:12];names.append(name);body=dict(name=name,description=desc,catalogBrandId=template['catalogBrandId'],catalogTypeId=template['catalogTypeId'],price=39.5,availableStock=12,restockThreshold=2,maxStockThreshold=50,pictureFileName=template.get('pictureFileName'))
  s,r=e.http('POST',base+'/items?api-version=1.0',body);assert s==201,(s,r)
 after=rows('after creating products');fresh=[x for x in after if x['Name'] in names];assert len(fresh)==2 and all(x['dimensions']==384 for x in fresh) and len({x['vector_hash'] for x in fresh})==2,fresh
 s,result=e.http('GET',base+'/items/withsemanticrelevance/waterproof%20mountain%20jacket?api-version=1.0');assert s==200 and any(x['id']==fresh[0]['Id'] for x in result['data']);e.verified('catalog_real_384_vectors_and_semantic_search',before=before,after=after,result=result,embedding_model='all-minilm',padding_or_fake_vectors=False)
 before=rows('before PG outage');d.role('postgres').stop(timeout=20);e.record('fault_injection',service='postgres',action='stop')
 try:s,r=e.http('GET',base+'/items?api-version=1.0');assert s>=500
 finally:d.role('postgres').start();e.record('recovery',service='postgres',action='start')
 deadline=time.time()+90
 while time.time()<deadline:
  s,r=e.http('GET',base+'/items?api-version=1.0')
  if s==200:break
  time.sleep(3)
 assert s==200;after=rows('after PG recovery');assert before==after;e.verified('postgres_outage_recovery_vectors_unchanged',before=before,after=after)
 e.finish(real_deepseek=False,real_embedding=True,model='all-minilm',dimensions=384)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
