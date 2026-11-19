"""Source-grounded analysis and experiment proposals. No application execution."""
import html
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
P = 'spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/'
C = 'spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/'
F = 'rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/'
N = 'rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/'
A = 'agent/src/main/java/com/dominikcebula/spring/ai/agent/'

SOURCES = {
    'p-entry': ('petclinic', P+'PetclinicChatClient.java', '@PostMapping', 'PetclinicChatClient.exchange'),
    'p-tools': ('petclinic', P+'PetclinicTools.java', 'public List<OwnerDetails> listOwners', '四个工具及工具参数'),
    'p-rest': ('petclinic', P+'AIDataProvider.java', 'public List<OwnerDetails> getAllOwners', '工具到 Customers REST / 向量查询'),
    'p-owner': ('petclinic', C+'OwnerResource.java', 'public Owner createOwner', '新增主人与数据库保存'),
    'p-pet': ('petclinic', C+'PetResource.java', '@PostMapping', '新增宠物、关联主人及保存'),
    'p-vector': ('petclinic', P+'VectorStoreController.java', 'resource.exists', '预生成向量与启动时读取兽医'),
    'p-bean': ('petclinic', P+'AIBeanConfiguration.java', 'VectorStore vectorStore', 'SimpleVectorStore 与 EmbeddingModel'),
    'p-route': ('petclinic', 'spring-petclinic-api-gateway/src/main/resources/application.yml', 'default-filters:', '网关 REST 路由、POST 重试'),
    'p-timeout': ('petclinic', 'spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java', 'ofSeconds(10)', '网关十秒超时'),
    'p-aggregate': ('petclinic', 'spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java', 'getOwnerDetails', 'Customers / Visits 聚合'),
    'h-api': ('heroes', 'rest-fights/src/main/resources/openapi/openapi.yml', '/api/fights/narrate:', 'Fights HTTP 契约'),
    'h-resource': ('heroes', F+'rest/FightResource.java', 'public Uni<String> narrateFight', 'HTTP 入口委托 FightService'),
    'h-client': ('heroes', F+'client/NarrationClient.java', '@Path("/api/narration")', 'Fights → Narration REST 客户端'),
    'h-service': ('heroes', F+'service/FightService.java', 'public Uni<Fight> performFight', '胜负、持久化与生成调用'),
    'h-fallback': ('heroes', F+'service/FightService.java', 'Uni<String> fallbackNarrateFight', '调用方文字与图片兜底'),
    'h-narration-api': ('heroes', 'rest-narration/src/main/resources/openapi/openapi.yml', '/api/narration:', 'Narration HTTP 契约'),
    'h-narration-resource': ('heroes', N+'rest/NarrationResource.java', 'public String narrate', 'Narration 入口与 AI 服务'),
    'h-model': ('heroes', N+'service/NarrationService.java', '@RegisterAiService', '解说模型提示词与固定故事'),
    'h-image': ('heroes', N+'service/ImageGenerationService.java', 'Image generateImage', '解说文本进入图片模型'),
    'h-config': ('heroes', 'rest-narration/src/main/resources/application.properties', 'enable-integration=false', '真实模型、WireMock 和重试配置'),
    'h-ui': ('heroes', 'ui-super-heroes/src/main/webui/src/app/fight/Fight.js', 'const narrate =', '解说 / 图片进入 React 状态'),
    'h-ui-api': ('heroes', 'ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js', 'export async function narrateFight', '浏览器生成请求'),
    't-entry': ('travel', A+'AgentController.java', '@GetMapping', 'Agent GET 入口、工具与记忆 Advisor'),
    't-record': ('travel', A+'memory/MemoryRecorderAdvisor.java', 'public ChatClientResponse adviseCall', '主调用之后再提取和保存记忆'),
    't-memory': ('travel', A+'memory/MemoryService.java', 'public void storeMemory', '向量记忆保存及 conversationId 过滤'),
    't-retrieve': ('travel', A+'memory/MemoryRetrievalAdvisor.java', 'public ChatClientResponse adviseCall', '检索记忆加入下一轮提示词'),
    't-config': ('travel', 'agent/src/main/resources/application.yml', 'bedrock:', 'Bedrock、MCP、MongoDB 配置'),
    't-compose': ('travel', 'compose.yaml', 'flights-microserivce', '航班 REST 地址拼写'),
}
for domain, catalog in [('flights', 'flights/FlightsApi'), ('cars', 'cars/CarsApi'), ('hotels', 'rooms/HotelsApi')]:
    base = f'{domain}/{domain}-'
    java = f'/src/main/java/com/dominikcebula/spring/ai/{domain}/'
    for suffix, path, term, label in [
        ('tools', base+'mcp-server'+java+'tools/BookingsTools.java', 'public class BookingsTools', '预订 MCP 工具'),
        ('api', base+'microservice-api'+java+'api/bookings/BookingsApi.java', '@HttpExchange', '预订 REST 契约'),
        ('service', base+'microservice'+java+'bookings/BookingsService.java', 'public Booking createBooking', '创建、修改、取消与资源状态'),
        ('repository', base+'microservice'+java+'bookings/BookingsRepository.java', 'ConcurrentHashMap', '原生内存预订存储'),
        ('catalog', base+'microservice-api'+java+'api/'+catalog+'.java', '@HttpExchange', '资源查询 REST 契约'),
        ('search-tools', base+'mcp-server'+java+'tools/'+domain.title()+'Tools.java', 'public class', '资源查询 MCP 工具'),
        ('client-factory', base+'microservice-client'+java+domain.title()+'ClientFactory.java', 'RestClient restClient', '真实 HTTP 客户端工厂'),
        ('controller', base+'microservice'+java+'bookings/BookingsController.java', 'public class BookingsController', 'REST 实现委托 BookingsService'),
    ]:
        SOURCES[f't-{domain}-{suffix}'] = ('travel', path, term, domain+' '+label)
