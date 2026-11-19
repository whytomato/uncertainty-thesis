"""Seven original Quarkus services, six dependencies, DeepSeek, Mongo/Kafka state proof."""
import sys,traceback,importlib.util,subprocess,signal,io,base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
from kafka import KafkaConsumer
from fastavro import schemaless_reader
from websocket import create_connection
d=Deployment('quarkus',attach=True);e=Evidence(d,__file__)
spec=importlib.util.spec_from_file_location('native_stack',ROOT/'outputs/services-behavior-2026-11-04/quarkus/run_stack.py');stack=importlib.util.module_from_spec(spec);spec.loader.exec_module(stack);stack.OUT=d.dest;stack.PIDS=d.dest/'native-processes.json'
stack.SPECS=[(n,p,c|({'quarkus.langchain4j.openai.base-url':'http://127.0.0.1:47192/v1/','quarkus.langchain4j.openai.api-key':'research-runtime','quarkus.langchain4j.openai.chat-model.model-name':'deepseek-flash','quarkus.langchain4j.openai.log-requests':'false','quarkus.langchain4j.openai.log-responses':'false'} if n=='rest-narration' else {}),r) for n,p,c,r in stack.SPECS]
def http(method,path,body=None):return e.http(method,'http://127.0.0.1:42002'+path,body,timeout=240)
def mongo(label):
 r=d.role('mongo').exec_run(['mongosh','--quiet','fights_fullstack_20261104','--eval','JSON.stringify(db.Fights.find({},{fightDate:0}).toArray())']);assert r.exit_code==0;rows=json.loads(r.output);e.record('database_read',database='MongoDB fights_fullstack_20261104.Fights',query='find({}, {fightDate:0})',rows=rows,label=label);return rows
