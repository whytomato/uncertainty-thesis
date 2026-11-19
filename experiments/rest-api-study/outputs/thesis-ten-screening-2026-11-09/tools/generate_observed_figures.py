from pathlib import Path
import json,hashlib,urllib.parse
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];OLD=ROOT/'outputs/services-behavior-2026-11-04';D=O/'models';D.mkdir(exist_ok=True)
selected={'petclinic','quarkus','banking','eshop','aks-store','otel'}
models=json.loads((OLD/'evidence/model-correspondence/behavior-evidence-map.json').read_text())['models'];index=[]
for m in models:
 if m['system'] not in selected or not m.get('steps'):continue
 raw=OLD/m['source'];assert hashlib.sha256(raw.read_bytes()).hexdigest()==m['source_sha256'],m['source']
 steps=m['steps']
 for a,b in zip(steps,steps[1:]):
  if a.get('end') is not None and b.get('start') is not None:assert a['end']<=b['start'],m['case']
 for part in range(0,len(steps),5):
  subset=steps[part:part+5];name=m['system']+'-'+m['case']+'-p'+str(part//5+1)
  nodes=[{'id':'observed-'+str(part+i+1),'lane':'observations','col':i,'type':'backend','label':s['method']+' → '+str(s['status']),'sublabel':urllib.parse.urlsplit(s['endpoint']).path or '/','tag':s['pointer'],'width':210} for i,s in enumerate(subset)]
  spec={'schema_version':2,'diagram_type':'workflow','meta':{'title':m['system']+' · 实测请求 '+str(part+1)+'–'+str(part+len(subset)),'subtitle':'历史 HTTP 观测顺序；不表示内部调用、事务或完整状态机','locale':'zh-CN','animation':'none','quality_profile':'showcase','visual_preset':'editorial'},'lanes':[{'id':'observations','label':'测试客户端观测'}],'nodes':nodes,'edges':[{'id':'order-'+str(i),'from':a['id'],'to':b['id'],'role':'main'} for i,(a,b) in enumerate(zip(nodes,nodes[1:]))],'cards':[{'dot':'slate','title':'证据边界','items':['场景：'+m['case'],'数据库与消息旁证见报告，不推断缺失的内部调用。','原记录 SHA256：'+m['source_sha256'][:16]]}]}
  if len(nodes)>1:spec['mainPath']=[n['id'] for n in nodes]
  target=D/(name+'.workflow.json')
  if not target.exists():target.write_text(json.dumps(spec,ensure_ascii=False,indent=2))
  else:
   frozen=json.loads(target.read_text());assert [(n['label'],n['tag']) for n in frozen['nodes']]==[(n['label'],n['tag']) for n in spec['nodes']], 'Frozen diagram differs: create a new evidence edition'
  index.append({'system':m['system'],'case':m['case'],'spec':'models/'+name+'.workflow.json','html':'models/'+name+'.html','source':str(raw),'source_sha256':m['source_sha256'],'start_index':part,'steps':subset,'warnings':m.get('warnings',[])})
previous=json.loads((O/'evidence/figure-index.json').read_text()) if (O/'evidence/figure-index.json').exists() else []
index += [x for x in previous if x['system'] not in selected]
(O/'evidence/figure-index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2));print('wrote',len(index),'trace-derived specs')