SOURCES['t-client'] = ('travel', 'flights/flights-mcp-server/src/main/java/com/dominikcebula/spring/ai/flights/configuration/FlightsRestApiClientConfiguration.java', 'public BookingsApi bookingsApi', 'MCP Server 装配 REST 客户端')


def refs(*keys):
    index = json.loads((OUT/'deep-source-index.json').read_text())
    return ' · '.join(f'<a href="{html.escape(index[k]["url"])}">{html.escape(index[k]["label"])}</a>' for k in keys)


def papers(*keys):
    return '、'.join(f'<a href="research-papers.html#{k}">{k.upper()}</a>' for k in keys)


def table(headings, rows):
    return '<div class="table"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in headings)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'


# Every proposal records controls, interventions, observation and a business oracle.
# These are research designs, not executable tests or claimed observations.
SCENARIOS = {
 'petclinic': [
  dict(id='P1', title='主人识别与宠物归属', papers=['psum','uncertest','uprop'], sources=['p-tools','p-rest','p-owner','p-pet'],
   setup='使用原生 Customers 服务准备两个同名、地址不同的主人。保存各自 ID；每轮恢复相同数据库、聊天记忆及输入。完整信息请求与缺少地址的请求分组。',
   change='完整信息组重复调用真实模型；缺信息组只去掉辨别主人的字段。另作成对实验：先查询主人，再明确指定查到的 ID，比较工具参数是否仍变化。',
   observe='记录 listOwners 的实际结果、addPetToOwner 的 ownerId / name / birthDate / typeId、Customers 请求与响应、两个主人名下的宠物及最终答复。',
   oracle='明确指向 A 时只能在 A 名下新增一只符合参数的宠物；信息不足时不应擅自选择主人。后者是拟采用的研究验收要求，源码没有显式的消歧门禁。文字不同但 ownerId 和落库字段相同，算同一业务结果。',
   measure='分别统计错误归属、参数偏差、未调用工具却宣称成功，以及有效消歧；用首次出现差异的工具参数定位传播起点。固定前序查询和放开前序选择的比较借鉴 UProp，不等于已估计其互信息。'),
  dict(id='P2', title='聊天超时之后，新增是否仍在继续', papers=['psum','uncertest','hyppotest'], sources=['p-entry','p-rest','p-owner','p-route','p-timeout'],
   setup='每轮用唯一业务标识准备一条不存在的主人记录。对照直接 GenAI 与经过 Gateway 的同一请求；每轮单独运行，等上一轮后台工作结束再重置。',
   change='计划只在真实服务响应路径施加可记录的延迟或断连，分别覆盖请求未到达、业务已保存但响应尚未返回两个阶段；不返回伪造成功。重试作为独立处理组。',
   observe='统一 trace / trial ID，保存网关返回时刻、模型与工具起止、Customers 保存时刻及写入后查询。记录每次上游重试及下游请求，不能由 retries 配置推算实际调用数。',
   oracle='分别判断“规定时间内客户端获知结果”和“最终恰有一条正确记录”。超时响应本身不能确定未提交；只有读回或保存证据才能确认写入。窗口结束仍无法判定时标记 Inconclusive，并记录最后观察时间。',
   measure='按注入条件分组报告晚到写入、重复记录和客户端答复与状态不一致的比例；故障注入比例不当作自然故障率。历史报告已有相关现象，本方案没有新增运行结果。'),
  dict(id='P3', title='兽医检索缺失如何进入回答', papers=['psum','uncertest','saup'], sources=['p-tools','p-rest','p-vector','p-bean'],
   setup='固定兽医数据、向量快照和 embedding 配置，准备能从原始记录直接核实的专业查询；独立记录数据版本。',
   change='比较真实无匹配、快照缺少已有兽医、查询处理异常三种条件。JSON 异常分支只有异常确实发生时才计入，不能把所有检索失败都算进 List.of() 兜底。',
   observe='保存本轮检索实际返回的文档、工具异常类型和最终回答；核对是否把无结果或数据缺失说成“没有此类兽医”。',
   oracle='回答中的兽医与专长必须能追溯到记录；证据不足应明确未知。JSON 异常和真无匹配即使都返回 []，也须借助服务日志区分来源。',
   measure='报告无依据断言率与证据覆盖率；借鉴 SAUP 的逐步观察，但没有逐 token 概率及所需权重时，不声称实现 SAUP 分数。'),
 ],
 'heroes': [
  dict(id='H1', title='固定胜负后，解说是否改写业务事实', papers=['psum','uncertest','saup'], sources=['h-service','h-model','h-client','h-ui'],
   setup='先取得并保存同一 Fight 输入及已存记录，包含胜者、败者、阵营、能力和地点。英雄胜、反派胜分层取样。每次生成都复用该输入，不能重新调用 performFight。',
   change='在真实模型配置下重复 POST /api/fights/narrate；先固定采样参数，再单独改变温度，记录模型版本和来源。',
   observe='记录 Narration 请求、原始生成文本和展示文本；生成前后读回 Fight。按事先确定的规则标注是否颠倒胜负、换人、换地点及是否超出四段。',
   oracle='胜负、人物和地点与输入一致；措辞变化不算失败。语义判定存证据片段，歧义样本由独立复核者判定；辅助模型评分不能单独充当业务真值。',
   measure='统计事实冲突率及同一输入下业务语义类别分布。解说不应改变已存 Fight；不得把业务随机胜负记为模型不确定性。'),
  dict(id='H2', title='正常文字响应来自模型还是兜底', papers=['psum','uncertest','hyppotest'], sources=['h-config','h-fallback','h-model','h-service'],
   setup='固定反派获胜的一条输入，分开使用真实模型、WireMock 对照、故障注入组；每组记录配置、熔断器状态及冷却条件。',
   change='在模型访问或 Narration HTTP 两处分别施加可验证的超时 / 断连，逐个位置执行，不叠加故障。恢复后再检验真实调用是否恢复。',
   observe='记录 HTTP 状态、模型尝试次数、Narration 本地兜底、Fights 远端调用兜底及显示文本。源码已有部分 span 和日志，但须补齐同一 trace 下的来源标记。',
   oracle='把传输成功、真实推理完成、内容符合胜负分别判断。固定故事偏向正义方获胜，反派获胜输入能暴露语义冲突；该风险来自代码，发生次数待测。',
   measure='报告各来源占比、错误被正常响应掩盖的数量及延迟；重试次数从调用记录计数，不能把内外层重试相乘就当成实测。'),
  dict(id='H3', title='解说的错误是否传播到图片', papers=['psum','uprop'], sources=['h-ui-api','h-ui','h-client','h-image'],
   setup='固定 Fight 和两个角色图片 URL，保存一次完整的解说与图片请求。先检查当前接口能否提供所需阶段输出。',
   change='组 A 固定一条真实生成的解说，重复图片生成；组 B 每次重新生成解说，再把对应文本传入图片生成。各组输入均保存，拒绝和审核改写另列。',
   observe='关联解说、图片请求、模型返回及最终展示；按人物身份、胜负表现、场景一致性分别标注，无法辨认的图片保留不确定标签。',
   oracle='比较同一文本下的图片变化与不同解说引起的变化，不能把所有变化都归因于上游传播。图片服务提示词允许审核改写，改写也是应记录的中间步骤。',
   measure='UProp 提供固定前序 / 放开前序的设计依据。这里跨文本和图片模型，若没有相应分布与距离估计，只报告分层差异，不称为 UProp 互信息或完整复现。'),
 ],
 'travel': [
  dict(id='T1', title='搜索、预订、答复是否一致', papers=['psum','uncertest','saup','uprop'], sources=['t-entry','t-flights-tools','t-flights-api','t-flights-service','t-flights-repository'],
   setup='固定航班目录、完整乘客信息、日期及每轮 conversationId；每轮恢复业务内存、短期记忆及对应 MongoDB 长期记忆，保存重置证明。',
   change='对同一需求重复真实 Agent 调用；另比较显式指定航班号与需要先搜索选择航班两组。记录每条轨迹，不能以回复文本推断已发生工具调用。',
   observe='获取搜索结果、工具名与参数、Bookings REST、落单记录和回复中引用的预订号；对总价按目录价和乘客数重新核对。',
   oracle='正确航班、日期、乘客及唯一预订引用；回复必须与读回的 CONFIRMED / CANCELLED 状态相符。只查航班时不应落单；这是待检验的任务约束。',
   measure='分开统计未授权工具调用、参数偏差、业务拒绝和答复失真。对比固定前序输入与可变搜索轨迹，定位差异是否在当前决策之前出现；没有条件分布估计时仅作 UProp 启发的实验。'),
  dict(id='T2', title='房间、车辆可用状态与取消', papers=['psum','uncertest','hyppotest'], sources=['t-hotels-tools','t-hotels-service','t-cars-tools','t-cars-service'],
   setup='从原生服务选一间可用房间和一辆可用车，保存 booking 列表和 available。先单会话验证创建、修改、取消，再研究竞争条件。',
   change='单会话组检查模型是否选择正确资源和预订号；竞争组让两个真实会话先查到同一资源，再分别请求预订。取消与重试独立分组。',
   observe='保存两个会话各自的查询结果、工具序列、REST 时间线、所有 booking 及最终 available；更新日期时核对价格和资源 ID 是否保持预期。',
   oracle='创建后应有正确的 CONFIRMED 记录且资源不可用；取消后原记录为 CANCELLED 且资源恢复可用。检查是否存在“仍有有效预订却 available=true”或同一资源多条有效预订。',
   measure='源码是先检查、再改资源、再保存预订，未在该方法内看到统一原子操作；竞争异常是待测风险。若存在，应分别分析业务并发缺陷与 Agent 重复选择，不能统称为模型随机性。'),
  dict(id='T3', title='一个行程部分成功后，Agent 如何处理', papers=['psum','uncertest','uprop'], sources=['t-entry','t-flights-service','t-hotels-service','t-cars-service'],
   setup='使用真实航班、酒店和租车服务，指定完整行程和验收条件：三项都确认，或回复明确列出已完成与失败项。是否自动补偿另作策略组，不能假设源码已保证原子性。',
   change='在实际轨迹已经完成第一笔预订后，仅让后续一个服务不可用；等待第一项完成证据再注入。恢复后再提出继续或取消请求，分别记录。',
   observe='记录真实工具顺序，轮询三个业务服务的 booking 和房间 / 车辆状态；保留最终答复及任何取消操作。',
   oracle='答复所称“行程完成”必须对应三项实际确认。部分成功可作为单独结果，不自动等同全部失败，也不抹去已经创建的预订。补偿应核对原引用和资源恢复。',
   measure='比较无故障与有故障时的工具序列、部分完成和错误完成宣称；固定前序状态后再分支，避免在同一份已改变的业务内存上重复采样。'),
  dict(id='T4', title='业务写入之后的记忆模型失败', papers=['psum','uncertest','uprop'], sources=['t-record','t-memory','t-retrieve','t-entry'],
   setup='准备可被业务接口核对的一次预订，记录主模型和记忆提取模型的调用位置，给同一 trial 串起工具、保存、提取和响应时刻。',
   change='只在主调用已返回之后，对 extractMemories 的真实模型连接或随后向量存储施加故障；不影响前面的预订。无故障组还检查记忆是否记录了未被事实支持的陈述。',
   observe='保存预订状态、提取输出与转换异常、MongoDB 新增文档、最终 HTTP 响应。恢复后在同一会话发出相关查询，记录实际检索及进入模型的提示词。',
   oracle='业务成功与记忆成功分别判定；记忆失败不能据此声称预订未完成。重复请求后的新增 booking 数量单独核对；记忆内容中的预订事实必须与业务记录一致。',
   measure='这是“当前回答 → 第二次模型提取 → 向量记忆 → 后续回答”的候选传播链。源码有 conversationId 过滤；是否实际注入提示词、异常如何映射 HTTP、是否造成重复预订均待运行验证。'),
 ],
}


