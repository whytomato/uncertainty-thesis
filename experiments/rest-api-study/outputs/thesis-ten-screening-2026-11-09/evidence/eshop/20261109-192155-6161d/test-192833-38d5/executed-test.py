"""Actual YARP -> native Catalog; compare original responses and SQL snapshot."""
import sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('eshop',attach=True);e=Evidence(d,__file__)
try:
 rows=json.loads((d.dest/'native-resources.json').read_text());bff=next(x for x in rows if x['displayName']=='mobile-bff');url=next(x['url'] for x in bff['urls'] if x['name']=='http')
 before=e.sql('SELECT count(*) count,max("Id") max_id FROM "Catalog"',db='catalogdb',role='postgres',label='before proxy read');s,direct=e.http('GET','http://localhost:5222/api/catalog/items?api-version=1.0');assert s==200
 s,proxied=e.http('GET',url+'/catalog-api/api/catalog/items?api-version=1.0',timeout=45);assert s==200 and proxied==direct,(s,proxied)
 after=e.sql('SELECT count(*) count,max("Id") max_id FROM "Catalog"',db='catalogdb',role='postgres',label='after proxy read');assert before==after;e.verified('mobile_yarp_catalog_same_data',before=before,after=after,identical=True);e.finish(real_deepseek=False)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
