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
<p>这条链可按 PSUM 的“来源—受影响内容—动作结果”追踪：信息不足首先影响身份判断，错误但合法的 ID 可以继续影响数据库归属。它目前是可由源码解释的风险，不能未经实验就认定为固有随机性。模型实际选择与结果分布需要额外证据，不能从工具声明直接推定。</p>
<p>另一个命题是“截至 t，新增是否完成”。Gateway 只能看到自己的超时，Customers 才能提供保存证据。PSUM 中的 Unknown 指观察者缺少证据，不能据此给数据库凭空增加 UNKNOWN 状态。网关配置有 POST 重试及十秒超时，实际重试和后台取消行为仍要靠时序记录核实。</p>'''+refs('p-timeout','p-route')+
    '<p>论文定位：'+papers('psum','uncertest')+'。选库时关注参数到业务写入的依赖，以及错误处理是否改变了结果含义。</p>')


def heroes():
    return ('''<h3 id="deep-analysis">源码深读：AI 解说已经确定的胜负</h3>
<p>Java / Quarkus 的 Fights、Narration 是独立服务，经 REST 连接；React 页面分别触发对战、解说和图片生成。OpenAPI、REST 客户端和异常处理为自动提取提供了明确位置。AI 对状态的影响范围也容易与普通业务代码区分。</p>'''+table(
 ['REST 路径','源码中的调用','状态影响'],[
 ('POST /api/fights', 'FightResource → performFight → determineWinner → persistFight；胜负依据等级和 java.util.Random 路径。'+refs('h-service'), '保存 Fight，再发送事件。该路径未调用解说模型；重复对战结果不同，不能归因于 AI。'),
 ('POST /api/fights/narrate → POST /api/narration', 'FightResource → FightService.narrateFight → NarrationClient → NarrationResource → @RegisterAiService NarrationService。提示词明确给出 winner / loser / location。'+refs('h-api','h-resource','h-client','h-narration-resource','h-model'), '返回故事；UI setNarration 更新展示状态。该调用链没有 persistFight，不能把故事中的“谁赢了”当作已存 Fight 的变更。'+refs('h-ui')),
 ('POST /api/fights/narrate/image → POST /api/narration/image', '页面发送 narration、winnerPictureUrl、loserPictureUrl；ImageGenerationService 把解说和图片 URL 放入模型输入。'+refs('h-ui-api','h-client','h-image'), '返回图片 URL 或 data URI，UI setGeneratedImage。解说错误可进入下一次生成；所查链路没有把图片或解说写回 Fight。'),
 ('GET /api/fights、GET /api/fights/{id}；/randomfighters、/randomlocation', '读取已存对战或选取业务输入；接口契约与 performFight 分开。'+refs('h-api','h-service'), '适合作为事实核对或实验准备入口，本身不构成模型调用。Narration 的 /hello 也只是健康问候。'+refs('h-narration-api'))])+
    '''<h3>为什么一定要记录生成来源</h3>
<p>NarrationService 出错时会返回固定故事，其中预设正义方获胜；Fights 调用方还有自己的文字与图片兜底。Fights 的解说调用配置了 30 秒超时、最多 3 次重试及熔断，模型客户端另有重试配置。dev/test 默认把模型请求送往 WireMock，默认配置关闭 OpenAI 集成，openai profile 才配置真实云端调用。因此“得到一个故事”可能来自真实生成、模拟响应或两层兜底中的一种。</p>'''+refs('h-model','h-fallback','h-service','h-config')+
    '''<div class="chain">固定 Fight 事实 → 解说模型或兜底 → React narration → 图片 REST → 图片模型或兜底 → React generatedImage</div>
<p>按 PSUM，服务不可达可作为有证据的来源，解说内容和展示是受影响元素；是否改变 Fight 状态则由独立查询判断。UncerTest 提醒分析者分开保留故障条件与结果证据。对反派获胜输入，固定故事可能与事实冲突，属于可确定检查的兜底缺陷候选；源码本身无法给出模型正常生成时的内容分布。</p>''')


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
<p>模型不能任意给 booking 赋 CONFIRMED 或自行指定总价；它通过选择创建、取消等工具及其参数，间接改变业务状态。DELETE 在这里保留记录，只把状态改成 CANCELLED。三个服务都用 ConcurrentHashMap 保存预订；重启丢失业务内存，Agent 的 MongoDB 记忆却是另一份状态，自动分析时应保留这两种存储的区别。</p>'''+refs('t-flights-repository','t-hotels-repository','t-cars-repository','t-memory')+
    '''<p>酒店和车辆的 available 是简单布尔值，不能当作按日期区间管理的真实库存。两个 BookingsService 在计算住宿夜数或租车天数时，将非正数按 1 计费；这是一条需要与入参验证一起检查的业务规则，不是模型采样造成的差异。资源可用性与 booking 分两步修改，代码中的先检查后写入不能直接证明并发安全。</p>'''+refs('t-hotels-service','t-cars-service')+
    '''<h3>容易漏掉的第二次 AI 调用</h3><div class="chain">Agent 主调用 / 工具写入 → MemoryRecorderAdvisor → ChatModel.call 提取记忆 → JSON 转换 → 相似记忆查询 → VectorStore.add → 返回聊天响应</div>
<p>MemoryRecorderAdvisor 先执行 nextCall，再从用户输入和助手回复提取最多五条记忆。它同步调用 ChatModel，并把转换后的内容交给 MemoryService 保存。该方法没有局部异常兜底或业务回滚：若前面已经预订成功，后面的模型、转换或向量存储失败，前面的业务写入仍需要独立核对，不能因客户端报错就视作未预订。</p>'''+refs('t-record','t-memory')+
    '''<p>MemoryService 按 conversationId 检索，MemoryRetrievalAdvisor 尝试把相关记忆加入后续提示词。因此模型影响的状态还包括长期记忆。记录“已预订”这类事实时，应同时保存 booking 证据；仅重复模型自己的答复会使错误进入后续上下文。实际检索内容及最终提示词仍需运行时验证。</p>'''+refs('t-memory','t-retrieve')+
    '''<p>整段行程由 Agent 选择工具顺序，所查入口和服务没有统一的三项提交事务。航班成功、酒店失败是有意义的中间结果；“全部成功”必须由三套状态共同支持。Compose 中 flights-microserivce 的地址拼写也需在未来部署前单独修正并记录，不能把连接错误算成 AI 不确定性。</p>'''+refs('t-compose'))


def render_detail(key):
    return {'petclinic':petclinic, 'heroes':heroes, 'travel':travel}[key]() if key in {'petclinic','heroes','travel'} else ''


def render_papers():
    index = json.loads((OUT/'paper-index.json').read_text())
    result = '<p class="lead">PSUM-SysML v2 为不确定性的表达提供参考。选库时关注源码能否支持来源、受影响元素与传播关系，并为这些判断保留证据。</p><p>下面保留此前五篇论文与当前选库任务的联系。这里只说明它们怎样帮助判断仓库是否适合研究，不展开实验方案；页码和原文版本保留在论文索引中。</p>'
    for p in index:
        result += f'<article class="flow" id="{p["id"]}"><h3>{p["short"]}</h3><p>{p["title"]}</p><p class="meta">{p["bibliography"]} · {p["locator"]}</p><p>{p["selection_relevance"]}</p><p>{p["selection_limit"]}</p><p><a href="{p["url"]}">原文</a></p></article>'
    return result + '<p><a href="paper-index.json">论文版本与位置</a> · <a href="deep-source-index.json">前三个仓库的源码依据</a></p>'