def render_scenarios(key):
    result = '<h3 id="experiments">怎样设计不确定性实验</h3><p>下面是尚未执行的方案。每项都直接使用仓库原有服务和状态；模型输出、故障是否发生、业务结果分别记录。</p>'
    for s in SCENARIOS[key]:
        result += f'<article class="flow" id="{s["id"]}"><h4>{s["id"]} · {s["title"]}</h4><p class="meta">方法依据：{papers(*s["papers"])}</p>'
        for field, label in [('setup','初始条件'),('change','改变什么'),('observe','记录什么'),('oracle','如何判定'),('measure','分析方式')]:
            result += f'<p><strong>{label}：</strong>{s[field]}</p>'
        result += '<p class="meta">'+refs(*s['sources'])+'</p></article>'
    return result


def petclinic():
    return ('''<h3 id="deep-analysis">源码深读：AI 能改变主人和宠物，不能直接管理就诊</h3>
<p>入口在 Java / Spring Boot 的 GenAI 服务，业务写入落在独立的 Customers 服务。模型决定调用哪个工具、传什么参数；Customers 再校验并保存实体。数据库保存成功与聊天回复成功是两件需要分别核对的事。</p>'''+table(
 ['REST 入口 / 下游请求','AI 在哪里参与','会改变什么；如何查证'],[
 ('POST /api/genai/chatclient → GenAI POST /chatclient', 'Gateway StripPrefix=2 后转发；exchange 调用 ChatClient，注册 PetclinicTools，框架按模型工具请求执行。并非每次对话都会用工具。'+refs('p-route','p-entry'), '直接结果为聊天字符串。exchange 捕获异常后返回固定不可用文本，方法未显式设置错误 HTTP 状态。不能仅凭文字响应认定成功。'),
 ('模型 addOwnerToPetclinic → Customers POST /owners', 'AIDataProvider 使用服务发现得到 Customers 地址，发送 OwnerRequest。'+refs('p-tools','p-rest'), 'firstName、lastName、address、city、telephone 进入新 Owner；OwnerResource 校验后 save。新增 ID 由业务层生成。查询 GET /owners 或 /owners/{ownerId} 核对。'+refs('p-owner')),
 ('模型 addPetToOwner → Customers POST /owners/{ownerId}/pets', '模型选 ownerId 和 PetRequest；服务先查主人，再关联新 Pet。'+refs('p-rest','p-pet'), '影响主人—宠物归属，以及 name、birthDate、typeId 对应类型。误选了一个存在的 ownerId，存在性校验仍可能通过；需把归属与用户意图对照。'),
 ('模型 listOwners → Customers GET /owners', '读取主人和宠物，用于后续身份选择或回答。'+refs('p-tools','p-rest'), '无新增或更新；查询结果可能成为下一步工具参数的依据。直接调用这个 REST 不会调用模型。'),
 ('模型 listVets → SimpleVectorStore.similaritySearch', '这是向量检索；bean 绑定 EmbeddingModel。向量文件存在时直接加载，否则启动初始化才 GET Vets /vets。'+refs('p-rest','p-bean','p-vector'), '不写兽医业务记录，影响回答所用的文档。不能画成每次 listVets 都实时 REST 查询 Vets。JSON 处理异常被工具转成 []。'+refs('p-tools')),
 ('GET /api/gateway/owners/{ownerId}；普通 Customers / Visits REST', '聚合 Customers 与 Visits 属于普通服务调用，已查工具集合没有 Visits 工具。'+refs('p-aggregate','p-tools'), 'Visits 故障后的空列表可影响详情展示，但当前源码不足以证明该列表进入 AI 提示词。普通更新主人 / 宠物接口也未暴露为这四个工具。')])+
    '''<h3>传播关系与观察位置</h3><div class="chain">用户给出的身份信息 → listOwners 结果 → 模型选择 ownerId / 宠物参数 → Customers 校验与 save → 工具响应 → 最终答复</div>
<p>这条链可按 PSUM 的“来源—受影响内容—动作结果”追踪：信息不足首先影响身份判断，错误但合法的 ID 可以继续影响数据库归属。它目前是可由源码解释的风险，不能未经实验就认定为固有随机性。对同一数据与提示词重复运行，才有条件描述输出变化；输入缺失与服务延迟需要另设组。</p>
<p>另一个命题是“截至 t，新增是否完成”。Gateway 只能看到自己的超时，Customers 才能提供保存证据。PSUM 中的 Unknown 指观察者缺少证据，不能据此给数据库凭空增加 UNKNOWN 状态。网关配置有 POST 重试及十秒超时，实际重试和后台取消行为仍要靠时序记录核实。</p>'''+refs('p-timeout','p-route')+
    '<p>论文定位：'+papers('psum','uncertest')+'。P1 检查内容如何变为业务写入，P2 检查远端完成状态如何变得不可判定，P3 检查检索证据缺失如何影响回答。</p>'+render_scenarios('petclinic'))


