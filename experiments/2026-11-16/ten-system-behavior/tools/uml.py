"""UML state/activity/sequence views derived from frozen models and actual records."""
import json,sys,html,hashlib,collections,re
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
LABELS={'submit_order':'提交订单并等待入库','read_order':'查询待处理订单','status_pending':'设为待处理（0）','status_processing':'设为处理中（1）','status_completed':'设为完成（2）','status_unknown':'提交状态值 99','a_to_b':'A 向 B 转账 25','b_to_a':'B 向 A 转账 25','self_transfer':'向自身转账 25','read_balances':'查询余额','observe':'独立状态回读','new_owner':'创建并选中主人','add_pet':'添加并选中宠物','add_visit':'登记就诊','aggregate':'聚合查询','read_visits':'读取就诊','rename_pet':'改名','invalid_owner':'无效主人输入','invalid_pet':'无效宠物输入'}
FIELDS={'selected_exists':'当前订单存在','status':'处理状态值','a_balance':'A 余额','b_balance':'B 余额','owner_present':'主人存在','owner_pet_count':'名下宠物数','selected_pet_present':'当前宠物存在','selected_pet_name':'当前宠物名字','selected_pet_visit_count':'当前宠物就诊数'}
LABELS.update({'add_one':'添加一件商品','clear_cart':'清空购物车','checkout':'结算并等待入账','upload':'上传并等待处理完成','retrieve':'向量检索','ask':'问答并核验消息保存','delete_document':'删除当前文档','unlink':'解除项目文件关联','delete_file':'请求删除当前文件','ask_sql':'生成 SQL 并等待任务结束','execute_sql':'执行生成 SQL 并核对业务结果','save_thread':'保存问题线程','fight':'战斗并核验消息和统计','narrate':'生成战斗叙述','duplicate_upload':'重复上传相同文件','link_album':'加入相册','unlink_album':'移出相册','trash':'移入回收站','restore':'恢复资产','search':'语义搜索','read_original':'下载原图并核验字节'})
FIELDS.update({'cart_quantity':'购物车商品数','cart_user_id':'购物车内用户标识','completed_orders':'已入账订单数','documents':'知识库文档数','selected_document_exists':'当前文档存在','parse_status':'解析状态','selected_file_exists':'当前文件存在','selected_file_status':'文件处理状态','selected_linked':'文件关联当前项目','selected_task_status':'当前问题任务状态','selected_thread_exists':'当前保存线程存在','fight_count':'当前角色战斗数','selected_fight_exists':'当前战斗存在','selected_asset_exists':'当前资产存在','trashed':'资产在回收站','asset_status':'资产状态','album_linked':'当前资产关联相册','embedding_persisted':'当前资产向量已保存','retrieved_selected_fact':'检索命中当前事实','answer_contains_selected_fact':'回答含当前事实','assistant_message_persisted':'助手消息已保存','indexed_chunks':'已生成索引分块','has_associations':'仍有关联阻止删除','candidate_sql_present':'生成 SQL 候选','independent_result_matches':'独立业务查询结果一致','thread_response_persisted':'线程回答已保存','kafka_correlated':'Kafka 消息 ID 一致','statistics_visible':'统计中可见战斗结果','winner_named':'叙述含胜者','loser_named':'叙述含败者','paragraphs_within_contract':'段落数符合契约','upload_status':'上传结果','selected_in_results':'搜索返回当前资产','original_bytes_match':'原文件字节一致','persisted_fact_in_chunks':'事实保存在文档分块'})
STYLE=['@startuml','!pragma layout smetana','skinparam defaultFontName PingFang SC','skinparam defaultFontSize 14','skinparam shadowing false','skinparam ArrowColor #2457A7','skinparam stateBackgroundColor #EFF6FF','skinparam activityBackgroundColor #EFF6FF']
def caption(obs):return '\\n'.join(FIELDS.get(k,k)+' = '+('是' if v is True else '否' if v is False else '无' if v is None else str(v)) for k,v in obs.items())
def emit(folder,name,lines):
 (folder/(name+'.puml')).write_text('\n'.join(STYLE+lines+['@enduml'])+'\n')
