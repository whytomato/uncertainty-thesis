from common import *
import subprocess
d=Deployment('quarkus',attach=True);out={'contracts':{},'databases':{},'native_artifacts':[]}
for role,port in [('heroes',42003),('villains',42004),('fights',42002),('narration',42007)]:
 try:
  r=requests.get(f'http://127.0.0.1:{port}/q/openapi',headers={'Accept':'application/json'},timeout=4);doc=r.json();assert r.ok and 'paths' in doc;out['contracts'][role]={'port':port,'method_path_operations':[{'method':m.upper(),'path':p} for p,v in doc['paths'].items() for m in v if m in ['get','post','put','patch','delete']]};(d.dest/(role+'-openapi.json')).write_text(json.dumps(doc,indent=2))
 except Exception as ex:out['contracts'][role]={'error':type(ex).__name__}
for role,user,db in [('heroes','superman','heroes_database'),('villains','superbad','villains_database')]:
 q="SELECT json_build_object('version',version(),'bytes',pg_database_size(current_database()),'tables',(SELECT json_agg(t) FROM (SELECT relname,n_live_tup,pg_total_relation_size(relid) bytes FROM pg_stat_user_tables)t))";r=d.role(role).exec_run(['psql','-U',user,'-d',db,'-tAc',q]);assert r.exit_code==0;out['databases'][role]={'query':q,'result':json.loads(r.output)}
q="SELECT JSON_OBJECT('version',VERSION(),'rows',(SELECT COUNT(*) FROM locations),'bytes',(SELECT SUM(data_length+index_length) FROM information_schema.tables WHERE table_schema='locations_database'))";r=d.role('locations').exec_run(['mariadb','-ulocations','-plocations','locations_database','-Nse',q]);assert r.exit_code==0;out['databases']['locations']={'query':q,'result':json.loads(r.output)}
r=d.role('mongo').exec_run(['mongosh','--quiet','fights_fullstack_20261104','--eval','JSON.stringify({version:db.version(),stats:db.stats(),collections:db.getCollectionNames()})']);assert r.exit_code==0;out['databases']['fights']=json.loads(r.output)
for jar in (ROOT/'work/repos/heroes').glob('*/target/quarkus-app/quarkus-run.jar'):out['native_artifacts'].append({'path':str(jar),'sha256':hashlib.sha256(jar.read_bytes()).hexdigest()})
out['source_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT/'work/repos/heroes',text=True).strip();out['source_diff_sha256']=hashlib.sha256(subprocess.check_output(['git','diff','HEAD'],cwd=ROOT/'work/repos/heroes')).hexdigest()
(d.dest/'application-runtime-details.json').write_text(json.dumps(out,indent=2));print('Quarkus contracts and database versions/sizes saved')
