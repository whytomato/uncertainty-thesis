"""Single-operation UML activities with guards/output witnesses from frozen models.
A validation word is an execution record, not an inferred business workflow.
"""
import json,hashlib,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TRAINING_PHASES={'learning','training'}
VALIDATION_PHASES={'heldout','validation','validation-v1','independent_conformance','read_transition_conformance'}
def phase_category(phase):
 if phase in TRAINING_PHASES:return 'training'
 if phase in VALIDATION_PHASES:return 'validation'
 raise ValueError('Unrecognized evidence phase: '+str(phase))
def unique_observation(state):
 snapshots=state['observed_snapshots']
 if len({json.dumps(x,sort_keys=True) for x in snapshots})!=1:raise ValueError('Missing or conflicting state observations: '+state['id'])
 return snapshots[0]
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def load(system):
 base=ROOT/'systems'/system
 origin=ROOT.parent/('petclinic-behavior' if system=='petclinic' else 'eshop-uml-behavior') if system in ['petclinic','eshop'] else base
 d=origin/(origin/'LATEST').read_text().strip();result=json.loads((d/'result.json').read_text());source=d/result.get('model_path','model.json');m=json.loads(source.read_text());files=[d/'queries.jsonl']
 if system=='petclinic':
  info=json.loads((d/'model-evidence.json').read_text());m=m|{'initial':m['initial_state'],'states':[s|{'observation':unique_observation(s)} for s in info['states']]}
 if system=='eshop':m=m|{'states':[s|{'observation':{'order_status':s['status']}} for s in m['states']]}
 if (origin/'CONFORMANCE').exists():files.append(origin/(origin/'CONFORMANCE').read_text().strip()/'queries.jsonl')
 return base,d,source,m,files

def audit(system):
 base,d,source,m,files=load(system);edges={(e['from'],e['input']):e for e in m['transitions']};witnesses={k:{'training':None,'validation':None} for k in edges};step_count=0
 for file in files:
  for line,q in enumerate(rows(file),1):
   category=phase_category(q['phase']);state=m['initial']
   for index,step in enumerate(q['steps']):
    key=(state,step['input']);edge=edges[key]
    out={k:step[k] for k in ['status','exception','events']} if system=='eshop' else json.loads(step['output']) if isinstance(step['output'],str) else step['output']
    if edge['output']!=out:raise AssertionError((system,str(file),line,index,'observed result disagrees with frozen model'))
    ref={'source':str(file),'line':line,'step_index':index,'phase':q['phase'],'query_id':q.get('id',q.get('query_id'))}
    if witnesses[key][category] is None:witnesses[key][category]=ref
    step_count+=1;state=edge['to']
 missing=[k for k,v in witnesses.items() if v['training'] is None or v['validation'] is None]
 if missing:raise AssertionError((system,'Missing actual training or validation witness',missing))
 return m,{'system':system,'model_source':str(source),'model_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'transition_count':len(edges),'replayed_steps':step_count,'transitions':[e|{'witnesses':witnesses[e['from'],e['input']]} for e in m['transitions']]}

def generate(system):
 from uml import LABELS,FIELDS,caption,emit
 FIELDS.update({'order_status':'订单状态','http_status':'HTTP 状态','body_kind':'响应类型','exception':'异常类型','events':'领域事件'})
 labels=LABELS|{'observe':'查询当前状态','fight':'发起战斗','narrate':'生成战斗叙述','ask':'提交问题','read_original':'下载原图','SetAwaitingValidationStatus':'开始库存校验','SetStockConfirmedStatus':'确认库存','SetPaidStatus':'确认支付','SetShippedStatus':'发货','SetCancelledStatus':'取消订单','SetCancelledStatusWhenStockIsRejected':'因库存不足取消','Read':'读取订单状态'}
 m,proof=audit(system);base=ROOT/'systems'/system;folder=ROOT.parent/'eshop-uml-behavior/diagrams' if system=='eshop' else base/'diagrams';states={s['id']:s for s in m['states']};activities=[]
 for action in sorted({e['input'] for e in m['transitions']}):
  if system=='eshop' and action=='Read':continue
  groups=collections.defaultdict(list)
  for edge in proof['transitions']:
   if edge['input']==action:groups[json.dumps(edge['output'],sort_keys=True)].append(edge)
  lines=['title '+system+'｜'+labels[action]+'（单次操作）','start','note right','适用范围：仅包含下列已验证的模型状态。','未列出的状态与操作组合不在本图范围内。','条件表示操作前的观测，不代表源码内部判断。','end note']
  if len(groups)>1:lines.append('switch (操作前的状态)')
  branches=[]
  for raw,edges in groups.items():
   ids=[e['from'] for e in edges];observations=list({json.dumps(states[s]['observation'],sort_keys=True):states[s]['observation'] for s in ids}.values())
   guard=' / '.join(ids)
   if len(groups)>1:lines.append('case ('+guard+')')
   lines.append(':'+labels[action]+';')
   # Conditions and outcomes are annotations, not fabricated business actions.
   lines+=['note right','前置观测（模型状态 '+guard+'）：']
   for obs in observations:lines.append(caption(obs).replace('\\n','\n'))
   out=json.loads(raw);lines+=['操作结果：',caption(out.get('observed',{})).replace('\\n','\n')]
   facts={k:v for k,v in out.items() if k!='observed'}
   if facts:lines.append(caption(facts).replace('\\n','\n'))
   lines+=['后继模型状态：'+' / '.join(sorted({e['to'] for e in edges})),'end note']
   branches.append({'guard_state_ids':ids,'guard_observations':observations,'output':out,'transitions':[[e['from'],e['input']] for e in edges]})
  if len(groups)>1:lines.append('endswitch')
  lines+=['stop','note right','结束节点表示这一次操作结束，','不表示订单、照片或其他业务对象进入终态。','分支及结果均有训练记录和独立验证记录。','end note'];emit(folder,'activity-'+action,lines)
  activities.append({'action':action,'label':labels[action],'source':str(folder/('activity-'+action+'.puml')),'source_sha256':hashlib.sha256((folder/('activity-'+action+'.puml')).read_bytes()).hexdigest(),'svg':str(folder/('activity-'+action+'.svg')),'branches':branches})
 proof.update({'view_kind':'single_operation_activity','activities':activities,'scope':'External operation precondition/action/result; no inference of internal workflow or mandatory sequence','notation_sources':['https://www.omg.org/spec/UML/2.5.1','https://plantuml.com/en/activity-diagram-beta']})
 (base/'activity-evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));return proof

def main():
 allproof=[]
 for s in json.loads((ROOT/'inventory.json').read_text())['systems']:
  proof=generate(s['system']);allproof.append({k:proof[k] for k in ['system','model_source','model_sha256','transition_count','replayed_steps']});print(s['system'],'verified transitions',proof['transition_count'])
 (ROOT/'evidence/behavior-semantic-audit.json').write_text(json.dumps({'systems':allproof,'all_transitions_have_training_and_validation_witnesses':True,'total_transitions':sum(x['transition_count'] for x in allproof),'claim_limit':'Evidence-backed correctness on published abstractions; no proof for unobserved behavior or internal business workflow'},indent=2))
if __name__=='__main__':main()
