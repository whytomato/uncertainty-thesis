from common import *
assert not client().containers.list(filters={'label':'research.phase=ai-live'}), 'Only one experiment may run at a time'
d=Deployment('weknora',attach='--resume' in sys.argv)
try:
 if '--resume' in sys.argv:
  for x in d.c.containers.list(all=True,filters={'label':['research.phase=ai-live','research.system=weknora']}):
   assert x.status!='running';x.remove()
  net=d.c.networks.create(d.state['prefix'],labels=LABEL|{'research.system':'weknora'});d.state['network']=net.id;d.record('resume_preserved_volumes',volumes=d.state['volumes'],network=net.id)
 d.run('db','paradedb/paradedb:v0.25.11-pg17',env={'POSTGRES_USER':'postgres','POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_DB':'weknora'},aliases=['postgres'],volumes={d.volume('postgres'):{'bind':'/var/lib/postgresql/data','mode':'rw'}})
 d.ready('db',['pg_isready','-U','postgres','-d','weknora'])
 d.run('cache','redis:7.0-alpine',command=['redis-server','--appendonly','yes','--requirepass','ResearchCache2026Local'],aliases=['redis'],volumes={d.volume('redis'):{'bind':'/data','mode':'rw'}})
 tmp=d.volume('docreader-tmp');files=d.volume('files')
 d.run('docreader','wechatopenai/weknora-docreader:v0.9.0',env={'DOCREADER_IMAGE_OUTPUT_DIR':'/tmp/docreader','LOG_LEVEL':'info'},aliases=['docreader'],volumes={tmp:{'bind':'/tmp/docreader','mode':'rw'}})
 env={'GIN_MODE':'release','LOG_LEVEL':'info','DB_DRIVER':'postgres','DB_HOST':'postgres','DB_PORT':'5432','DB_USER':'postgres','DB_PASSWORD':'ResearchDb2026Local','DB_NAME':'weknora','RETRIEVE_DRIVER':'postgres','REDIS_ADDR':'redis:6379','REDIS_PASSWORD':'ResearchCache2026Local','REDIS_DB':'0','STORAGE_TYPE':'local','LOCAL_STORAGE_BASE_DIR':'/data/files','DOCREADER_ADDR':'docreader:50051','DOCREADER_TRANSPORT':'grpc','JWT_SECRET':'SyntheticResearchAuth2026NotAProductionSecret','OLLAMA_BASE_URL':'http://192.168.5.2:47191','SSRF_WHITELIST':'192.168.5.2','AUTO_MIGRATE':'true','WEKNORA_SANDBOX_DOCKER_ENABLED':'false','LLM_DEBUG_LOG':'false'}
 d.run('api','wechatopenai/weknora-app:v0.9.0',env=env,aliases=['app'],port=(47201,8080),volumes={files:{'bind':'/data/files','mode':'rw'},tmp:{'bind':'/tmp/docreader','mode':'ro'}})
 d.ready('api',['curl','-f','http://localhost:8080/health'],timeout=300)
 d.run('web','wechatopenai/weknora-ui:v0.9.0',env={'APP_HOST':'app','APP_PORT':'8080'},aliases=['frontend'],port=(47202,80))
 d.record('deployed',scope='native app, frontend, docreader gRPC, ParadeDB PostgreSQL+vectors, Redis task queue, local persistent file volume, real external chat and local embeddings')
 print('WEKNORA DEPLOYED',d.dest,flush=True)
except BaseException:d.logs();raise
