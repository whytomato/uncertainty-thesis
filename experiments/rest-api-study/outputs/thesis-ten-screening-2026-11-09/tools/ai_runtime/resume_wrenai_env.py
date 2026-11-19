from common import *
import subprocess,signal
d=Deployment('wrenai',attach=True)
for line in subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines():
 if line.strip().endswith('tools/ai_runtime/deploy_wrenai.py') and 'Python' in line:
  os.kill(int(line.strip().split(None,1)[0]),signal.SIGTERM)
old=d.role('api');(d.dest/'api-missing-entrypoint-env.log').write_bytes(old.logs());env=dict(x.split('=',1) for x in old.attrs['Config']['Env']);env.update(QDRANT_HOST='qdrant',WREN_AI_SERVICE_PORT='5555',WREN_UI_PORT='3000',WREN_UI_ENDPOINT='http://wren-ui:3000',SHOULD_FORCE_DEPLOY='1')
d.record('deployment_repair',reason='Official AI entrypoint additionally requires QDRANT_HOST and WREN_AI_SERVICE_PORT from .env; config.yaml alone is insufficient')
old.stop(timeout=10);old.remove();d.run('api','ghcr.io/canner/wren-ai-service:0.29.3',env=env,aliases=['wren-ai-service'],port=(47301,5555),files={'/app/config.yaml':(d.dest/'config.yaml').read_text()})
try:
 d.ready('api',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:5555/health")'],timeout=300)
 d.record('deployed',scope='native UI SQLite, AI service, Java SQL engine, Ibis, Qdrant, real business PostgreSQL, DeepSeek and Nomic embedding');print('WrenAI READY',flush=True)
except BaseException:d.logs();raise