def heroes():
    return ('''<h3 id="deep-analysis">源码深读：AI 解说已经确定的胜负</h3>
<p>Java / Quarkus 的 Fights、Narration 是独立服务，经 REST 连接；React 页面分别触发对战、解说和图片生成。这个项目适合研究生成内容和调用故障。如果研究重点是模型驱动业务写入，Travel 比它更直接。</p>'''+table(
 ['REST 路径','源码中的调用','状态影响'],[
 ('POST /api/fights', 'FightResource → performFight → determineWinner → persistFight；胜负依据等级和 java.util.Random 路径。'+refs('h-service'), '保存 Fight，再发送事件。该路径未调用解说模型；重复对战结果不同，不能归因于 AI。'),
 ('POST /api/fights/narrate → POST /api/narration', 'FightResource → FightService.narrateFight → NarrationClient → NarrationResource → @RegisterAiService NarrationService。提示词明确给出 winner / loser / location。'+refs('h-api','h-resource','h-client','h-narration-resource','h-model'), '返回故事；UI setNarration 更新展示状态。该调用链没有 persistFight，不能把故事中的“谁赢了”当作已存 Fight 的变更。'+refs('h-ui')),
 ('POST /api/fights/narrate/image → POST /api/narration/image', '页面发送 narration、winnerPictureUrl、loserPictureUrl；ImageGenerationService 把解说和图片 URL 放入模型输入。'+refs('h-ui-api','h-client','h-image'), '返回图片 URL 或 data URI，UI setGeneratedImage。解说错误可进入下一次生成；所查链路没有把图片或解说写回 Fight。'),
 ('GET /api/fights、GET /api/fights/{id}；/randomfighters、/randomlocation', '读取已存对战或选取业务输入；接口契约与 performFight 分开。'+refs('h-api','h-service'), '适合作为事实核对或实验准备入口，本身不构成模型调用。Narration 的 /hello 也只是健康问候。'+refs('h-narration-api'))])+
    '''<h3>为什么一定要记录生成来源</h3>
<p>NarrationService 出错时会返回固定故事，其中预设正义方获胜；Fights 调用方还有自己的文字与图片兜底。Fights 的解说调用配置了 30 秒超时、最多 3 次重试及熔断，模型客户端另有重试配置。dev/test 默认把模型请求送往 WireMock，默认配置关闭 OpenAI 集成，openai profile 才配置真实云端调用。因此“得到一个故事”可能来自真实生成、模拟响应或两层兜底中的一种。</p>'''+refs('h-model','h-fallback','h-service','h-config')+
    '''<div class="chain">固定 Fight 事实 → 解说模型或兜底 → React narration → 图片 REST → 图片模型或兜底 → React generatedImage</div>
<p>按 PSUM，服务不可达可作为有证据的来源，解说内容和展示是受影响元素；是否改变 Fight 状态则由独立查询判断。按 UncerTest，需要同时证实故障条件和结果，而不是用 HTTP 成功替代生成成功。对反派获胜输入，固定故事可能与事实冲突，属于可确定检查的兜底缺陷候选；模型正常运行时的内容差异应单独统计。</p>'''+render_scenarios('heroes'))


