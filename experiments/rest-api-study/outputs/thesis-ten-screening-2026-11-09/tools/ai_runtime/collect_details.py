from common import *
d=Deployment(sys.argv[1],attach=True);result={'time':time.time(),'system':d.system,'services':[]}
for role,ident in d.state['roles'].items():
 x=d.role(role);a=x.attrs;im=x.image
 result['services'].append({'role':role,'container_id':ident,'image_id':im.id,'digests':im.attrs.get('RepoDigests'),'architecture':im.attrs['Architecture'],'image_labels':im.attrs.get('Config',{}).get('Labels'),'state':{k:a['State'].get(k) for k in ['Status','OOMKilled','ExitCode','StartedAt','FinishedAt']},'ports':a['NetworkSettings'].get('Ports'),'mounts':a.get('Mounts'),'memory_limit':a['HostConfig'].get('Memory')})
if 'db' in d.state['roles'] and d.system in ['onyx','weknora','wrenai']:
 db={'onyx':'postgres','weknora':'weknora','wrenai':'research'}.get(d.system,'postgres');queries={
 'version':"SELECT version() AS version,current_database() AS database,pg_database_size(current_database()) AS bytes",
 'extensions':"SELECT extname,extversion FROM pg_extension ORDER BY extname",
 'tables':"SELECT schemaname,relname,n_live_tup AS estimated_live_rows,pg_total_relation_size(relid) AS bytes FROM pg_stat_user_tables ORDER BY relname",
 'schema':"SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema='public' ORDER BY table_name,ordinal_position"}
 result['database']={}
 for name,q in queries.items():
  r=d.role('db').exec_run(['psql','-U','postgres','-d',db,'-t','-A','-c',"SELECT coalesce(json_agg(t),'[]'::json) FROM ("+q+')t'],environment={'PGOPTIONS':'-c default_transaction_read_only=on'});assert r.exit_code==0;result['database'][name]={'query':q,'rows':json.loads(r.output)}
 if 'cache' in d.state['roles']:
  cmd=['redis-cli']+(['-a','ResearchCache2026Local','--no-auth-warning'] if d.system=='weknora' else [])+['INFO'];r=d.role('cache').exec_run(cmd);result['redis_info']=r.output.decode()
port={'onyx':47101,'weknora':47201,'wrenai':47301}.get(d.system)
if port:
 for path in ['/openapi.json','/swagger/doc.json']:
  try:
   r=requests.get(f'http://127.0.0.1:{port}'+path,timeout=10);doc=r.json()
   if r.ok and 'paths' in doc:
    (d.dest/'runtime-openapi.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2));operations=[{'method':m.upper(),'path':p} for p,v in doc['paths'].items() for m in v if m.lower() in ['get','post','put','patch','delete','head','options']];result['runtime_contract']={'url':r.url,'operations':operations,'count':len(operations),'scope':'published runtime contract; conditional/router reachability still needs per-operation tests'};break
  except (ValueError,requests.RequestException):pass
(d.dest/'runtime-details.json').write_text(json.dumps(scrub(result),ensure_ascii=False,indent=2));print(d.system,'runtime details saved; services',len(result['services']))