def render(system):
 from activity_views import unique_observation
 base=ROOT/'systems'/system;base.mkdir(parents=True,exist_ok=True)
 if system=='petclinic':
  origin=ROOT.parent/'petclinic-behavior';dest=origin/(origin/'LATEST').read_text().strip();raw=json.loads((dest/'model-evidence.json').read_text());model={'initial':raw['initial_state'],'states':[{'id':s['id'],'access':s['access_sequence'],'observation':unique_observation(s)} for s in raw['states']],'transitions':raw['transitions']};source=dest/'model.json'
  queries=[json.loads(x) for x in (dest/'queries.jsonl').read_text().splitlines()];events=[json.loads(x) for x in (dest/'http.jsonl').read_text().splitlines()]
 else:
  dest=base/(base/'LATEST').read_text().strip();result=json.loads((dest/'result.json').read_text());source=dest/result.get('model_path','model.json');model=json.loads(source.read_text());queries=[json.loads(x) for x in (dest/'queries.jsonl').read_text().splitlines()];events=[json.loads(x) for x in (dest/'events.jsonl').read_text().splitlines()]
 states={s['id']:s for s in model['states']};folder=base/'diagrams';folder.mkdir(exist_ok=True)
 lines=['title '+system+'｜业务状态机','hide empty description']
 for state in states.values():
  label=caption(state['observation'])
  if 'Moore' in model.get('method',''):
   incoming=[t['output'] for t in model['transitions'] if t['to']==state['id']]
   if incoming:
    signatures={json.dumps(o,sort_keys=True) for o in incoming}
    if len(signatures)!=1:raise ValueError('Moore destination has inconsistent output')
    out=incoming[0];facts={k:v for k,v in out.items() if k!='observed'}
    if facts:label+='\\n上次操作输出：\\n'+caption(facts)
  lines.append('state "'+label+'\\n('+state['id']+')" as '+state['id'])
 lines.append('[*] --> '+model['initial'])
 changed=[t for t in model['transitions'] if t['from']!=t['to']]
 # Each learned edge is independently traceable; group only identical source/target for legibility.
 groups=collections.defaultdict(list)
 for t in changed:groups[t['from'],t['to']].append(t)
 for (a,b),group in groups.items():lines.append(a+' --> '+b+' : '+' / '.join(LABELS.get(t['input'],t['input']) for t in group))
 lines+=['legend bottom','图中显示 '+str(len(changed))+' 条改变状态的转移；全部 '+str(len(model['transitions']))+' 条转移见表。','状态与转移来自冻结模型。Moore 节点含上次输出，不等同于内部实体状态。','缺少边表示未知；没有补边或默认成功。','endlegend'];emit(folder,'state-machine',lines)
 # Actual interaction of a fresh held-out query, with raw evidence index references.
 novelty=json.loads((ROOT/'evidence/business-novelty.json').read_text())
 allowed_lines={x['line'] for x in novelty[system]['novel'] if Path(x['source'])==dest/'queries.jsonl'} if system in novelty else None
 final_phase='heldout' if system=='petclinic' else 'validation-v'+str(result['accepted_revision']) if 'accepted_revision' in result else 'validation'
 candidates=[q for i,q in enumerate(queries,1) if q.get('phase')==final_phase and (allowed_lines is None or i in allowed_lines)]
 if not candidates:raise ValueError('No independent validation trace available')
 q=max(candidates,key=lambda q:(len({s['input'] for s in q['steps']}),len(q['steps'])))
 trace_activity=['title '+system+'｜一次验证的操作记录','start']
 for step in q['steps']:
  if step['input'] in ['observe','Read']:continue
  out=json.loads(step['output']) if isinstance(step['output'],str) else step['output'];obs=out.get('observed',{})
  trace_activity.append(':'+LABELS.get(step['input'],step['input'])+'\\n'+caption(obs)+';')
 trace_activity+=['stop','note right','按顺序记录一次测试，重复动作来自测试输入。','此图不是业务规定的流程；操作条件与结果见各操作活动图。','end note']
 emit(folder,'activity-business-trace',trace_activity)
 qid=q.get('id',q.get('query_id'))
 selected=[e for e in events if e.get('query_id')==qid]
 lines=['title '+system+'｜新业务序列的实际交互','actor "实验客户端" as Client']
 participants=set();messages=[]
 for e in selected:
  kind=e.get('kind','http')
  if kind=='http':
   u=urlsplit(e.get('url',''));role=e.get('role') or ('API_'+str(u.port));role=re.sub(r'\W','_',role);participants.add(role)
   path=e.get('path') or u.path;path=re.sub(r'[a-f0-9]{8}-[a-f0-9-]{27,}', '{id}',path)
   eid=e.get('event_id',e.get('id','?'));method=e['method'];status=e.get('status',e.get('response_status'))
   if status is None:raise ValueError('HTTP observation has no status')
   messages.extend(['Client -> '+role+' : '+method+' '+path+' [证据 '+str(eid)+']',role+' --> Client : '+str(status)])
  elif kind=='database_read':
   participants.add('DatabaseObserver');messages.extend(['Client -> DatabaseObserver : 独立数据库回读 [证据 '+str(e['event_id'])+']','DatabaseObserver --> Client : 真实对象与状态，保留原始关联 ID'])
 if not messages:raise ValueError('No real interactions for selected validation query')
 for role in sorted(participants):lines.append('participant "'+role+'" as '+role)
 lines+=['note over Client','验证查询 '+str(qid)+'；只显示实际记录的请求与回读。','内部异步消息另按关联 ID 连接，不能从 HTTP 顺序猜测。','end note']+messages;emit(folder,'sequence',lines)
 (base/'view-manifest.json').write_text(json.dumps({'frozen_model':str(source),'model_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'selected_validation_query':qid,'selected_validation_phase':q['phase'],'states':len(states),'transitions':len(model['transitions']),'changed_edges':len(changed)},indent=2))
 sections=['<h2>业务状态机</h2><div class="canvas"><img src="diagrams/state-machine.svg"></div>','<details><summary>查看一次验证的操作记录（非业务流程图）</summary><div class="canvas"><img src="diagrams/activity-business-trace.svg"></div></details><h2>单次业务操作的活动图</h2><p>各图说明操作前的观测、实际动作与结果。它们不规定多个操作必须按某个顺序执行。</p>']
 for action in sorted({t['input'] for t in model['transitions']}):sections.append('<details><summary>'+html.escape(LABELS.get(action,action))+'</summary><div class="canvas"><img src="diagrams/activity-'+action+'.svg"></div><a href="diagrams/activity-'+action+'.puml">可编辑 UML 源文件</a></details>')
 sections.append('<h2>新的业务序列</h2><a href="diagrams/sequence.svg">打开完整序列图</a><div class="sequence"><img src="diagrams/sequence.svg"></div><h2>完整转移表</h2><table><tr><th>状态</th><th>操作</th><th>后继</th><th>真实预测输出</th></tr>')
 for t in model['transitions']:sections.append('<tr><td>'+t['from']+'</td><td>'+html.escape(LABELS.get(t['input'],t['input']))+'</td><td>'+t['to']+'</td><td><code>'+html.escape(json.dumps(t['output'],ensure_ascii=False))+'</code></td></tr>')
 sections.append('</table>')
 (base/'report.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+system+' UML 行为模型</title><style>body{font:16px/1.7 -apple-system,"PingFang SC",sans-serif;margin:0;color:#17334f;background:#f5f7fa}main{max-width:1250px;padding:28px;margin:auto}.canvas{overflow:auto;background:white}img{max-width:100%;height:auto}details{background:white;padding:16px;margin:12px 0;border:1px solid #d3dfe8}summary{cursor:pointer}table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:10px;border:1px solid #d3dfe8;text-align:left}code{overflow-wrap:anywhere}.sequence{max-height:700px;overflow:auto}a{color:#2457a7}</style><main><h1>'+system+' 业务行为模型</h1><p>UML 2.x；'+str(len(states))+' 个学习状态、'+str(len(model['transitions']))+' 条转移。图件由冻结模型和真实验证记录生成。</p><p><a href="README.md">范围、原始证据与验证说明</a> · <a href="view-manifest.json">模型来源与哈希</a></p>'+''.join(sections)+'</main></html>')
 from activity_views import generate
 generate(system)
 print(system,'UML source generated')
if __name__=='__main__':render(sys.argv[1])
