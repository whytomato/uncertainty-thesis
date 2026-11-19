"""Run upstream gateway tests plus the uncertainty smoke in a disposable copy.

The original clone stays unchanged. Requires local JDK and Maven dependencies.
"""
from pathlib import Path
import io
import json
import os
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'work/repos/spring-petclinic-microservices'
EXPECTED = '1d76b00d683e86b62867a6bf59530f8ab301244f'
sha = subprocess.check_output(['git', '-C', str(SOURCE), 'rev-parse', 'HEAD'], text=True).strip()
if sha != EXPECTED:
    raise SystemExit(f'Wrong upstream SHA: {sha}')
replays = ROOT / 'work/replays'
replays.mkdir(exist_ok=True)
checkout = Path(tempfile.mkdtemp(prefix='petclinic-', dir=replays))
archive = subprocess.check_output(['git', '-C', str(SOURCE), 'archive', 'HEAD'])
with tarfile.open(fileobj=io.BytesIO(archive)) as source_archive:
    source_archive.extractall(checkout, filter='data')
target = checkout / 'spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/GatewayUncertaintySmokeTest.java'
shutil.copyfile(ROOT / 'tests/petclinic/GatewayUncertaintySmokeTest.java', target)
environment = os.environ.copy()
environment['JAVA_HOME'] = str(next((ROOT / 'work/runtime').glob('jdk-*/Contents/Home')))
environment['MAVEN_USER_HOME'] = str(ROOT / 'work/runtime/maven-home')
environment['PATH'] = environment['JAVA_HOME'] + '/bin:' + environment['PATH']
command = ['./mvnw', '-B', '-ntp', '-pl', 'spring-petclinic-api-gateway', '-am',
           '-Dmaven.repo.local=' + str(ROOT / 'work/runtime/maven-repository'),
           '-Dtest=ApiGatewayControllerTest,FallbackControllerTest,GatewayUncertaintySmokeTest',
           '-Dsurefire.failIfNoSpecifiedTests=false', 'test']
log = ROOT / 'work/evidence/petclinic-tests.log'
(ROOT / 'work/evidence/petclinic-run.json').write_text(json.dumps({'sha':sha,'checkout':str(checkout),'command':command},indent=2))
with log.open('w') as output:
    result = subprocess.run(command, cwd=checkout, env=environment, stdout=output, stderr=subprocess.STDOUT)
reports = checkout / 'spring-petclinic-api-gateway/target/surefire-reports'
dest = ROOT / 'work/evidence/petclinic-surefire'
dest.mkdir(exist_ok=True)
if reports.exists():
    for path in reports.glob('TEST-*.xml'):
        shutil.copyfile(path, dest / path.name)
print(f'Petclinic exit={result.returncode}; log={log}; checkout={checkout}')
raise SystemExit(result.returncode)
