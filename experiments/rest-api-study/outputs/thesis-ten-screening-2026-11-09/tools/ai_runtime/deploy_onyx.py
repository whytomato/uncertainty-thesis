from common import *
d=Deployment('onyx')
try:
 pg=d.run('db','postgres:15.2-alpine',env={'POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_USER':'postgres'},command=['postgres','-c','max_connections=250'],volumes={d.volume('postgres'):{'bind':'/var/lib/postgresql/data','mode':'rw'}},aliases=['relational_db'])
 d.ready('db',['pg_isready','-U','postgres'])
 d.run('cache','redis:7.4-alpine',aliases=['cache'],volumes={d.volume('redis'):{'bind':'/data','mode':'rw'}})
 d.run('search','opensearchproject/opensearch:3.6.0',env={'discovery.type':'single-node','OPENSEARCH_INITIAL_ADMIN_PASSWORD':'ResearchSearch2026!Local','OPENSEARCH_JAVA_OPTS':'-Xms1g -Xmx1g','bootstrap.memory_lock':'false'},volumes={d.volume('opensearch'):{'bind':'/usr/share/opensearch/data','mode':'rw'}},aliases=['opensearch'])
 d.ready('search',['bash','-c','curl -ksf -u admin:ResearchSearch2026!Local https://localhost:9200/_cluster/health'],timeout=300)
 # Original default MinIO-compatible storage path; isolated credentials are synthetic.
 d.run('store','onyxdotapp/minio:RELEASE.2025-07-23T15-54-02Z-cpuv1',env={'MINIO_ROOT_USER':'researchstore','MINIO_ROOT_PASSWORD':'ResearchStore2026Local'},command=['server','/data'],volumes={d.volume('objects'):{'bind':'/data','mode':'rw'}},aliases=['minio'])
 common={'AUTH_TYPE':'basic','USER_AUTH_SECRET':uuid.uuid4().hex+uuid.uuid4().hex,'POSTGRES_HOST':'relational_db','POSTGRES_USER':'postgres','POSTGRES_PASSWORD':'ResearchDb2026Local','POSTGRES_DB':'postgres','OPENSEARCH_HOST':'opensearch','OPENSEARCH_ADMIN_PASSWORD':'ResearchSearch2026!Local','REDIS_HOST':'cache','MODEL_SERVER_HOST':'inference_model_server','INDEXING_MODEL_SERVER_HOST':'indexing_model_server','S3_ENDPOINT_URL':'http://minio:9000','S3_AWS_ACCESS_KEY_ID':'researchstore','S3_AWS_SECRET_ACCESS_KEY':'ResearchStore2026Local','FILE_STORE_BACKEND':'s3','ENABLE_CRAFT':'false','DISABLE_TELEMETRY':'true','DISABLE_MODEL_AUTO_UPDATE':'true'}
 for role,alias,extra in [('inference','inference_model_server',{}),('indexing','indexing_model_server',{'INDEXING_ONLY':'True'})]:
  d.run(role,'onyxdotapp/onyx-model-server:v5.1.0',env=extra,volumes={d.volume(role+'-models'):{'bind':'/app/.cache/huggingface','mode':'rw'}},aliases=[alias])
  d.ready(role,['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:9000/api/health")'],timeout=300)
 d.run('api','onyxdotapp/onyx-backend:v5.1.0',env=common,command=['/bin/sh','-c','alembic upgrade head && uvicorn onyx.main:app --host 0.0.0.0 --port 8080'],port=(47101,8080),aliases=['api_server'])
 d.ready('api',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:8080/health")'],timeout=600)
 d.run('background','onyxdotapp/onyx-backend:v5.1.0',env=common,command=['/bin/sh','/app/scripts/supervisord_entrypoint.sh'])
 d.run('web','onyxdotapp/onyx-web-server:v5.1.0',env={'INTERNAL_URL':'http://api_server:8080','WEB_DOMAIN':'http://localhost:47102'},port=(47102,3000),aliases=['web_server'])
 d.record('deployed',scope='original API, workers, two model servers, PostgreSQL, Redis, OpenSearch, object storage, web; optional Craft/external connectors excluded')
 print('ONYX DEPLOYED',d.dest,flush=True)
except BaseException:
 d.logs();raise
