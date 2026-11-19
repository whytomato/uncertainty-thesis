"""Run original seven-module stack; leave processes alive for browser interaction."""
import pathlib,os,subprocess,json,time,urllib.request,socket,sys
OUT=pathlib.Path(__file__).resolve().parent;ROOT=OUT.parents[2];REPO=ROOT/'work/repos/heroes';JAVA=ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java'
COMMON={'quarkus.http.host':'127.0.0.1','quarkus.otel.enabled':'false','quarkus.log.console.level':'DEBUG'}
SCHEMA={'quarkus.hibernate-orm.schema-management.strategy':'validate','quarkus.hibernate-orm.sql-load-script':'no-file'}
KAFKA={'kafka.bootstrap.servers':'127.0.0.1:39092','mp.messaging.connector.smallrye-kafka.apicurio.registry.url':'http://127.0.0.1:38486/apis/registry/v2'}
FALLBACK='quarkus.fault-tolerance."io.quarkus.sample.superheroes.fight.service.FightService/'
SPECS=[
 ('rest-heroes',42003,SCHEMA|{'quarkus.datasource.reactive.url':'postgresql://127.0.0.1:42013/heroes_database','quarkus.datasource.username':'superman','quarkus.datasource.password':'superman'},'/api/heroes/random'),
 ('rest-villains',42004,SCHEMA|{'quarkus.datasource.jdbc.url':'jdbc:postgresql://127.0.0.1:42014/villains_database','quarkus.datasource.username':'superbad','quarkus.datasource.password':'superbad'},'/api/villains/random'),
 ('grpc-locations',42009,SCHEMA|{'quarkus.datasource.jdbc.url':'jdbc:mariadb://127.0.0.1:42019/locations_database','quarkus.datasource.username':'locations','quarkus.datasource.password':'locations'},'/q/health/ready'),
 ('rest-narration',42007,{'quarkus.langchain4j.openai.enable-integration':'true','quarkus.langchain4j.openai.base-url':'http://127.0.0.1:11435/v1/','quarkus.langchain4j.openai.api-key':'local-only-unused','quarkus.langchain4j.openai.chat-model.model-name':'qwen3-vl:8b-instruct','quarkus.langchain4j.openai.timeout':'240s','quarkus.langchain4j.openai.max-retries':'1','quarkus.langchain4j.openai.log-requests':'true','quarkus.langchain4j.openai.log-responses':'true','quarkus.fault-tolerance."io.quarkus.sample.superheroes.narration.service.NarrationService$$QuarkusImpl/narrate".fallback.enabled':'false'},'/api/narration/hello'),
 ('event-statistics',42005,KAFKA|{'quarkus.otel.enabled':'true','quarkus.otel.sdk.disabled':'true','mp.messaging.incoming.fights.group.id':'quarkus-fullstack-20261104'},'/q/health/ready'),
 ('rest-fights',42002,KAFKA|{'quarkus.mongodb.connection-string':'mongodb://127.0.0.1:38417','quarkus.mongodb.database':'fights_fullstack_20261104','quarkus.stork.hero-service.service-discovery.address-list':'127.0.0.1:42003','quarkus.stork.villain-service.service-discovery.address-list':'127.0.0.1:42004','quarkus.stork.narration-service.service-discovery.address-list':'127.0.0.1:42007','quarkus.grpc.clients.locations.host':'127.0.0.1','quarkus.grpc.clients.locations.port':'42009','quarkus.rest-client.narration-client.read-timeout':'240000',FALLBACK+'narrateFight".timeout.value':'180',FALLBACK+'narrateFight".timeout.unit':'seconds',FALLBACK+'narrateFight".fallback.enabled':'false',FALLBACK+'generateImageFromNarration".fallback.enabled':'false',FALLBACK+'findRandomFighters".fallback.enabled':'false',FALLBACK+'findRandomHero".fallback.enabled':'false',FALLBACK+'findRandomVillain".fallback.enabled':'false',FALLBACK+'findRandomLocation".fallback.enabled':'false'},'/api/fights/hello'),
 ('ui-super-heroes',42000,{'api.base.url':'http://127.0.0.1:42002'},'/'),
]
PIDS=OUT/'processes.json'
def main():
 state=json.loads(PIDS.read_text()) if PIDS.exists() else {}
 for name,port,config,ready in SPECS:
  if sys.argv[1:] and name not in sys.argv[1:]:continue
  if name in state:
   try:
    os.kill(state[name]['pid'],0)
    actual=subprocess.check_output(['ps','-p',str(state[name]['pid']),'-o','command='],text=True)
    if str(REPO/name/'target/quarkus-app/quarkus-run.jar') in actual and f'-Dquarkus.http.port={port}' in actual:
     print(name,'already alive');continue
   except (ProcessLookupError,subprocess.CalledProcessError):pass
  with socket.socket() as s:
   s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',port))
  jar=REPO/name/'target/quarkus-app/quarkus-run.jar'
  if not jar.exists():raise RuntimeError('Build missing: '+str(jar))
  opts=COMMON|{'quarkus.http.port':str(port)}|config
  cmd=[str(JAVA),'-Xms32m','-Xmx256m',*[f'-D{k}={v}' for k,v in opts.items()],'-jar',str(jar)]
  with (OUT/(name+'.log')).open('a') as f:p=subprocess.Popen(cmd,cwd=REPO/name,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  state[name]={'pid':p.pid,'port':port,'url':f'http://127.0.0.1:{port}','command':cmd};PIDS.write_text(json.dumps(state,indent=2))
  for _ in range(150):
   if p.poll() is not None:raise RuntimeError(name+' exited; see log')
   try:
    with urllib.request.urlopen(f'http://127.0.0.1:{port}'+ready,timeout=2) as r:
     if r.status==200:break
   except OSError:time.sleep(1)
  else:raise RuntimeError(name+' readiness failed; kept for diagnosis')
  print(name,port,'ready',flush=True)
if __name__=='__main__':main()
