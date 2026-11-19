from common import *
import subprocess
# Reuse original dependency volumes, not canned model responses.
d=Deployment('otel',attach='--resume' in sys.argv);config=json.loads((ROOT/'work/services-behavior-2026-11-04/config/otel.compose.json').read_text());config['services'].pop('load-generator',None)
for name,service in config['services'].items():
 service['restart']='no';service.get('depends_on',{}).pop('load-generator',None);labels=service.setdefault('labels',{});assert isinstance(labels,dict);labels.update(LABEL|{'research.system':'otel','research.role':name})
config['services']['kafka']['deploy']['resources']['limits']['memory']='2147483648'
for role in ['checkout','shipping','currency']:config['services'][role]['deploy']['resources']['limits']['memory']='268435456'
p=d.dest/'runtime.compose.json';p.write_text(json.dumps(config,indent=2));env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')};cmd=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker','compose','-f','-','up','-d','--no-build']
with (d.dest/'compose-start.log').open('w') as log:r=subprocess.run(cmd,env=env,input=p.read_text(),text=True,stdout=log,stderr=subprocess.STDOUT)
assert r.returncode==0
for x in d.c.containers.list(all=True,filters={'label':'com.docker.compose.project=research-otel'}):
 role=x.labels.get('com.docker.compose.service')
 if role=='load-generator':continue
 d.state['roles'][role]=x.id;d.state['volumes']+= [m['Name'] for m in x.attrs.get('Mounts',[]) if m['Type']=='volume']
oldnet=d.c.networks.get(d.state['network']);net=d.c.networks.get('research-otel-default');d.state['network']=net.id;d.state['preserve_network']=True;oldnet.remove();d.save()
image=json.loads((O/'evidence/otel-agent-build/result.json').read_text())['tag'];d.run('agent',image,env={'AGENT_PORT':'8010','APPLICATION_ENDPOINT':'frontend:8080','LLM_MODEL':'deepseek-flash','LLM_BASE_URL':'http://192.168.5.2:47192/v1','API_KEY':'research-runtime','USE_VCR':'False','MCP_ENABLED':'False','FLAGD_HOST':'flagd','FLAGD_PORT':'8013','OTEL_SERVICE_NAME':'research-agent','OTEL_EXPORTER_OTLP_ENDPOINT':'http://otel-collector:4318','OTEL_EXPORTER_OTLP_INSECURE':'true','TRACELOOP_TELEMETRY':'false'},port=(47410,8010),aliases=['agent'],files={'/app/src/agents/tools.py':(ROOT/'work/services-behavior-2026-11-04/repos/otel/src/shared/tools.py').read_text()})
deadline=time.time()+240
while time.time()<deadline:
 try:
  if requests.get('http://127.0.0.1:45200/api/products?currencyCode=USD',timeout=5).ok and requests.get('http://127.0.0.1:47410/openapi.json',timeout=5).ok:break
 except requests.RequestException:pass
 time.sleep(3)
else:d.logs();raise RuntimeError('OTel original shop/agent not ready')
d.record('deployed',scope='Original shop, gRPC dependencies, Valkey, Kafka, accounting PG and observability; freshly source-built Agent, live DeepSeek, VCR=False. Existing shop image/source mismatch remains explicitly unaccepted.')
print('OTel and native Agent ready',flush=True)
