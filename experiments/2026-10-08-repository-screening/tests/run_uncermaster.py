"""Compile byte-identical upstream classes; exercise real loopback HTTP boundaries.
Order confirmation adds H2 JPA and loopback gRPC; no PostgreSQL or Kafka is deployed.
"""
from pathlib import Path
import hashlib, json, os, shutil, subprocess, tempfile
ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'work/repos/uncermaster-example'
expected = '35669066791845c3f3239c64fcb521f0600b89a3'
assert subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip() == expected
replay = Path(tempfile.mkdtemp(prefix='uncermaster-',dir=ROOT/'work/replays'))
shutil.copy(ROOT/'tests/uncermaster/pom.xml', replay/'pom.xml')
files = ['ecommerce/checkout-service/src/main/kotlin/com/example/ecommerce/checkout/ExchangeRateService.kt', 'ecommerce/fraud-service/src/main/kotlin/com/example/ecommerce/fraud/ExternalFraudClient.kt']
files += ['ecommerce/order-confirmation-service/src/main/kotlin/com/example/ecommerce/orderconfirmation/' + name + '.kt' for name in ['OrderConfirmationService', 'OrderConfirmation', 'OrderConfirmationModels', 'OrderConfirmationRepository']]
proto = 'ecommerce/common-proto/src/main/proto/ecommerce.proto'
proto_target = replay/'src/main/proto/ecommerce.proto'
proto_target.parent.mkdir(parents=True)
shutil.copyfile(source/proto, proto_target)
hashes = {proto: hashlib.sha256(proto_target.read_bytes()).hexdigest()}
for file in files:
    target = replay/'src/main/kotlin'/Path(file).name
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source/file,target)
    assert target.read_bytes() == (source/file).read_bytes()
    hashes[file] = hashlib.sha256(target.read_bytes()).hexdigest()
target = replay/'src/test/kotlin/BoundarySmokeTest.kt'
target.parent.mkdir(parents=True)
for test in (ROOT/'tests/uncermaster').glob('*Test.kt'): shutil.copy(test,target.parent/test.name)
env = os.environ.copy()
env['JAVA_HOME'] = str(next((ROOT/'work/runtime').glob('jdk-*/Contents/Home')))
env['PATH'] = env['JAVA_HOME']+'/bin:'+env['PATH']
env['MAVEN_USER_HOME'] = str(ROOT/'work/runtime/maven-home')
maven = next((ROOT/'work/runtime/maven-home').glob('wrapper/dists/**/bin/mvn'))
command = [str(maven),'-B','-ntp','-Dmaven.repo.local='+str(ROOT/'work/runtime/maven-repository'),'test']
evidence = ROOT/'work/evidence'
(evidence/'uncermaster-run.json').write_text(json.dumps(dict(sha=expected,original_files_sha256=hashes,command=command,replay=str(replay),harness=dict(database='H2 via Spring Data JPA',grpc='1.76.0 generator and direct runtime dependencies; upstream specifies 1.60.1',reason='Upstream osx-aarch_64 generator is x86_64 and cannot execute on this host without Rosetta',broker='not deployed; handler is invoked directly',upstream_source_changed=False)),indent=2))
with (evidence/'uncermaster-tests.log').open('w') as log:
    result = subprocess.run(command,cwd=replay,env=env,stdout=log,stderr=subprocess.STDOUT)
dest = evidence/'uncermaster-surefire'
dest.mkdir(exist_ok=True)
for file in (replay/'target/surefire-reports').glob('TEST-*.xml'): shutil.copy(file,dest/file.name)
print('exit=',result.returncode,'replay=',replay,flush=True)
raise SystemExit(result.returncode)
