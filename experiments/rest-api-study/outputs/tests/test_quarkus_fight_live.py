"""Real original Fight HTTP -> MongoDB -> Kafka/Apicurio -> Narration -> model smoke.
Start infra with outputs/start_quarkus_infra.py first. Requires kafka-python.
"""
import base64, io, json, os, pathlib, socket, subprocess, time, unittest, urllib.error, urllib.request, uuid
import test_quarkus_live as narration
from datetime import datetime
from kafka import KafkaConsumer
from fastavro import schemaless_reader

ROOT=pathlib.Path(__file__).resolve().parents[2]
REPO=ROOT/'work/repos/heroes/rest-fights'
EVIDENCE=ROOT/'work/evidence/quarkus-continuation'
EVENTS=[]
BASE='http://127.0.0.1:38482'


def record(kind,**data):
    EVENTS.append({'time':time.time(),'kind':kind,**data})
    (EVIDENCE/'fight-live-results.json').write_text(json.dumps(EVENTS,ensure_ascii=False,indent=2))

narration.record=record


def request(method,path,body=None,timeout=300):
    req=urllib.request.Request(BASE+path, data=None if body is None else json.dumps(body).encode(),method=method,headers={'Content-Type':'application/json'})
    start=time.monotonic()
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r:status,text=r.status,r.read().decode()
    except urllib.error.HTTPError as e:
        with e:status,text=e.code,e.read().decode()
    try:content=json.loads(text)
    except ValueError:content=text
    record('http',method=method,path=path,request=body,status=status,response=content,seconds=round(time.monotonic()-start,3))
    return status,content


class FightApplication:
    def __init__(self,config=None):self.config=config or {}
    def __enter__(self):
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            s.bind(('127.0.0.1',38482))
        config={'quarkus.http.host':'127.0.0.1','quarkus.http.port':'38482','quarkus.mongodb.connection-string':'mongodb://127.0.0.1:38417','quarkus.mongodb.database':'fights_live_research','quarkus.otel.enabled':'false','kafka.bootstrap.servers':'127.0.0.1:39092','mp.messaging.connector.smallrye-kafka.apicurio.registry.url':'http://127.0.0.1:38486/apis/registry/v2','quarkus.rest-client.narration-client.url':'http://127.0.0.1:38487'}
        timeout=os.environ.get('QUARKUS_FIGHT_NARRATION_TIMEOUT_SECONDS')
        if timeout is not None:
            if int(timeout)<=0:raise ValueError('Narration timeout must be positive')
            key='quarkus.fault-tolerance."io.quarkus.sample.superheroes.fight.service.FightService/narrateFight".timeout.'
            config[key+'value']=str(int(timeout))
            config[key+'unit']='seconds'
        config.update(self.config)
        cmd=[str(narration.JAVA),'-Xms64m','-Xmx512m',*[f'-D{k}={v}' for k,v in config.items()],'-jar',str(REPO/'target/quarkus-app/quarkus-run.jar')]
        with (EVIDENCE/'fight-app.log').open('w') as f:self.p=subprocess.Popen(cmd,cwd=REPO,stdout=f,stderr=subprocess.STDOUT)
        record('process_start',name='fight-app',pid=self.p.pid,command=cmd)
        try:
            deadline=time.monotonic()+150
            while time.monotonic()<deadline:
                if self.p.poll() is not None:raise RuntimeError(f'Fight exited {self.p.returncode}')
                try:
                    with urllib.request.urlopen(BASE+'/api/fights/hello',timeout=2) as r:
                        if r.status==200:return self
                except OSError:time.sleep(.5)
            raise RuntimeError('Fight readiness timeout')
        except BaseException:
            self.__exit__(None,None,None);raise
    def __exit__(self,*unused):
        self.p.terminate()
        try:self.p.wait(timeout=15)
        except subprocess.TimeoutExpired:self.p.kill();self.p.wait()
        record('process_stop',name='fight-app',code=self.p.returncode)


