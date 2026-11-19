"""Publish evidence-bounded status and business-first documentation."""
import json,html,hashlib
from conformance_summary import immich_summary
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAMES={'petclinic':'Petclinic','quarkus':'Quarkus Super Heroes','banking':'Online Banking','eshop':'eShop','otel':'OpenTelemetry Demo','aks-store':'AKS Store','onyx':'Onyx','weknora':'WeKnora','wrenai':'WrenAI','immich':'Immich'}
SCOPES={
'petclinic':('主人—宠物—就诊','当前选中主人/宠物的创建、修改、就诊、聚合读取及无效顺序。可创建多个真实对象，但没有任意切回历史对象的输入。','成熟 L* 学习原 HTTP 与数据库结果。250 条验证输入、2,458 步、144/144 转移覆盖沿用已有独立补测；其中 106 条去掉读取后仍为新业务组合，另 144 条为独立环境一致性覆盖。'),
'aks-store':('订单投递—处理状态—入库','提交经 RabbitMQ 进入 DocumentDB，再读取/设置状态 0、1、2、99；当前选中订单。','提交宏操作等待一条关联的新订单真实落库；保留 640 条 RabbitMQ 跟踪记录。状态 99 被原系统接受，未替它补校验。'),
'banking':('开户—转账—余额—事件','每个序列真实注册并新建两账户，初始 A=25、B=0；双向转账 25、自转账、余额读取。','开户是每次实验的真实前置过程；学习核心为两账户资金流转。余额不足与自转账实际响应保留；Cosmos 余额/转账单及 Redis 流独立回读。'),
'eshop':('下单—库存—支付—取消/发货','原 Order 领域方法学习，另有新数据库上的取消、发货、库存不足、模拟支付失败四条整链。','领域模型 250 条/4,263 步与四条服务链分别报告；18 次消息投递按 UUID 关联。支付是原模拟器，非真实扣款。'),
'otel':('加购—清空—结算—异步入账','一个随机新用户的固定商品购物车、反复清空/加购/结算；Valkey 和 PostgreSQL 独立回读。','数量公开抽象为 0/1/2+。结算宏操作等真实 accounting 落库；保留 userId 清空后不回填的真实差异。OTLP 序列箭头按 traceId/parentSpanId 连接。'),
'quarkus':('角色—场景—战斗—统计—叙述','真实创建并选中两角色，读取原场景，战斗落 MongoDB、Kafka 发布、统计消费、真实模型叙述。','战斗宏操作等待同战斗 ID 的 Kafka 消息、MongoDB 和累计胜场统计；两个原 WebSocket 订阅在实验前建立，排行榜最多十人，不要求所有新胜者入榜；叙述只验证人物和段落契约，不把文学质量打成成功分数。图像生成功能不在范围内。'),
'weknora':('知识库—解析—检索—问答—删除','每次新用户/知识库；上传随机事实文档、等待解析、真实向量检索、问答保存、删除，再上传。','上传宏操作等解析 completed；问答每次新会话。回答必须含该文档随机事实并保存到 messages。计数公开为 0/1/2+；未知操作组合不补边。'),
'onyx':('项目文件—索引—问答—关联—删除','新项目中上传文件并索引、回答项目事实、尝试删除有关联文件、解除关联、异步删除。','关联未解除时的删除拒绝也是实际输出。删除宏操作等待真实行消失；后台版本冲突和原系统重试保留。短文件可能直接注入上下文，不冒称每次问答都调用检索工具。'),
'wrenai':('数据源—语义模型—SQL—执行—线程','真实 PostgreSQL 三行订单与语义模型；固定已付款订单合计问题，生成 SQL、实际执行、独立核对、保存线程。','问题任务是内存状态，线程在 SQLite；验证业务操作组合，不评估任意自然语言问题的泛化。生成宏操作等终态，不声称覆盖所有异步中间态。复用有严格 schema 校验的历史 DeepSeek JSON 兼容层，并修复官方文档索引说明头解析；两项补丁均在运行副本，非未经修改的上游服务。'),
'immich':('上传去重—向量—相册—回收站—恢复','每次新用户/相册与带随机标记的合成图片；上传去重、真实 ML 向量、关联/解除相册、搜索、回收站/恢复、原图下载。','上传宏操作等待真实 smart_search 向量。合成红色图只验证推理链与原文件完整性，不代表通用视觉语义准确率。读取边的补测单独列为一致性验证，不增加新业务序列数量。')}
def main():
 inv=json.loads((ROOT/'inventory.json').read_text());visual={x['system']:x for x in json.loads((ROOT/'evidence/visual-check.json').read_text())['checks']} if (ROOT/'evidence/visual-check.json').exists() else {}
 novelty=json.loads((ROOT/'evidence/business-novelty.json').read_text())
 rows=[]
 for item in inv['systems']:
  key=item['system'];base=ROOT/'systems'/key;base.mkdir(exist_ok=True);title,scope,limits=SCOPES[key];item['business_scope']=scope
  result=None;dest=None;artifact='systems/'+key+'/report.html'
  if key=='petclinic':
   origin=ROOT.parent/'petclinic-behavior';dest=origin/(origin/'LATEST').read_text().strip();first=json.loads((dest/'result.json').read_text());second_dir=origin/(origin/'CONFORMANCE').read_text().strip();second=json.loads((second_dir/'result.json').read_text());validation=json.loads((dest/'validation.json').read_text());result={'states':first['states'],'transitions':first['transitions'],'validation_sequences':first['heldout_sequences']+second['sequences'],'validation_steps':first['heldout_steps']+second['steps'],'covered_transitions':second['covered_transitions'],'model_sha256':second['model_sha256']};passed=first['passed'] and second['mismatched_sequences']==0 and second['frozen_model_unchanged'] and validation['model_sha256']==second['model_sha256'] and json.loads((second_dir/'cleanup.json').read_text())['listening_ports_after_cleanup']==[]
  elif key=='eshop':
   origin=ROOT.parent/'eshop-uml-behavior';dest=origin/(origin/'LATEST').read_text().strip();result=json.loads((dest/'result.json').read_text());passed=(base/'LATEST').exists() and json.loads((base/(base/'LATEST').read_text().strip()/'result.json').read_text())['passed'];artifact='../eshop-uml-behavior/report.html'
  elif (base/'LATEST').exists():
   dest=base/(base/'LATEST').read_text().strip();raw=json.loads((dest/'result.json').read_text());passed=raw['passed'];result=raw['attempts'][-1] if 'attempts' in raw else raw
  else:passed=False
  cleanup_dir=(base/(base/'LATEST').read_text().strip()) if key=='eshop' and (base/'LATEST').exists() else dest
  if passed and key!='petclinic':
   cleanup_path=cleanup_dir/'cleanup.json'
   if not cleanup_path.exists():passed=False
   else:
    cleanup=json.loads(cleanup_path.read_text());passed=not cleanup['errors'] and not cleanup['running_owned_containers'] and all(x['closed'] for x in cleanup['ports'])
  rendered=visual.get(key)
  if key=='eshop':
   check=ROOT.parent/'eshop-uml-behavior/evidence/visual-check.json'
   rendered=json.loads(check.read_text()) if check.exists() else None
  has_views=bool(rendered and result and rendered.get('model_sha256')==result['model_sha256'] and rendered.get('svg_sha256') and all(Path(p).exists() and hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in rendered['svg_sha256'].items()))
  if key in novelty:
   nr=novelty[key];passed=passed and nr['business_novel_sequences']>0 and nr['model_sha256']==result['model_sha256']
   item['business_novel_validation']={k:v for k,v in nr.items() if k not in ['novel','other_conformance_sequences']}
  item.update(fresh_business_validation=passed,uml_activity_verified=has_views,uml_state_machine_verified=has_views,uml_sequence_verified=has_views,complete=bool(passed and has_views),artifact=artifact,stage='bounded_scope_verified' if passed and has_views else 'live_verified_views_pending' if passed else 'live_work_pending')
  item['next_required_work']='公开范围内已完成；范围外能力不据此推定' if item['complete'] else '继续完成本系统当前补测/图件验收'
  workflow_path=base/'workflow/audit.json'
  if workflow_path.exists():
   workflow=json.loads(workflow_path.read_text());item['whole_activity']={'artifact':'systems/'+key+'/workflow/viewer.html','model_sha256':workflow['model_sha256'],'business_view_states':workflow['business_view_states'],'business_view_transitions':workflow['business_view_transitions'],'business_pair_coverage':{k:v for k,v in workflow['business_pair_coverage'].items() if k!='not_seen_in_validation'},'internal_workflow_complete':False,'audit':str(workflow_path)}
   item['completion_scope']='previously validated frozen operation abstraction; not all internal workflow phases'
   item['next_required_work']=json.loads((ROOT/'content/workflow-guides.json').read_text())[key]['plan']
  if dest:item['accepted_evidence']=str(dest)
  if result:item['current_validation']=result
  desc='尚未达到全部验收条件。'
  if result:
   desc=f"学习状态 {result['states']}，转移 {result['transitions']}；验证输入序列 {result['validation_sequences']}，验证步数 {result['validation_steps']}，覆盖 {result['covered_transitions']} 条已知转移。"
  if key in novelty:
   nr=novelty[key];desc+=f" 去掉读取后仍为新业务组合的有 {nr['business_novel_sequences']} 条，覆盖 {nr['business_novel_covered_transitions']}/{nr['all_model_transitions']} 条转移；其他序列仅计一致性验证。"
  item['verified_coverage']=result['covered_transitions'] if result else 0
  if key=='immich' and result:
   supplement=immich_summary()
   if supplement:
    item['supplemental_conformance']=supplement;item['verified_coverage']=supplement['combined_covered_transitions']
    desc+=f" 另有 {supplement['sequences']} 条读取一致性补测、{supplement['steps']} 步，合并覆盖 {supplement['combined_covered_transitions']}/{supplement['total_transitions']} 条转移；新业务序列数量不变，模型哈希不变。"
   else:desc+=' 两条读取边等待一致性补测。'
  (base/'README.md').write_text(f'''# {title}：可观察业务行为模型

范围：{scope}

{limits}

当前结果：{desc} 完成状态以总 inventory.json 为准。

## 怎么读三张图

先看状态机中的实际业务字段，再看箭头操作和活动图的输出分支，最后用序列图追到具体 HTTP、数据库回读或有 ID 关联的消息。L* 节点表示可区分的输入输出行为；Moore RPNI 节点还包含上次输出，因此节点不是原系统内部枚举状态，也不是为凑流程手工起的状态名。读取可能改变 Moore 的输出节点而不修改业务实体。

活动图由学习转移分组生成，表示操作在已观测状态下的结果，不能冒充源码内部控制流重建。序列图展示实际验证过程；没有 parentSpanId、事件 UUID 或对象 ID 依据的内部交互不画。缺少边意味着未知，不意味着允许、禁止或默认成功。

整体业务活动见 workflow/viewer.html；它由完整冻结模型作只读投影和行为等价化简后生成，包含所有派生业务分支与循环。workflow/activity.uml 保存 UML 源模型。单次操作图是展开细节。流程缺口、不确定性关联与后续任务见总报告本系统页，不能将转移全覆盖解释为所有路径都验证过。

## 证据与复现

{('接受的证据目录：'+str(dest)) if dest else '尚未产生接受的本次模型。'}

当前模型与原始记录保留在 LATEST 所指目录（Petclinic/eShop 领域证据另在原输出目录）。queries.jsonl 保存动作、输出和对象标识；events.jsonl/http.jsonl 保存原始观察。结果文件给出冻结哈希、验证计划和覆盖。失败目录不删除，cleanup.json 记录关闭结果，数据库卷保留。

本次系统入口是 run.py（eShop 为 live.py；Petclinic 复用 ../../../petclinic-behavior 下既有入口）。共享工具在 ../../tools。请先按总 README 启动指定专用 VM；模型认证通过内存中转，不能把密钥写进脚本或文档。运行器只创建本次网络/新数据库。

默认 smoke：在总输出目录运行 `python -m unittest discover -s tests -v`；服务实测入口亦固化到各系统 tests/test_live_smoke.py，必须显式设置 RUN_LIVE_SMOKE=1。实际图形检查为 tests/check_diagrams.py。
''')
  rows.append(f'<tr><td><strong>{NAMES[key]}</strong><br>{html.escape(title)}</td><td>{html.escape(scope)}</td><td>{html.escape(desc)}</td><td>{"已验证" if item["complete"] else "进行中"}</td><td><a href="{artifact}">打开模型</a></td></tr>')
 (ROOT/'inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2)+'\n')
 n=sum(x['complete'] for x in inv['systems'])
 (ROOT/'overview.html').write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>十系统业务行为模型</title><style>body{font:16px/1.7 -apple-system,"PingFang SC",sans-serif;color:#183048;background:#f5f7fa;margin:0}main{max-width:1300px;padding:28px;margin:auto}table{border-collapse:collapse;width:100%;background:white}td,th{border:1px solid #d3dfe8;padding:14px;text-align:left;vertical-align:top}a{color:#2457a7}.table{overflow:auto}td:first-child{min-width:160px}</style><main><h1>十系统业务行为模型</h1><p>UML 2.x 活动图、状态机图与序列图。当前验收：'''+str(n)+''' / 10，完成仅针对下表公开的业务范围。</p><p>状态和转移来自 AALpy L* 或 Moore RPNI；图件由冻结模型、真实 HTTP/数据库和关联消息生成。未知边不补齐。新验证在冻结后执行，不用训练数据冒充。</p><p><a href="README.md">复现与阅读指南</a> · <a href="AUDIT.md">发现的问题、删改决策与边界</a> · <a href="inventory.json">机器可检查的验收清单</a></p><div class="table"><table><tr><th>系统与业务链</th><th>覆盖范围</th><th>验证证据</th><th>状态</th><th>交付</th></tr>'''+''.join(rows)+'</table></div></main></html>')
 from paged_report import main as build_pages
 build_pages()
 print('Published verified scopes',n,'/10')
if __name__=='__main__':main()
