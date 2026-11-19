from pathlib import Path
import re,json,time
O=Path(__file__).resolve().parents[1];pattern=re.compile(rb'\bsk-[A-Za-z0-9_-]{20,}|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}');hits=[];excluded=[];count=0
for p in O.rglob('*'):
 if not p.is_file() or any(x in p.parts for x in ['bin','obj','__pycache__']):continue
 raw=p.read_bytes();count+=1
 if p.name=='runtime-openapi.json' and 'onyx' in p.parts:
  d=json.loads(raw)
  for path in ['/auth/mobile/login','/auth/mobile/refresh']:
   example=d['paths'][path]['post']['responses']['200']['content']['application/json']['example']
   if pattern.search(str(example.get('access_token','')).encode()):
    excluded.append({'file':str(p.relative_to(O)),'path':path,'field':'response schema example/access_token','reason':'upstream public OpenAPI example; not an execution token'});example['access_token']='[PUBLIC SCHEMA EXAMPLE OMITTED FROM SCAN]'
  raw=json.dumps(d).encode()
 if pattern.search(raw):hits.append(str(p.relative_to(O)))
r={'time':time.time(),'scanned_files':count,'unexpected_key_or_jwt_matches':hits,'public_schema_examples_excluded':excluded,'scope':'Pattern scan; matched values never printed. Actual model key was only in terminated relay process memory.'};(O/'evidence/credential-scan.json').write_text(json.dumps(r,indent=2));assert not hits,hits;print('Credential pattern scan passed',count,'files; documented schema examples',len(excluded))
