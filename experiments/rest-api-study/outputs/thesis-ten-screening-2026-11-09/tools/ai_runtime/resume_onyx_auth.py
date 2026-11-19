from common import *
d=Deployment('onyx',attach=True);old=d.role('api');env=dict(x.split('=',1) for x in old.attrs['Config']['Env']);env['USER_AUTH_SECRET']=uuid.uuid4().hex+uuid.uuid4().hex
(d.dest/'api-startup-missing-auth-secret.log').write_bytes(old.logs());d.record('deployment_repair',reason='Onyx basic auth requires nonempty USER_AUTH_SECRET; isolated random signing secret configured',original_container=old.id)
old.remove();d.run('api','onyxdotapp/onyx-backend:v5.1.0',env=env,command=['/bin/sh','-c','alembic upgrade head && uvicorn onyx.main:app --host 0.0.0.0 --port 8080'],port=(47101,8080),aliases=['api_server'])
try:
 d.ready('api',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:8080/health")'],timeout=600)
 d.run('background','onyxdotapp/onyx-backend:v5.1.0',env=env,command=['/bin/sh','/app/scripts/supervisord_entrypoint.sh'])
 d.run('web','onyxdotapp/onyx-web-server:v5.1.0',env={'INTERNAL_URL':'http://api_server:8080','WEB_DOMAIN':'http://localhost:47102'},port=(47102,3000),aliases=['web_server'])
 d.record('deployed',scope='native API, workers, web, two model servers, PostgreSQL, OpenSearch, Redis and MinIO');print('ONYX READY',flush=True)
except BaseException:d.logs();raise
