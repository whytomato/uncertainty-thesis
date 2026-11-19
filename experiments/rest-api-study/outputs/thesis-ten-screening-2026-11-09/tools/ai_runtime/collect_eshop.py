from common import *
d=Deployment('eshop',attach=True);r={'time':time.time(),'databases':{},'scope':'Native .NET services, PostgreSQL/pgvector, Redis, RabbitMQ; original simulated payment processor'}
for db in ['catalogdb','orderingdb','identitydb','webhooksdb']:
 r['databases'][db]={}
 for name,q in {'version':"SELECT version(),current_database() database,pg_database_size(current_database()) bytes",'extensions':"SELECT extname,extversion FROM pg_extension",'tables':"SELECT schemaname,relname,n_live_tup estimated_rows,pg_total_relation_size(relid) bytes FROM pg_stat_user_tables ORDER BY 1,2"}.items():
  x=d.role('postgres').exec_run(['sh','-c','export PGPASSWORD="$POSTGRES_PASSWORD"; exec "$@"','--','psql','-U','postgres','-d',db,'-Atc',"SELECT coalesce(json_agg(t),'[]'::json) FROM ("+q+')t']);assert x.exit_code==0,x.output;r['databases'][db][name]={'query':q,'rows':json.loads(x.output)}
x=d.role('redis').exec_run(['sh','-c','export REDISCLI_AUTH="$REDIS_PASSWORD"; exec redis-cli -p 6380 INFO']);r['redis_info']=x.output.decode()
for role in ['catalog-api','ordering-api','identity-api']:
 port={'catalog-api':5222,'ordering-api':5224,'identity-api':5223}[role]
 for path in ['/openapi/v1.json','/swagger/v1/swagger.json']:
  x=requests.get(f'http://localhost:{port}'+path,timeout=10)
  try:doc=x.json()
  except ValueError:continue
  if x.ok and 'paths' in doc:(d.dest/(role+'-openapi.json')).write_text(json.dumps(doc,indent=2));break
r['rabbitmq']={}
for name,command in {'version':['rabbitmq-diagnostics','server_version'],'queues':['rabbitmqctl','list_queues','name','messages','consumers'],'bindings':['rabbitmqctl','list_bindings','source_name','destination_name','routing_key']}.items():
 x=d.role('eventbus').exec_run(command,user='rabbitmq');r['rabbitmq'][name]={'exit_code':x.exit_code,'output':x.output.decode()}
(d.dest/'application-runtime-details.json').write_text(json.dumps(r,indent=2))
