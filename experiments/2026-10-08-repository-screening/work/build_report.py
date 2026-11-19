from pathlib import Path
import html
import json
import subprocess
import zipfile
from report_summary import render_summary

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs'
snapshots = json.loads((ROOT / 'work/evidence/repository-snapshots.json').read_text())
by_name = {x['local_name']: x for x in snapshots}
broader = json.loads((ROOT/'work/evidence/broader-candidates.json').read_text())

def evidence(repo, file, needle, claim, count=8, revision=None):
    if revision:
        lines = subprocess.check_output(['git', '-C', str(ROOT/'work/repos'/repo), 'show', f'{revision}:{file}'], text=True).splitlines()
    else:
        lines = (ROOT / 'work/repos' / repo / file).read_text().splitlines()
    start = next(i + 1 for i, line in enumerate(lines) if needle in line)
    end = min(len(lines), start + count - 1)
    meta = by_name[repo]
    return dict(file=file, start=start, end=end, claim=claim, revision=revision or meta['sha'],
                url=f"{meta['url'].removesuffix('.git')}/blob/{revision or meta['sha']}/{file}#L{start}-L{end}")

P = 'spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/'
E = 'order-service/order-service-sagas/src/main/java/io/eventuate/examples/tram/sagas/customersandorders/orders/sagas/'
candidates = [
 dict(id='uncermaster',repo='uncermaster-example',name='Zhang Man 论文配套电商（UncerMaster running example）',priority='指定参照：论文电商',domain='结算、支付、风控、订单确认、物流',protocol='REST 入口＋gRPC＋Kafka；共享 PostgreSQL',license='固定提交未发现 LICENSE 文件；公开可读不等于已确认再分发许可',
      reason='论文第 5 节脚注 10 直接链接该仓库，已建立论文与源码对应关系。它与本地 healthcare 共同作为后续选库参照。',
      uncertainty='汇率刷新／缓存／fallback 改变相同购物篮的报价；订单确认先保存再调用发货，存在部分执行与重试边界；物流记录可能缺少 trackingId；历史特征变化影响风控阈值决策。',
      boundary='UncerMaster 是论文提出的框架，仓库只实现简化电商示例。外部欺诈信号由用户固定种子生成；ensemble 也以固定种子构造，不能声称相同全部输入下逐次随机。论文中的概率示例是 hypothetical，不是本次测量结果。',
      validation='7 个 smoke 通过：原汇率服务 3 个 HTTP 边界、固定欺诈信号重复；原订单确认服务 3 个 H2 JPA＋真实 loopback gRPC 对照。RPC 失败留下 CREATED 记录；端点恢复后重放不再发起 RPC。未部署 Kafka／PostgreSQL；测试生成器和 gRPC 运行库改用 1.76 以适配本机，原业务源码与 proto 不变。',
      next='组件持久化与 RPC 重放已验证；进一步核对真实 Kafka 的重投递行为。healthcare 工具到 GP 提示词的传播差分已完成。',
      evidence=[evidence('uncermaster-example','README.md','framework itself','示例与尚未实现的框架的边界',4), evidence('uncermaster-example','ecommerce/checkout-service/src/main/kotlin/com/example/ecommerce/checkout/ExchangeRateService.kt','return try','实时汇率失败后固定 fallback，缺少币种时返回 1',10),evidence('uncermaster-example','ecommerce/order-confirmation-service/src/main/kotlin/com/example/ecommerce/orderconfirmation/OrderConfirmationService.kt','if (repository.existsByOrderId','先存在性检查再写确认；RPC 在写入之后',50),evidence('uncermaster-example','ecommerce/shipping-service/src/main/kotlin/com/example/ecommerce/shipping/ShippingGrpcService.kt','val dispatchResult','dispatch status 未用于响应；trackingId 可为空',24),evidence('uncermaster-example','ecommerce/fraud-service/src/main/kotlin/com/example/ecommerce/fraud/ExternalFraudClient.kt','val random','固定用户种子使同输入信号可重复',3),evidence('uncermaster-example','ecommerce/fraud-service/src/main/kotlin/com/example/ecommerce/fraud/FraudScoringEngine.kt','baseSeed =','固定 ensemble 种子和手设权重；不代表训练或校准证据',10)]),
 dict(id='trainticket',repo='train-ticket-fault-replicate',name='Train Ticket 工业故障复现材料',priority='扩展：事件顺序与资料冲突',domain='车票预订、付款、取消与退款',protocol='HTTP REST、多服务异步任务、独立状态读写',license='主分支及 F1 根目录未发现项目 LICENSE；第三方 node_modules 许可不能代替项目许可',
      reason='有作者维护的故障说明、故障分支、触发测试和归档执行轨迹，可补充论文电商的部分执行案例。优先研究 F1 取消与退款的顺序；不是把 22 个故障都当成不确定性样本。',
      uncertainty='两个异步任务分别写取消与取消中状态，完成顺序影响最终业务状态；文档声称随机延迟，但 F1 分支的延迟条件恒成立，可检验提取器能否处理资料冲突。',
      boundary='主分支是材料集合；F1 必须单独固定到 4d660725abdc138eba1e94ea81c45d91baaa04a6。nextDouble()<1.0 总为真，8 秒延迟是注入设置，不是经验分布。历史技术栈与未核实项目许可限制正式数据集采用；未运行本系统。',
      validation='源码核查及作者归档数据分析：30 份 cancel2.json 中有 27 份不同的规范化内容；10 个 success 标签均为退款先完成，20 个 fail 标签均为取消先完成。未运行 Train Ticket，文件不同不等于独立实验。',
      next='已完成归档内 trace 关联与去重；生成版本未证实。成功轨迹的退款耗时仅 40–93 ms，不能归因于当前总延迟 8 秒的 F1 源码。暂不作为固定源码的运行真值。',
      evidence=[evidence('train-ticket-fault-replicate','README.md','### F1:','作者故障索引与 F1 说明',15),evidence('train-ticket-fault-replicate','ts-cancel-service/src/main/java/cancel/async/AsyncTask.java','Thread.sleep(4000)','更新订单延迟 4 秒；退款的延迟条件恒成立，延迟 8 秒',20,revision='4d660725abdc138eba1e94ea81c45d91baaa04a6'),evidence('train-ticket-fault-replicate','ts-cancel-service/src/main/java/cancel/service/CancelServiceImpl.java','Future<Boolean> taskDrawBackMoney','启动两个异步任务后等待；并未约束状态更新顺序',29,revision='4d660725abdc138eba1e94ea81c45d91baaa04a6'),evidence('train-ticket-fault-replicate','Document/fault_replicate_steps.txt','Setup System:','作者的部署、触发过程和测试入口',24,revision='4d660725abdc138eba1e94ea81c45d91baaa04a6')]),
 dict(id='otel', repo='opentelemetry-demo', name='OpenTelemetry Astronomy Shop', priority='扩展：Agent 工具与远端结果未知', domain='电商＋可选 Agent', protocol='HTTP、gRPC、Kafka；含 Agent/MCP 路径', license='根目录 Apache-2.0；具体组件仍以文件声明为准',
      reason='Agent 与 MCP 复用同一 HTTP 工具文件；工具能区分业务空结果与 HTTP 失败。可对照 healthcare 的提示词压缩，并补充远端操作完成状态不可知的边界。',
      uncertainty='故障开关控制的随机失败；调用方观察不到远端完成状态；支付成功后发货失败；Agent 的工具选择与服务结果传播。',
      boundary='支付是演示实现；USE_VCR 默认开启，录制回放不能证明真实 LLM 输出的随机性。当前版本混用 HTTP 与 gRPC，不能称作纯 REST 系统。',
      validation='4 个 payment、5 个 HTTP 工具及 4 个框架 smoke 通过。执行原 MCP 注册代码与 Streamable HTTP，以及 Agent 使用的 LangChain tool 包装操作；checkout 500／断连错误文本仍在，ToolMessage.status=success、MCP isError=false。缺少参数时两个框架均识别错误。业务后端为合成端点，未执行完整 Agent 或真实订单流程。',
      next='框架边界已验证；真实模型如何使用失败文本及完成状态未知，仍需另行评价。当前筛选阶段不再扩展测试。',
      evidence=[evidence('opentelemetry-demo','src/shared/tools.py','async def get_cart','空 JSON 业务数据与 HTTP 异常分开返回',11),evidence('opentelemetry-demo','src/shared/tools.py','async def checkout','保留 HTTP 失败正文、附加通用建议；连接异常返回错误字符串',25),evidence('opentelemetry-demo','src/agent/Dockerfile','COPY src/shared/tools.py','Agent 构建复制共用工具',2),evidence('opentelemetry-demo','src/mcp/Dockerfile','COPY src/shared/tools.py','MCP 构建复制同一工具',2),evidence('opentelemetry-demo','src/mcp/src/mcp_server/astronomy_shop_mcp_server.py','self.mcp.tool("checkout")','MCP 注册原 checkout 工具',4),evidence('opentelemetry-demo','src/payment/charge.js','const numberVariant','数值开关控制随机失败',16), evidence('opentelemetry-demo','src/flagd/demo.flagd.json','"paymentFailure"','90% 标签实际配置为 0.95',15), evidence('opentelemetry-demo','src/checkout/main.go','txID, err := cs.chargeCard','支付后发货失败向上返回错误',20), evidence('opentelemetry-demo','src/checkout/main.go','_ = cs.emptyUserCart','清空购物车错误被忽略',5), evidence('opentelemetry-demo','src/checkout/main.go','if err := cs.sendOrderConfirmation','邮件失败仅记录日志，订单继续返回',14), evidence('opentelemetry-demo','src/agent/src/agents/llm.py','use_vcr =','默认使用录制回放',8), evidence('opentelemetry-demo','src/agent/src/agents/agents.py','async def get_tool_list','MCP 开关决定使用远程工具或直接工具包装',22)]),
 dict(id='petclinic',repo='spring-petclinic-microservices',name='Spring Petclinic Microservices',priority='扩展：REST＋AI 对照',domain='宠物诊所，非人类医疗',protocol='REST、Spring Cloud、Spring AI 工具',license='Apache-2.0',
      reason='流程比大型医院系统小，降级逻辑和上游测试明确，适合验证提取器是否发现丢失的信息。',
      uncertainty='就诊服务不可达→空就诊列表；兽医工具捕获 Jackson 异常→空结果（具体可达性尚待验证）；下游消费者是否把数据缺失当成事实。',
      boundary='网关与 AI 工具是两条独立路径。AIDataProvider.getVets 当前主要在序列化请求时使用 Jackson，不能直接称为解析服务响应失败；该异常的真实可达性尚未验证。宠物诊所不能直接替代临床医疗案例。',
      validation='已执行 3 个上游网关测试和 1 个新增差分 smoke，全部通过。原 WebFlux 控制器对真实空列表与服务不可达返回相同 HTTP 200 响应体；下游服务使用 Mockito 替身。',
      next='网关差分已完成；后续核查真实 HTTP 客户端边界，以及 AI 工具 Jackson 异常是否在真实业务输入下可达。',
      evidence=[evidence('spring-petclinic-microservices',P+'ApiGatewayController.java','public Mono<OwnerDetails> getOwnerDetails','异常经 circuit breaker 变成空 visits',36),evidence('spring-petclinic-microservices','spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java','public List<String> getVets','Jackson 调用位于请求序列化；检索经 VectorStore 完成',18),evidence('spring-petclinic-microservices',P+'FallbackController.java','public ResponseEntity<String> fallback','全局 fallback 明确保留 HTTP 503',5),evidence('spring-petclinic-microservices','spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java','public List<String> listVets','JSON 异常转成空列表',10),evidence('spring-petclinic-microservices','spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayControllerTest.java','void getOwnerDetails_withServiceError','既有测试要求错误情况下 HTTP 200 和空 visits',27)]),
 dict(id='medplum',repo='medplum-transfer-center-demo',name='Medplum Transfer Center Demo',priority='扩展：转院业务；许可待核',domain='医院转院与床位分配',protocol='FHIR REST、Subscription、Bot、HL7 接入',license='README 声称 Apache，当前提交缺少所链接的 LICENSE.txt，尚未确认完整授权文本',
      reason='有具体医疗业务对象和多步写入，能观察部分执行与重放；比通用患者 CRUD 更贴近既有 healthcare。',
      uncertainty='Communication 已完成→Encounter 已 arrived→Location 更新失败；调用重放是否导致重复业务记录。',
      boundary='Bot 是事件处理函数，Medplum Agent 是集成组件，不能仅凭名称归类为 LLM Agent。已补充真实 FHIR HTTP／PostgreSQL 测试；服务器 5.2.3 与示例 SDK 5.0.10 单独固定。沿用原服务器测试设置，云服务和 BullMQ 为替身；订阅投递未验证。',
      validation='62 个示例上游测试及 3 个 MockClient smoke 通过。另有 1 个服务器 seed 与 7 个真实 HTTP／PostgreSQL smoke：事务开关关闭时部分写入、启用时回滚；原床位 handler 的独立写入遇不存在 Location 时留下 Communication 与 Encounter；重放生成两条 Encounter。',
      next='当前筛选阶段不再扩展测试。若以后正式采用，再按需要核对订阅投递及许可文本。',
      evidence=[evidence('medplum-transfer-center-demo','src/bots/patient-bed-assignment-bot.ts','// Create a Communication','三次独立写入：Communication、Encounter、Location',40),evidence('medplum-transfer-center-demo','src/bots/patient-intake-bot.ts','const responseBundle','入院另一路径明确使用 transaction Bundle，可作同项目对照',7),evidence('medplum-transfer-center-demo','README.md','LICENSE.txt','README 许可链接；git ls-files 未找到许可文件',3)]),
 dict(id='eventuate',repo='eventuate-sagas',name='Eventuate Customers and Orders（Saga 编排版）',priority='补充：最小分布式状态案例',domain='订单与客户信用',protocol='REST 入口、消息驱动 Saga、数据库与 CDC',license='Apache-2.0',
      reason='订单和客户两个业务服务就能表达等待、批准、拒绝与补偿，适合分析异步传播，代码范围较小。',
      uncertainty='信用预留请求已发出但回复尚未到达时，调用方不知道预留结果；命令与回复的延迟、丢失、重复需要故障实验。',
      boundary='信用不足导致拒绝是已知业务规则；PENDING 是状态名，只有结合观察主体和缺失证据才能说明不确定性。不能把消息中间件的所有故障都写成已确认缺陷。',
      validation='核查 CreateOrderSaga 与端到端测试入口；没有运行 Kafka／CDC／数据库集成测试。',
      next='在信用预留提交后、回复送达前断开链路，观察订单状态、信用状态和重复消息处理。',
      evidence=[evidence('eventuate-sagas',E+'CreateOrderSaga.java','private SagaDefinition','创建、信用预留、批准与拒绝补偿',11),evidence('eventuate-sagas','end-to-end-tests/src/endToEndTest/java/io/eventuate/examples/tram/sagas/customersandorders/endtoendtests/CustomersAndOrdersEndToEndTest.java','public void shouldApprove','端到端测试通过 REST 创建客户和订单后检查状态',10)]),
 dict(id='tau',repo='tau2-bench',name='Sierra τ-bench（仓库名 tau2-bench）',priority='补充：Agent 决策对照',domain='零售客服',protocol='Python 工具与模拟业务数据库；框架另有 API 层',license='MIT',
      reason='有零售任务、规则、工具和任务评价，可以提供受控的 Agent 决策样本。',
      uncertainty='用户信息不足、政策约束、工具调用选择；需要多次真实模型运行才能测输出差异。',
      boundary='retail 工具直接读写 RetailDB，不是独立部署的订单／支付微服务。仓库当前 README 已介绍 τ³，不能继续将 main 当成原始 τ² 论文固定版本。',
      validation='源码与 JSON 核查：114 个 retail tasks，train 74、test 40、base 114。未运行模型评测，未消耗模型 API。',
      next='固定本次提交；以规则遵循与未知信息处理作为辅助任务，和真实微服务案例分开报告。',
      evidence=[evidence('tau2-bench','src/tau2/domains/retail/environment.py','db = RetailDB.load','从本地数据库构造零售工具环境',12),evidence('tau2-bench','src/tau2/domains/retail/tools.py','def cancel_pending_order','取消订单的约束与确定性状态修改',48),evidence('tau2-bench','README.md',"What's New",'当前主分支的代际说明',16)]),
 dict(id='eshop',repo='eshop',name='dotnet/eShop',priority='扩展：业务状态不确定性',domain='电商订单、库存、支付事件',protocol='ASP.NET API、RabbitMQ、PostgreSQL、Aspire',license='MIT',
      reason='原始业务处理器能展示检查时的信息与执行时的状态不一致，补充了故障开关和空列表降级之外的案例。',
      uncertainty='库存检查未预留→付款后才扣减；验证结果可能在使用前过时。商品缺失被忽略、重复事件重复扣减，可作为错误传播和信息丢失的边界样本。',
      boundary='缺失商品被确认是确定性的错误，不应直接叫随机不确定性；研究重点是调用方能否从证据判断确认结论是否仍成立。PaymentProcessor 由配置模拟支付结果。RabbitMQ 异常后 ACK 目前只完成源码检查。',
      validation='4 个组件 smoke 通过，直接执行上游 Catalog 处理器和实体，采用 EF InMemory 替代 PostgreSQL，并记录发出的事件。未启动 HTTP、RabbitMQ 或 PostgreSQL。',
      next='在真实数据库和消息投递下重做检查—扣减窗口、重复事件与异常确认实验；不要把组件测试写成线上超卖复现。',
      evidence=[evidence('eshop','src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs','foreach (var orderStockItem','仅校验找到的商品，空结果集合也发出确认事件',19),evidence('eshop','src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs','//we','付款后扣减，未使用 RemoveStock 返回的实际数量',10),evidence('eshop','src/Catalog.API/Model/CatalogItem.cs','public int RemoveStock','不足时仅扣剩余量并返回实际数量',19),evidence('eshop','src/EventBusRabbitMQ/RabbitMQEventBus.cs','// Even on exception','消费者异常后仍 ACK；本轮未运行 broker',4),evidence('eshop','src/PaymentProcessor/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs','// Here','支付结果来自配置，非真实支付服务',15)]),
]
for c in candidates:
    c.update(by_name[c['repo']])

