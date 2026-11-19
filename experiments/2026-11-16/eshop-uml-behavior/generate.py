"""Generate UML notation from learned transitions and retained execution evidence."""
import collections,html,json
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
LABEL={'Submitted':'已提交','AwaitingValidation':'待库存校验','StockConfirmed':'库存已确认','Paid':'已支付','Shipped':'已发货','Cancelled':'已取消'}
ACTION={'SetAwaitingValidationStatus':'开始库存校验','SetStockConfirmedStatus':'确认库存','SetPaidStatus':'确认支付','SetShippedStatus':'发货','SetCancelledStatus':'取消订单','SetCancelledStatusWhenStockIsRejected':'因库存不足取消','Read':'读取状态'}
STYLE=['@startuml','!pragma layout smetana','skinparam defaultFontName PingFang SC','skinparam defaultFontSize 15','skinparam shadowing false','skinparam backgroundColor white','skinparam ArrowColor #2457A7','skinparam stateBackgroundColor #EFF6FF','skinparam stateBorderColor #2457A7','skinparam activityBackgroundColor #EFF6FF','skinparam activityBorderColor #2457A7']

def write(name,lines):
 p=ROOT/'diagrams'/(name+'.puml');p.write_text('\n'.join(STYLE+lines+['@enduml'])+'\n')

