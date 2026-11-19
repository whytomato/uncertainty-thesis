from common import *
d=Deployment('wrenai',attach=True);out={}
code="const db=require('better-sqlite3')('/app/data/db.sqlite3',{readonly:true});console.log(JSON.stringify({version:db.prepare('select sqlite_version() as version').get(),schema:db.prepare(\"select name,sql from sqlite_master where type='table' order by name\").all(),counts:db.prepare(\"select name from sqlite_master where type='table'\").all().map(x=>({table:x.name,rows:db.prepare('select count(*) as n from ['+x.name+']').get().n}))}));db.close()"
r=d.role('web').exec_run(['node','-e',code]);assert r.exit_code==0;out['sqlite']=json.loads(r.output)
code="""import requests,json
base='http://qdrant:6333';cols=requests.get(base+'/collections').json();out={'version':requests.get(base).json(),'collections':[]}
for c in cols['result']['collections']:
 name=c['name'];info=requests.get(base+'/collections/'+name).json();points=requests.post(base+'/collections/'+name+'/points/scroll',json={'limit':2,'with_vector':True,'with_payload':False}).json();items=points.get('result',{}).get('points',[]);out['collections'].append({'name':name,'info':info,'vector_samples':[{'id':x['id'],'dimension':len(x.get('vector',[]))} for x in items]})
print(json.dumps(out))"""
r=d.role('api').exec_run(['python','-c',code]);assert r.exit_code==0;out['qdrant']=json.loads(r.output)
for role in ['api','web','engine','ibis']:
 c=d.role(role);out[role+'_image']={'id':c.image.id,'labels':c.image.attrs.get('Config',{}).get('Labels')}
r=requests.get('http://127.0.0.1:47302',timeout=20);out['web']={'status':r.status_code,'bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest()}
(d.dest/'application-runtime-details.json').write_text(json.dumps(out,indent=2));print('SQLite, actual Qdrant vectors and image identity captured')