extras = [
 dict(name='Google Online Boutique',url='https://github.com/GoogleCloudPlatform/microservices-demo',decision='电商备选；先不与 Astronomy Shop 同时作为独立跨项目测试集',reason='README 明确服务间以 gRPC 为主，支付和发货为 mock；若采用，应先检查与 Astronomy Shop 的代码同源性。',verified='仓库 README 核查；未下载、未运行'),
 dict(name='HAPI FHIR JPA Server Starter',url='https://github.com/hapifhir/hapi-fhir-jpaserver-starter',decision='医疗 REST 基础设施备选',reason='可部署 FHIR 服务器；适合资源版本和并发更新实验，但本身不提供完整转院业务流程。',verified='已下载待审；尚未实测，暂缓优先级'),
 dict(name='Sock Shop',url='https://github.com/microservices-demo/microservices-demo',decision='降低优先级',reason='仓库于 2023-12-29 归档；可复现旧文献，但新论文主案例优先采用可维护的候选。',verified='GitHub 归档标记核查；未运行'),
]

manifest = dict(title='REST API／微服务不确定性研究候选：累计调研（参照已校正）',date='2026-10-08',scope='工程资料中提取有证据的不确定性来源、影响和传播关系；SysML v2 为后续输出语言。',
    selection='不限业务领域，以 REST API、AI／Agent、微服务及不确定性提取依据筛选；healthcare 与论文电商仅为参考案例，交叉覆盖优先但不要求三项同时具备。',
    candidates=candidates,screened_only=extras,broader_candidates=broader,
    local_baseline=dict(path='/Users/whytomato/Desktop/healthcare',sha='2f3a21e42641ed4e2a63f536cc0493cfa2ac1a83',validation='6 个真实 loopback HTTP 用例通过：原工具 3 个＋原急诊 Agent 到 GP 提示词传播 3 个。执行原 Agent 与 LlmClient；模型输出为固定测试响应，未运行完整医院业务。',findings=['缺失 readiness 字段默认 ready','503 重试 3 次后返回 unavailable，但 payload 声称 fallback_ready 并列出资源','急诊 decisions、handoff contract 和 timeline decision 均声称 confirmed；timeline 的 tool event 保留 unavailable','四种资源返回状态的 GP HTTP 请求体相同，提示词丢弃 data.tool_results；未验证真实模型输出'],evidence=json.loads((ROOT/'work/evidence/healthcare-propagation-sources.json').read_text())['evidence']),
    paper_reference=dict(authors=['Man Zhang','Tao Yue','Andrea Arcuri'],title='Fuzzing Microservices in Face of Intrinsic Uncertainties',year=2026,venue='arXiv preprint',id='2603.02551',url='https://arxiv.org/html/2603.02551v1',locator='Section 5, footnote 10',repository='https://github.com/man-zhang/microservices-projects'),
    optional_follow_up=['Medplum 的订阅投递与许可文本；HTTP／数据库边界已补充验证','指定电商真实 Kafka 投递与 PostgreSQL 验证；组件层已完成','Astronomy Shop 工具、LangChain 包装和 MCP 传输边界已完成；模型使用未知信息的行为仍未验证'],
    status='按用户最新要求完成候选仓库筛选；不要求逐个完成测试',delivery_scope='先交付候选短名单及可提取不确定性的依据；后续验证仅为可选',shortlist=['ragflow','conductor','edgex','otel'],conditional_license_candidates=['dify'],previous_domain_shortlist=['petclinic','otel','eshop','medplum','eventuate'],supporting_server=dict(repository='https://github.com/medplum/medplum',sha='39c4978d683cb4186d1b54b507a8b68d627396b6',version='5.2.3',client_version='5.0.10',validation='1 个原 seed 测试及 7 个 HTTP／PostgreSQL smoke 通过；云服务、node-fetch 和 BullMQ 使用上游测试替身'),e2e_verified=False)
