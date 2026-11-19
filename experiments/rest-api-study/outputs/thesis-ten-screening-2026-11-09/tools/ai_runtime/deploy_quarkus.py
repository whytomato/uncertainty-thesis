from common import *
import importlib.util
spec=importlib.util.spec_from_file_location('legacy_infra',ROOT/'outputs/start_quarkus_infra.py');legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
d=Deployment('quarkus')
try:
 for name,image,options,args in legacy.SPECS:
  role=name.removeprefix('research-q-');env={};port=None;extra={};i=0
  while i<len(options):
   item=options[i]
   if item=='-e':k,v=options[i+1].split('=',1);env[k]=v;i+=2
   elif item=='-p':_,hp,cp=options[i+1].split(':');port=(int(hp),int(cp));i+=2
   elif item=='--entrypoint':extra['entrypoint']=options[i+1];i+=2
   elif item=='--no-healthcheck':extra['healthcheck']={'test':['NONE']};i+=1
   else:raise ValueError(item)
  volumes={}
  if role=='mongo':
   volumes={d.volume('mongo'):{'bind':'/data/db','mode':'rw'}};args=['--bind_ip_all','--dbpath','/data/db','--port','27017']
  if role=='kafka':volumes={d.volume('kafka'):{'bind':'/tmp/kraft-combined-logs','mode':'rw'}}
  d.run(role,image,env=env,command=args,port=port,aliases=[name],volumes=volumes,**extra)
 for role,port,user,db,module in [('heroes',42013,'superman','heroes_database','rest-heroes'),('villains',42014,'superbad','villains_database','rest-villains')]:
  d.run(role,'postgres@sha256:3a4264520e121176619f54ff867d12774bc81e95e7b84db58d63bccdb6144b81',env={'POSTGRES_USER':user,'POSTGRES_PASSWORD':user,'POSTGRES_DB':db},port=(port,5432),volumes={d.volume(role):{'bind':'/var/lib/postgresql','mode':'rw'}});d.ready(role,['pg_isready','-U',user,'-d',db]);q=(ROOT/'work/repos/heroes'/module/'deploy/db-init/initialize-tables.sql').read_text();r=d.role(role).exec_run(['psql','-U',user,'-d',db,'-v','ON_ERROR_STOP=1','-c',q]);assert r.exit_code==0,r.output.decode()
 d.run('locations','mariadb@sha256:2d50fe0f77dac919396091e527e5e148a9de690e58f32875f113bef6506a17f5',env={'MARIADB_USER':'locations','MARIADB_PASSWORD':'locations','MARIADB_DATABASE':'locations_database','MARIADB_ROOT_PASSWORD':'locations'},port=(42019,3306),volumes={d.volume('locations'):{'bind':'/var/lib/mysql','mode':'rw'}});d.ready('locations',['mariadb','-ulocations','-plocations','locations_database','-e','SELECT 1']);q=(ROOT/'work/repos/heroes/grpc-locations/deploy/db-init/initialize-tables.sql').read_text();r=d.role('locations').exec_run(['mariadb','-ulocations','-plocations','locations_database','-e',q]);assert r.exit_code==0,r.output.decode()
 d.ready('mongo',['mongosh','--quiet','--eval','db.adminCommand({ping:1})']);deadline=time.time()+180
 while time.time()<deadline:
  try:
   if requests.get('http://127.0.0.1:38486/apis/registry/v2/system/info',timeout=3).ok:break
  except requests.RequestException:pass
  time.sleep(2)
 else:raise RuntimeError('registry not ready')
 d.record('deployed',scope='PG heroes/villains, MariaDB locations, Mongo fights, Kafka, Apicurio; original native applications start in smoke script')
except BaseException:d.logs();raise
