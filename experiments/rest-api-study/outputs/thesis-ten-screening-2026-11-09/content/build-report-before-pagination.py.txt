from pathlib import Path
import json,hashlib,shutil,html,re,time,collections
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];OLD=ROOT/'outputs/services-behavior-2026-11-04'
def h(x):return html.escape(str(x))
def j(x):return json.dumps(x,ensure_ascii=False,indent=2)
def link(path,label=None):return '<a href="'+h(path)+'">'+h(label or path)+'</a>'
def pre(x):return '<pre>'+h(j(x))+'</pre>'
def table(head,rows):return '<div class="table"><table><thead><tr>'+''.join('<th>'+h(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def copy_old(rel):
 src=OLD/rel;dest=O/'historical-evidence'/rel
 if src.is_file():
  dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest);return 'historical-evidence/'+rel
 return str(src)
selection=json.loads((O/'selection.json').read_text());selected=selection['selected'];metrics={r['system']:r for r in json.loads((O/'evidence/repository-measurements.json').read_text())['repositories']};oldscope=json.loads((OLD/'scope-and-progress.json').read_text());scope={r['id']:r for r in oldscope['systems']};figures=json.loads((O/'evidence/figure-index.json').read_text());maps=json.loads((OLD/'evidence/model-correspondence/behavior-evidence-map.json').read_text())['models'];maps=[m for m in maps if m['system'] in {s['system'] for s in selected}];copied=[]
for m in maps:
 for key in ['source','model','model_json']:
  if m.get(key):copy_old(m[key])
 for side in m.get('support',[]):
  if side.get('source'):copy_old(side['source'])
 for test in m.get('tests',[]):
  if test.get('file'):copy_old(test['file'])
(O/'evidence/selected-historical-correspondence.json').write_text(j(maps))
for rel in ['evidence/technical-data/deployment-fields.json','evidence/technical-data/host-config.json','evidence/technical-data/cosmos-partitions.json','evidence/technical-data/offline-readback.json']:
 copy_old(rel)
# Source inventories keep all candidates and contracts separate, including full file, line and hash provenance.
for s in selected:
 r=metrics[s['system']];dest=O/'evidence/interfaces'/ (s['system']+'.json');dest.parent.mkdir(exist_ok=True)
 dest.write_text(j({k:r[k] for k in ['system','commit','source_path','declaration_candidates','contract_entries','rpc_unique_methods','graphql_candidates','compose_manifests']}))
blocks=[]
blocks.append('''<header><p class="eyebrow">REST / AI · 研究样本复核 · 2026-11-09</p><h1>十套研究样本：取舍、规模与实测证据</h1><p>老师您好，本轮在确定十套样本后，按系统顺序补做了真实业务、模型调用、数据库前后状态和失败恢复实验。Onyx、WeKnora、WrenAI 已从源码核实推进到实际运行；原有系统也补充了可使用 DeepSeek 的业务链。报告保留每次失败、修复和重测记录，并把行为模型与接口、状态回读及测试文件逐项对应。</p><p class="note">十套名单已经选定，完整依赖验收仍未完成。这里不把“源码已核实”“历史业务场景通过”和“本轮完整跑通”混写。</p></header>''')
blocks.append('<nav>'+''.join(link('#'+s['system'],s['name']) for s in selected)+'</nav>')
overview=json.loads((O/'evidence/final-overview.json').read_text()) if (O/'evidence/final-overview.json').exists() else None
if overview:blocks.append('<section><h2>本轮完成情况</h2><p>'+h(overview['summary'])+'</p>'+table(['样本','完整测试中已验证场景','DeepSeek 实际调用'],[[h(r['system']),str(r['cases']),'有' if r['deepseek'] else '无；见原协议/模型边界'] for r in overview['systems']])+'<p>'+h(overview['model_scope'])+'</p><details><summary>关键发现与未完成边界</summary>'+pre(overview['findings'])+'</details></section>')
blocks.append('''<section><h2>选择依据</h2><p>论文目标仍是从源码、配置和真实运行记录中识别接口、动作、状态与依赖，分析不确定性怎样影响后续业务，再以 SysML v2 表达。缺少运行证据的分支、事务和概率不能靠人工补齐。</p><p>我优先选择有独立业务服务、跨服务状态变化、持久化、失败传播与恢复路径的系统；同时检查 AI 输出是否进入实际业务。代码量和 star 只作背景。分布式 AI 应用、主应用加 worker、业务微服务分别标注，不按容器个数认定微服务。</p><p>Petclinic 保留为小规模对照：Visits 的数据库写入和 Gateway 聚合能形成可核验的边界。Travel 虽有真实 Agent→MCP→REST，但预订状态只有内存 Map，因此移出正式十套。两者的差别来自业务状态，不来自 star 大小。</p></section>''')
tr=[]
for s in selected:
 c=s['counts'];i=s['interfaces'];tr.append([link('#'+s['system'],s['name']),h('原六套' if s['original'] else '新增'),f"{s['stars']['stars']:,}",f"{c.get('non_test_source',0):,}",f"{c.get('test',0):,}",str(i['source_declaration_candidates']),str(i['openapi_distinct_method_paths_across_files']) if i['openapi_file_entries'] else '未检出契约',str(i['rpc_distinct_package_service_methods']),str(i['graphql_declaration_candidates'])])
blocks.append('<section><h2>固定源码统计</h2>'+table(['样本','来源','Star','实现非空行','测试非空行','HTTP 声明候选','OpenAPI 方法/路径去重','gRPC 方法','GraphQL 候选'],tr)+'''<p>Star 来自官方 GitHub API，采集时间逐项目列出。实现行含注释、前端与后端，不含测试、翻译、迁移、工具、生成物和第三方文件；它不是可执行语句数。分项与逐文件 SHA256 见统计文件。</p><p>接口列不能相加：源码声明可能包含客户端、动态路由和条件注册；OpenAPI 跨文件去重也可能合并不同服务的同名路径。gRPC 按 package/service/method 去重，GraphQL 是声明候选。没有契约不等于没有接口，以上均不是运行路由总数或覆盖率。</p><p>本轮修复了 Java/Kotlin 包名 sample 被误排除、前端 static/scripts 被误作工具、重复 proto 声明被重复计数的问题；相应回归固化在 tests/。因此与旧报告的计数变化不能解释为仓库代码增减。</p>'''+link('evidence/repository-measurements.json','20 个仓库逐文件与接口统计（含 SHA256）')+'</section>')
contracts=json.loads((O/'evidence/runtime-contract-inventory.json').read_text())
blocks.append('<section><h2>本轮取得的运行契约</h2>'+table(['样本','契约文件','方法 / 路径条目'],[[h(c['system']),link(c['artifact']),str(c['operation_count'])] for c in contracts])+'<p>这些数量按契约文件分别统计，不能相加当覆盖率。Onyx 来自同镜像应用工厂导出；其他来自运行服务。条件路由、鉴权和付费能力仍需逐接口测试。实际调用以逐场景请求和最终状态为准。</p>'+link('evidence/runtime-contract-inventory.json','具体方法、路径和契约哈希')+'</section>')
blocks.append('<section><h2>原十套中移出的四套</h2>'+table(['系统','实现非空行','取舍'],[[h(s['system']),str(s['source_nonblank_lines']),h(s['decision'])] for s in selection['excluded_originals']])+'<p>上述源码和历史运行证据均保留。淘汰是针对这组正式样本的研究收益，不是断言这些项目没有学习或测试价值。</p></section>')
for s in selected:
 sid=s['system'];r=metrics[sid];models=[m for m in maps if m['system']==sid];figs=[f for f in figures if f['system']==sid]
 blocks.append('<section id="'+sid+'"><p class="eyebrow">'+h(s['identity'])+'</p><h2>'+h(s['name'])+'</h2><p>'+h(s['decision'])+'</p>')
 blocks.append(table(['项目','核实内容'],[['架构',h(s['architecture'])],['服务边界',h(s['services'])],['数据库与中间件',h(s['database_middleware'])],['状态、AI 与限制',h(s['state_and_limits'])],['固定源码',link(s['source']['source_url'],s['source']['repo'])+'<br>'+h(s['source']['version'])+'<br><code>'+h(s['source']['commit'])+'</code>'],['Star',link(s['stars']['api_url'],str(s['stars']['stars']))+' · '+h(s['stars']['collected_at_utc'])],['本机源码',link(s['source']['source_path'])],['接口与依赖清单',link('evidence/interfaces/'+sid+'.json')],['本报告历史模型内的 HTTP 观测',h(str(s['interfaces'].get('historical_model_http_records',0))+' 条记录；'+str(s['interfaces'].get('historical_model_unique_method_endpoints',0))+' 个具体方法+URL。动态 ID 未归并；不是接口覆盖率。')]]))
 blocks.append('<details><summary>实现代码分项与主要目录</summary>'+pre({'implementation_split':s['implementation_split'],'categories':s['counts'],'top_directories':s['top_implementation_directories']})+'</details>')
 if s['source_fact_files']:blocks.append('<p>源码证据：'+' · '.join(link(f['url'],f['file']) for f in s['source_fact_files'])+'</p>')
 if sid in scope:
  old=scope[sid];blocks.append('<h3>历史实测范围</h3><p>'+h(old['proof'])+'</p><p class="note">'+h(old['limits'])+'</p>')
 else:blocks.append('<p class="note">新选样本：下文若无本轮运行记录，只完成了源码与部署配置核实。没有实际轨迹时不生成 behavior 模型，也不绘制假定的成功流程。</p>')
 if s.get('fresh_ai_runtime'):
  ar=s['fresh_ai_runtime'];blocks.append('<h3>本轮 AI 与业务实测</h3>'+table(['项目','本轮结果'],[['已验证观察数（含明确标注的缺陷复现）',str(ar['case_count'])],['具体方法+URL 数',str(ar['observed_unique_concrete_method_urls'])+'（含动态 ID，不是覆盖率）'],['已验证用例','<br>'.join(h(c) for c in ar['verified_cases'])],['边界与发现','<br>'.join(h(c) for c in ar['limits'])]])+'<details><summary>运行、接口与数据库完整数据</summary>'+pre(ar)+'</details><p>'+link(ar['details'],'实际数据库、表结构与容器明细')+'</p>')
 if s.get('fresh_ai_runtime') and s['fresh_ai_runtime'].get('services'):
  services=s['fresh_ai_runtime']['services'];blocks.append('<details><summary>实测服务、镜像、架构、端口与内存</summary>'+table(['运行角色','镜像 ID','架构','绑定端口','容器内存上限（字节）'],[[h(x['role']),h(x.get('image_id','')),h(x.get('architecture','')),pre(x.get('ports',{})),h(str(x.get('memory_limit',0))) ] for x in services])+'</details>')
 if sid=='immich' and (O/'evidence/immich-findings.json').exists():blocks.append('<h3>失败尝试如何归因</h3>'+pre(json.loads((O/'evidence/immich-findings.json').read_text())))
 if sid=='immich' and (O/'evidence/image-source-identity.json').exists():blocks.append('<details><summary>本轮镜像、摘要、架构与源码版本对应</summary>'+pre(json.loads((O/'evidence/image-source-identity.json').read_text()))+'</details>')
 if (O/'evidence'/sid/'active-deployment.json').exists():
  deployment=json.loads((O/'evidence'/sid/'active-deployment.json').read_text());dp=O/deployment['evidence_dir'];blocks.append('<h3>本轮实际环境与版本</h3>'+pre(deployment)+'<p>'+link(str((dp/'deployment-events.json').relative_to(O)),'镜像摘要、配置与启动记录')+'</p>')
 if (O/'evidence'/sid/'active-deployment.json').exists():
  for extra in ['application-runtime-details.json','native-runtime-artifacts.json','deepseek-json-schema-compat.patch','agent-cart-parameter.patch','catalog-seed-sequence.patch','native-resources.json','findings.json','source-change-scope.json']:
   if (dp/extra).exists():blocks.append('<p>'+link(str((dp/extra).relative_to(O)),extra)+'</p>')
 if (O/'evidence'/sid/'active-deployment.json').exists() and (dp/'application-runtime-details.json').exists():blocks.append('<details><summary>本轮数据库版本、容量、表与中间件实际读数</summary>'+pre(json.loads((dp/'application-runtime-details.json').read_text()))+'</details>')
 if sid=='wrenai':blocks.append('<p>WrenAI 的 <code>_ask_results</code> 是 TTLCache；<code>allow_dry_plan_fallback</code> 默认开启。它们是已定位的源码行为，尚不能直接定性为 bug。本轮已验证：AI 服务重启后旧任务返回 failed/not found，SQLite 线程仍在，新任务可重试成功。SQL 降级的全部分支仍未覆盖；本轮正例必须通过实际 SQL 执行和独立数据库结果比对。</p>')
 if models:
  blocks.append('<h3>行为图与接口、状态、证据对应</h3><p>箭头仅表示测试客户端记录的先后顺序，不代表服务内部调用。数据库/消息旁证独立列出；无前快照、无时间戳、记录可变引用等原始限制全部保留。历史测试文件当前哈希不当作当年运行哈希。</p>')
  for m in models:
   if not m.get('steps'):
    blocks.append('<details><summary>'+h(m['case'])+'（无可绘制 HTTP 序列）</summary>'+pre(m)+'</details>');continue
   fm=[f for f in figs if f['case']==m['case']];blocks.append('<details class="case"><summary>'+h(m['case'])+' · '+str(len(m['steps']))+' 个 HTTP 观测</summary>')
   for f in fm:blocks.append('<p>'+link(f['html'],'打开完整行为图')+'</p><iframe loading="lazy" title="'+h(f['case'])+'" src="'+h(f['html'])+'"></iframe>')
   blocks.append(table(['序号/证据位置','实际请求','状态码','请求状态 → 响应状态'],[[h(st['id'])+'<br>'+link('historical-evidence/'+st['source'],st['pointer']),h(st['method']+' '+st['endpoint']),str(st['status']),pre({'request':st['request_states'],'response':st['response_states']})] for st in m['steps']]))
   blocks.append('<p>'+h(m.get('database_before_state',''))+'</p>')
   if m.get('warnings'):blocks.append('<p class="note">'+h('；'.join(m['warnings']))+'</p>')
   supports=m.get('support',[])
   blocks.append(table(['旁证类型','证据与位置','关联方式','实际状态'],[[h(x['kind']),link('historical-evidence/'+x['source'],x['source'])+'<br>'+h(x['pointer']),h(x.get('linkage',''))+'<br>'+h(x.get('position','')),pre(x.get('states',[]))] for x in supports]))
   blocks.append('<p>模型：'+link('historical-evidence/'+m['model'],'SysML v2')+' · '+link('historical-evidence/'+m['model_json'],'模型 JSON')+' · '+link('historical-evidence/'+m['source'],'原始观测')+'</p>')
   for t in m.get('tests',[]):blocks.append('<details><summary>'+link('historical-evidence/'+t['file'],t['file'])+'：断言对应</summary>'+pre(t['assertions'])+'</details>')
   blocks.append('</details>')
 # New actual runs are included regardless of success. Failure is never hidden by a later retry.
 runs=sorted((O/'evidence'/sid).rglob('events.json')) if (O/'evidence'/sid).exists() else []
 if runs:
  blocks.append('<h3>本轮实际执行</h3>')
  for ep in runs:
   events=json.loads(ep.read_text());res=ep.parent/'result.json';failure=ep.parent/'failure.txt';status=json.loads(res.read_text()) if res.exists() else {'passed':False,'reason':'未完成验收；查看执行记录/失败日志'}
   blocks.append('<details open><summary>'+h(ep.parent.name)+'</summary>'+pre(status)+'<p>'+link(str(ep.relative_to(O)),'原始事件')+'</p>')
   state=[e for e in events if e.get('kind') in ['verified','database_read','state_snapshot','fault_injection','recovery','restart','not_verified','transport_error']]
   blocks.append('<details><summary>数据库前后状态、失败与恢复记录</summary>'+pre(state)+'</details>')
   detail=ep.parent/'final-database-details.json'
   if detail.exists():
    dd=json.loads(detail.read_text());blocks.append('<h4>收尾前独立数据库只读回查</h4>'+pre(dd['queries'])+'<p>'+link(str(detail.relative_to(O)),'数据库、扩展、schema 与部署详情')+'</p>')
   if failure.exists():blocks.append(pre(failure.read_text()[-7000:]))
   blocks.append('</details>')
 livefile=O/'evidence/live-model-correspondence.json'
 if livefile.exists():
  live=[x for x in json.loads(livefile.read_text()) if x['system']==sid]
  for model in live:
   blocks.append('<details class="case"><summary>本轮 behavior：'+h(model['case'])+'</summary>'+('<p class="note">该模型来自已完成的缺陷断言，所在整次测试随后失败；不计整次运行通过。</p>' if model.get('source_run_passed') is False else ''))
   if model['source'].endswith('events.normalized.json'):blocks.append('<p>该记录仅按实测结束时间减开始时间补充 duration 字段，原请求/响应不变：'+link(str(Path(model['source']).parent/'normalization.json'),'规范化清单与原始哈希')+'</p>')
   for figure in [f for f in figures if f['system']==sid and f['case']==model['case']]:
    blocks.append('<p>'+link(figure['html'],'打开完整行为图')+'</p><iframe loading="lazy" title="'+h(model['case'])+'" src="'+h(figure['html'])+'"></iframe>')
   blocks.append(table(['HTTP 请求','响应码','原始事件位置'],[[h(st['method']+' '+st['endpoint']),str(st['status']),link(model['source'],st['evidence_pointer'])] for st in model['steps']]))
   blocks.append('<p>'+link(model['sysml'],'SysML 模型')+' · '+link(model['model'],'模型 JSON')+' · '+link(model['test'],'实际测试代码')+'</p><p>执行时测试 SHA256：<code>'+h(model['test_sha256_at_run'])+'</code></p>'+pre({'verification_pointer':model['verification_pointer'],'database_evidence_scope':model.get('database_evidence_scope','见原始旁证'),'facts':model['facts'],'database_fault_recovery':model['side_evidence']})+'</details>')
 blocks.append('</section>')
blocks.append('<section><h2>尚未完成的验收</h2>'+pre(json.loads((O/'scope-and-progress.json').read_text()))+'<p>Banking 原版 Foundry worker/copilot 仍缺项目、模型部署与授权身份；通用聊天模型不能代替该验收。Quarkus/AKS 图片服务、OTel 原生 Agent 已有真实调用证据，但店铺源码/镜像一致性和超时后写入语义仍有缺口。新增系统的实际通过项见本轮运行记录；未完成项以 scope-and-progress.json 为准。</p><p>本轮数据库前后状态与恢复实验见各套对应表。十套限定核心业务均已有本轮证据；这不等于所有可选功能、全部接口或所有失败分支通过。</p></section>')
clock=O/'evidence/immich-clock-finding/finding.json'
if clock.exists():
 blocks.append('<section><h2>本轮定位的运行阻碍：数据库迁移与时钟回拨</h2>'+pre(json.loads(clock.read_text()))+'<p>'+link('evidence/immich-clock-finding/host-clock-events.json','Lima 同秒校时日志')+' · '+link('evidence/immich/20261109-165307-d3f782/migration-order-readback.json','失败数据库迁移表只读快照')+' · '+link('evidence/immich-clock-finding/remediation.json','校时参数前后与实际采样')+'</p><p>官方 Lima 2.2.1 实现每 10 秒同步 guest 时钟，见 '+link('https://github.com/lima-vm/lima/blob/v2.2.1/pkg/hostagent/timesync.go','官方源码')+'。本轮修正专用实验环境，不设置 DB_SKIP_MIGRATIONS、不启用无序迁移、不修改已有迁移时间戳。</p></section>')
cleanup=O/'evidence/final-cleanup.json'
blocks.append('<section><h2>环境与复现</h2><p>原系统的历史环境明细：<a href="historical-evidence/evidence/technical-data/deployment-fields.json">部署、镜像和依赖字段</a> · <a href="historical-evidence/evidence/technical-data/host-config.json">主机配置</a> · <a href="historical-evidence/evidence/technical-data/cosmos-partitions.json">Cosmos 容器与分区键</a> · <a href="historical-evidence/evidence/technical-data/offline-readback.json">历史数据库/中间件回读</a>。这些是归档记录，不是本轮重新上线状态。</p><p>本轮对 WrenAI 增加了显式 DeepSeek JSON Schema 兼容补丁，并修正 OTel Agent 读取购物车的真实接口参数、eShop 种子数据的自增序列初始化，补丁和原始失败证据均保留；没有 PR、commit 或 push。其余新增改动主要是实验脚本、统计、smoke 用例、证据生成和环境配置。</p><p>本轮按系统顺序切换 real-business-lab、travel-atlas 和 services-lab 专用 VM。旧研究容器的自动重启配置已单独检查并关闭，避免 VM 启动时同时拉起多套系统。原始证据、源码和命名数据卷保留；实验容器和 VM 收尾后关闭。默认不为查看历史报告启动服务。</p>'+ (pre(json.loads(cleanup.read_text())) if cleanup.exists() else '<p>本轮运行尚在执行，最终清理记录尚未生成。</p>')+'<p>'+link('RUNBOOK.txt','复现说明')+' · '+link('selection.json','十套名单与决策数据')+' · '+link('evidence/selected-historical-correspondence.json','逐模型完整对应表')+' · '+link('evidence/figure-receipts.json','全部观测图的校验收据')+'</p><p>图件通过 Archify 的确定性结构与排版检查；未进行浏览器视觉验收。</p></section>')
css='''body{margin:0;background:#f4f2ed;color:#25312e;font:16px/1.75 system-ui,-apple-system,"PingFang SC",sans-serif}main{max-width:1240px;margin:auto;padding:48px 30px}header{border-top:7px solid #286551;padding:24px 0 32px}h1{font-size:36px;line-height:1.3}h2{font-size:26px;margin-top:8px}h3{font-size:19px}section{background:white;border:1px solid #dce2dc;padding:28px;margin:24px 0;border-radius:8px}.eyebrow{color:#286551;font-weight:650;font-size:13px;letter-spacing:.08em}.note{background:#fff7df;border-left:4px solid #b28a30;padding:12px 16px}nav{display:flex;flex-wrap:wrap;gap:10px 22px}a{color:#23634f;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:left;vertical-align:top;border-bottom:1px solid #dbe3df;padding:12px}th{background:#eaf0eb;white-space:nowrap}.table{overflow:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f3;padding:12px;font:12px/1.6 ui-monospace,monospace;max-height:420px;overflow:auto}code{overflow-wrap:anywhere}details{border-top:1px solid #ddd;padding:12px 0}summary{cursor:pointer;font-weight:600}.case{margin:12px 0}iframe{width:100%;height:510px;border:1px solid #dce2dc;background:white}footer{color:#6d7772;font-size:13px}@media print{main{padding:0}section{break-inside:avoid}iframe{height:360px}}'''
(O/'report.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>十套研究样本筛选与证据复核</title><style>'+css+'</style><main>'+''.join(blocks)+'<footer>生成时间：'+h(time.strftime('%Y-%m-%d %H:%M:%S %Z'))+'。每条通过结论只适用于其证据记录的版本和路径。</footer></main></html>')
print('report generated; historical models',len(maps),'figures',len(figures))