# The active catalog contains engineering facts, not assigned uncertainty labels.
repository_review = json.loads((ROOT/'work/evidence/repository-review.json').read_text())
manifest['repository_review'] = repository_review
manifest['petclinic_review'] = json.loads((ROOT/'work/evidence/petclinic-review.json').read_text())
manifest['review_date'] = repository_review['date']
manifest['additional_candidates'] = [r for r in repository_review['rows'] if r['id'] in {'openmeteo', 'homeassistant', 'traccar', 'owntracks'}]
manifest['historical_analysis_sources'] = ['research-details.html', 'work/evidence/paper-aligned-review.json', 'work/evidence/environment-location-candidates.json']
for key in ['shortlist', 'previous_domain_shortlist']:
    manifest.pop(key, None)
# Keep old interpretations in the historical appendix, not in active candidate fields.
manifest['candidates'] = [{k: v for k, v in c.items() if k not in {'priority', 'reason', 'uncertainty', 'next'}} for c in candidates]
manifest['broader_candidates'] = [{k: v for k, v in c.items() if k not in {'research', 'priority'}} for c in broader]
manifest['title'] = '不确定性发现与建模：候选仓库与工程资料目录'
manifest['scope'] = '从原始工程资料中发现不确定性及其影响和传播关系，再建模；选库阶段不预分配类别或性质。'
manifest['selection'] = '按功能、架构、REST API／AI／微服务特征、资料可获得性、许可与版本可追溯性整理，不按不确定性类别筛选或排序。'
manifest['status'] = '已改为工程资料目录；历史分类与分析不作标准答案；未新增系统测试。'
manifest['delivery_scope'] = '仓库目录、功能架构、接口与资料入口；不要求逐库测试。'

