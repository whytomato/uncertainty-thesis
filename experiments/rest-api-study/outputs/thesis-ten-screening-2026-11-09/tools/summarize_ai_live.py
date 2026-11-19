from pathlib import Path
import json,time,hashlib
O=Path(__file__).resolve().parents[1];s=json.loads((O/'selection.json').read_text());rows=[]
for selected in s['selected']:
 sid=selected['system'];runs=[];endpoints=set();cases=[]
 for result_path in sorted((O/'evidence'/sid).glob('*/test-*/result.json')):
  result=json.loads(result_path.read_text())
  if not result.get('passed'):continue
  events=json.loads((result_path.parent/'events.json').read_text());runs.append(str(result_path.relative_to(O)));cases.extend(result['cases']);endpoints.update((x['method'],x['url']) for x in events if x['kind']=='http')
 if not runs:continue
 pointer=json.loads((O/'evidence'/sid/'active-deployment.json').read_text());dp=O/pointer['evidence_dir'];deploy=json.loads((dp/'deployment-events.json').read_text());details=json.loads((dp/'runtime-details.json').read_text()) if (dp/'runtime-details.json').exists() else {}
 row={'system':sid,'accepted_runs':runs,'verified_cases':cases,'case_count':len(cases),'observed_unique_concrete_method_urls':len(endpoints),'observed_methods_urls':[{'method':m,'url':u} for m,u in sorted(endpoints)],'runtime_contract':next((e for e in reversed(deploy) if e['kind']=='runtime_contract'),None),'deployment':str((dp/'deployment-events.json').relative_to(O)),'details':str((dp/'runtime-details.json').relative_to(O)),'database':details.get('database'),'services':details.get('services'),'cleanup':next((e for e in reversed(deploy) if e['kind']=='cleanup'),None),'limits':[]}
 if sid=='onyx':row['limits']=['本轮验证文档项目问答、真实向量索引、鉴权失败、数据库故障与重启；未覆盖所有连接器、Craft/Kubernetes 或付费功能。','短项目文件直接作为上下文进入回答，tool_calls 为空；不能声称本轮验证了每次回答的向量搜索工具调用。','默认公开 API 文档关闭；736 个操作来自相同运行镜像应用工厂注册契约，不等于全部可访问或全部已测试。','单节点 OpenSearch 的文档索引有 1 个副本未分配，状态 yellow；主分片正常，非高可用验证。','ENABLE_CRAFT=false 时后台沙箱清理仍报无 Kubernetes 配置；保留日志，不计该可选功能通过。']
 if sid=='weknora':row['limits']=['本轮验证默认 PostgreSQL 向量检索、Redis 队列、持久化文件、gRPC PDF 解析和 DeepSeek 问答；未启用图谱、多模态与外部连接器。','未配置独立 rerank 模型，实际 API 返回 rerank.applied=false、outcome=no_model；纯向量命中另有验证。','PDF 解析服务恢复后，客户端曾继续返回连接错误，随后自动重试成功；该等待过程保留在实际轨迹。','gRPC 仅在隔离容器网络内部开放，使用官方默认无 TLS 配置；未做跨主机部署验收。']
 if sid=='wrenai':
  row['limits']=['实际自然语言生成 SQL，经 Ibis 查询 PostgreSQL，与独立 SQL 合计 200.75 一致；SQLite 线程与 Qdrant 768 维向量分别回读。','原版 json_schema 不兼容 DeepSeek；运行了显式适配补丁，仅转换结构化请求，并在本地按原 schema 校验。普通文本步骤不改。','推荐问题后台任务仍有 JSON 解析错误，未计入通过。','AI 重启后旧 task 返回 HTTP 200 + failed/not found；SQLite 线程仍保留，新任务重试成功。任务缓存不是持久化工作流。','allow_dry_plan_fallback 的全部降级分支尚未覆盖；本轮 SQL 通过实际执行和独立数据库结果校验。']
  selected['state_and_limits']='本轮核心 SQL 问答、数据库故障恢复、SQLite 线程与 AI 重启重试已实测通过；使用明示的 JSON Schema 兼容补丁。后台推荐问题仍失败，不能标成整个 AI 功能全部通过。'
 if sid=='petclinic':
  row['limits']=['本轮重新构建固定源码，真实 DeepSeek 工具写入外置文件 HSQLDB，并做 SQL 前后回读、模型鉴权故障与重启。','原版聊天控制器把模型异常转换成 HTTP 200 + unavailable 文本，已实际复现；不能仅用状态码计成功。','Vets 的向量数据来自原版预计算资源，本轮不将其计作新向量或兽医检索验收。Visits/Vets 的内存数据库与 Customers 持久化 HSQLDB 分开说明。']
  selected['state_and_limits']='本轮真实 DeepSeek 工具写入、直接 SQL 回读、鉴权失败无写入与恢复、Customers 重启保留记录通过。原版 AI 异常仍返回 HTTP 200 文本；预计算兽医向量未重新验收。'
 if sid=='quarkus':row['limits']=['真实角色写入 PostgreSQL，战斗落 MongoDB，Kafka Avro 事件与两个原版 WebSocket 统计通道回读；DeepSeek 叙述及服务停机恢复通过。','只订阅赢家统计会被无订阅者的团队统计通道连带取消；本轮按原版 UI 同时订阅两个通道。图片生成没有验收。','原有 fallback 在本轮配置中关闭；叙述必须包含本轮合成角色名且 MongoDB 战斗记录不变。']
 if sid=='aks-store':row['limits']=['原版八个角色、真实 DeepSeek 商品描述、RabbitMQ 消费、DocumentDB 订单状态与重启回读通过。商品目录仍是原版内存状态。','DocumentDB 内置 sampledb 初始化脚本重启时重复插入导致退出；使用镜像原生 --skip-init-data 后，在同一数据卷恢复原订单并再次重启通过。','图片生成未验收。首次商品描述测试误要求包含商品名，与原版提示词禁止商品名的约束冲突，已修正测试并保留失败记录。']
 if sid=='otel':row['limits']=['Agent 从固定源码构建，VCR 明确关闭，真实 DeepSeek 调用原版购物车工具；Valkey 前后状态与结账 PostgreSQL 回读。','修正 get_cart 的 user_id 参数为真实 API 的 sessionId，并补 currencyCode；同一失败购物车回读通过。','实际复现工具超时返回失败后，底层请求在服务恢复后延迟写入。无重试也从 2 增至 3；重试安全未通过。缺陷复现不能计为正常业务通过。','原店铺镜像与统计源码 SHA 不一致，不能将其规模与运行版本等同。支付仍为原版模拟支付。','旧配置 Kafka 限制 620 MiB，checkout/shipping/currency 各 20 MiB，本轮均出现 OOM。最终分别调整到 2 GiB 与 256 MiB，并限制管理 JVM 后重测。Topic offsets 只证明活动，不单独证明某条消息相关性。']
 if sid=='eshop':row['limits']=['本轮验证原版 OAuth、gRPC 购物车、REST 下单、RabbitMQ 异步处理及 PostgreSQL 最终状态；PaymentProcessor 是原版模拟支付。','真实 all-minilm 384 维嵌入必须落库并按语义查询回读；模型返回和健康状态不能替代向量状态检查。','种子数据最大 ID=101，但自增序列 last_value=1，新增接口实际主键冲突；仅推进序列，不改删原行。源码种子初始化补丁供后续构建，当前进程通过记录的 SQL 修复恢复。','聊天 smoke 直接调用原版 ChatState/CatalogService/BasketState，后端为真实服务；没有将组件测试写成浏览器 UI 验收。']
 if sid=='banking':row['limits']=['本轮实际 JWT、Cosmos 账户余额/转账单、Redis Streams、自转账拒绝与账户服务故障恢复。','原版 Foundry worker/copilot 需要 Azure 项目与授权身份，DeepSeek API key 不能替代。风险接口缺模型返回 503，不能默认零风险。']
 row['real_deepseek_executed']=any(json.loads((O/p).read_text()).get('real_deepseek') for p in runs)
 row['defect_reproduction_cases']=[c for c in cases if c.startswith('observed_')]
 row['positive_or_recovery_case_count']=len(cases)-len(row['defect_reproduction_cases'])
 rows.append(row);selected['fresh_ai_runtime']=row;selected['runtime_status']='scoped_live_business_evidence'
 if sid in ['quarkus','aks-store','otel','banking','eshop']:selected['state_and_limits']='；'.join(row['limits'])

 if sid=='onyx':selected['state_and_limits']='本轮已验证项目、文档索引、带引用回答及消息持久化、模型鉴权失败、数据库故障与重启。未覆盖全部连接器、租户权限和 Craft。短项目文件直接进入上下文，不能声称调用了搜索工具。'
 if sid=='weknora':selected['state_and_limits']='本轮已验证知识库、文本/PDF 解析、真实 768 维向量检索、问答持久化、数据库故障恢复和解析服务重试。独立 rerank、图谱、多模态与跨租户权限仍未覆盖。'
(O/'evidence/ai-live-summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(O/'selection.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
progress=json.loads((O/'scope-and-progress.json').read_text());passed={r['system'] for r in rows};progress['fresh_ai_business_pass_systems']=sorted(r['system'] for r in rows if r['real_deepseek_executed']);progress['fresh_business_pass_systems']=sorted(passed|{'immich'});progress['all_ten_scoped_business_executed']=len(passed|{'immich'})==10;progress['fresh_real_embedding_systems']=['immich','onyx','weknora','wrenai','eshop'];progress['new_systems_not_executed']=[x for x in ['onyx','weknora','wrenai'] if x not in passed];progress['updated']=time.time();progress['status']='十套均已执行限定核心业务场景；可选云依赖、全部接口和故障分支没有全部验收。缺陷复现另列，不能并入正常通过数量。';(O/'scope-and-progress.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2));print([(x['system'],x['case_count']) for x in rows])
