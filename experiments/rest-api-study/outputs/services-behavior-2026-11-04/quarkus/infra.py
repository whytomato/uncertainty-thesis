import sys,pathlib,subprocess,json,time
OUT=pathlib.Path(__file__).resolve().parent;ROOT=OUT.parents[2]
sys.path.insert(0,str(ROOT/'outputs'));import start_quarkus_infra as old
old.EVIDENCE=OUT
# Retain old names/labels, but keep data in named volumes for browser handoff.
old.SPECS=[(n,i,o+(['-v','research-q-mongo-data:/data/db'] if n=='research-q-mongo' else []),(['--bind_ip_all','--dbpath','/data/db','--port','27017'] if n=='research-q-mongo' else a)) for n,i,o,a in old.SPECS]
D=old.docker
SPECS=[('research-q-heroes-db','postgres@sha256:3a4264520e121176619f54ff867d12774bc81e95e7b84db58d63bccdb6144b81',42013,5432,['POSTGRES_USER=superman','POSTGRES_PASSWORD=superman','POSTGRES_DB=heroes_database'],'/var/lib/postgresql'),('research-q-villains-db','postgres@sha256:3a4264520e121176619f54ff867d12774bc81e95e7b84db58d63bccdb6144b81',42014,5432,['POSTGRES_USER=superbad','POSTGRES_PASSWORD=superbad','POSTGRES_DB=villains_database'],'/var/lib/postgresql'),('research-q-locations-db','mariadb@sha256:2d50fe0f77dac919396091e527e5e148a9de690e58f32875f113bef6506a17f5',42019,3306,['MARIADB_USER=locations','MARIADB_PASSWORD=locations','MARIADB_DATABASE=locations_database','MARIADB_ROOT_PASSWORD=locations'],'/var/lib/mysql')]
def execute_input(name,args,body):
 c=[str(old.LIMA),'shell','--workdir=/tmp',old.VM,'docker','exec','-i',name,*args]
 r=subprocess.run(c,input=body,text=True,env=old.ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 with (OUT/'database-init.log').open('a') as f:f.write(json.dumps(c)+'\n'+r.stdout)
 if r.returncode:raise RuntimeError(r.stdout)
 return r.stdout
if __name__=='__main__':
 old.main()
 for name,image,host,port,env,volume_path in SPECS:
  if sys.argv[1:] and name not in sys.argv[1:]:continue
  if not old.inspect_owned(name):
   opts=[v for e in env for v in ['-e',e]]
   D('run','-d','--name',name,'--label',old.LABEL,'--network',old.NETWORK,'--memory','512m','-p',f'127.0.0.1:{host}:{port}','-v',name+'-data:'+volume_path,*opts,image)
  elif not old.inspect_owned(name)['State']['Running']:D('start',name)
  for _ in range(90):
   cmd=['psql','-U',('superman' if 'heroes' in name else 'superbad'),'-d',('heroes_database' if 'heroes' in name else 'villains_database'),'-tAc','SELECT 1'] if image.startswith('postgres') else ['mariadb','-ulocations','-plocations','locations_database','-Nse','SELECT 1']
   if D('exec',name,*cmd,check=False).returncode==0:break
   time.sleep(2)
  else:raise RuntimeError(name+' not ready')
  module,user,db,table=({'research-q-heroes-db':('rest-heroes','superman','heroes_database','hero'),'research-q-villains-db':('rest-villains','superbad','villains_database','villain'),'research-q-locations-db':('grpc-locations','locations','locations_database','locations')})[name]
  if image.startswith('postgres'):
   query=D('exec',name,'psql','-U',user,'-d',db,'-tAc',f"SELECT to_regclass('public.{table}')").stdout.strip()
   if not query:execute_input(name,['psql','-v','ON_ERROR_STOP=1','-U',user,'-d',db],(ROOT/'work/repos/heroes'/module/'deploy/db-init/initialize-tables.sql').read_text())
  else:
   query=D('exec',name,'mariadb','-ulocations','-plocations','locations_database','-Nse',"SHOW TABLES LIKE 'locations'")
   if not query.stdout.strip():execute_input(name,['mariadb','-ulocations','-plocations','locations_database'],(ROOT/'work/repos/heroes'/module/'deploy/db-init/initialize-tables.sql').read_text())
 pins={i:json.loads(D('image','inspect',i).stdout)[0]['RepoDigests'] for n,i,*_ in SPECS if not sys.argv[1:] or n in sys.argv[1:]}
 (OUT/'database-image-pins.json').write_text(json.dumps(pins,indent=2))
 print('Original databases ready; schema initialized only if absent. Containers left running.')
