"""Restore fixed research repositories and build real applications.
Requires git, Maven 3.9+, RESEARCH_JAVA_HOME (21), RESEARCH_JAVA25_HOME (25).
No cloud credentials, containers, global services, or application patches.
"""
import os,pathlib,subprocess,json,shutil
ROOT=pathlib.Path(__file__).resolve().parent.parent
REPOS=ROOT/'work/repos';REPOS.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'work/evidence';OUT.mkdir(parents=True,exist_ok=True)
rows=json.loads((ROOT/'outputs/repositories-baseline.json').read_text())
selected=[r for r in rows if r['id'] in ['petclinic','petclinic-config','travel']]
selected.append({'id':'petclinic-current','remote':'https://github.com/spring-petclinic/spring-petclinic-microservices.git','commit':'e8b747ab522721076cacb5cf688eb8a54ba8c5c9'})
for r in selected:
 p=REPOS/r['id']
 if not p.exists():
  subprocess.run(['git','init',str(p)],check=True)
  subprocess.run(['git','-C',str(p),'fetch','--depth','1',r['remote'],r['commit']],check=True)
  subprocess.run(['git','-C',str(p),'checkout','--detach','FETCH_HEAD'],check=True)
 actual=subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()
 dirty=subprocess.check_output(['git','-C',str(p),'status','--porcelain','--untracked-files=no'],text=True)
 if actual!=r['commit'] or dirty:raise RuntimeError(f'Refuse to overwrite modified/different checkout: {p}')
mvn=os.environ.get('RESEARCH_MAVEN_BIN') or shutil.which('mvn')
if not mvn:raise RuntimeError('Set RESEARCH_MAVEN_BIN to Maven executable')
cache=os.environ.get('RESEARCH_MAVEN_CACHE',str(ROOT/'work/runtime/maven-repository'))
for repo,key,extra in [('petclinic','RESEARCH_JAVA_HOME',['-DskipTests']),('petclinic-current','RESEARCH_JAVA_HOME',['-pl','spring-petclinic-customers-service','-am','-DskipTests']),('travel','RESEARCH_JAVA25_HOME',['-pl',','.join(f'{d}/{d}-{s}' for d in ['cars','flights','hotels'] for s in ['microservice','mcp-server']),'-am','-Dspring-boot.build-image.skip=true'])]:
 java=os.environ[key]
 command=[mvn,'-B','-f',str(REPOS/repo/'pom.xml'),f'-Dmaven.repo.local={cache}',*extra,'package']
 with (OUT/f'{repo}-build.log').open('w') as log:subprocess.run(command,env=os.environ|{'JAVA_HOME':java},stdout=log,stderr=subprocess.STDOUT,check=True)
print('Prepared fixed source versions; run outputs/tests scripts as documented.')
