"""Merge only completed, real AI smoke evidence; keep Immich and historical models."""
from pathlib import Path
import json,hashlib,subprocess,urllib.parse,re
from trace_to_behavior import generate,scenarios
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1]
ids=['onyx','weknora','wrenai','petclinic','quarkus','banking','eshop','otel','aks-store']
def read(n):
 p=O/'evidence'/n;return json.loads(p.read_text()) if p.exists() else []
figures=[f for f in read('figure-index.json') if not f.get('ai_live')]
models=[m for m in read('live-model-correspondence.json') if not m.get('ai_live')]
accepted=[m for m in read('accepted-model-sources.json') if not m.get('ai_live')]
attempts=[]
for sid in ids:
 for source in sorted((O/'evidence'/sid).glob('*/test-*/events.json')):
  p=source.parent;rp=p/'result.json';result=json.loads(rp.read_text()) if rp.exists() else None
  attempts.append({'system':sid,'run':str(p.relative_to(O)),'passed':bool(result and result.get('passed')),'failure':(p/'failure.txt').read_text() if (p/'failure.txt').exists() else None})
  events=json.loads(source.read_text())
  defect_only=not (result and result.get('passed'))
  if defect_only and not any(e.get('kind')=='verified' and e.get('case','').startswith('observed_') for e in events):continue
  executed=p/'executed-test.py'
  if defect_only:result={'passed':False,'scope':'Only completed defect assertions before later test failure; whole run did not pass','test_sha256_at_run':hashlib.sha256(executed.read_bytes()).hexdigest(),'hash_origin':'executed-test.py captured at Evidence initialization, no claim of whole-run success'}
  sha=result['test_sha256_at_run'];assert hashlib.sha256(executed.read_bytes()).hexdigest()==sha
  events=json.loads(source.read_text());raw_source=source;normalized=[]
  for i,event in enumerate(events):
   if event.get('kind')=='http' and 'seconds' not in event:
    import math
    start=event.get('start');end=event.get('end')
    assert isinstance(start,(int,float)) and isinstance(end,(int,float)) and math.isfinite(start) and math.isfinite(end) and end>=start
    event['seconds']=end-start;normalized.append({'pointer':'/'+str(i),'field':'seconds','derivation':'recorded end - recorded start'})
  if normalized:
   source=p/'events.normalized.json';source.write_text(json.dumps(events,ensure_ascii=False,indent=2));(p/'normalization.json').write_text(json.dumps({'original':str(raw_source.relative_to(O)),'original_sha256':hashlib.sha256(raw_source.read_bytes()).hexdigest(),'derived':str(source.relative_to(O)),'derived_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'operations':normalized,'no_request_or_response_changed':True},indent=2))
  accepted.append({'ai_live':True,'system':sid,'source':str(source.relative_to(O)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'result':result})
  for case,observed in scenarios(events):
   if defect_only and not case.startswith('observed_'):continue
   dest=O/'models'/sid/p.parent.name/p.name/case;m=generate(source,dest,case)
   v=subprocess.run([str(ROOT/'work/services-behavior-2026-11-04/validator/sysml-darwin-arm64'),'-no-record-cache','-validate',str(dest/'behavior.sysml')],capture_output=True,text=True,timeout=60);(dest/'validation.txt').write_text(v.stdout+v.stderr);assert v.returncode==0
   vi,ver=next((i,e) for i,e in enumerate(events) if e.get('kind')=='verified' and e.get('case')==case)
   prev=max([i for i in range(vi) if events[i].get('kind')=='verified'] or [-1]);side=[{'pointer':'/'+str(i),'event':e} for i,e in enumerate(events) if prev<i<=vi and e['kind'] not in ['http','verified']]
   models.append({'ai_live':True,'source_run_passed':result['passed'],'system':sid,'case':case,'source':str(source.relative_to(O)),'source_sha256':m['evidence_sha256'],'verification_pointer':'/'+str(vi),'facts':ver['facts'],'database_snapshot_count':sum(x['event']['kind']=='database_read' for x in side),'database_evidence_scope':'direct database/store snapshots; actual engine and query recorded per event' if any(x['event']['kind']=='database_read' for x in side) else 'API readback only; see separate SQL restart test for direct database proof','side_evidence':side,'steps':m['steps'],'model':str((dest/'behavior.json').relative_to(O)),'sysml':str((dest/'behavior.sysml').relative_to(O)),'test':str(executed.relative_to(O)),'test_sha256_at_run':sha})
   for start in range(0,len(m['steps']),4):
    steps=m['steps'][start:start+4];name='ai-'+sid+'-'+case+'-'+p.name+'-p'+str(start//4+1);nodes=[]
    for i,st in enumerate(steps):
     path=urllib.parse.urlsplit(st['endpoint']).path;path=re.sub(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}','{ID}',path)
     event=events[int(st['evidence_pointer'].strip('/'))];request=event.get('request');operation=re.search(r'\{\s*(\w+)',request.get('query','')) if isinstance(request,dict) else None
     if operation:path=operation.group(1)+' · '+path
     nodes.append({'id':'observed-'+str(start+i+1),'lane':'observations','col':i,'type':'backend','label':st['method']+' → '+str(st['status']),'sublabel':path,'tag':st['evidence_pointer'],'width':210})
    spec={'schema_version':2,'diagram_type':'workflow','meta':{'title':sid+' · '+case,'locale':'zh-CN','animation':'none','quality_profile':'showcase'},'lanes':[{'id':'observations','label':'测试客户端观测'}],'nodes':nodes,'edges':[{'id':'order-'+str(i),'from':a['id'],'to':b['id'],'role':'main'} for i,(a,b) in enumerate(zip(nodes,nodes[1:]))],'cards':[{'dot':'slate','title':'证据范围','items':['运行：'+p.parent.name+'/'+p.name,'数据库前后状态与恢复结果见报告对应表。','仅表示外部 HTTP 观测顺序；不推断内部因果。']}]}
    if len(nodes)>1:spec['mainPath']=[n['id'] for n in nodes]
    sp=O/'models'/(name+'.workflow.json');(None if sp.exists() else sp.write_text(json.dumps(spec,ensure_ascii=False,indent=2)));figures.append({'ai_live':True,'system':sid,'case':case,'spec':str(sp.relative_to(O)),'html':'models/'+name+'.html','source':str(source.resolve()),'source_sha256':m['evidence_sha256'],'start_index':start,'steps':[s|{'pointer':s['evidence_pointer']} for s in steps],'warnings':[]})
for n,data in [('figure-index.json',figures),('live-model-correspondence.json',models),('accepted-model-sources.json',accepted),('ai-run-attempts.json',attempts)]: (O/'evidence'/n).write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('Observed sources (including explicitly failed defect runs)',sum(bool(m.get('ai_live')) for m in accepted),'models',sum(bool(m.get('ai_live')) for m in models))
