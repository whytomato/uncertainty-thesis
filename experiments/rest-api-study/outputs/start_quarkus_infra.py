"""Start/stop isolated original Quarkus backing services in this task's Lima VM.
Requires the official Lima Docker VM already running. No replacement services.
"""
import json, os, pathlib, subprocess, sys, time, urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent
EVIDENCE=ROOT/'work/evidence/quarkus-continuation'
LIMA=pathlib.Path(os.environ.get('RESEARCH_LIMACTL',str(ROOT/'work/runtime/lima/bin/limactl')))
VM=os.environ.get('RESEARCH_LIMA_VM','travel-atlas')
ENV=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
LABEL='codex.research=restapi-uncertainty-20261028'
NETWORK='research-quarkus'
SPECS=[
 # Official mongo:8 exits on this Ubuntu kernel's version-string guard.
 # Use the already available official 8.0.14 binary as standalone MongoDB.
 ('research-q-mongo','mongodb/mongodb-atlas-local:8.0.14',['-p','127.0.0.1:38417:27017','--no-healthcheck','--entrypoint','mongod'],['--bind_ip_all','--dbpath','/tmp','--port','27017']),
 ('research-q-registry','quay.io/apicurio/apicurio-registry:3.1.7',['-p','127.0.0.1:38486:8086','-e','QUARKUS_HTTP_PORT=8086','-e','REGISTRY_AUTH_ANONYMOUS_READ_ACCESS_ENABLED=true','-e','JAVA_OPTS_APPEND=-Xmx384m'],[]),
 ('research-q-kafka','apache/kafka-native:4.2.0',['-p','127.0.0.1:39092:39092',
  '-e','KAFKA_NODE_ID=1','-e','KAFKA_PROCESS_ROLES=broker,controller',
  '-e','KAFKA_LISTENERS=INTERNAL://:9092,EXTERNAL://:39092,CONTROLLER://:9093',
  '-e','KAFKA_ADVERTISED_LISTENERS=INTERNAL://research-q-kafka:9092,EXTERNAL://127.0.0.1:39092',
  '-e','KAFKA_LISTENER_SECURITY_PROTOCOL_MAP=INTERNAL:PLAINTEXT,EXTERNAL:PLAINTEXT,CONTROLLER:PLAINTEXT',
  '-e','KAFKA_INTER_BROKER_LISTENER_NAME=INTERNAL','-e','KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER',
  '-e','KAFKA_CONTROLLER_QUORUM_VOTERS=1@research-q-kafka:9093',
  '-e','KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1','-e','KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=1',
  '-e','KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=1','-e','KAFKA_AUTO_CREATE_TOPICS_ENABLE=true'],[])
]

PIN_FILE=ROOT/'outputs/quarkus-container-images.json'
if PIN_FILE.exists():
    pins=json.loads(PIN_FILE.read_text())
    SPECS=[(name,pins[image]['digest'],options,args)
           for name,image,options,args in SPECS]


def docker(*args,check=True):
    command=[str(LIMA),'shell','--workdir=/tmp',VM,'docker',*args]
    chunks=[]
    with (EVIDENCE/'infra-commands.log').open('a',buffering=1) as f:
        f.write(json.dumps(command)+'\n')
        process=subprocess.Popen(command,env=ENV,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        for line in process.stdout:
            chunks.append(line)
            f.write(line)
        code=process.wait()
    result=subprocess.CompletedProcess(command,code,stdout=''.join(chunks))
    if check and result.returncode:raise RuntimeError(result.stdout)
    return result


def inspect_owned(name):
    r=docker('inspect',name,check=False)
    if r.returncode:return None
    item=json.loads(r.stdout)[0]
    if item['Config'].get('Labels',{}).get('codex.research')!='restapi-uncertainty-20261028':
        raise RuntimeError('Refusing to touch an unrelated container: '+name)
    return item


def main():
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    if '--pull' in sys.argv:
        inventory=[]
        for name,image,_,_ in SPECS:
            docker('pull',image)
            inventory.append({'name':name,'image_ref':image,'image':json.loads(docker('image','inspect',image).stdout)[0]})
            (EVIDENCE/'container-images.json').write_text(json.dumps(inventory,indent=2))
        return
    if '--stop' in sys.argv:
        for name,_,_,_ in reversed(SPECS):
            if inspect_owned(name):docker('rm','-f','-v',name)
        network=docker('network','inspect',NETWORK,check=False)
        if not network.returncode:
            labels=json.loads(network.stdout)[0].get('Labels',{})
            if labels.get('codex.research')!='restapi-uncertainty-20261028':
                raise RuntimeError('Refusing to remove an unrelated network')
            docker('network','rm',NETWORK)
        return
    r=docker('network','inspect',NETWORK,check=False)
    if r.returncode:docker('network','create','--label',LABEL,NETWORK)
    elif json.loads(r.stdout)[0].get('Labels',{}).get('codex.research')!='restapi-uncertainty-20261028':
        raise RuntimeError('Refusing to reuse an unrelated network')
    inventory=[]
    for name,image,options,args in SPECS:
        item=inspect_owned(name)
        if item is None:
            docker('run','-d','--name',name,'--label',LABEL,'--network',NETWORK,*options,image,*args)
        elif item['Config']['Image']!=image:
            raise RuntimeError(name+' uses another image; preserve its data and explicitly remove it before recreating')
        elif not item['State']['Running']:
            docker('start',name)
        inventory.append({'name':name,'image_ref':image,'image':json.loads(docker('image','inspect',image).stdout)[0]})
        (EVIDENCE/'container-images.json').write_text(json.dumps(inventory,indent=2))
    deadline=time.monotonic()+180
    while time.monotonic()<deadline:
        try:
            with urllib.request.urlopen('http://127.0.0.1:38486/apis/registry/v2/system/info',timeout=3) as r:
                if r.status==200:break
        except OSError:time.sleep(2)
    else:raise RuntimeError('Registry did not become ready; inspect infra-commands.log/container logs')
    for name,_,_,_ in SPECS:
        item=inspect_owned(name)
        if not item or not item['State']['Running']:
            raise RuntimeError(name+' stopped: '+docker('logs','--tail','30',name,check=False).stdout)
    r=docker('exec','research-q-mongo','mongosh','--quiet','--eval','JSON.stringify(db.adminCommand({ping:1}))')
    if '"ok":1' not in r.stdout:raise RuntimeError('MongoDB ping failed: '+r.stdout)
    print('Mongo 38417; Kafka 39092; Apicurio 38486. Images, ping and commands recorded.')

if __name__=='__main__':main()
