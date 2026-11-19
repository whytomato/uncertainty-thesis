"""Query the research AppHost PostgreSQL without printing/storing generated credentials."""
from pathlib import Path
import json,subprocess,os
ROOT=Path(__file__).resolve().parents[3]
def query(sql,database='orderingdb'):
 snapshot=json.load(open(ROOT/'work/services-behavior-2026-11-04/logs/eshop-resources-retry.json'))
 pg=next(x['name'] for x in snapshot['resources'] if x['displayName']=='postgres')
 cmd=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker']
 env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
 inspect=subprocess.run(cmd+['inspect',pg],capture_output=True,text=True,env=env,timeout=20);inspect.check_returncode()
 container=json.loads(inspect.stdout)[0];config=container['Config']
 image=subprocess.run(cmd+['image','inspect',container['Image']],capture_output=True,text=True,env=env,timeout=20);image.check_returncode()
 tags=json.loads(image.stdout)[0].get('RepoTags',[])
 assert any(t.startswith(('ankane/pgvector:','registry-1.docker.io/ankane/pgvector:')) for t in tags),'Unexpected database image'
 values=dict(x.split('=',1) for x in config['Env'] if '=' in x);secret=values['POSTGRES_PASSWORD']
 script='IFS= read -r PGPASSWORD; export PGPASSWORD; exec psql -U postgres -d "$1" -tAc "$2"'
 r=subprocess.run(cmd+['exec','-i',pg,'sh','-c',script,'--',database,sql],input=secret+'\n',capture_output=True,text=True,env=env,timeout=20)
 if r.returncode:raise RuntimeError('PostgreSQL readback failed: '+r.stderr[-500:])
 return r.stdout.strip()
