"""Run original Medplum HTTP/SQL stack against workspace-only Postgres/Redis.

Uses upstream test setup (cloud providers, node-fetch and BullMQ are mocked).
No claim about subscription delivery, workers, or a production deployment.
"""
from pathlib import Path
import hashlib, json, os, shutil, socket, subprocess, sys, time

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'work/repos/medplum-core'
SHA='39c4978d683cb4186d1b54b507a8b68d627396b6'
REPLAY=ROOT/'work/replays/medplum-server-39c4978d'
SERVER=REPLAY/'packages/server'
EVIDENCE=ROOT/'work/evidence'
NODE=ROOT/'work/runtime/node-v24.21.0-darwin-arm64/bin/node'
PG=ROOT/'work/runtime/postgres-16.15.0/bin'
REDIS=ROOT/'work/runtime/redis-7.4.2/src/redis-server'
DATA=ROOT/'work/runtime/medplum-postgres-data'
env={**os.environ,'PATH':str(NODE.parent)+os.pathsep+os.environ['PATH'],'NO_PROXY':'127.0.0.1,localhost','TEST_MAX_WORKERS':'1'}
env['RESEARCH_EVIDENCE']=str(EVIDENCE)
def run(cmd,**kwargs): return subprocess.run(list(map(str,cmd)),check=True,env=env,**kwargs)
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def logged(name,cmd,cwd):
    print(name,flush=True)
    with (EVIDENCE/name).open('w') as log:run(cmd,cwd=cwd,stdout=log,stderr=subprocess.STDOUT)

assert subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()==SHA
for package in ['server','core','fhir-router','definitions']:
    for source in (REPO/'packages'/package/'src').rglob('*'):
        if source.is_file():assert source.read_bytes()==(REPLAY/source.relative_to(REPO)).read_bytes(),source
pgport,redisport=port(),port()
env['POSTGRES_HOST']='127.0.0.1';env['POSTGRES_PORT']=str(pgport)
config=json.loads((REPO/'packages/server/medplum.config.json').read_text())
config['database'].update(host='127.0.0.1',port=pgport)
config['redis'].update(host='127.0.0.1',port=redisport)
(SERVER/'medplum.config.json').write_text(json.dumps(config,indent=2))
if not (DATA/'PG_VERSION').exists():logged('medplum-initdb.log',[PG/'initdb','-D',DATA,'-U','medplum','-A','trust','--no-locale','--encoding=UTF8'],ROOT)
redislog=(EVIDENCE/'medplum-redis.log').open('a')
redisproc=None;pg_started=False
try:
    run([PG/'pg_ctl','-D',DATA,'-l',EVIDENCE/'medplum-postgres.log','-o',f"-h 127.0.0.1 -p {pgport} -c unix_socket_directories=''",'start','-w'],stdout=subprocess.DEVNULL)
    pg_started=True
    redisproc=subprocess.Popen([str(REDIS),'--bind','127.0.0.1','--port',str(redisport),'--requirepass','medplum','--save','','--appendonly','no'],stdout=redislog,stderr=subprocess.STDOUT)
    for _ in range(100):
        try:
            with socket.create_connection(('127.0.0.1',redisport),timeout=.1):break
        except OSError:time.sleep(.05)
    else:raise RuntimeError('Redis failed to start')
    if not (DATA/'research-seeded').exists():
        bootstrap="""import pg from 'pg';
const c=new pg.Client({host:'127.0.0.1',port:Number(process.env.POSTGRES_PORT),user:'medplum',database:'postgres'});await c.connect();
if(!(await c.query("SELECT 1 FROM pg_database WHERE datname='medplum_test'")).rowCount)await c.query('CREATE DATABASE medplum_test');
if(!(await c.query("SELECT 1 FROM pg_roles WHERE rolname='medplum_test_readonly'")).rowCount)await c.query("CREATE USER medplum_test_readonly WITH PASSWORD 'medplum_test_readonly'");
await c.query('GRANT pg_read_all_data TO medplum_test_readonly');await c.end();"""
        run([NODE,'--input-type=module','-e',bootstrap],cwd=REPLAY)
        logged('medplum-server-seed.log',[NODE,REPLAY/'node_modules/vitest/vitest.mjs','run','--config','vite.seed.config.ts','--testTimeout=400000'],SERVER)
        (DATA/'research-seeded').write_text(SHA)
    if '--seed-only' not in sys.argv:
        demo=ROOT/'work/repos/medplum-transfer-center-demo'
        bot=demo/'src/bots/patient-bed-assignment-bot.ts'
        assert bot.read_bytes()==subprocess.check_output(['git','-C',str(demo),'show','328137be5246ba7af83cf50967b90aeee01200b1:src/bots/patient-bed-assignment-bot.ts'])
        client=demo/'node_modules/@medplum/core/dist/esm/index.mjs'
        entry=SERVER/'src/research-bed-entry.ts'
        entry.write_text('export { handler } from '+json.dumps(str(bot))+';\nexport { MedplumClient } from '+json.dumps(str(client))+';\n')
        run([NODE,REPLAY/'node_modules/esbuild/bin/esbuild',entry,'--bundle','--platform=node','--format=esm','--outfile='+str(SERVER/'src/research-bed-adapter.mjs')],cwd=REPLAY)
        (EVIDENCE/'medplum-server-source-hashes.json').write_text(json.dumps({'server_sha':SHA,'demo_handler_sha256':hashlib.sha256(bot.read_bytes()).hexdigest(),'demo_sdk_sha256':hashlib.sha256(client.read_bytes()).hexdigest(),'server_lock_sha256':hashlib.sha256((REPO/'package-lock.json').read_bytes()).hexdigest()},indent=2))
        shutil.copyfile(ROOT/'tests/medplum-server.smoke.ts',SERVER/'src/research-boundary.test.ts')
        logged('medplum-server-tests.log',[NODE,REPLAY/'node_modules/vitest/vitest.mjs','run','src/research-boundary.test.ts','--maxWorkers=1'],SERVER)
finally:
    if redisproc:
        redisproc.terminate();redisproc.wait(timeout=10)
    redislog.close()
    if pg_started:run([PG/'pg_ctl','-D',DATA,'stop','-m','fast','-w'],stdout=subprocess.DEVNULL)
print('Local experiment complete; database/cache processes stopped.',flush=True)
