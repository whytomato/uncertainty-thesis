"""Live original seven-service business evidence; no replacement routes or replies."""
import json,pathlib,urllib.request,urllib.error,urllib.parse,time,uuid,io,base64,sys
from kafka import KafkaConsumer
from fastavro import schemaless_reader
from websocket import create_connection
from infra import D
OUT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(OUT/'generated'))
import grpc,locationservice_v1_pb2 as pb,locationservice_v1_pb2_grpc as rpc
from google.protobuf.json_format import MessageToDict
EVENTS=[]
def record(kind,**kw):
 EVENTS.append({'kind':kind,'time':time.time(),**kw});(OUT/'business-results.json').write_text(json.dumps(EVENTS,ensure_ascii=False,indent=2))
def req(port,path,method='GET',body=None):
 start=time.monotonic();r=urllib.request.Request(f'http://127.0.0.1:{port}'+path,method=method,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(r,timeout=240) as x:status,text=x.status,x.read().decode();headers=dict(x.headers)
 except urllib.error.HTTPError as x:
  with x:status,text=x.code,x.read().decode();headers=dict(x.headers)
 try:result=json.loads(text)
 except ValueError:result=text
 record('http',port=port,path=path,method=method,request=body,headers=headers,status=status,response=result,seconds=round(time.monotonic()-start,3));return status,result

def actor_crud(port,plural):
 body={'name':'Smoke '+uuid.uuid4().hex[:10],'level':20,'powers':'Test fixture record created through original API','picture':'https://example.test/smoke.png'}
 status,_=req(port,'/api/'+plural,'POST',body);assert status==201
 location=next(v for k,v in EVENTS[-1]['headers'].items() if k.lower()=='location');path=urllib.parse.urlparse(location).path
 status,created=req(port,path);assert status==200 and created['name']==body['name']
 try:
  revised=created|{'name':body['name']+' Updated'}
  status,_=req(port,path,'PUT',revised);assert status==204
  status,updated=req(port,path);assert status==200 and updated['name']==revised['name']
  status,_=req(port,path,'PATCH',{'otherName':'Smoke alias'});assert status==200
  status,patched=req(port,path);assert status==200 and patched['otherName']=='Smoke alias'
 finally:
  status,_=req(port,path,'DELETE');assert status==204
 status,_=req(port,path);assert status==404
 record('actor_crud_pass',service=plural,id=created['id'])

def main():
 actor_crud(42003,'heroes');actor_crud(42004,'villains')
 with grpc.insecure_channel('127.0.0.1:42009') as channel:
  stub=rpc.LocationsStub(channel)
  places=stub.GetAllLocations(pb.AllLocationsRequest(),timeout=15)
  assert len(places.locations)>0
  chosen=stub.GetLocationByName(pb.GetLocationRequest(name=places.locations[0].name),timeout=15)
  assert chosen.name==places.locations[0].name
  record('grpc_locations_direct',count=len(places.locations),selected=MessageToDict(chosen))
 team=create_connection('ws://127.0.0.1:42005/stats/team',timeout=20)
 winners=create_connection('ws://127.0.0.1:42005/stats/winners',timeout=20)
 try:
  status,actors=req(42002,'/api/fights/randomfighters');assert status==200
  status,loc=req(42002,'/api/fights/randomlocation');assert status==200
  # Validate downstream-selected objects really exist in their original stores.
  for role,port,container,user,db in [('hero',42003,'research-q-heroes-db','superman','heroes_database'),('villain',42004,'research-q-villains-db','superbad','villains_database')]:
   actor=actors[role];quoted=actor['name'].replace("'","''")
   value=D('exec',container,'psql','-U',user,'-d',db,'-tAc',f"SELECT coalesce(json_agg(t),'[]') FROM (SELECT id,name,level,powers,picture FROM {role} WHERE name='{quoted}') t").stdout.strip()
   matches=[x for x in json.loads(value) if all(x[k]==actor[k] for k in ['name','level','powers','picture'])];assert matches;stored=matches[0]
   ident=int(stored['id']);status,row=req(port,f'/api/{role}es/{ident}' if role=='hero' else f'/api/villains/{ident}');assert status==200 and row['name']==actor['name']
   record('sql_actor_readback',role=role,row=stored)
  locname=loc['name'].replace("'","''")
  value=D('exec','research-q-locations-db','mariadb','-ulocations','-plocations','locations_database','-Nse',"SELECT JSON_OBJECT('id',id,'name',name,'description',description) FROM locations WHERE name='"+locname+"'").stdout.strip();stored=json.loads(value);assert stored['description']==loc['description'];record('mariadb_location_readback',row=stored)
  status,fight=req(42002,'/api/fights','POST',actors|{'location':loc});assert status==200 and fight['id']
  status,stored=req(42002,'/api/fights/'+fight['id']);assert status==200 and stored['winnerName']==fight['winnerName']
  raw=D('exec','research-q-mongo','mongosh','--quiet','fights_fullstack_20261104','--eval',f'JSON.stringify(db.Fights.findOne({{_id:ObjectId("{fight["id"]}")}}))').stdout.strip();record('mongo_direct_readback',raw=raw)
  assert fight['winnerName'] in raw
  consumer=KafkaConsumer('fights',bootstrap_servers='127.0.0.1:39092',group_id='fullstack-proof-'+uuid.uuid4().hex,auto_offset_reset='earliest',enable_auto_commit=False,consumer_timeout_ms=20000)
  try:
   found=None
   for m in consumer:
    if fight['id'].encode() in m.value:found=m;break
   assert found is not None
   cid=int.from_bytes(found.value[1:5],'big')
   with urllib.request.urlopen(f'http://127.0.0.1:38486/apis/registry/v2/ids/contentIds/{cid}') as r:schema=json.load(r)
   event=schemaless_reader(io.BytesIO(found.value[5:]),schema);assert event['id']==fight['id'] and event['winnerName']==fight['winnerName']
   record('real_avro_event',topic=found.topic,offset=found.offset,content_id=cid,event={k:str(v) if k=='fightDate' else v for k,v in event.items()},binary=base64.b64encode(found.value).decode())
  finally:consumer.close()
  score=None
  for _ in range(30):
   data=json.loads(winners.recv());record('statistics_winners_ws',data=data)
   if any(x['name']==fight['winnerName'] and x['score']>=1 for x in data):score=data;break
  assert score is not None
  data=json.loads(team.recv());record('statistics_team_ws',data=data);assert data['heroWins']+data['villainWins']>=1
  if '--no-model' not in sys.argv:
   status,text=req(42002,'/api/fights/narrate','POST',fight);assert status==200 and isinstance(text,str)
   assert 'clear victory for the forces of good' not in text
   record('real_narration',text=text,winner=fight['winnerName'],loser=fight['loserName'],paragraph_limit_pass=len([p for p in text.split('\n\n') if p.strip()])<=4,note='Semantic interpretation must be read, not inferred from HTTP200; run tests/test_narration_contract_readback.py separately.')
  record('business_smoke_pass',fight_id=fight['id'],model_called='--no-model' not in sys.argv)
 finally:team.close();winners.close()
if __name__=='__main__':main()
