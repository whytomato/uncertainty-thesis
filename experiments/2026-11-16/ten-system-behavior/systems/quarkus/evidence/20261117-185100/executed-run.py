import sys,json,time,uuid,traceback,shutil,subprocess,socket,os,signal,importlib.util,hashlib,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from isolated import Runtime,BASE
from passive import learn_and_validate,canonical
import requests
from pymongo import MongoClient
from kafka import KafkaConsumer
from fastavro import schemaless_reader
from websocket import create_connection
ROOT=Path(__file__).resolve().parent
PORTS={42000:49500,42002:49502,42003:49503,42004:49504,42005:49505,42007:49507,42009:49509,42013:49513,42014:49514,42019:49519,38417:49517,38486:49586,39092:49592}
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def remap(value):
 for old,new in PORTS.items():value=value.replace(str(old),str(new))
 return value
class Stack(Runtime):
 def __init__(self,dest):super().__init__(dest,'quarkus',BASE/'work/lima/travel-atlas/sock/docker.sock');self.children=[]
 def ready_cmd(self,role,cmd):
  deadline=time.monotonic()+120
  while True:
   r=self.roles[role].exec_run(cmd)
   if r.exit_code==0:return
   if time.monotonic()>deadline:raise RuntimeError(role+' readiness '+r.output.decode())
   time.sleep(1)
 def start(self):
  self.start_network();infra=load('legacy_infra',BASE/'outputs/start_quarkus_infra.py')
  for name,image,options,args in infra.SPECS:
   role=name.removeprefix('research-q-');env={};port=None;extra={};i=0
   while i<len(options):
    item=options[i]
    if item=='-e':k,v=options[i+1].split('=',1);env[k]=remap(v);i+=2
    elif item=='-p':_,hp,cp=options[i+1].split(':');port=(PORTS[int(hp)],int(remap(cp)) if role=='kafka' else int(cp));i+=2
    elif item=='--entrypoint':extra['entrypoint']=options[i+1];i+=2
    elif item=='--no-healthcheck':extra['healthcheck']={'test':['NONE']};i+=1
    else:raise ValueError(item)
   volumes=[]
   if role=='mongo':volumes=['/data/db'];args=['--bind_ip_all','--dbpath','/data/db','--port','27017']
   if role=='kafka':volumes=['/tmp/kraft-combined-logs']
   self.run(role,image,env=env,command=args,port=port,aliases=[name],volume_paths=volumes,**extra)
  for role,port,user,db,module in [('heroes',49513,'superman','heroes_database','rest-heroes'),('villains',49514,'superbad','villains_database','rest-villains')]:
   self.run(role,'postgres@sha256:3a4264520e121176619f54ff867d12774bc81e95e7b84db58d63bccdb6144b81',env={'POSTGRES_USER':user,'POSTGRES_PASSWORD':user,'POSTGRES_DB':db},port=(port,5432),volume_paths=['/var/lib/postgresql']);self.ready_cmd(role,['pg_isready','-U',user,'-d',db])
   q=(BASE/'work/repos/heroes'/module/'deploy/db-init/initialize-tables.sql').read_text();r=self.roles[role].exec_run(['psql','-U',user,'-d',db,'-v','ON_ERROR_STOP=1','-c',q]);assert r.exit_code==0,r.output
  self.run('locations','mariadb@sha256:2d50fe0f77dac919396091e527e5e148a9de690e58f32875f113bef6506a17f5',env={'MARIADB_USER':'locations','MARIADB_PASSWORD':'locations','MARIADB_DATABASE':'locations_database','MARIADB_ROOT_PASSWORD':'locations'},port=(49519,3306),volume_paths=['/var/lib/mysql']);self.ready_cmd('locations',['mariadb','-ulocations','-plocations','locations_database','-e','SELECT 1'])
  q=(BASE/'work/repos/heroes/grpc-locations/deploy/db-init/initialize-tables.sql').read_text();r=self.roles['locations'].exec_run(['mariadb','-ulocations','-plocations','locations_database','-e',q]);assert r.exit_code==0,r.output
  self.ready_cmd('mongo',['mongosh','--quiet','--eval','db.adminCommand({ping:1})']);self.ready_http('http://127.0.0.1:49586/apis/registry/v2/system/info')
  stack=load('old_stack',BASE/'outputs/services-behavior-2026-11-04/quarkus/run_stack.py');manifest=[]
  for name,oldport,config,ready in stack.SPECS:
   if name=='ui-super-heroes':continue
   port=PORTS[oldport];s=socket.socket();s.bind(('127.0.0.1',port));s.close();self.ports.append(port)
   source=BASE/'work/repos/heroes'/name/'target/quarkus-app';target=self.dest/'native'/name;shutil.copytree(source,target)
   for f in target.rglob('*'):
    if f.is_file():manifest.append({'path':str(f.relative_to(self.dest)),'original':str(source/f.relative_to(target)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
   config={k:remap(str(v)) for k,v in config.items()}
   if name=='rest-narration':config.update({'quarkus.langchain4j.openai.base-url':'http://127.0.0.1:47192/v1/','quarkus.langchain4j.openai.api-key':'research-runtime','quarkus.langchain4j.openai.chat-model.model-name':'deepseek-flash','quarkus.langchain4j.openai.log-requests':'false','quarkus.langchain4j.openai.log-responses':'false'})
   if name=='event-statistics':config['mp.messaging.incoming.fights.group.id']=self.tag
   opts=stack.COMMON|{'quarkus.http.port':str(port)}|config
   cmd=[str(stack.JAVA),'-Xms32m','-Xmx256m',*[f'-D{k}={v}' for k,v in opts.items()],'-jar',str(target/'quarkus-run.jar')]
   with (self.dest/(name+'.log')).open('w') as f:p=subprocess.Popen(cmd,cwd=target,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
   self.children.append((name,p));self.events.append({'native_role':name,'pid':p.pid,'port':port,'command':cmd});self.save()
   deadline=time.monotonic()+120
   while True:
    if p.poll() is not None:raise RuntimeError(name+' exited')
    try:
     if requests.get('http://127.0.0.1:'+str(port)+ready,timeout=2).status_code==200:break
    except requests.RequestException:pass
    if time.monotonic()>deadline:raise RuntimeError(name+' not ready')
    time.sleep(1)
  (self.dest/'source-manifest.json').write_text(json.dumps(manifest,indent=2))
 def close(self):
  for name,p in reversed(self.children):
   if p.poll() is None:
    p.terminate()
    try:p.wait(timeout=20)
    except subprocess.TimeoutExpired:p.kill();p.wait()
  super().close()
class SUL:
 def __init__(self,dest,rt):
  self.dest=dest;self.rt=rt;self.qid=0;self.eid=0;self.phase='training';self.http=requests.Session();self.mongo=MongoClient('mongodb://127.0.0.1:49517');self.col=self.mongo.fights_fullstack_20261104.Fights
  self.team_totals={'heroWins':0,'villainWins':0}
  self.ws_team=create_connection('ws://127.0.0.1:49505/stats/team',timeout=40)
  self.ws_winners=create_connection('ws://127.0.0.1:49505/stats/winners',timeout=40)
  self.consumer=KafkaConsumer('fights',bootstrap_servers='127.0.0.1:49592',group_id=rt.tag+'-observer',auto_offset_reset='earliest',enable_auto_commit=False,consumer_timeout_ms=30000)
 def record(self,kind,**data):
  self.eid+=1
  with (self.dest/'events.jsonl').open('a') as f:f.write(json.dumps({'event_id':self.eid,'query_id':self.qid,'phase':self.phase,'kind':kind,'time':time.time(),**data},default=str)+'\n')
  return self.eid
 def call(self,method,path,body=None,port=49502):
  r=self.http.request(method,'http://127.0.0.1:'+str(port)+path,json=body,timeout=240)
  try:b=r.json()
  except ValueError:b=r.text
  eid=self.record('http',method=method,url=r.url,request=body,status=r.status_code,response=b)
  if r.status_code>=500:raise RuntimeError('Service error at '+str(eid))
  return r.status_code,b,eid
 def pre(self):
  self.qid+=1;self.selected=None;self.names={};self.actors={};self.current={'id':self.qid,'phase':self.phase,'steps':[]}
  for key,port,user,db,plural in [('hero',49503,'superman','heroes_database','heroes'),('villain',49504,'superbad','villains_database','villains')]:
   name='Model'+key+uuid.uuid4().hex[:12];self.names[key]=name;body={'name':name,'level':30 if key=='hero' else 15,'powers':'Flight, Strength','picture':'https://example.test/'+key+'.png'}
   code,_,_=self.call('POST','/api/'+plural,body,port);assert code==201
   q="SELECT coalesce(json_agg(t),'[]') FROM (SELECT id,name,level,powers,picture FROM "+key+" WHERE name='"+name+"')t";r=self.rt.roles[plural].exec_run(['psql','-U',user,'-d',db,'-tAc',q]);assert r.exit_code==0;rows=json.loads(r.output);self.record('database_read',database=db,query=q,rows=rows);assert len(rows)==1
   code,actual,_=self.call('GET','/api/'+plural+'/'+str(rows[0]['id']),port=port);assert code==200 and actual['name']==name
   self.actors[key]={k:actual[k] for k in ['name','level','powers','picture']}
  code,self.location,_=self.call('GET','/api/fights/randomlocation');assert code==200
 def snapshot(self):
  rows=list(self.col.find({'$or':[{'winnerName':self.names['hero']},{'winnerName':self.names['villain']}]}));self.record('database_read',database='MongoDB',rows=rows)
  if self.selected:
   match=[r for r in rows if str(r['_id'])==self.selected['id']];assert len(match)==1 and match[0]['winnerName']==self.selected['winnerName']
  return {'fight_count':str(len(rows)) if len(rows)<2 else '2+','selected_fight_exists':self.selected is not None}
 def post(self):
  with (self.dest/'queries.jsonl').open('a') as f:f.write(json.dumps(self.current)+'\n')
 def step(self,action):
  code=200;eid=None;facts={}
  if action=='fight':
   code,self.selected,eid=self.call('POST','/api/fights',self.actors|{'location':self.location});assert code==200 and self.selected['id']
   found=next((m for m in self.consumer if self.selected['id'].encode() in m.value),None);assert found is not None,'Missing correlated Kafka event'
   cid=int.from_bytes(found.value[1:5],'big');r=requests.get('http://127.0.0.1:49586/apis/registry/v2/ids/contentIds/'+str(cid),timeout=10);r.raise_for_status();message=schemaless_reader(io.BytesIO(found.value[5:]),r.json());assert message['id']==self.selected['id'];self.record('message_read',topic='fights',offset=found.offset,event=message)
   expected=self.team_totals.copy();team=message['winnerTeam'].lower();assert team in ('heroes','villains')
   expected['heroWins' if team=='heroes' else 'villainWins']+=1
   scores=json.loads(self.ws_team.recv())
   self.record('websocket_read',url='ws://127.0.0.1:49505/stats/team',response=scores,expected=expected,correlated_fight_id=message['id'])
   assert {k:scores[k] for k in expected}==expected, 'Statistics did not consume exactly the correlated fight'
   self.team_totals=expected;facts={'kafka_correlated':True,'statistics_visible':True}
   ranking=json.loads(self.ws_winners.recv());assert isinstance(ranking,list) and 0<len(ranking)<=10
   self.record('websocket_read',url='ws://127.0.0.1:49505/stats/winners',response=ranking,correlated_fight_id=message['id'])
  elif action=='narrate':
   if self.selected is None:raise ValueError('No observed selected fight; undefined input')
   code,text,eid=self.call('POST','/api/fights/narrate',self.selected)
   facts={'winner_named':self.selected['winnerName'] in text,'loser_named':self.selected['loserName'] in text,'paragraphs_within_contract':len([p for p in text.split('\n\n') if p.strip()])<=4}
   if code!=200 or not all(facts.values()):raise ValueError('Narration semantic contract failed')
  elif action!='observe':raise ValueError(action)
  output={'http_status':code,'observed':self.snapshot(),**facts};self.current['steps'].append({'input':action,'output':output,'action_event':eid,'fight_id':self.selected['id'] if self.selected else None});return canonical(output)
 def close(self):self.consumer.close();self.ws_team.close();self.ws_winners.close();self.mongo.close();self.http.close()
def main():
 dest=ROOT/'evidence'/time.strftime('%Y%m%d-%H%M%S');rt=Stack(dest);shutil.copy2(__file__,dest/'executed-run.py');sul=None
 try:
  rt.start();sul=SUL(dest,rt)
  model,result=learn_and_validate(sul,dest,[['fight','narrate'],['fight','fight','narrate'],['fight','narrate','fight','narrate'],['fight','narrate','narrate']],validation_count=8)
  (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result),flush=True)
 except BaseException:(dest/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if sul:sul.close()
  rt.close()
if __name__=='__main__':main()
