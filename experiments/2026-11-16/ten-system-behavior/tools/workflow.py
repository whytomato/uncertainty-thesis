"""Translate the entire frozen transition system to a reactive UML activity.
No trace mining, flow completion, state merging, final states or causal inference.
Each model transition becomes one guarded CallBehaviorAction and routes back to
an AcceptEventAction at the actual successor. The overview collapses these calls
by input only; the expanded graph and executable JSON retain every context.
"""
import json,hashlib,collections,html,os,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from activity_views import load,audit,rows,phase_category
from uml import LABELS,caption
from audit_novelty import READS
from business_projection import project
ROOT=Path(__file__).resolve().parents[1]
XMI='http://www.omg.org/spec/XMI/20131001';UML='http://www.omg.org/spec/UML/20161101'
ET.register_namespace('xmi',XMI);ET.register_namespace('uml',UML)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def q(x):return json.dumps(str(x),ensure_ascii=False)
def text_width(label,size=12):
 return max(sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in line) for line in label.split('\n'))*size*.57/72+.3
def lab(action):return {'observe':'查询当前状态','fight':'发起战斗','ask':'提交问题','Read':'读取订单','SetAwaitingValidationStatus':'开始库存校验','SetStockConfirmedStatus':'确认库存','SetPaidStatus':'确认支付','SetShippedStatus':'发货','SetCancelledStatus':'取消订单','SetCancelledStatusWhenStockIsRejected':'库存不足取消'}.get(action,LABELS.get(action,action))
def replay(activity,word):
 nodes={n['id']:n for n in activity['nodes']};outgoing=collections.defaultdict(list)
 for edge in activity['flows']:outgoing[edge['source']].append(edge)
 def one(ident):
  if len(outgoing[ident])!=1:raise ValueError('Expected one unconditional control flow at '+ident)
  return outgoing[ident][0]['target']
 current=one('initial');outputs=[]
 for action in word:
  if nodes[current]['type']!='MergeNode':raise ValueError('Missing state merge')
  wait=one(current)
  if nodes[wait]['type']!='AcceptEventAction' or action not in nodes[wait]['inputs']:raise ValueError('Undefined request in this activity context: '+action)
  decision=one(wait);options=[e for e in outgoing[decision] if e.get('guard')=={'request':action}]
  if len(options)!=1:raise ValueError('Missing or ambiguous activity guard')
  call=nodes[options[0]['target']]
  if call['type']!='CallBehaviorAction' or call['action']!=action:raise ValueError('Activity call mismatch')
  outputs.append(call['output']);current=one(call['id'])
 return outputs,nodes[current]['state']
def control_model(system,m,edges,source):
 states={s['id']:s for s in m['states']};alphabet=sorted({e['input'] for e in edges});lookup={(e['from'],e['input']):e for e in edges}
 nodes=[{'id':'initial','type':'InitialNode'}];flows=[]
 def node(ident,typ,**extra):nodes.append({'id':ident,'type':typ,**extra})
 def flow(a,b,**extra):flows.append({'id':'f'+str(len(flows)),'source':a,'target':b,**extra})
 for s in states:
  node('merge_'+s,'MergeNode',state=s);node('wait_'+s,'AcceptEventAction',state=s,inputs=[a for a in alphabet if (s,a) in lookup]);node('choose_'+s,'DecisionNode',state=s)
  flow('merge_'+s,'wait_'+s);flow('wait_'+s,'choose_'+s)
 flow('initial','merge_'+m['initial'])
 for i,e in enumerate(edges):
  ident='call_'+str(i);node(ident,'CallBehaviorAction',state=e['from'],action=e['input'],output=e['output'],successor=e['to'],witnesses=e['witnesses'],origins=e.get('origins',[e]))
  flow('choose_'+e['from'],ident,guard={'request':e['input']});flow(ident,'merge_'+e['to'])
 return {'system':system,'source':str(source),'source_sha256':sha(source),'kind':'reactive_business_activity','initial_model_state':m['initial'],'states':list(states.values()),'alphabet':alphabet,'nodes':nodes,'flows':flows,'scope':'Frozen behavior at published operation granularity; read-only projection is explicitly recorded; no internal workflow inference','final_nodes':[],'control_contract':'One external request at a time; guards enumerate known requests in current model context. Undefined combinations are outside this model, never default success.'}