def main():
 dest=ROOT/(ROOT/'LATEST').read_text().strip();model=json.loads((dest/'model.json').read_text());states={s['id']:s for s in model['states']}
 lines=['title eShop 订单生命周期｜UML 状态机','hide empty description']
 for s in states.values():lines.append(f'state "{LABEL[s["status"]]}\\n{s["status"]}" as {s["id"]}')
 lines.append('[*] --> '+model['initial'])
 changed=[];unchanged=[]
 for t in model['transitions']:
  (changed if t['from']!=t['to'] else unchanged).append(t)
  if t['from']!=t['to']:
   event=''
   lines.append(f'{t["from"]} --> {t["to"]} : {ACTION[t["input"]]}{event}')
 lines+=['legend bottom','仅展示改变订单状态的转移；未画终结节点，取消/发货后仍可接收输入。','异常、无效顺序、重复操作和 Read 共 '+str(len(unchanged))+' 条保态转移见完整转移表。','从真实 Order 领域方法执行结果学习；没有模拟数据库或消息消费者。','endlegend']
 write('order-state-machine',lines)
 queries=[json.loads(x) for x in (dest/'queries.jsonl').read_text().splitlines()]
 novel_lines={x['line'] for x in json.loads((ROOT.parent/'ten-system-behavior/evidence/business-novelty.json').read_text())['eshop']['novel']}
 qi,q=max(((i,q) for i,q in enumerate(queries) if q['phase']=='validation' and i+1 in novel_lines),key=lambda pair:(len({x['status'] for x in pair[1]['steps']}),-len(pair[1]['steps'])))
 lines=['title eShop｜一次验证的操作记录','start']
 for step in q['steps']:
  if step['input']=='Read':continue
  lines.append(':'+ACTION[step['input']]+'\\n状态：'+LABEL[step['status']]+'\\n结果：'+(step['exception'] or '正常返回')+';')
 lines+=['stop','note right','独立验证 queries.jsonl 第 '+str(qi+1)+' 行，按实际动作与结果绘制。','本图是测试的执行顺序，不是业务规定的完整流程。','end note'];write('activity-business-trace',lines)
 events=json.loads((ROOT/'evidence/historical-events.json').read_text())
 result=json.loads((ROOT/'evidence/historical-result.json').read_text())
 if result['passed'] is not True:raise ValueError('Historical run did not pass')
 # End-to-end observer trace: never infer invisible service-service messages.
 lines=['title eShop 下单至 Paid｜历史实测 UML 序列图','actor "测试客户端" as Client','participant "Identity" as Identity','participant "Catalog" as Catalog','participant "Basket" as Basket','participant "Ordering" as Ordering','database "PostgreSQL\\n独立回查" as DB','note over Client,DB','历史运行 2026-11-09；按记录次序重放，非新整链实测。','内部 RabbitMQ 消息无逐条关联日志，因此不画成已观测交互。','end note']
 previous=None;skipped=[];refs=[]
 for i,e in enumerate(events):
  kind=e['kind']
  if kind=='http':
   u=urlsplit(e['url']);service={5223:'Identity',5222:'Catalog',5224:'Ordering'}[u.port]
   response=e.get('response');observed=[]
   if isinstance(response,list):observed=[x['status'] for x in response if isinstance(x,dict) and 'status' in x]
   signature=(e['method'],u.path,e['status'],tuple(observed))
   if signature==previous:skipped.append(i);continue
   if skipped:lines.append('note right of Client : 同结果轮询省略 '+str(len(skipped))+' 次，原始序号 '+','.join(map(str,skipped)));skipped=[]
   lines += [f'Client -> {service} : {e["method"]} {u.path} [记录 {i}]',f'{service} --> Client : HTTP {e["status"]}'+(' / '+','.join(observed) if observed else '')]
   previous=signature;refs.append(i)
  elif kind=='grpc':
   lines+=['Client -> Basket : 购物车操作/回读（合并记录） [记录 '+str(i)+']','Basket --> Client : 数量 '+str(e['quantity']),'note right of Basket : 本次复用前次失败尝试的购物车，不能据此新增一次写入箭头。'];refs.append(i);previous=None
  elif kind=='database_read':
   lines+=['Client -> DB : '+e.get('label','订单持久状态回查')+' [记录 '+str(i)+']','DB --> Client : 原始查询结果保留于 evidence'];refs.append(i);previous=None
  elif kind=='verified' and e.get('case')=='eshop_order_processors_sql_and_basket_clear':
   facts=e['facts'];lines+=['note over Client,DB','实测状态：'+' → '.join(facts['statuses_observed']),'最终 SQL = '+facts['final_status']+'；购物车为空。','支付由原版 PaymentProcessor 模拟，无真实扣款。','end note']
 write('checkout-sequence',lines)
 (ROOT/'diagrams/traceability.json').write_text(json.dumps({'state_changing_edges':changed,'unchanged_edges':unchanged,'sequence_source':'evidence/historical-events.json','sequence_event_indices':refs,'state_source':str((dest/'model.json').relative_to(ROOT)),'activity_validation_query_line':qi+1},indent=2))
 results=json.loads((dest/'result.json').read_text());novelty=json.loads((ROOT.parent/'ten-system-behavior/evidence/business-novelty.json').read_text())['eshop'];sections=[]
 sections.append('<h2>1. 订单状态机</h2><p>显示状态改变；完整 '+str(len(model['transitions']))+' 条转移在下方。没有把取消、发货误画成不能再接受输入的终结状态。</p><img src="diagrams/order-state-machine.svg">')
 sections.append('<details><summary>查看一次验证的操作记录（非业务流程图）</summary><img src="diagrams/activity-business-trace.svg"></details>')
 sections.append('<h2>2. 单次业务操作的活动图</h2><p>分支条件和返回结果来自真实执行记录。结束节点表示一次操作结束。</p>')
 for action in model['alphabet']:
  if action!='Read':sections.append('<details'+(' open' if action=='SetCancelledStatus' else '')+'><summary>'+ACTION[action]+'</summary><img src="diagrams/activity-'+action+'.svg"><a href="diagrams/activity-'+action+'.puml">PlantUML 源文件</a></details>')
 sections.append('<h2>3. 下单至支付的交互</h2><p>来自已保存的整链实测，SQL 箭头表示测试客户端独立回查。它不证明没有记录到的内部消息因果关系。</p><a href="diagrams/checkout-sequence.svg">打开完整序列图</a><div class="sequence"><img src="diagrams/checkout-sequence.svg"></div>')
 live=ROOT.parent/'ten-system-behavior/systems/eshop';run=live/(live/'LATEST').read_text().strip();live_result=json.loads((run/'result.json').read_text())
 if not live_result['passed'] or live_result['domain_model_sha256']!=json.loads((dest/'result.json').read_text())['model_sha256']:raise ValueError('New live evidence does not match frozen domain model')
 deliveries=len(json.loads((run/'message-correlations.json').read_text())['matched_deliveries'])
 sections.append('<h2>4. 新整链与消息关联</h2><p>独立环境执行取消、发货、库存拒绝、模拟支付失败四种新业务链，SQL 最终状态分别为 Cancelled、Shipped、Cancelled、Cancelled。按事件 UUID 关联了 '+str(deliveries)+' 次实际跨服务投递。下图是订单 2 的消息偏序的一种拓扑排列。</p><div class="sequence"><img src="../ten-system-behavior/systems/eshop/diagrams/live-sequence.svg"></div>')
 sections.append('<h2>全部学习转移</h2><table><tr><th>原状态</th><th>操作</th><th>新状态</th><th>响应与领域事件</th></tr>')
 for t in model['transitions']:
  values=[LABEL[states[t['from']]['status']],ACTION[t['input']],LABEL[states[t['to']]['status']],(t['output']['exception'] or '正常返回')+'；'+(', '.join(t['output']['events']) or '无事件')]
  sections.append('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in values)+'</tr>')
 sections.append('</table>')
 page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>eShop UML 业务行为模型</title><style>body{font:16px/1.7 -apple-system,"PingFang SC",sans-serif;color:#183048;background:#f4f7fa;margin:0}main{max-width:1150px;margin:0 auto;padding:32px}h1{font-size:32px}h2{margin-top:40px}img{display:block;max-width:100%;height:auto;margin:20px auto;background:white}details{padding:16px;background:white;border:1px solid #d6e0eb;margin:10px 0}summary{cursor:pointer;font-weight:600}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #d6e0eb;padding:10px;text-align:left;overflow-wrap:anywhere}.sequence{max-height:900px;overflow:auto;background:white}.note{padding:16px;background:#e8f1ff;border-left:4px solid #2457a7}a{color:#2457a7}</style><main><h1>eShop 订单业务行为模型</h1><p>提交、库存校验、支付、取消与发货。UML 2.x + PlantUML。</p><div class="note">本次新实测：未修改的 Order 领域源码，'''+str(results['states'])+' 个状态、'+str(results['transitions'])+' 条转移；冻结后 '+str(results['validation_sequences'])+' 条验证输入序列、'+str(results['validation_steps'])+''' 步通过；其中 '''+str(novelty['business_novel_sequences'])+' 条去掉读取后仍为新业务组合，覆盖 '+str(novelty['business_novel_covered_transitions'])+''' 条转移。<br>历史整链：下单、状态轮询、SQL 与购物车回查。<br><b>2026-11-17 补测：四条新整链通过，'''+str(deliveries)+''' 次消息投递有 UUID 关联。覆盖订单领域与所列整链；不代表整个 eShop 的所有功能。</b></div>'''+''.join(sections)+'<p><a href="README.md">范围与复现</a> · <a href="diagrams/order-state-machine.puml">状态机源文件</a> · <a href="diagrams/checkout-sequence.puml">序列图源文件</a></p></main></html>'
 (ROOT/'report.html').write_text(page)
 import sys
 sys.path.insert(0,str(ROOT.parent/'ten-system-behavior/tools'))
 from activity_views import generate
 generate('eshop')
 print('UML generated; frozen model unchanged:',results['model_sha256'])
if __name__=='__main__':main()
