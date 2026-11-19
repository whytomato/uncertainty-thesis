"""Selection criteria for repository-to-SysML v2 uncertainty-model research."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent

# These are source-review judgments, not results from an implemented extractor.
ASSESSMENTS = {
 'petclinic': {
  'reason':'首选样本。服务目录、Spring REST 注解、工具声明和实体保存位置都较集中，可以从同一仓库追踪服务组成、调用和数据变化。',
  'extract':'Gateway 路由与聚合、GenAI 工具到 Customers REST、Owner / Pet 字段及保存动作、超时与空列表分支。',
  'boundary':'服务发现地址和模型实际选择的工具需要结合配置或运行证据；Visits 聚合与 AI 工具是两条路径。源码不能给出各结果的发生概率。',
  'role':'第一套完整分析样本',
  'sources':['p-route','p-tools','p-rest','p-owner','p-pet','p-aggregate'],
 },
 'heroes': {
  'reason':'适合与 Petclinic 并列做首批样本。OpenAPI、REST 客户端、故障处理注解和生成服务边界明确，便于核对自动提取的调用关系。',
  'extract':'Fights / Narration 的 API 契约、REST 调用、超时与重试、两层兜底，以及解说进入图片生成的依赖。',
  'boundary':'业务胜负由普通代码计算并保存，AI 输出只进入解说和图片展示。生成式接口实现、运行 profile 和 gRPC / Kafka 支路需单独识别。',
  'role':'接口与异常分支对照样本',
  'sources':['h-api','h-client','h-service','h-model','h-image','h-config'],
 },
 'travel': {
  'reason':'适合在首批样本之后覆盖 Agent。工具、HTTP 契约、控制器和预订状态相互对应，还能追踪回答进入长期记忆的路径。',
  'extract':'Agent → MCP 工具 → REST 代理 → BookingsService；创建 / 取消状态、房间和车辆 available、记忆提取与存储。',
  'boundary':'源码给出可用工具及条件，实际调用顺序由模型选择。三项预订没有统一提交事务；预订内存和 MongoDB 记忆需分别表示。',
  'role':'动态工具选择与状态依赖扩展',
  'sources':['t-entry','t-flights-tools','t-flights-api','t-flights-controller','t-hotels-service','t-cars-service','t-record','t-memory'],
 },
 'banking': {
  'reason':'补充银行业务及跨语言调用。AI 查询工具和转账服务都有明确 REST 入口，但两者不能直接拼成同一条 Agent 写入链。',
  'extract':'聊天查询工具、账户 / 交易接口、Transfer 发起借记和贷记的顺序调用。',
  'boundary':'已查聊天工具未确认转账写入能力；AI 配置和内存业务模式需从部署配置识别。',
  'role':'跨语言业务查询扩展',
 },
 'shopping': {
  'reason':'结构较小，适合补充工具参数到订单金额的依赖；与 Travel 结构相近，不宜当作独立架构的代表。',
  'extract':'Products / Orders 服务、MCP 工具、订单 REST、单价与数量到总额的计算关系。',
  'boundary':'请求价格被业务层使用，不代表模型输出正确；内存订单与真实支付必须区分。',
  'role':'参数与业务字段依赖扩展',
 },
 'aks-store': {
  'reason':'适合补充 Rust、Python、JavaScript、Go 混合仓库及异步处理。AI HTTP 代理明确，生成与保存之间还经过客户端。',
  'extract':'Product → AI REST、客户端保存商品、Order → RabbitMQ → Makeline 的消息与状态关系。',
  'boundary':'AI 生成和订单处理是不同支路；不能仅凭同属电商流程就建立模型输出到所有订单状态的传播关系。',
  'role':'多语言及消息处理扩展',
 },
 'smartfix': {
  'reason':'适合补充编排服务中的异常与默认值处理，尤其是下游失败后继续执行的分支。',
  'extract':'编排器的服务调用、错误转为空对象、安全结果默认值、离线合成路径。',
  'boundary':'业务调用需结合编排配置解析；默认值与合成结果是代码行为，不能直接标注为模型随机输出。',
  'role':'编排与默认值分支扩展',
 },
 'eshop': {
  'reason':'服务和业务状态丰富，适合作为后续较大样本；可选 AI、gRPC 和事件总线增加了跨项目解析范围。',
  'extract':'聊天工具到商品 / 购物车服务，以及订单、库存校验、付款事件与扣减动作。',
  'boundary':'AI 由 AppHost 开关控制，聊天工具不含支付；事件传播不能简化成连续 REST 调用。',
  'role':'可选 AI 与事件状态扩展',
 },
 'otel': {
  'reason':'适合覆盖 REST、gRPC 与可观测性资料，服务和语言较多，先做它会扩大自动分析范围。',
  'extract':'Agent checkout 工具到前端 REST、REST 到 gRPC、支付后配送及错误转换。',
  'boundary':'默认 VCR 回放与真实模型需分开；不能只读 Python Agent 就还原后续业务状态。',
  'role':'跨协议与大规模仓库扩展',
 },
 'boutique': {
  'reason':'适合补充可选 RAG 服务及检索依赖，购物助手与下单业务的联系弱于前三个。',
  'extract':'购物助手部署配置、图片描述、向量检索和商品 ID 返回路径。',
  'boundary':'普通部署不一定启用助手；推荐结果没有直接证明订单状态变化，云模型名称也不证明当前可用。',
  'role':'RAG 与可选组件扩展',
 },
}


def render_fit(key, refs):
    item = ASSESSMENTS[key]
    evidence = '<p class="meta">'+refs(*item['sources'])+'</p>' if item.get('sources') else ''
    return ('<h3 id="modeling-fit">对自动生成不确定性模型的价值</h3>'
            f'<p><strong>源码依据：</strong>{item["extract"]}</p>'
            f'<p><strong>提取边界：</strong>{item["boundary"]}</p>'+evidence)


def render_criteria():
    return '''<p class="lead">研究目标是从代码和仓库资料自动生成不确定性模型，以 SysML v2 表达。选库先看结构、调用和状态能否追溯到源码，再看这些关系是否包含值得表达的不确定性。</p>
<p>首批建议用 Petclinic 和 Quarkus Super Heroes。两者都以 Java 为主，REST 和故障处理位置清楚，可以先控制语言与框架范围。Travel 随后加入，用来覆盖模型选择工具、MCP 转 REST 和长期记忆。这是样本选择建议，尚未验证自动提取器或 SysML v2 生成器。</p>
<h3>筛选看什么</h3>
<ul><li>服务边界有部署文件、目录和调用代码支持，能区分独立业务服务与数据库、网关等基础设施。</li>
<li>REST 路由、请求类型、客户端和处理函数能相互对应；MCP、gRPC 和消息调用各自保留协议身份。</li>
<li>AI 的输入、输出、工具参数或检索结果能继续追到后续动作与状态；仅出现模型依赖包还不够。</li>
<li>异常、超时、重试、兜底、数据缺失及状态条件有具体代码，可作为识别不确定性来源和影响关系的依据。</li>
<li>固定提交、配置和源码行号可保留在生成结果的证据索引中；动态路由、反射、生成代码和环境配置造成的缺口能够明确指出。</li></ul>
<h3>哪些结论不能由源码直接给出</h3>
<p>源码通常能说明某条调用或异常分支存在，却不能证明它实际发生过，也不能给出发生概率、模型置信度或全部工具执行顺序。生成模型时应区分代码事实、依据代码提出的候选关系，以及仍缺证据的部分。不能把每个异常都直接归为随机不确定性，也不能用一个成功率补齐未知信息。</p>
<p>SysML v2 是输出语言，不确定性的语义与传播依据仍需明确。这里保留服务组成、接口、动作、状态和依赖这些选库线索；具体映射规则、自动生成实现与实验方法另行确定。</p>
<p>Travel 与 Shopping 的结构相近，扩充样本数量时应控制这种重复。历史实测只用于说明仓库曾运行到什么程度，不决定其建模价值，也不证明自动生成模型的正确性。</p>'''


def export_selection():
    ranking = json.loads((OUT/'priority-ranking.json').read_text())
    data = {'purpose':'从代码和仓库自动生成不确定性模型，以 SysML v2 表达',
            'status':'source-screening; extraction and generation not implemented',
            'runtime_actions':0, 'items':{r['id']:ASSESSMENTS[r['id']] for r in ranking['items']}}
    (OUT/'repository-modeling.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    (OUT/'top-three-analysis.json').write_text(json.dumps({**{k:v for k,v in data.items() if k!='items'},
        'systems':{k:data['items'][k] for k in ranking['recommended']}},ensure_ascii=False,indent=2))
