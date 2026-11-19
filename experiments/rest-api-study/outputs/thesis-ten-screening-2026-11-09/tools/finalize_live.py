from pathlib import Path
import json,hashlib,subprocess,urllib.parse,sys
from trace_to_behavior import generate,scenarios
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];accepted=[];models=[];attempts=[];figures=json.loads((O/'evidence/figure-index.json').read_text());figures=[f for f in figures if f['system']!='immich']
for p in sorted((O/'evidence/immich').glob('*')):
 if not p.is_dir():continue
 result=json.loads((p/'result.json').read_text()) if (p/'result.json').exists() else None;cleanup=json.loads((p/'cleanup.json').read_text()) if (p/'cleanup.json').exists() else None
 attempts.append({'run':str(p.relative_to(O)),'passed':bool(result and result['passed']),'cleanup':cleanup,'failure':(p/'failure.txt').read_text() if (p/'failure.txt').exists() else None})
 if not result or not cleanup or not result['passed'] or not result.get('ml_verified') or cleanup['errors'] or cleanup.get('remaining_owned') or cleanup['listening']:continue
 source=p/'events.json';events=json.loads(source.read_text());test=O/'tests/test_immich_live.py';assert hashlib.sha256(test.read_bytes()).hexdigest()==result['test_sha256']
 accepted.append({'system':'immich','source':str(source.relative_to(O)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'result':result,'cleanup':cleanup})
 for case,observed in scenarios(events):
  dest=O/'models/immich'/p.name/case;m=generate(source,dest,case);v=subprocess.run([str(ROOT/'work/services-behavior-2026-11-04/validator/sysml-darwin-arm64'),'-no-record-cache','-validate',str(dest/'behavior.sysml')],capture_output=True,text=True,timeout=60);(dest/'validation.txt').write_text(v.stdout+v.stderr);assert v.returncode==0
  vi,ver=next((i,e) for i,e in enumerate(events) if e.get('kind')=='verified' and e.get('case')==case)
  prev=max([i for i in range(vi) if events[i].get('kind')=='verified'] or [-1]);side=[{'pointer':'/'+str(i),'event':e} for i,e in enumerate(events) if prev<i<=vi and e['kind'] in ['database_read','state_snapshot','fault_injection','recovery','restart','not_verified','transport_error']]
  model={'system':'immich','case':case,'source':str(source.relative_to(O)),'source_sha256':m['evidence_sha256'],'verification_pointer':'/'+str(vi),'facts':ver['facts'],'side_evidence':side,'steps':m['steps'],'model':str((dest/'behavior.json').relative_to(O)),'sysml':str((dest/'behavior.sysml').relative_to(O)),'test':'tests/test_immich_live.py','test_sha256_at_run':result['test_sha256']};models.append(model)
  for start in range(0,len(m['steps']),4):
   steps=m['steps'][start:start+4];name='immich-'+case+'-'+p.name+'-p'+str(start//4+1)
   nodes=[]
   for i,st in enumerate(steps):
    path=urllib.parse.urlsplit(st['endpoint']).path
    import re
    path=re.sub(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}','{ID}',path)
    nodes.append({'id':'observed-'+str(start+i+1),'lane':'observations','col':i,'type':'backend','label':st['method']+' → '+str(st['status']),'sublabel':path,'tag':st['evidence_pointer'],'width':210})
   spec={'schema_version':2,'diagram_type':'workflow','meta':{'title':'Immich · '+case,'subtitle':'本轮真实 HTTP 观测；数据库/模型旁证在报告单列','locale':'zh-CN','animation':'none','quality_profile':'showcase','visual_preset':'editorial'},'lanes':[{'id':'observations','label':'测试客户端观测'}],'nodes':nodes,'edges':[{'id':'order-'+str(i),'from':a['id'],'to':b['id'],'role':'main'} for i,(a,b) in enumerate(zip(nodes,nodes[1:]))],'cards':[{'dot':'slate','title':'证据位置','items':['run: '+p.name,'{ID} 仅缩写 UUID；精确请求路径见报告。','不将 HTTP 顺序推断为内部因果链。']}]}
   if len(nodes)>1:spec['mainPath']=[n['id'] for n in nodes]
   sp=O/'models'/(name+'.workflow.json');sp.write_text(json.dumps(spec,ensure_ascii=False,indent=2))
   figures.append({'system':'immich','case':case,'spec':str(sp.relative_to(O)),'html':'models/'+name+'.html','source':str(source.resolve()),'source_sha256':m['evidence_sha256'],'start_index':start,'steps':[s|{'pointer':s['evidence_pointer']} for s in steps],'warnings':[]})
(O/'evidence/figure-index.json').write_text(json.dumps(figures,ensure_ascii=False,indent=2))
for name,data in [('accepted-model-sources',accepted),('live-model-correspondence',models),('run-attempts',attempts)]: (O/'evidence'/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('accepted runs',len(accepted),'models',len(models),'total figure specs',len(figures))
