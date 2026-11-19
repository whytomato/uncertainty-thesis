"""Verify original mobile YARP proxy against original catalog after tunnel repair."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 out=Path(__file__).resolve().parents[1]
 rows=json.loads((out/'evidence/eshop/resources-current.json').read_text())
 bff=next(r for r in rows if r['displayName']=='mobile-bff');assert bff['state']=='Running' and bff['healthStatus']=='Healthy'
 url=next(u['url'] for u in bff['urls'] if u['name']=='http')
 e=Evidence(out/'evidence/eshop/bff-events.json')
 s,direct=e.request('GET','http://localhost:5222/api/catalog/items?api-version=1.0');assert s==200 and direct
 s,proxied=e.request('GET',url+'/catalog-api/api/catalog/items?api-version=1.0');assert s==200 and proxied==direct,(s,proxied)
 e.verified('eshop_original_mobile_bff_catalog',url=url,identical_to_catalog=True)
 print('PASS original mobile-bff -> network tunnel -> catalog:',url)
if __name__=='__main__':main()