def build(system):
 base,d,source,original,files=load(system);_,proof=audit(system);folder=base/'workflow';folder.mkdir(exist_ok=True);original_edges=proof['transitions']
 raw_activity=control_model(system,original,original_edges,source);dump(folder/'activity-observed.json',raw_activity)
 m=project(system,original,original_edges);dump(folder/'business-model.json',m);edges=m['transitions'];states={s['id']:s for s in m['states']};alphabet=sorted({e['input'] for e in edges})
 model=control_model(system,m,edges,source);model['projection']=m['projection'];nodes=model['nodes'];flows=model['flows']
 dump(folder/'activity.json',model)
 # UML 2 XMI: actual activity nodes/control flows; source comments carry evidence.
 root=ET.Element('{'+XMI+'}XMI',{'{'+XMI+'}version':'2.5.1'});um=ET.SubElement(root,'{'+UML+'}Model',{'{'+XMI+'}id':'model','name':system})
 for i,a in enumerate(alphabet):
  ET.SubElement(um,'packagedElement',{'{'+XMI+'}type':'uml:Signal','{'+XMI+'}id':'sig'+str(i),'name':a})
  ET.SubElement(um,'packagedElement',{'{'+XMI+'}type':'uml:SignalEvent','{'+XMI+'}id':'evt'+str(i),'signal':'sig'+str(i)})
  ob=ET.SubElement(um,'packagedElement',{'{'+XMI+'}type':'uml:OpaqueBehavior','{'+XMI+'}id':'behavior'+str(i),'name':lab(a)})
  ET.SubElement(ob,'language').text='Natural language';ET.SubElement(ob,'body').text='Execute observed business operation '+a+'; outcomes and successor contexts are in activity.json.'
 act=ET.SubElement(um,'packagedElement',{'{'+XMI+'}type':'uml:Activity','{'+XMI+'}id':'activity','name':system+' business behavior'})
 for n in nodes:
  attrs={'{'+XMI+'}type':'uml:'+n['type'],'{'+XMI+'}id':n['id'],'name':lab(n['action']) if 'action' in n else n['id']}
  if n['type']=='CallBehaviorAction':attrs['behavior']='behavior'+str(alphabet.index(n['action']))
  el=ET.SubElement(act,'node',attrs)
  if n['type']=='AcceptEventAction':
   for a in n['inputs']:ET.SubElement(el,'trigger',{'{'+XMI+'}id':n['id']+'_'+a,'event':'evt'+str(alphabet.index(a))})
  if 'witnesses' in n:
   comment=ET.SubElement(el,'ownedComment',{'{'+XMI+'}id':'comment_'+n['id']});ET.SubElement(comment,'body').text=json.dumps(n['witnesses'],ensure_ascii=False)
 for f in flows:
  el=ET.SubElement(act,'edge',{'{'+XMI+'}type':'uml:ControlFlow','{'+XMI+'}id':f['id'],'source':f['source'],'target':f['target']})
  if 'guard' in f:
   guard=ET.SubElement(el,'guard',{'{'+XMI+'}type':'uml:OpaqueExpression','{'+XMI+'}id':'guard_'+f['id']});ET.SubElement(guard,'language').text='Natural language';ET.SubElement(guard,'body').text='accepted request = '+f['guard']['request']
 ET.ElementTree(root).write(folder/'activity.uml',encoding='utf-8',xml_declaration=True)
 # DOT is rendering only. Expanded graph preserves the complete activity graph.
 header=['digraph G {','graph [rankdir=TB, bgcolor="white", nodesep=.22, ranksep=.45, fontname="PingFang SC"];','node [fontname="PingFang SC",fontsize=12,color="#607887",style="filled",fillcolor="#f4f8fb"];','edge [fontname="PingFang SC",fontsize=10,color="#54748a",arrowsize=.65,arrowhead=open];']
 lines=header+[f'label={q(system+"｜业务整体活动图（全部模型分支）")};','labelloc=t;']
 for n in nodes:
  typ=n['type'];attrs={}
  if typ=='InitialNode':attrs={'shape':'circle','label':'','width':'.15','height':'.15','fillcolor':'#203746'}
  elif typ=='MergeNode':attrs={'shape':'diamond','label':'','width':'.12','height':'.12'}
  elif typ=='AcceptEventAction':attrs={'shape':'box','style':'rounded,filled','label':'«acceptEvent» 等待请求\n'+n['state']+'\n'+caption(states[n['state']]['observation']).replace('\\n','\n')}
  elif typ=='DecisionNode':attrs={'shape':'diamond','label':'请求','width':'.45','height':'.28'}
  else:attrs={'shape':'box','style':'rounded,filled','fillcolor':'#e9f3ef','label':lab(n['action'])+'\n'+n['state']+' → '+n['successor'],'tooltip':json.dumps(n['output'],ensure_ascii=False),'URL':'../activity-evidence.json','target':'_blank'}
  if typ in ['AcceptEventAction','CallBehaviorAction']:attrs['width']=text_width(attrs['label'])
  lines.append(q(n['id'])+' ['+','.join(k+'='+q(v) for k,v in attrs.items())+'];')
 for f in flows:lines.append(q(f['source'])+' -> '+q(f['target'])+(' [label='+q('['+lab(f['guard']['request'])+']')+']' if 'guard' in f else '')+';')
 lines.append('}');(folder/'activity-expanded.dot').write_text('\n'.join(lines))
 # Hierarchical overview: one call per operation. The exact contextual branches
 # remain in the referenced full activity and the pre-existing subactivity views.
 lines=header+['rankdir=LR;','nodesep=.45;','ranksep=.7;','label='+q(system+'｜业务整体活动图（分层总览）')+';','labelloc=t;','initial [shape=circle,label="",width=.15,fillcolor="#203746"];','merge [shape=diamond,label="",width=.16,height=.16];','wait [shape=box,style="rounded,filled",width=3.7,height=.8,label="接收下一业务请求\n保留前次操作后的上下文"];','choice [shape=diamond,width=2.3,height=.7,label="请求与当前状态"];','initial -> merge;','merge -> wait;','wait -> choice;']
 for i,a in enumerate(alphabet):
  es=[e for e in edges if e['input']==a];ids=[e['from'] for e in es]
  title=lab(a)+'\n'+str(len(es))+' 个已验证状态分支\n点击展开操作细节'
  url=os.path.relpath((ROOT.parent/'eshop-uml-behavior/diagrams' if system=='eshop' else base/'diagrams')/('activity-'+a+'.svg'),folder)
  if system=='eshop' and a=='Read':url='activity-expanded.svg'
  lines+=['a'+str(i)+' [shape=box,style="rounded,filled",width='+str(max(3.3,text_width(title)))+',height=1,fillcolor="#e9f3ef",label='+q(title)+',URL='+q(url)+',target="_blank",tooltip='+q('前置模型状态：'+', '.join(ids)) +'];','choice -> a'+str(i)+' [label='+q('[对应请求及已验证状态]')+'];','a'+str(i)+' -> merge;']
 lines+=['}'];(folder/'activity-overview.dot').write_text('\n'.join(lines))
 # Pair coverage stays in original model coordinates. The business view is
 # checked separately against the business projection of every saved sequence.
 projected_states=len(states);projected_edges=len(edges)
 m=original;edges=original_edges;states={s['id']:s for s in m['states']};alphabet=sorted({e['input'] for e in edges});lookup={(e['from'],e['input']):e for e in edges}
 reads=READS.get(system,{'observe'})
 def closure(state):
  found={state};todo=[state]
  while todo:
   current=todo.pop()
   for e in edges:
    if e['from']==current and e['input'] in reads and e['to'] not in found:found.add(e['to']);todo.append(e['to'])
  return found
 expected_business={(e['from'],e['input'],n['from'],n['input']) for e in edges if e['input'] not in reads for n in edges if n['input'] not in reads and n['from'] in closure(e['to'])}
 seen_business={'training':set(),'validation':set()}
 expected={(e['from'],e['input'],n['input']) for e in edges for n in edges if e['to']==n['from']};seen={'training':set(),'validation':set()};seqs=collections.Counter();steps=collections.Counter()
 for file in files:
  for query in rows(file):
   actual_outputs,end_state=replay(raw_activity,[s['input'] for s in query['steps']])
   expected_outputs=[{k:s[k] for k in ['status','exception','events']} if system=='eshop' else json.loads(s['output']) if isinstance(s['output'],str) else s['output'] for s in query['steps']]
   if actual_outputs!=expected_outputs:raise ValueError('Whole activity does not replay real evidence: '+system)
   selected=[i for i,s in enumerate(query['steps']) if s['input'] not in reads]
   business_outputs,_=replay(model,[query['steps'][i]['input'] for i in selected])
   if business_outputs!=[expected_outputs[i] for i in selected]:raise ValueError('Business projection does not replay real evidence: '+system)
   category=phase_category(query['phase']);seqs[category]+=1;state=m['initial'];previous=None;previous_business=None
   for step in query['steps']:
    edge=lookup[state,step['input']]
    if previous:seen[category].add((previous[0],previous[1],step['input']))
    if step['input'] not in reads:
     if previous_business:seen_business[category].add((*previous_business,state,step['input']))
     previous_business=(state,step['input'])
    previous=(state,step['input']);state=edge['to'];steps[category]+=1
 eventsfile=next((p for p in [d/'events.jsonl',d/'http.jsonl',d/'raw.jsonl'] if p.exists()),None)
 kinds=collections.Counter()
 if eventsfile:
  for e in rows(eventsfile):kinds[e.get('kind','http' if 'method' in e else 'domain_record')]+=1
 resources=[source,*files]+([eventsfile] if eventsfile else [])
 if system=='eshop':
  sd=base/(base/'LATEST').read_text().strip();resources += [p for p in [sd/'result.json',sd/'events.json',sd/'message-correlations.json'] if p.exists()]
 elif system=='otel':resources += [d/'jaeger-traces.json',d/'span-correlations.json']
 record={'system':system,'model_sha256':sha(source),'transitions':len(edges),'activity_nodes':len(nodes),'activity_flows':len(flows),'undefined_state_input_pairs':[{'state':s,'input':a} for s in states for a in alphabet if (s,a) not in lookup],'pair_coverage':{'possible_in_model':len(expected),'training':len(seen['training']),'validation':len(seen['validation']),'observed_either':len(seen['training']|seen['validation']),'not_seen_in_validation':[list(p) for p in sorted(expected-seen['validation'])]},'replayed_sequences':dict(seqs),'replayed_steps':dict(steps),'raw_event_types':dict(kinds),'sources':[{'path':str(p),'sha256':sha(p)} for p in resources],'activity_json_sha256':sha(folder/'activity.json'),'internal_workflow_complete':False,'translation':'exact finite-state to reactive activity translation; overview is hierarchical, not a mined test trace','live_retest_this_revision':False}
 record.update(business_view_states=projected_states,business_view_transitions=projected_edges,projection=model['projection'])
 record['business_pair_coverage']={'ignored_reads':sorted(reads),'possible_in_model':len(expected_business),'training':len(seen_business['training']),'validation':len(seen_business['validation']),'observed_either':len(seen_business['training']|seen_business['validation']),'not_seen_in_validation':[list(p) for p in sorted(expected_business-seen_business['validation'])],'definition':'Pairs of business actions with both source states retained; known read transitions may intervene. Not a count of new business sequences or proof of arbitrary-length coverage.'}
 dump(folder/'audit.json',record);return record

def main():
 records=[build(s['system']) for s in json.loads((ROOT/'inventory.json').read_text())['systems']]
 dump(ROOT/'evidence/workflow-audit.json',{'systems':records,'total_transitions':sum(r['transitions'] for r in records),'all_internal_workflows_complete':False,'policy':'Reuse accepted evidence; no new live run or data-driven claim inflation. Missing internal phases stay missing.'})
 print('Generated ten whole activities from',sum(r['transitions'] for r in records),'frozen transitions')
if __name__=='__main__':main()