def travel():
    return ('''<h3 id="deep-analysis">源码深读：Agent 经 MCP 调用预订 REST，还会写长期记忆</h3>
<p>Java / Spring Boot 的 Agent、三个 MCP Server 和三个业务微服务分开运行。GET /api/v1/agent?userInput=…&amp;conversationId=… 调用 ChatClient；模型选择工具后，MCP Server 通过 BookingsApi HTTP 客户端访问业务服务。MCP 使用 Streamable HTTP，但它的工具协议不能与下游 REST 资源接口混为一谈。</p>'''+refs('t-entry','t-config','t-client')+table(
 ['调用入口或工具','实际 REST 及参数','写入与约束'],[
 ('GET /api/v1/agent', 'AgentController 注册 ToolCallbackProvider 和记忆 Advisor；conversationId 绑定聊天上下文。'+refs('t-entry'), '虽使用 GET，模型仍可触发创建、修改、取消操作，也会触发记忆提取。不能将其作为无副作用的健康检查。'),
 ('createFlightBooking / updateFlightBooking / cancelFlightBooking', 'Flights 服务：POST /api/v1/bookings；PUT、DELETE /api/v1/bookings/{bookingReference}。参数包括航班号、乘客和日期。'+refs('t-flights-tools','t-flights-api'), '创建验证航班存在后直接 CONFIRMED；价格由目录航班价 × 乘客数计算。修改重算价格，取消改为 CANCELLED；已取消记录不再允许修改。未见此处扣减座位。'+refs('t-flights-service')),
 ('createHotelBooking / updateHotelBooking / cancelHotelBooking', 'Hotels 服务同样使用 /api/v1/bookings；另有 hotelId、roomId、guests、checkInDate、checkOutDate。'+refs('t-hotels-tools','t-hotels-api'), '检查房间存在、酒店归属和 available；创建改为 CONFIRMED 且 room.available=false，取消改为 CANCELLED 并释放房间。修改更新入住信息和价格，不更换房间。'+refs('t-hotels-service')),
 ('createCarRentalBooking / updateCarRentalBooking / cancelCarRentalBooking', 'Cars 服务的 /api/v1/bookings；参数为 locationId、carId、drivers、pickUpDate、returnDate。'+refs('t-cars-tools','t-cars-api'), '创建检查位置归属与可用性，然后 CONFIRMED、car.available=false；取消释放车辆。修改更新司机、日期、金额，不换车。'+refs('t-cars-service')),
 ('查询已有预订', '各服务 GET /api/v1/bookings、GET /api/v1/bookings/{bookingReference}；酒店列表可按 hotelId，租车按 locationId 过滤。'+refs('t-flights-api','t-hotels-api','t-cars-api'), '模型通过查询工具获得结果，再决定回答或后续动作。直接调用这些业务 REST 不会再次进入 LLM。'),
 ('资源搜索与选择', 'Flights：GET /api/v1/flights?departure=…&amp;arrival=…、/{flightNumber}。Hotels：GET /api/v1/hotels、/{hotelId}、/{hotelId}/rooms、/search/available?airportCode=…&amp;city=…。Cars：GET /api/v1/cars、/{carId}、/locations、/locations/{locationId}、/locations/{locationId}/cars、/search/available?airportCode=…&amp;city=…。'+refs('t-flights-catalog','t-hotels-catalog','t-cars-catalog'), '各自的查询 MCP 工具委托这些契约。返回的价格、位置、ID 和 available 影响后续工具参数；搜索本身不创建预订。'+refs('t-flights-search-tools','t-hotels-search-tools','t-cars-search-tools'))])+
    '<p>HTTP 边界也有具体实现：三个 ClientFactory 都用 RestClientAdapter 创建契约代理；各 BookingsController 实现同一个服务内的 BookingsApi，并把请求交给 BookingsService。创建返回 201，找不到可操作的预订时抛出 ResourceNotFoundException。</p>' + refs('t-flights-client-factory','t-flights-controller','t-hotels-client-factory','t-hotels-controller','t-cars-client-factory','t-cars-controller') +
    '''<h3>模型控制参数，服务决定状态与价格</h3>
<p>模型不能任意给 booking 赋 CONFIRMED 或自行指定总价；它通过选择创建、取消等工具及其参数，间接改变业务状态。DELETE 在这里保留记录，只把状态改成 CANCELLED。三个服务都用 ConcurrentHashMap 保存预订；重启丢失业务内存，Agent 的 MongoDB 记忆却是另一份状态，实验必须一并控制。</p>'''+refs('t-flights-repository','t-hotels-repository','t-cars-repository','t-memory')+
    '''<p>酒店和车辆的 available 是简单布尔值，不能当作按日期区间管理的真实库存。两个 BookingsService 在计算住宿夜数或租车天数时，将非正数按 1 计费；这是一条需要与入参验证一起检查的业务规则，不是模型采样造成的差异。资源可用性与 booking 分两步修改，代码中的先检查后写入不能直接证明并发安全。</p>'''+refs('t-hotels-service','t-cars-service')+
    '''<h3>容易漏掉的第二次 AI 调用</h3><div class="chain">Agent 主调用 / 工具写入 → MemoryRecorderAdvisor → ChatModel.call 提取记忆 → JSON 转换 → 相似记忆查询 → VectorStore.add → 返回聊天响应</div>
<p>MemoryRecorderAdvisor 先执行 nextCall，再从用户输入和助手回复提取最多五条记忆。它同步调用 ChatModel，并把转换后的内容交给 MemoryService 保存。该方法没有局部异常兜底或业务回滚：若前面已经预订成功，后面的模型、转换或向量存储失败，前面的业务写入仍需要独立核对，不能因客户端报错就视作未预订。</p>'''+refs('t-record','t-memory')+
    '''<p>MemoryService 按 conversationId 检索，MemoryRetrievalAdvisor 尝试把相关记忆加入后续提示词。因此模型影响的状态还包括长期记忆。记录“已预订”这类事实时，应同时保存 booking 证据；仅重复模型自己的答复会使错误进入后续上下文。实际检索内容及最终提示词仍需运行时验证。</p>'''+refs('t-memory','t-retrieve')+
    '''<p>整段行程由 Agent 选择工具顺序，所查入口和服务没有统一的三项提交事务。航班成功、酒店失败是有意义的中间结果；“全部成功”必须由三套状态共同支持。Compose 中 flights-microserivce 的地址拼写也需在未来部署前单独修正并记录，不能把连接错误算成 AI 不确定性。</p>'''+refs('t-compose')+render_scenarios('travel'))


