"""Rebuild the pinned original Quarkus services using JDK25 and Maven.
User authorized direct Maven here because the checkout's mandated Dev MCP is not
available. Does not modify business code or add application extensions.
"""
import json, os, pathlib, shutil, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
REPO=ROOT/'work/repos/heroes'
OUT=ROOT/'work/evidence/quarkus-continuation'
SHA='0d5a6a32dbfc387f52be407a8f5a515881c9cf00'
REMOTE='https://github.com/quarkusio/quarkus-super-heroes.git'
OUT.mkdir(parents=True,exist_ok=True)
if not REPO.exists():
    subprocess.run(['git','init',str(REPO)],check=True)
    subprocess.run(['git','-C',str(REPO),'fetch','--depth','1',REMOTE,SHA],check=True)
    subprocess.run(['git','-C',str(REPO),'checkout','--detach','FETCH_HEAD'],check=True)
actual=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()
dirty=subprocess.check_output(['git','-C',str(REPO),'status','--porcelain','--untracked-files=no'],text=True)
if actual!=SHA or dirty:raise RuntimeError('Refuse to overwrite changed/different upstream checkout')
java=os.environ.get('RESEARCH_JAVA25_HOME',str(ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home'))
mvn=os.environ.get('RESEARCH_MAVEN_BIN') or shutil.which('mvn')
if not mvn:raise RuntimeError('Set RESEARCH_MAVEN_BIN')
cache=os.environ.get('RESEARCH_MAVEN_CACHE',str(ROOT/'work/runtime/maven-repository'))
commands=[]
# Serial builds avoid redundant cache traffic. 300s also handles Quarkus's own
# concurrent platform-classifier downloads that share a per-GAV resolver lock.
jobs=[('rest-narration',['package'],[]),('rest-narration',['failsafe:integration-test','failsafe:verify'],[]),('rest-fights',['package'],['-DskipTests','-Dquarkus.devservices.enabled=false'])]
if '--fight-tests' in sys.argv:
    jobs=[('rest-fights',['test'],['-Dquarkus.devservices.enabled=false','-Dquarkus.mongodb.connection-string=mongodb://127.0.0.1:38417','-Dquarkus.mongodb.database=fights_upstream_tests','-Dquarkus.http.test-port=38483'])]
for module,goals,extra in jobs:
    cmd=[mvn,'-B','-f',str(REPO/module/'pom.xml'),f'-Dmaven.repo.local={cache}','-Daether.syncContext.named.time=300','-Dquarkus.otel.enabled=false',*extra,*goals]
    commands.append(cmd)
    name=module+'-'+goals[0].replace(':','-')
    environment=os.environ|{'JAVA_HOME':java}
    if '--fight-tests' in sys.argv:
        # Upstream assertions compare English Bean Validation messages.
        # Keep this test environment choice explicit; do not change app locale.
        environment['JAVA_TOOL_OPTIONS']=(os.environ.get('JAVA_TOOL_OPTIONS','')+' -Duser.language=en -Duser.country=US').strip()
    with (OUT/(name+'-rebuild.log')).open('w') as f:
        subprocess.run(cmd,env=environment,stdout=f,stderr=subprocess.STDOUT,check=True)
(OUT/'rebuild-commands.json').write_text(json.dumps(commands,indent=2))
print('Requested upstream build/tests completed. Original test doubles and the separate real smoke have different acceptance scopes.')
