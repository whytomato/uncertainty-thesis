from common import *
d=Deployment('otel',attach=True);r={'time':time.time(),'database':{}}
for k,q in {'version':"SELECT version(),pg_database_size(current_database()) bytes",'tables':"SELECT schemaname,relname,n_live_tup estimated_rows,pg_total_relation_size(relid) bytes FROM pg_stat_user_tables ORDER BY 1,2",'extensions':"SELECT extname,extversion FROM pg_extension"}.items():
 x=d.role('astronomy-db').exec_run(['psql','-U','postgres','-d','astronomy_db','-Atc',"SELECT coalesce(json_agg(t),'[]'::json) FROM ("+q+')t']);assert x.exit_code==0,x.output;r['database'][k]={'query':q,'rows':json.loads(x.output)}
x=d.role('valkey-cart').exec_run(['valkey-cli','INFO']);r['valkey_info']=x.output.decode()
x=requests.get('http://127.0.0.1:47410/openapi.json');assert x.ok;(d.dest/'runtime-openapi.json').write_text(json.dumps(x.json(),indent=2));r['agent_contract_operations']=[{'method':m.upper(),'path':p} for p,v in x.json()['paths'].items() for m in v if m in ['get','post','delete','put','patch']]
r['scope']='Agent source-built plus recorded cart parameter patch; original shop images do not match measured repository SHA. Kafka offsets demonstrate activity, not exact-message correlation.'
(d.dest/'application-runtime-details.json').write_text(json.dumps(r,indent=2))
