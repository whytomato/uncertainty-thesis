"""Start only the research Atlas Local container in the dedicated Lima VM."""
import pathlib,subprocess,os,json,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[1];e=ROOT/'work/evidence/travel-agent-continuation';e.mkdir(parents=True,exist_ok=True)
lima=os.environ.get('RESEARCH_LIMACTL',str(ROOT/'work/runtime/lima/bin/limactl'));vm=os.environ.get('RESEARCH_LIMA_VM','travel-atlas');env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
name='research-travel-atlas';image='mongodb/mongodb-atlas-local:8.0.14';label='restapi-uncertainty-20261028'
def docker(*args,check=True):
 cmd=[lima,'shell','--workdir=/tmp',vm,'docker',*args]
 r=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 with (e/'atlas-commands.log').open('a') as f:f.write(json.dumps(cmd)+'\n'+r.stdout+'\n')
 if check and r.returncode:raise RuntimeError(r.stdout)
 return r
r=docker('inspect',name,check=False)
if r.returncode==0:
 item=json.loads(r.stdout)[0]
 assert item['Config'].get('Labels',{}).get('codex.research')==label,'Unrelated container'
 if '--stop' in sys.argv:docker('stop',name);sys.exit()
 if not item['State']['Running']:docker('start',name)
else:
 if '--stop' in sys.argv:sys.exit()
 docker('run','-d','--name',name,'--label','codex.research='+label,'-p','127.0.0.1:37017:27017',image)
(e/'atlas-image.json').write_text(docker('image','inspect',image).stdout)
deadline=time.monotonic()+180
while time.monotonic()<deadline:
 r=docker('exec',name,'mongosh','--quiet','--eval','JSON.stringify(db.adminCommand({ping:1}))',check=False)
 if r.returncode==0 and '"ok":1' in r.stdout:print('Atlas Local ready on 127.0.0.1:37017');break
 time.sleep(2)
else:raise RuntimeError('Atlas did not become ready; inspect container logs')