OUT.mkdir(exist_ok=True)
(OUT/'repository-candidates.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))

h=html.escape
def link(url,label): return f'<a href="{h(url,quote=True)}">{h(label)}</a>'
rows=''.join(f'<tr><td>{link(c["url"].removesuffix(".git"),c["name"])}</td><td>{h(c["priority"])}</td><td>{h(c["protocol"])}</td><td>{h(c["validation"])}</td></tr>' for c in candidates)
cards=''
for c in candidates:
    sources=''.join(f'<li>{link(e["url"],e["claim"])}<small>{h(e["file"])} · L{e["start"]}–L{e["end"]}</small></li>' for e in c['evidence'])
    cards+=f'''<section id="{c['id']}"><h2>{h(c['name'])}</h2><p class="meta">{h(c['priority'])} · 提交 <code>{c['sha'][:12]}</code> · 提交时间 {h(c['commit_date'])}</p><p>{h(c['reason'])}</p><dl><dt>可提取的内容</dt><dd>{h(c['uncertainty'])}</dd><dt>适用边界</dt><dd>{h(c['boundary'])}</dd><dt>本轮验证</dt><dd>{h(c['validation'])}</dd><dt>后续验证</dt><dd>{h(c['next'])}</dd><dt>许可记录</dt><dd>{h(c['license'])}</dd></dl><details><summary>源码证据（固定提交）</summary><ul>{sources}</ul></details></section>'''
extra_rows=''.join(f'<tr><td>{link(c["url"],c["name"])}</td><td>{h(c["decision"])}</td><td>{h(c["reason"])}<small>{h(c["verified"])}</small></td></tr>' for c in extras)
broader_rows=''.join(f'<tr><td>{link(c["url"],c["name"])}<small>{h(c["sha"][:12])} · {h(c["license_note"])}</small></td><td>{h(c["domain"])}<br>{h(c["fit"])}</td><td>{h(c["research"])}</td><td>{h(c["architecture"])}<br>{h(c["boundary"])}<br>{link(c["architecture_source"],"固定提交 README 依据")}</td></tr>' for c in broader)
additional_cards = ''.join(
    f'<section id="{h(c["id"])}"><h2>{h(c["name"])} · 补充仓库</h2>'
    f'<p class="meta">固定提交 {h(c["sha"])} · {h(c["license"])}</p>'
    f'<p>{h(c["function"])}；{h(c["architecture"])}。REST：{h(c["rest_api"])}。</p>'
    f'<p>工程资料：{h(c["materials"])}</p>'
    f'<p>{h(c["inspection_status"])}。{h(c["boundary"])}</p><ul>'
    + ''.join(f'<li>{link(e["url"], e["claim"])}</li>' for e in c['evidence'])
    + '</ul></section>' for c in manifest['additional_candidates'])
report=f''' <!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>论文候选仓库调研 · REST API 与微服务不确定性</title><style>
:root{{color-scheme:light;--ink:#1c3040;--muted:#526573;--line:#d9e2e7;--accent:#136568}}*{{box-sizing:border-box}}body{{margin:0;background:#f4f6f5;color:var(--ink);font:16px/1.8 system-ui,-apple-system,"PingFang SC",sans-serif}}main{{max-width:1120px;margin:auto;padding:44px 30px 80px}}h1{{font-size:32px;line-height:1.4;margin:12px 0 20px}}h2{{font-size:23px;margin:0 0 14px}}h3{{font-size:18px}}p{{margin:10px 0 18px}}a{{color:var(--accent);text-underline-offset:3px}}section{{background:white;padding:28px;margin:22px 0;border:1px solid var(--line);border-radius:10px;scroll-margin-top:15px}}.lead{{font-size:19px}}.meta,small{{color:var(--muted);font-size:13px}}small{{display:block;overflow-wrap:anywhere}}nav{{display:flex;flex-wrap:wrap;gap:9px 20px;margin:24px 0}}.table{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:14px;min-width:640px}}th,td{{text-align:left;vertical-align:top;padding:12px;border-bottom:1px solid var(--line)}}th{{background:#eef4f3}}td:first-child{{min-width:145px}}dt{{font-weight:650;margin-top:14px}}dd{{margin:3px 0 0}}code,pre{{font-family:ui-monospace,monospace;font-size:13px}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f5f5;padding:16px}}details{{margin-top:20px}}summary{{cursor:pointer;color:var(--accent)}}li{{margin:10px 0}}.callout{{border-left:4px solid var(--accent);padding:10px 20px;background:#eaf3f1}}@media(max-width:650px){{main{{padding:24px 16px}}section{{padding:20px}}h1{{font-size:26px}}}}@media print{{body{{background:white}}main{{padding:0}}section{{break-inside:avoid;border-radius:0}}details{{display:block}}}}
</style><main><div class="meta">开题与毕业论文案例来源 · 累计调研（参照已校正）调研 · 2026-10-08</div><h1>从 REST API 与微服务仓库中<br>提取有证据的不确定性传播关系</h1>
<p class="lead">业务领域不限，重点是 REST API、AI／Agent 与微服务，以及可从工程资料中提取的不确定性。healthcare 和 Zhang Man 论文电商是已知参考案例，不是业务范围限制。</p>
<p class="callout">2026-10-13：本文为历史源码与测试附录。当前按工程功能、架构和资料入口整理，见 <a href="restapi-uncertainty-research.html">最新简报</a> 和 JSON 的 repository_review。下文的人工分析、研究假设与旧排序仅供回溯，不是自动发现的输入标签或评价真值。</p>{additional_cards}<section id="broader"><h2>历史跨领域初筛</h2><p>初筛曾优先 RAGFlow、Conductor OSS、EdgeX Foundry，并保留 Astronomy Shop 作为交叉对照；Dify 因附加许可条件单列。三项技术不要求同时具备，交叉覆盖优先。本轮读取官方仓库 README 与许可文件，固定提交和文件哈希；没有克隆、安装或运行新候选。</p><div class="table"><table><tr><th>仓库／版本</th><th>功能与技术</th><th>可研究的不确定性切口（待核查）</th><th>架构依据与边界</th></tr>{broader_rows}</table></div><p>以上研究切口由官方功能与架构推导，不是已经确认的缺陷或测得的概率。多容器不自动等于微服务，LLM 功能也不自动证明输出具有某种统计分布。</p></section>
<p>此前列出论文电商及 10 个扩展候选，其中 8 个纳入源码证据表；本轮另增 4 个跨领域官方资料初筛候选。以下保留历史验证记录。前两轮执行 80 个测试；论文电商现有 7 个组件 smoke，healthcare 新增 3 个 Agent 传播差分用例，Astronomy Shop 新增 5 个工具 HTTP 用例及 4 个框架用例，另补充 Medplum 服务器 1 个 seed 与 7 个 HTTP／PostgreSQL 用例，累计 66 个上游测试及 41 个现状刻画 smoke；测试数不作为样本质量评分。上游源码均未修改；本轮结论不包含完整系统端到端验收。</p>
<p class="callout">最新范围：用户要求先找出一些开源仓库，不要求逐个完成测试。业务不局限于医疗／电商；当前目录见不预设类别的简报。下文保留的后续验证属于可选项，不作为本阶段完成门槛。</p><nav><a href="#broader">跨领域候选</a><a href="#anchors">两个指定参照</a><a href="#uncermaster">论文电商</a><a href="#criteria">筛选依据</a><a href="#comparison">候选比较</a><a href="#eshop">订单库存</a><a href="#otel">电商 Agent 工具</a><a href="#otel-tool-boundary">HTTP 边界实测</a><a href="#otel-framework">框架状态实测</a><a href="#petclinic">REST＋AI</a><a href="#medplum">转院</a><a href="#baseline">原 healthcare</a><a href="#healthcare-propagation">Agent 传播</a><a href="#train-ticket-audit">轨迹审计</a><a href="#experiment">论文实验</a><a href="#reproduce">验证记录</a></nav>
<section id="anchors"><h2>两个指定参照及论文对应关系</h2><p>本地参照为 <code>/Users/whytomato/Desktop/healthcare</code>。论文参照为 Man Zhang、Tao Yue、Andrea Arcuri，<i>Fuzzing Microservices in Face of Intrinsic Uncertainties</i>，2026，arXiv:2603.02551；<a href="https://arxiv.org/html/2603.02551v1#S5">第 5 节脚注 10</a>直接链接作者仓库的 <code>ecommerce/</code>。本轮固定提交为 <code>35669066791845c3f3239c64fcb521f0600b89a3</code>。</p><p>论文电商的 REST 入口是 Checkout 与 Payment，内部有 gRPC 与 Kafka，并使用共享 PostgreSQL。它是构造的说明示例，不能当成已实现的 UncerMaster 平台或工业验证。</p><p>比较重点是业务证据如何随调用和事件变化：healthcare 中资源服务不可用却产生就绪载荷；电商中实时汇率失败却产生数值报价、订单已保存但发货尚未完成。前者已有 HTTP 组件复现；后者的汇率路径与订单重放链均已有组件实测；订单实验采用 H2 与真实本地 gRPC，未包含真实 Kafka 投递。</p><p>这两个系统都已被用于研究设计，应作为开发和解释案例。外部仓库才可用于按项目隔离的泛化评价，且须排除同源代码泄漏。Fraud 的固定种子、确定性校验失败可作负对照，检验提取器是否过度识别不确定性。</p></section>
<section id="criteria"><h2>筛选依据与研究对象</h2><p>研究对象沿用已有开题记录：从代码、需求、配置和测试中识别不确定性来源、受影响对象与传播关系，形成带证据索引的模型。SysML v2 是后续表达语言。本轮没有生成 SysML 模型，也没有宣称这些仓库已有不确定性标注。</p>
<p>入选案例应有一条具体业务链、可定位的观测边界，以及能区分正常、缺失和失败的实验入口。REST API、AI／Agent、微服务分别记录，优先交叉覆盖；星数和服务数量不能替代证据。</p>
<div class="callout">确定的异常分支不自动构成不确定性。需要明确：谁不知道什么、在什么时间点不知道、缺少什么证据，以及这份未知是否影响后续决策。</div>
<div class="table"><table><tr><th>类别</th><th>适合观察的内容</th><th>不能直接作出的结论</th></tr><tr><td>随机变化</td><td>受控概率开关、运行时延迟与输出差异</td><td>演示配置的概率等于真实业务失败率</td></tr><tr><td>知识缺失</td><td>响应丢失、数据不可达、历史信息缺失</td><td>缺少记录等于不存在记录；超时等于操作未完成</td></tr><tr><td>传播与消除</td><td>错误被转为空集合、默认成功、部分执行后状态汇总</td><td>调用链存在就证明语义上的不确定性已经传播</td></tr><tr><td>确定性对照</td><td>信用额度不足、卡号校验失败、明确的 503</td><td>任何失败都要附加概率，或任何 fallback 都必须删除</td></tr></table></div></section>
<section id="comparison"><h2>固定版本的候选比较</h2><div class="table"><table><tr><th>仓库</th><th>用途</th><th>接口与架构</th><th>已验证范围</th></tr>{rows}</table></div></section>
{cards}
<section id="confirmation-experiment"><h2>论文电商：持久化后 RPC 失败，重放为何没有恢复</h2><p>直接执行固定提交的 <code>OrderConfirmationService.handlePaymentEvent</code>，使用原 JPA 实体与 Repository，H2 提供真实存取；由原 proto 生成客户端，通过本地 HTTP/2 gRPC 访问受控 Shipping 端点。测试不在一个外层事务中运行，各次 Repository 写入独立提交，以保留原服务的提交边界。</p><div class="table"><table><tr><th>输入与故障</th><th>持久化结果</th><th>重放结果</th></tr><tr><td>批准付款，Shipping 成功</td><td>SHIPMENT_REQUESTED，shipment-1</td><td>仅 1 条记录、1 次 RPC，成功去重</td></tr><tr><td>批准付款，Shipping 返回 UNAVAILABLE</td><td>CREATED，shipmentId 为 null</td><td>端点恢复后仍是 CREATED；RPC 次数仍为 1</td></tr><tr><td>明确拒付</td><td>FAILED</td><td>没有调用 Shipping，作为确定性拒绝对照</td></tr></table></div><p>失败路径的根因是入口仅检查 <code>existsByOrderId</code>，把“记录存在”与“业务已完成”混为一谈。适合提取的关系是付款事件、确认记录、RPC 结果、重放决策与未完成发货之间的依赖。受控失败不是测得的自然失败率，也未证明真实 broker 会自动重试。</p><p>原 gRPC 1.60.1 的 macOS arm64 生成器文件实际为 x86_64，在本机无法执行。测试工程使用 1.76.0 生成器及直接运行库依赖；原 Kotlin 文件和 proto 字节不变。该依赖差异、H2 替代 PostgreSQL、直接调用替代 Kafka 均记录在复现文件和运行元数据中，因此这里只报告组件级结论。</p></section>
<section id="otel-tool-boundary"><h2>Astronomy Shop：保留错误信息，也保留未知</h2><p>Agent 与 MCP 的 Dockerfile 都复制 <code>src/shared/tools.py</code>；分别经 LangChain tool 和 MCP 注册。使用与上游锁文件一致的 httpx 0.28.1 及传递依赖，直接执行这份未修改的工具代码，对本地 HTTP 端点完成 5 个差分用例。这 5 个用例只验证 HTTP 工具；后续 4 个框架用例见下一节。未执行模型推理。</p><div class="table"><table><tr><th>受控输入</th><th>原工具输出</th><th>可提取内容</th></tr><tr><td>购物车 200，items=[]；购物车 503</td><td>前者是 JSON 字典，后者是含 503 的错误字符串</td><td>保留“没有商品”和“查询失败”的区别；失败响应正文的业务原因没有进入 get_cart 返回文本</td></tr><tr><td>checkout 500，正文说明合成发货故障</td><td>保留状态码与正文，同时附加 call add_to_cart first</td><td>原始失败证据与通用恢复建议并存；不能据此声称建议正确或模型会执行</td></tr><tr><td>接受操作前断连；接受操作后断连</td><td>相同的 Error while performing checkout 文本；各只发起 1 次请求</td><td>观测到连接失败不等于远端没有完成。工具自身没有自动重试</td></tr><tr><td>checkout 200，返回订单 JSON</td><td>保留原 JSON</td><td>成功返回的对照</td></tr><tr><td>删除购物车返回 204</td><td>明确 success</td><td>根据 HTTP 成功语义处理空响应，不能与 healthcare 的空 JSON 缺字段默认 ready 混为一谈</td></tr></table></div><p>“操作后断连”的操作计数由合成端点记录，仅用于区分两种远端状态；没有执行真实支付、发货或订单服务。该实验展示 HTTP 工具的观察能力，不能当作 Astronomy Shop 重复扣款、丢订单或完整分布式故障的复现。</p><p>与 healthcare 对比，Astronomy Shop 在工具输出层保留失败文本，healthcare 在原始工具事件中也保留失败，却在生成 GP 提示词时丢失差异。两者的对照必须注明观察层级：目前不能断言 Astronomy Shop 最终模型必然理解这些错误。工具返回文本经过框架后的结构化状态已补充验证，见下一节。</p></section>
<section id="otel-framework"><h2>Astronomy Shop：失败文本与工具状态分属不同语义</h2>
<p>新增 4 个 smoke 使用上游 MCP 锁文件的精确依赖子集：FastMCP 3.4.7、MCP SDK 1.30.0、LangChain 1.4.3、langchain-core 1.6.6。原始 MCP 注册文件与共享工具逐字节校验后复制到隔离目录，实际通过本地 Streamable HTTP 调用；日志记录协商协议版本为 2025-11-25。LangChain 执行与原 Agent 相同的 <code>tool(original_checkout)</code> 包装操作，但未启动完整 Agent 循环。</p>
<div class="table"><table><tr><th>合成后端／参数</th><th>LangChain 观察</th><th>MCP 观察</th><th>解释</th></tr>
<tr><td>checkout HTTP 500</td><td>status=success，文本包含 HTTP 500 与响应正文</td><td>isError=false，文本保留失败</td><td>原工具捕获异常并正常返回字符串，包装器没有收到异常信号</td></tr>
<tr><td>后端记录接受后断连</td><td>status=success，文本说明断连</td><td>isError=false，文本说明断连</td><td>远端完成状态仍未知；成功元数据不能证明业务完成</td></tr>
<tr><td>checkout HTTP 200，订单 JSON</td><td>status=success，保留订单内容</td><td>isError=false，并有订单 structuredContent</td><td>成功返回对照</td></tr>
<tr><td>缺少必填 checkout_person</td><td>抛出 ValidationError</td><td>isError=true</td><td>没有访问后端；框架并非无法报告错误</td></tr></table></div>
<p>这里的 success 表示工具调用正常返回，不能解释成订单完成。<a href="https://reference.langchain.com/python/langchain-core/messages/tool/ToolMessage">LangChain ToolMessage 官方参考</a>将 status 定义为工具调用状态；<a href="https://modelcontextprotocol.io/specification/2025-11-25/server/tools">MCP 2025-11-25 工具规范</a>区分协议错误与工具结果中的 isError。实验定位到原工具将异常转换为普通返回值的边界，尚不能认定框架缺陷或模型误判。</p>
<p>这为论文增加了一个可核验的提取要求：必须标明证据来自 HTTP 状态、工具文本、框架元数据还是业务持久化状态。同一次观察中，文本与元数据可能表达不同层次的事实。断连用例中的两次合成接受分别来自 LangChain 和 MCP 的独立调用，不是工具自动重试，也不是重复支付证据。</p>
<p>入口 <code>tests/otel_framework_smoke.py</code>；原始记录 <code>work/evidence/otel-framework-results.json</code>、测试日志与依赖清单均收入证据包。没有调用真实模型、支付或订单服务。</p></section>
<section id="healthcare-propagation"><h2>healthcare：工具记录还在，但 GP 看不到</h2><p>运行原急诊 Agent 和 GP Agent，五个急诊工具使用原 HTTP 实现连接本地合成端点；GP 的原 LlmClient 向本地捕获端点发出请求。GP 内部独立 consultation 工具隔离为测试替身，模型返回固定文本，不涉及真实推理。</p><div class="table"><table><tr><th>资源端点</th><th>发给 encounter 服务的 readiness</th><th>急诊 decisions／交接理由</th><th>GP 所见</th></tr><tr><td>200，明确 ready</td><td>ready＋资源列表</td><td>confirmed</td><td rowspan="4">四种情况下 HTTP 请求体完全相同；提示词包含 confirmed，不包含工具原始状态与失败证据</td></tr><tr><td>200，明确 unavailable</td><td>unavailable＋空资源列表</td><td>confirmed</td></tr><tr><td>200，空 JSON</td><td>ready＋空资源列表</td><td>confirmed</td></tr><tr><td>503，重试 3 次</td><td>fallback_ready＋请求中的资源列表</td><td>confirmed</td></tr></table></div><p>源码中的两个转换共同造成问题：<code>app/agents/emergency.py</code> 无条件写入 confirmed；<code>app/agents/base.py::_context_summary</code> 仅拼接 summary 和 decisions。后续提示词因此无法区分资源真实就绪与资源无法获取。<code>handoff_contracts.py</code> 和 timeline 的 decision 事件也重复该断言。</p><p>反向证据同样保留：timeline 的 tool event 仍带有 unavailable，原 Agent data 中也有工具结果。因此准确的研究对象是“不同观察接口获得了相互矛盾的信息”，不能说整个系统删除了失败证据。Agent status=ready 与固定 confidence=0.82 也不能当作资源就绪概率或校准置信度。</p><p>这条样本适合评价不确定性来源、受影响字段、信息压缩位置和证据冲突的识别。它证明了提示词输入的信息损失，不证明真实模型必然作出错误临床判断，更不代表完整医院链路或生产医疗系统。</p></section>
<section id="train-ticket-audit"><h2>Train Ticket：归档轨迹可分析，版本真值仍有缺口</h2><p>对固定材料提交中 F1 的 <code>step2_fault_origin_traces/*/*/cancel2.json</code> 做了可重复分析。30 份文件每份包含一条 trace；按完整 JSON 规范化内容去重后为 27 份。重复项为 case1/fail1 与 case5/fail1、case1/fail2 与 case4/fail2、case1/success 与 case7/success。27 份不同文件仍不等于 27 个独立业务实验。</p><p>按文件夹标签划分，10 份 success 都是退款任务先结束，20 份 fail 都是取消状态更新先结束。success 的退款 span 为 40.373–92.610 ms，fail 为约 8 秒，与两类执行顺序相符。但轨迹没有提供订单状态载荷作为独立判据，文件夹标签仍是作者标签，不能仅凭这些 span 重新认证业务成功。</p><p>这些轨迹中的快速退款分支无法直接对应当前固定 F1 源码中的恒成立 8 秒延迟。所检查的说明和轨迹未发现生成代码提交号；这不证明轨迹错误，却足以阻止把它与该源码组合成已验证真值。当前将其保留为历史轨迹和资料一致性研究材料。</p><p>复现分析：<code>python3 work/audit_train_ticket_traces.py</code>。结果与重复文件清单保存于证据包的 <code>work/evidence/train-ticket-trace-audit.json</code>；本轮没有运行 Train Ticket 服务。</p></section>
<section id="comparison-anchors"><h2>按两个参照比较，候选分别补充什么</h2><div class="table"><table><tr><th>参照中的研究边界</th><th>优先对照候选</th><th>新增价值与取舍</th></tr><tr><td>healthcare：不可用工具结果被包装为就绪</td><td>Petclinic 网关</td><td>服务不可达与真实空列表得到相同响应，已有差分组件实测；适合最小 REST 语义对照。</td></tr><tr><td>论文电商：先写确认，再调用发货</td><td>Medplum 转院、Eventuate Saga</td><td>前者补充多资源部分写入，后者补充补偿与等待状态；真实 FHIR 边界已补充实测；消息投递仍未验证。</td></tr><tr><td>论文电商：跨请求、跨时间的状态变化</td><td>eShop、Train Ticket F1</td><td>eShop 已复现库存检查后状态失效；F1 有事件顺序源码与作者归档轨迹；已发现重复数据和版本对应缺口。</td></tr><tr><td>healthcare：Agent 使用工具结果决策</td><td>Astronomy Shop Agent、τ-bench</td><td>Astronomy Shop 已完成 5 个 HTTP 工具和 4 个框架差分实测：失败文本保留，工具状态仍为成功；模型行为未验证。τ-bench 提供零售工具任务；Python 数据库操作不等于真实分布式运行。</td></tr></table></div><p>外部方法开发对照优先保留三种互补现象：Petclinic 的 REST 信息丢失、eShop 的状态时效、Astronomy Shop 工具的错误保留与远端结果未知。Train Ticket 暂作为历史资料冲突与轨迹分析材料；补齐版本对应前不列为可复现运行基准。Medplum 已补充真实 HTTP／数据库结果，订阅投递仍未验证。候选数量不作为研究质量指标。</p><p>Train Ticket 资料出处：Xiang Zhou、Xin Peng、Tao Xie、Jun Sun、Chao Ji、Wenhai Li、Dan Ding，<i>Fault Analysis and Debugging of Microservice Systems: Industrial Survey, Benchmark System, and Empirical Study</i>，2021，<i>IEEE Transactions on Software Engineering</i> 47(2):243–260，<a href="https://doi.org/10.1109/TSE.2018.2887384">DOI:10.1109/TSE.2018.2887384</a>。<a href="https://fudanselab.github.io/research/MSFaultEmpiricalStudy/">作者复现材料</a>提供故障、代码和轨迹的对应入口；本轮未复现其全部实验结论。</p></section>
<section id="round2"><h2>第二轮增加的业务证据</h2><p>eShop 使用受控顺序执行复现了检查与扣减之间的时间窗口：库存为 5，两张各需 4 件商品的订单先完成校验，均得到确认；付款事件随后执行，第一次扣 4 件，第二次只扣剩余 1 件，却都正常返回。重复调用同一个付款事件还会再次扣减。这里运行的是原业务处理器，不能解释成已完成真实消息并发或线上超卖测试。</p><p>另一个用例只请求不存在的商品，校验处理器仍发出库存确认。原因是缺失商品被跳过，最终用“没有任何条目库存不足”判断成功；它没有验证所有请求项是否都被检查。这是确定性的错误，可用于检验提取方法是否把缺失证据错误解释成肯定证据。</p><p>Petclinic 的新增差分用例检查相同宠物信息下的两种输入：就诊服务正常返回空列表、就诊服务连接失败。通过原 WebFlux 控制器和 Resilience4j 后，两者均返回 HTTP 200，且响应体完全一致。全局 fallback 则返回 503，作为保留失败语义的对照。</p><p>关于 AI 工具，首轮“JSON 解析失败”的说法已修正为 Jackson 异常分支。当前 <code>AIDataProvider.getVets</code> 主要在请求序列化时使用 Jackson，尚未复现真实输入如何触发异常；不把这个分支列作已实测的传播链。</p></section><section id="baseline"><h2>原 healthcare：保留为已知问题对照</h2><p>已重新检查本地提交 <code>2f3a21e42641ed4e2a63f536cc0493cfa2ac1a83</code>。资源工具收到空 JSON 成功响应时，<code>readiness_status_from_tool_result</code> 返回 <code>ready</code>；收到 HTTP 503 后重试 3 次，外层状态为 <code>unavailable</code>，载荷却包含 <code>fallback_ready</code> 和请求中的资源列表。这两项均通过实际 loopback HTTP 请求复现。</p>
<p><code>app/agents/emergency.py</code> 第 180 行仍把 <code>emergency_resource_readiness</code> 写死为 <code>confirmed</code>。本轮执行原急诊 Agent.run 和 GP.run，确认该值进入交接理由、timeline 决策事件及 GP 提示词。模型端返回固定测试响应，因此不对真实模型的临床判断作结论。</p>
<p>适合作为“提取方法能否发现未知信息被消除”的已知反例。该项目此前已经分析过，不适合充当完全未知的外部测试集。论文电商身份现已由论文脚注与作者仓库相互核对，见上方两个指定参照。</p></section>
<section><h2>其他候选与暂缓原因</h2><div class="table"><table><tr><th>仓库</th><th>当前安排</th><th>依据</th></tr>{extra_rows}</table></div></section>
<section><h2>需要保留、标注或修正的降级行为</h2><p>本轮研究不批量删除外部项目的 fallback，而是先判断它是否改变了业务事实。候选中的处理可以分成三类：</p>
<ul><li>Petclinic 的全局 fallback 返回 HTTP 503，保留服务不可用语义，适合做负对照。网关把就诊服务失败转成空列表、AI 工具把 Jackson 异常转成空列表，则需要显式区分“无记录”和“未知”。</li><li>原 healthcare 的默认 ready、本地 fallback 资源和硬编码 confirmed 会制造超出服务证据的确定性，适合做已知错误样本。</li><li>Astronomy Shop 邮件发送失败后仍完成订单，可能是合理的非关键步骤降级；不能只因日志中有失败就判为缺陷。清空购物车错误被忽略，则要看用户是否会重复下单及业务要求，仍需实验。</li></ul><p>Medplum 的部分状态不是兜底造成的，而是多次独立写入缺少统一提交边界。论文样本应同时覆盖“错误地消除未知”和“执行中产生观察差异”，避免只研究一种代码模式。</p></section>
<section id="experiment"><h2>最小够用的论文实验设计</h2><p>先以本地 healthcare 和论文电商建立开发与解释样本，再从独立的外部候选中保留评价项目。两个已知案例都不作为完全未知的保留集。每个样本以一条功能过程为单位，保存提交 SHA、输入资料、来源位置、观察主体、时间点、未知命题、传播边和执行结果。不设没有数据依据的置信度，不把为实验注入的故障伪装成原系统已发生的事故。</p>
<ol><li><b>指定论文电商：</b>汇率正常／缓存／fallback，订单确认保存后 Shipping 调用失败及事件重放。以订单标识关联数据库状态、RPC 结果与调用方已知信息。汇率与订单确认组件均已实测；Kafka 投递和 PostgreSQL 尚待验证。</li><li><b>本地 healthcare：</b>已复现资源就绪、明确不可用、空响应及 503 进入 Agent 后形成相同 GP 请求；后续应区分提示词信息缺失和真实模型行为，不能把固定响应当成模型实验。</li><li><b>REST 聚合：</b>真实空就诊列表与 Visits 服务不可达使用相同客户数据。比较外部响应以及提取器是否识别两种输入的证据差异。</li><li><b>医疗转院：</b>正常分配、第三次写入失败、同一事件重放。逐项对照 Communication、Encounter 和 Location；已在固定版本服务器上复现，订阅投递未验证。</li><li><b>Agent 扩展：</b>先锁定业务工具；将录制回放和真实 LLM 多次运行分组。比较未知信息是否被保留，不能用回放一致性替代模型稳定性测量。</li></ol>
<p>最小方法对照可比较“直接从整仓库提示生成”与“要求每个来源／关系提供代码证据、允许输出未知的生成”。分别评测来源识别、传播关系、证据支持、无依据断言和未知保留；若后续生成 SysML v2，再单独报告可加载性。上述为拟议实验设计，本轮没有给出模型性能数字。</p>
<p>事件跟踪只能确认实际执行的路径，不能覆盖未触发分支；参考标注需要结合源码和干预实验审核。人工审核参考答案用于评价，不应把手写映射或固定输出放进被评价系统，替代自动提取能力。切分时按项目及代码同源家族隔离，避免近似电商示例互相泄漏。</p></section>
<section id="reproduce"><h2>已执行的验证与可复现材料</h2><div class="table"><table><tr><th>验证</th><th>结果</th><th>边界</th></tr><tr><td>指定论文电商 smoke</td><td>7 / 7 通过</td><td>4 个汇率／信号用例＋3 个 H2 JPA、loopback gRPC 订单用例；不含 Kafka／PostgreSQL</td></tr><tr><td>Medplum 上游测试</td><td>62 / 62 通过</td><td>项目自带 MockClient 测试；不代表真实 FHIR 部署</td></tr><tr><td>Medplum 新增 smoke</td><td>3 / 3 通过</td><td>原 handler＋官方 MockClient；最后写入失败由测试注入</td></tr><tr><td>Medplum 真实服务器</td><td>1 个 seed＋7 个 smoke 通过</td><td>原服务器 HTTP 与 PostgreSQL 16.15；云服务／BullMQ 替身。SDK 5.0.10，服务器 5.2.3；无订阅投递验证。</td></tr><tr><td>Astronomy Shop Agent 工具 smoke</td><td>5 / 5 通过</td><td>原 shared/tools.py＋本地 HTTP；无 LangChain／MCP 传输或真实模型</td></tr><tr><td>Astronomy Shop 框架 smoke</td><td>4 / 4 通过</td><td>原 MCP 注册代码＋Streamable HTTP；LangChain tool 包装；合成后端，无完整 Agent 或模型</td></tr><tr><td>Astronomy Shop payment smoke</td><td>4 / 4 通过</td><td>原 charge.js；flagd 边界替身＋固定随机样本</td></tr><tr><td>原 healthcare HTTP／Agent smoke</td><td>6 / 6 通过</td><td>原工具 3 个＋原急诊／GP 传播 3 个；HTTP 模型端为固定响应，无真实推理</td></tr><tr><td>Petclinic WebFlux 测试</td><td>4 / 4 通过（3 上游＋1 新增）</td><td>原网关＋Resilience4j，Mockito 替换下游服务边界</td></tr><tr><td>eShop 组件 smoke</td><td>4 / 4 通过</td><td>原处理器与实体＋EF InMemory，外部事件服务由记录器替换</td></tr><tr><td>Eventuate / τ-bench 模型运行</td><td>未执行</td><td>前者尚未部署数据库与消息环境；后者仅检查源码和数据</td></tr></table></div>
<p>新增 smoke 是现状刻画：通过表示成功复现该行为，不表示行为正确，也不表示问题已经修复。本机没有 Docker／Podman。第二轮已在工作区配置并校验 JDK 21 与 .NET SDK 10.0.302，但尚未部署真实分布式基础设施。测试曾暴露夹具配置问题，修正为加载官方 FHIR 定义并按当前业务引用过滤预置数据后重新通过；未为通过测试修改业务源码。</p>
<p>{link('repository-candidates.json','候选与源码证据 JSON')} · {link('research-evidence.zip','smoke 测试与日志包')} · {link('reproduce.txt','复现步骤与后续工作')}</p><p class="meta">资料来源：各项目维护者的官方仓库、固定提交源码、上游测试与本轮本地执行记录。初筛条目仅依据官方 README／归档标记。开题记录用于确定研究边界；本轮额外核对 Zhang 等（2026）论文第 5 节与作者源码，不是对 UncerMaster 的实现或评价。</p></section>
</main></html>'''
appendix = report.replace('<title>论文候选仓库调研 · REST API 与微服务不确定性</title>', '<title>仓库资料与验证附录</title>')
appendix = appendix.replace('<main>', '<main><p><a href="restapi-uncertainty-research.html">返回选库报告</a></p>', 1)
(OUT/'research-details.html').write_text(appendix)
(OUT/'restapi-uncertainty-research.html').write_text(render_summary(manifest))
reproduce='''2026-10-13 研究口径调整：先从工程材料发现不确定性并建模，不在选库阶段预分配类别或性质。
当前目录数据源为 work/evidence/repository-review.json；构建器生成 JSON 的 repository_review 和简报。
initial_selection 记录起步建议：Petclinic、Eventuate Saga、Astronomy Shop、Traccar，以及建议阅读范围和固定源码入口。按流程清晰度、可追踪性和范围选择，不预设不确定性类别。
Petclinic 详细分析数据源为 work/evidence/petclinic-review.json，随清单写入 petclinic_review，并直接呈现在主报告的 petclinic-detail 一节。包含功能、服务调用关系、11 组主要接口和固定源码入口；本轮仅静态核查，未部署或运行业务测试。
主清单保留 20 项的功能、架构、REST API、AI、工程资料与边界，取消按不确定性类别筛选／排序。
论文用于概念定义及后续表达；先前 paper-aligned-review.json 和 environment-location-candidates.json 仅保留为历史人工分析，不作为标准答案。
新增四库的原始源码、SHA、许可和哈希仍在 work/evidence/environment-location-discovery/；现列于 additional_candidates。
未新增部署、模型调用或业务测试；下文为历史行为记录，不能把已分析案例当完全未知样本。

REST API / 微服务不确定性候选累计调研（参照已校正）
日期：2026-10-08；本文件路径相对调研目录。
正文 restapi-uncertainty-research.html 为选库简报；research-details.html 保留完整资料与验证记录。
在调研目录运行 python3 work/build_report.py 可同步生成正文、附录、清单和证据包。
当前范围：业务领域不限，重点 REST API、AI／Agent、微服务；先找仓库，不逐个完成测试。
新增初筛：RAGFlow、Conductor OSS、EdgeX Foundry、Dify（附加许可条件）。
四个仓库的 README／许可／SHA 在 broader_candidates 和 work/evidence/discovery；未安装运行。
以下为先前验证的复现记录，不是新候选必须完成的任务。

1. repository-candidates.json 固定了 8 个上游仓库的 URL、SHA、源码证据。
   在 work/repos/<local_name> 下载对应仓库，再 git checkout --detach <sha>。
   当前工作区已有这些克隆；不要用最新 main 替代记录的 SHA。
2. 在 work/repos/medplum-transfer-center-demo 执行：
   npm ci --ignore-scripts --no-audit --no-fund
   npm test
3. 在 work/repos/opentelemetry-demo/src/payment 执行：
   npm ci --ignore-scripts --no-audit --no-fund
4. 在调研目录根执行：
   work/repos/medplum-transfer-center-demo/node_modules/.bin/vitest run --config tests/medplum.vitest.config.mjs
   node --test tests/payment.smoke.cjs
   python3 -m unittest discover -s tests -p 'test_*.py' -v
5. healthcare 用例需原仓库，默认 /Users/whytomato/Desktop/healthcare。
   其他环境设置 HEALTHCARE_SOURCE 指向提交 2f3a21e42641ed4e2a63f536cc0493cfa2ac1a83。
   HTTP 用例只监听 127.0.0.1 随机端口，需要允许本地回环连接。
   python3 -m unittest discover -s tests -p "test_healthcare*.py" -v
   现有 6 个用例，新增原急诊 Agent 到 GP HTTP 提示词的差分测试；固定模型响应，不调用真实 LLM。

执行环境：Node v26.7.0、npm 11.19.0、Python 3.14.7、Temurin 21.0.12.1+1、.NET SDK 10.0.302。
6. Petclinic：python3 tests/run_petclinic.py；脚本使用 work/runtime 下 JDK 和隔离 Maven 缓存，
   以固定提交建立工作副本、加入 tests/petclinic 下差分用例，原仓库不变。
7. eShop：python3 tests/run_eshop.py；脚本固定 SHA 并设置工作区运行时和依赖缓存。
   首次需要网络恢复 NuGet；不需要容器，未运行真实 broker／数据库。
8. 论文电商：python3 tests/run_uncermaster.py；隔离 Maven 工程复制 6 个原始 Kotlin 文件和原 proto，校验字节一致。
   3 个真实 loopback HTTP＋1 个固定信号用例＋3 个 H2 JPA／真实 gRPC 订单用例。
   订单服务直接调用，没有 Kafka；H2 不是 PostgreSQL。原 1.60.1 生成器的 arm64 标记文件实际为 x86，
   因此测试工程使用 gRPC 1.76.0 生成器及直接运行库依赖；原业务文件未改，不等同原部署环境复现。
9. Astronomy Shop Agent 工具：
   python3 -m venv work/runtime/otel-tools-env
   work/runtime/otel-tools-env/bin/python -m pip install --require-hashes -r tests/otel-tools-requirements.txt
   work/runtime/otel-tools-env/bin/python tests/otel_agent_tools_smoke.py
   requirements 为上游锁文件的精确 HTTP 客户端依赖子集；只访问本地合成 HTTP 服务。
   5 个用例不含框架／模型／真实电商后端，独立环境避免改变其他项目依赖。
10. Astronomy Shop 框架边界：
   work/runtime/otel-tools-env/bin/python -m pip install --require-hashes -r tests/otel-framework-requirements.txt
   work/runtime/otel-tools-env/bin/python tests/otel_framework_smoke.py
   4 个用例：500、接受后断连、正常订单、缺少必填参数。
   执行原 MCP 注册代码与 Streamable HTTP；LangChain 仅执行 tool 包装，不含完整 Agent 循环。
   精确版本及 SHA256 取自原 MCP 锁文件，实际环境另见 otel-framework-environment.txt。
   后端仍为合成 HTTP 服务；不把工具 status=success／isError=false 当成订单成功。
上游代码未修改。Medplum npm lock 和支付服务 npm lock 均随固定提交获取。
测试是行为刻画，不是缺陷修复验收；包括对已知问题现状的断言。
没有部署真实医疗服务，没有真实患者数据，没有真实支付，没有 LLM API 调用。

按用户最新要求，本阶段完成仓库筛选；以下仅为可选深入方向，不必逐项测试：
- Petclinic 网关实测已完成；AI 工具 Jackson 异常的可达性仍需核验。
- Medplum 已完成 7 个真实 HTTP／PostgreSQL 用例；订阅投递与缺失许可文本仍可后续核对。
  入口 tests/run_medplum_server.py，依赖准备见 work/prepare_medplum_runtime.py；工作副本 work/replays/medplum-server-39c4978d。
  使用 Medplum 39c4978d683cb4186d1b54b507a8b68d627396b6 的服务端依赖锁文件，npm ci --workspace=@medplum/server --include-workspace-root --ignore-scripts。
  Node 24.21.0、PostgreSQL 16.15.0、Redis 7.4.2；Redis 在工作区 make -j4 BUILD_TLS=no 编译。只监听本地回环，测试结束自动停止。
- eShop 已完成 4 个处理器组件实测；继续验证 PostgreSQL 与 RabbitMQ 边界。
- 论文电商已定位：Man Zhang 等（2026）arXiv:2603.02551 第 5 节脚注 10，man-zhang/microservices-projects/ecommerce。
- 指定电商的 H2／gRPC 重放和 healthcare Agent 提示词传播均已实测；Astronomy Shop 原 HTTP 工具也已完成 5 个用例；另有 4 个框架用例确认失败文本可与成功工具状态并存；模型行为尚未验证。
- python3 work/audit_train_ticket_traces.py 可复查作者 30 份 F1 cancel2.json 的顺序与去重，得到 27 份不同内容。
  生成源码版本未知，不能当作当前 F1 源码的已验证运行数据。
- Train Ticket 材料主分支 ddd6760e00495b3cbca23df794490edfa8cc584d；F1 分支 4d660725abdc138eba1e94ea81c45d91baaa04a6。
  在仓库内 git fetch --depth 1 origin ts-error-process-seq-F1；用 git show <F1-sha>:<path> 读取原分支源码，勿把主分支当成 F1。
- 保留来源、未知与未验证状态，不添加无证据概率，不把运行时错误全当不确定性。
'''
(OUT/'reproduce.txt').write_text(reproduce)
with zipfile.ZipFile(OUT/'research-evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
    for path in sorted((ROOT/'tests').rglob('*')):
        if path.is_file() and not any(x in path.parts for x in ['bin','obj','__pycache__']): z.write(path,str(path.relative_to(ROOT)))
    for path in sorted((ROOT/'work/evidence').rglob('*')):
        if path.is_file() and not path.name.startswith('dotnet-'): z.write(path,str(path.relative_to(ROOT)))
    z.write(ROOT/'work/audit_train_ticket_traces.py','work/audit_train_ticket_traces.py')
    z.write(ROOT/'work/prepare_medplum_runtime.py','work/prepare_medplum_runtime.py')
    for filename in ['build_report.py', 'report_summary.py']:
        z.write(ROOT/'work'/filename, 'work/'+filename)
    z.write(OUT/'restapi-uncertainty-research.html','restapi-uncertainty-research.html')
    z.write(OUT/'research-details.html','research-details.html')
    z.write(OUT/'repository-candidates.json','repository-candidates.json')
    z.write(OUT/'reproduce.txt','reproduce.txt')
print('Wrote report, candidate manifest, reproduction notes and evidence archive.')
