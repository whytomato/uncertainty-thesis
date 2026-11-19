from common import *
d=Deployment('aks-store',attach='--resume' in sys.argv);config=json.loads((ROOT/'work/services-behavior-2026-11-04/config/aks.compose.json').read_text());aliases={'documentdb':'db','rabbitmq':'queue'}
try:
 if '--resume' in sys.argv:
  try:d.c.networks.get(d.state['network'])
  except docker.errors.NotFound:d.state['network']=d.c.networks.create(d.state['prefix'],labels=LABEL|{'research.system':'aks-store'}).id
  for role,ident in list(d.state['roles'].items()):
   try:d.c.containers.get(ident)
   except docker.errors.NotFound:del d.state['roles'][role]
  d.save()
 for service in ['documentdb','rabbitmq','ai-service','product-service','order-service','makeline-service','store-front','store-admin']:
  spec=config['services'][service];role=aliases.get(service,service);ref=spec.get('image') or 'research-aks-'+service;env=spec.get('environment',{})
  if role in d.state['roles']:
   d.role(role).reload();assert d.role(role).status=='running';continue
  if isinstance(env,list):env=dict(v.split('=',1) for v in env)
  if service=='ai-service':env.update(LOCAL_LLM_ENDPOINT='http://192.168.5.2:47192/v1',LOCAL_LLM_MODEL='deepseek-flash')
  ports=spec.get('ports',[]);port=None
  if ports:
   _,hp,cp=ports[0].split(':');port=(int(hp),int(cp))
  volumes={}
  for v in spec.get('volumes',[]):
   name,path=v.split(':')[:2];volumes[d.volume(name)]={'bind':path,'mode':'rw'}
  d.run(role,ref,env=env,command=(spec.get('command',[])+['--skip-init-data']) if service=='documentdb' else spec.get('command'),port=port,volumes=volumes,aliases=[service],**{k:spec[k] for k in ['privileged','cap_add','security_opt','user'] if k in spec})
  if service=='rabbitmq':d.ready(role,['rabbitmq-diagnostics','-q','ping'],timeout=180,user='rabbitmq')
 deadline=time.time()+240
 while time.time()<deadline:
  try:
   a=requests.get('http://127.0.0.1:45380/api/products',timeout=5);b=requests.get('http://127.0.0.1:45309/order/fetch',timeout=5)
   if a.ok and b.ok:break
  except requests.RequestException:pass
  time.sleep(3)
 else:raise RuntimeError('AKS business readiness failed')
 d.record('deployed',scope='8 original roles: storefront/admin/product/order/makeline/AI, DocumentDB and RabbitMQ; virtual load generators excluded')
except BaseException:d.logs();raise