try:
 stack.main()
 for role,user,db,table in [('heroes','superman','heroes_database','hero'),('villains','superbad','villains_database','villain')]:
  r=d.role(role).exec_run(['psql','-U',user,'-d',db,'-tAc',f'SELECT json_build_object(\'version\',version(),\'rows\',(SELECT count(*) FROM {table}),\'bytes\',pg_database_size(current_database()))']);assert r.exit_code==0;e.record('database_read',database=db,rows=json.loads(r.output),label='dependency version and rows')
 s,actors=http('GET','/api/fights/randomfighters');assert s==200;s,loc=http('GET','/api/fights/randomlocation');assert s==200
 # Controlled names avoid treating omission of a canonical-name parenthetical as wrong identity.
 # Both actors are created through real APIs and read back directly from their databases.
 for key,role,plural,port,user,db in [('hero','heroes','heroes',42003,'superman','heroes_database'),('villain','villains','villains',42004,'superbad','villains_database')]:
  name='Research'+key.title()+uuid.uuid4().hex[:6];q="SELECT id,name,level,powers,picture FROM "+key+" WHERE name='"+name+"'"
  def read_actor(label):
   result=d.role(role).exec_run(['psql','-U',user,'-d',db,'-tAc',"SELECT coalesce(json_agg(t),'[]') FROM ("+q+")t"]);assert result.exit_code==0;rows=json.loads(result.output);e.record('database_read',database=db,query=q,rows=rows,label=label);return rows
  assert not read_actor('before actor creation');body={'name':name,'level':30 if key=='hero' else 15,'powers':'Flight, Strength','picture':'https://example.test/'+key+'.png'};s,_=e.http('POST',f'http://127.0.0.1:{port}/api/{plural}',body);assert s==201;stored=read_actor('after actor creation');assert len(stored)==1
  s,actual=e.http('GET',f'http://127.0.0.1:{port}/api/{plural}/'+str(stored[0]['id']));assert s==200 and actual['name']==name;actors[key]={k:actual[k] for k in ['name','level','powers','picture']}
 before=mongo('before fight');team=create_connection('ws://127.0.0.1:42005/stats/team',timeout=30);ws=create_connection('ws://127.0.0.1:42005/stats/winners',timeout=30)
 s,fight=http('POST','/api/fights',actors|{'location':loc});assert s==200 and fight['id'];after=mongo('after fight');assert len(after)==len(before)+1 and any(x.get('winnerName')==fight['winnerName'] for x in after)
 s,back=http('GET','/api/fights/'+fight['id']);assert s==200 and back['winnerName']==fight['winnerName']
 consumer=KafkaConsumer('fights',bootstrap_servers='127.0.0.1:39092',group_id='deepseek-proof-'+uuid.uuid4().hex,auto_offset_reset='earliest',enable_auto_commit=False,consumer_timeout_ms=20000)
 try:
  found=next((m for m in consumer if fight['id'].encode() in m.value),None);assert found is not None;cid=int.from_bytes(found.value[1:5],'big');schema=requests.get(f'http://127.0.0.1:38486/apis/registry/v2/ids/contentIds/{cid}',timeout=10).json();message=schemaless_reader(io.BytesIO(found.value[5:]),schema);assert message['id']==fight['id'];e.record('message_read',topic=found.topic,offset=found.offset,content_id=cid,event=message,binary_sha256=hashlib.sha256(found.value).hexdigest())
 finally:consumer.close()
 try:
  for _ in range(25):
   scores=json.loads(ws.recv())
   if any(x['name']==fight['winnerName'] and x['score']>=1 for x in scores):break
  else:raise AssertionError('statistics did not consume fight')
  e.record('websocket_read',url='ws://127.0.0.1:42005/stats/winners',response=scores)
 finally:
  team_data=json.loads(team.recv());e.record('websocket_read',url='ws://127.0.0.1:42005/stats/team',response=team_data);ws.close();team.close()
 e.verified('fight_mongo_kafka_statistics',fight=fight,before=before,after=after,scores=scores)
 before=mongo('before narration');s,text=http('POST','/api/fights/narrate',fight);assert s==200 and isinstance(text,str) and fight['winnerName'] in text and fight['loserName'] in text and 'clear victory for the forces of good' not in text,(s,text)
 paragraphs=[p for p in text.split('\n\n') if p.strip()];assert len(paragraphs)<=4,(len(paragraphs),text);after=mongo('after narration');assert before==after;e.verified('deepseek_narration_original_contract',text=text,paragraph_count=len(paragraphs),database_unchanged=True)
 # Stop actual downstream narration. No response stub or hidden fallback is permitted.
 p=json.loads(stack.PIDS.read_text())['rest-narration']['pid'];os.kill(p,signal.SIGTERM);deadline=time.time()+30
 while time.time()<deadline:
  try:
   requests.get('http://127.0.0.1:42007/api/narration/hello',timeout=1)
  except requests.RequestException:break
  time.sleep(1)
 try:os.waitpid(p,0)
 except ChildProcessError:pass
 e.record('fault_injection',service='rest-narration',action='stop owned Java process');before=mongo('before unavailable narration');s,failed=http('POST','/api/fights/narrate',fight);assert s>=500,(s,failed);after=mongo('after failed narration');assert before==after
 oldargv=sys.argv;sys.argv=['run_stack','rest-narration']
 try:stack.main()
 finally:sys.argv=oldargv
 e.record('recovery',service='rest-narration',action='restart');s,text=http('POST','/api/fights/narrate',fight);assert s==200 and fight['winnerName'] in text;after2=mongo('after recovered narration');assert after2==before;e.verified('narration_outage_visible_and_recovery',failed_response=failed,recovered_text=text,before=before,after=after2)
 e.finish(real_deepseek=True,full_core_dependencies=True,excluded='image generation requires separate provider; fault-tolerance fallback disabled explicitly as test configuration')
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
finally:
 if stack.PIDS.exists():
  for name,row in reversed(list(json.loads(stack.PIDS.read_text()).items())):
   try:
    actual=subprocess.check_output(['ps','-p',str(row['pid']),'-o','command='],text=True)
    if str(ROOT/'work/repos/heroes'/name/'target/quarkus-app/quarkus-run.jar') in actual:os.kill(row['pid'],signal.SIGTERM)
   except (ProcessLookupError,subprocess.CalledProcessError):pass
  time.sleep(5)
 d.clean()