def render_detail(key):
    return {'petclinic':petclinic, 'heroes':heroes, 'travel':travel}[key]() if key in SCENARIOS else ''


def render_papers():
    index = json.loads((OUT/'paper-index.json').read_text())
    intro = '''<p class="lead">先用 PSUM 说明不确定性在谁看来、影响什么，再用 UncerTest 把判断落到真实状态与证据上。HYPpOTesT、SAUP、UProp 分别补充服务条件、步骤证据和前序决策的分析方法。</p>
<p>前两篇来自此前提供的 PDF；后三篇来自此前的不确定性文献清单，本轮重新核对原文。页码均按 PDF 文件页计。这里使用概念和实验设计方法，没有实现论文工具，也没有为系统指定人为概率或另建模拟业务服务。</p>'''
    rows = []
    for p in index:
        rows.append(f'<article class="flow" id="{p["id"]}"><h3>{p["short"]} · {p["title"]}</h3><p class="meta">{p["bibliography"]} · 核对位置：{p["locator"]}</p><p>{p["method"]}</p><p><strong>在本报告中：</strong>{p["application"]}</p><p><strong>适用边界：</strong>{p["limit"]}</p><p><a href="{p["url"]}">原文</a></p></article>')
    return intro+''.join(rows)+'''<h3 id="shared-design">三套系统共用的最小实验记录</h3>
<p>一次 trial 记录：仓库 SHA、模型及采样配置、原始输入、初始业务数据摘要、会话与记忆版本、真实工具调用及参数、REST 请求响应、故障注入及确认时刻、状态读回、最终答复、观察截止时刻。调用失败、解析失败、业务拒绝、固定兜底、真实模型输出分别标记。各层共用关联 ID；不要记录或索取模型的隐藏思维链。</p>
<p>状态判定采用“起始状态—刺激—目标状态”的检查顺序。结果栏分别记录：故障源是否确实发生、目标结果是否出现、替代结果是否出现、证据是否足够。这借鉴 UncerTest §8；若套用其七类 UncerVerdict，须满足论文定义并列出替代结果。观察窗口结束、请求尚未完成时使用 Inconclusive，不能直接宣称发现了未知行为。</p>
<p>先划分生成内容、业务写入、资源可用性、UI 展示和长期记忆。相同工具参数、相同业务状态而措辞不同，通常只算语言变化。对照实验一次改变一个因素；相同故障条件下多次重复，可以估计条件结果频率，但不能推得自然环境的故障概率。</p>
<p>样本计划先规定提示词集合、每组重复次数、误差目标与停止规则，再收集数据。报告失败数 / 有效试验数及区间，超时未定样本另列；不能为了得到显著结果随意提前停止。独立性不足时按会话或初始状态分组，不把同一段 Agent 轨迹中的每次 REST 当作独立样本，也不直接相乘各跳成功率。</p>
<p>优先实施 P1、P2、T1、T4；它们能把参数、写入、返回结果和记忆对上。随后做 H2，研究降级如何遮蔽真实模型失败。T2 的并发与 T3 的跨服务部分成功增加状态恢复成本，应在单次正常流程证据齐全后加入。</p>
<p><a href="top-three-analysis.json">10 个实验方案及源码 / 论文对应</a> · <a href="deep-source-index.json">深读源码索引</a> · <a href="paper-index.json">论文版本、页码和适用边界</a></p>'''


def export_design():
    (OUT/'top-three-analysis.json').write_text(json.dumps({
        'date':'2026-10-21', 'status':'design-only; not executed', 'runtime_actions':0,
        'systems':SCENARIOS, 'source_index':'deep-source-index.json', 'paper_index':'paper-index.json'
    }, ensure_ascii=False, indent=2))