class FightChainLiveTests(unittest.TestCase):
    def test_original_business_chain_and_event(self):
        with narration.Application('fight-real-narration',{'quarkus.langchain4j.openai.enable-integration':'true'}), FightApplication():
            fixture={'hero':{'name':'Captain Sunwaffle','level':10,'powers':'Flying and making waffles','picture':'https://example.test/hero.png'},'villain':{'name':'Doctor Moonpickle','level':100,'powers':'Clever wordplay and harmless confetti','picture':'https://example.test/villain.png'},'location':{'name':'Maple Park','description':'A cheerful park hosting a friendly nonviolent puzzle contest.','picture':'https://example.test/park.png'}}
            status,fight=request('POST','/api/fights',fixture)
            self.assertEqual(status,200)
            self.assertEqual(fight['winnerName'],fixture['villain']['name'])
            self.assertEqual(fight['winnerTeam'],'villains')
            self.assertEqual(fight['loserName'],fixture['hero']['name'])
            self.assertTrue(fight['id'])
            status,persisted=request('GET','/api/fights/'+fight['id'])
            self.assertEqual(status,200)
            for field in fight:
                if field!='fightDate':self.assertEqual(persisted[field],fight[field])
            # Mongo BSON dates store milliseconds; preserve both original values
            # in evidence while checking the actual persistence precision.
            returned_date=datetime.fromisoformat(fight['fightDate'].replace('Z','+00:00'))
            stored_date=datetime.fromisoformat(persisted['fightDate'].replace('Z','+00:00'))
            self.assertEqual(stored_date,returned_date.replace(microsecond=(returned_date.microsecond//1000)*1000))
            record('mongo_roundtrip',fight_id=fight['id'],response_date=fight['fightDate'],persisted_date=persisted['fightDate'])
            consumer=KafkaConsumer('fights',bootstrap_servers='127.0.0.1:39092',group_id='quarkus-live-'+uuid.uuid4().hex,auto_offset_reset='earliest',enable_auto_commit=False,consumer_timeout_ms=45000)
            try:
                matching=None
                for message in consumer:
                    if fight['id'].encode() in message.value:
                        matching=message;break
                self.assertIsNotNone(matching,'No Kafka event for the persisted fight id')
                self.assertIn(fight['winnerName'].encode(),matching.value)
                self.assertIn(fight['loserName'].encode(),matching.value)
                # Apicurio 3.1.7 SerdeConfig defaults to Default4ByteIdHandler:
                # magic byte 0, 4-byte content id, then Avro datum. Its actual
                # serializer bytecode is saved with the runtime evidence.
                self.assertEqual(matching.value[0],0)
                content_id=int.from_bytes(matching.value[1:5],'big')
                with urllib.request.urlopen(f'http://127.0.0.1:38486/apis/registry/v2/ids/contentIds/{content_id}',timeout=10) as r:
                    registered_schema=json.load(r)
                decoded=schemaless_reader(io.BytesIO(matching.value[5:]),registered_schema)
                self.assertEqual(decoded['id'],fight['id'])
                self.assertEqual(decoded['winnerName'],fight['winnerName'])
                self.assertEqual(decoded['loserName'],fight['loserName'])
                self.assertEqual(decoded['winnerTeam'],fight['winnerTeam'])
                record('registered_avro_event_decoded',content_id=content_id,schema=registered_schema,event={k:str(v) if k=='fightDate' else v for k,v in decoded.items()})
                record('kafka_event',topic=matching.topic,partition=matching.partition,offset=matching.offset,fight_id=fight['id'],value_base64=base64.b64encode(matching.value).decode(),headers=[(k,None if v is None else base64.b64encode(v).decode()) for k,v in matching.headers],validation='Actual binary event contains unique persisted id and both participants; no simulated producer or consumer response.')
            finally:consumer.close()
            with urllib.request.urlopen('http://127.0.0.1:38486/apis/registry/v2/search/artifacts',timeout=10) as r:registry=json.load(r)
            record('registry_artifacts',response=registry)
            self.assertGreaterEqual(registry['count'],1)
            if os.environ.get('QUARKUS_FIGHT_DATA_ONLY')=='1':
                record('data_and_event_chain_completed',fight_id=fight['id'],boundary='Explicit data-only run: original Fight POST, Mongo GET, Kafka Avro decoding and registered schema verified. Narration/model not called.')
                return
            payload={k:v for k,v in fight.items() if k not in ['id','fightDate']}
            status,text=request('POST','/api/fights/narrate',payload)
            self.assertEqual(status,200)
            self.assertIsInstance(text,str)
            self.assertNotEqual(text.strip(),narration.FALLBACK.strip(),'Outer or inner fallback masked real model failure')
            # A title may be omitted in natural prose (Captain Sunwaffle ->
            # Sunwaffle). The distinctive fixture name must still be present.
            self.assertIn(fight['winnerName'].split()[-1],text)
            self.assertIn(fight['loserName'].split()[-1],text)
            record('real_business_chain_completed',fight_id=fight['id'],winner=fight['winnerName'],boundary='Direct original APIs; UI and random fighter/location lookup not included. Model semantic result requires reading recorded narration.')

class FightFailureTransparencyTests(unittest.TestCase):
    def test_original_framework_configuration_exposes_provider_failure(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));closed_port=s.getsockname()[1]
        narration_config={
            'quarkus.langchain4j.openai.enable-integration':'true',
            'quarkus.langchain4j.openai.base-url':f'http://127.0.0.1:{closed_port}/v1/',
            'quarkus.langchain4j.openai.timeout':'2s',
            # LangChain4j copies annotations onto this generated implementation.
            # The source interface identifier was tested and is ineffective.
            'quarkus.fault-tolerance."io.quarkus.sample.superheroes.narration.service.NarrationService$$QuarkusImpl/narrate".fallback.enabled':'false',
        }
        fight_config={'quarkus.fault-tolerance."io.quarkus.sample.superheroes.fight.service.FightService/narrateFight".fallback.enabled':'false'}
        with narration.Application('fight-no-fallback-provider-failure',narration_config), FightApplication(fight_config):
            direct_status,direct_text=narration.request('POST','/api/narration',narration.FIGHT)
            self.assertGreaterEqual(direct_status,500)
            self.assertNotIn('clear victory for the forces of good',direct_text)
            status,text=request('POST','/api/fights/narrate',narration.FIGHT)
            self.assertGreaterEqual(status,500)
            self.assertNotIn('clear victory for the forces of good',str(text))
            record('failure_transparency_verified',direct_http_status=direct_status,fight_http_status=status,configuration={'narration':narration_config,'fight':fight_config},boundary='Real connection-refused provider, both original framework method fallbacks disabled; no replacement business response.')

if __name__=='__main__':unittest.main(verbosity=2)
