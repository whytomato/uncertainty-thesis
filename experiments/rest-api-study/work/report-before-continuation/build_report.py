"""Build a standalone Chinese report from frozen evidence; stdlib only."""
from pathlib import Path
import json,html,re
O=Path(__file__).resolve().parent
H=html.escape
refs=json.loads((O/'source-index.json').read_text())
heads=json.loads((O/'evidence/upstream-heads.json').read_text())
ranking=json.loads((O/'baseline-priority-ranking.json').read_text())['items']
def a(url,label):return f'<a href="{H(url,quote=True)}">{H(label)}</a>'
def src(repo,end,term=None,label=None):
 r=next(r for r in refs if r['repo']==repo and r['path'].endswith(end))
 text=(O/r['local']).read_text().splitlines();line=next((i for i,t in enumerate(text,1) if term and term in t),1)
 return a(r['url']+f'#L{line}',label or f'{Path(end).name}:{line}')
def ev(name,label='运行记录'):return a('evidence/'+name,label)
def table(headers,rows):return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def section(id,title,body):return f'<section id="{id}"><div class="section-title"><span>{len(sections)+1:02}</span><h2>{title}</h2></div>{body}</section>'
sections=[]
names={'petclinic':'Spring Petclinic Microservices','heroes':'Quarkus Super Heroes','travel':'Spring AI Travel Agent','banking':'Online Banking Demo','shopping':'Spring AI Shopping Agent','aks-store':'AKS Store Demo','smartfix':'SmartFix','eshop':'dotnet/eShop','otel':'OpenTelemetry Astronomy Shop','boutique':'Online Boutique'}
def p(t):return '<p>'+t+'</p>'
sections.append(section('decision','选库结论与本轮进展',p('<strong>继续以 Petclinic 为首个样本，Travel 用于补充 MCP 工具与预订状态，Quarkus 用于补充随机胜负、AI 解说和多层降级。</strong> 三者的源码关系各有侧重，原来的主选范围仍合适。实际推进时先使用已验证的 Petclinic 链路和 Travel 业务/MCP 链路；Quarkus 保留为待运行的对照样本。')+p('本轮不是重新罗列仓库：核对了十个候选及一个配置仓库的远端 HEAD，复跑 Petclinic，新增 Travel 六服务运行，比较 Petclinic 新旧提交，并检查论文配套仓库。已有 <strong>15 个不同的进程级 smoke 用例</strong>通过；其中部分用例专门复现原版缺陷。Travel 自带的 <strong>118 个测试</strong>也通过。两组数字分别统计，不能理解为 133 个端到端业务场景。')+table(['对象','本轮做到哪里','尚未取得的证据'],[
['Petclinic','Config、Eureka、Gateway、Customers、Visits、Vets、GenAI 七个真实进程；REST 写入、聚合、真实模型工具写入、故障恢复；另对照新版 Customers。','未验收聊天浏览器交互、兽医向量检索、云模型；完整版运行使用旧报告固定提交，新版只运行 Customers 对照。'],
['Travel','原始三业务服务 + 三 MCP 服务；标准 MCP 建连、发现工具、创建/读回/取消；库存标志恢复；重启丢失预订状态。','中央 Agent、AWS Bedrock、MongoDB Atlas 向量记忆和浏览器聊天未运行。'],
['Quarkus','复核 Narration、FightService、配置、测试与最新提交差异。','未启动应用、未运行 Quarkus 测试、未调用真实生成模型。'],
['其余七个候选','核对远端版本，继承上版源码筛选依据；保留各自作用和限制。','本轮未重新部署，也未把上次 AKS 的运行记录算成本次成功。']])+p('研究对象仍是不确定性模型，SysML v2 是表达语言。当前产出是选库结论、源码依据和可重跑的运行证据；自动提取器、模型生成器及 SysML v2 解析验收尚未实现。')))
rows=[]
roles={
'petclinic':'首个样本。REST、工具参数、实体保存与聚合故障都有真实证据。',
'heroes':'机制对照。随机胜负与模型叙述可以区分，适合研究降级内容与既定结果的关系。',
'travel':'第二个落地样本。MCP 到 REST 的映射清楚，但预订是简化内存状态。',
'banking':'扩展候选。聊天查询与转账借贷链分开分析，不能拼成未经证实的 Agent 转账。',
'shopping':'扩展候选。工具参数到订单金额的依赖较短，但与 Travel 同源结构相近。',
'aks-store':'异步与多语言对照。AI 生成描述和客户端保存是两步；订单链另经队列。',
'smartfix':'默认值与错误处理对照。需重点检查下游异常是否被空对象、规则或离线文本掩盖。',
'eshop':'后续大样本。HTTP、gRPC、事件共同驱动业务，分析成本高于前三者。',
'otel':'跨协议与观测对照。固定版本的模型回放必须标识，不能当真实模型输出。',
'boutique':'RAG 对照。图片推荐与核心下单链联系较弱，AI 助手依赖额外云资源。'}
for r in ranking:
 id=r['id']; head=next(x for x in heads if x['id']==id)
 evidence='；'.join(a(e['url'],Path(e['path']).name) for e in r['evidence'][:2])
 status='本轮实测' if id in ['petclinic','travel'] else ('本轮源码复核' if id=='heroes' else '继承源码筛选')
 rows.append([f'<b>{r["rank"]}. {a(head["remote"].removesuffix(".git"),names[id])}</b><br><small>{status}</small>',H(r['rest'])+'<br>'+H(r['internal_ai']),roles[id]+'<br><small>'+evidence+'</small>'])
sections.append(section('candidates','十个候选的保留理由',p('沿用旧报告的源码适用性排序，不用本次跑通数量替代研究价值。下表中第 4—10 项属于继承材料，本轮只刷新远端版本；对应源码链接仍指向旧报告固定提交。')+table(['候选与证据层级','调用与 AI 参与方式','建议与源码入口'],rows)))
pet_body=p('主要业务链：<code>Gateway → Customers（主人/宠物）→ Visits（聚合就诊）</code>；AI 写入链：<code>/chatclient → ChatClient → PetclinicTools → Customers REST → HSQLDB</code>。工具中没有 Visits 写入工具，提示词提到 visits 不等于具备相应能力。'+src('petclinic','genai/PetclinicTools.java','@Tool')+'。')
pet_body+=table(['实测现象','源码原因与判断','最小处理建议'],[
['Visits 停机前有 4 条就诊；停机后 HTTP 200、0 条；重启后恢复。<br>'+ev('petclinic-results.json'),src('petclinic','web/ApiGatewayController.java','emptyVisitsForPets')+' 把下游失败替换为空列表。调用者无法从响应区分“没有记录”与“没有取到记录”。','不要把错误当成空数据。最简做法是保留失败状态；若页面必须展示部分资料，再显式附带 visits 获取状态。'],
['网关在 10.011 秒返回 503，之后仍读到新增主人。<br>'+ev('petclinic-extended-results.json'), src('petclinic','api/ApiGatewayApplication.java','timeoutDuration')+' 配置的 10 秒时限先结束请求，下游模型/工具仍可能完成。503 只能说明调用者未及时取得成功响应，不能证明数据库没有写入。','对写操作保留可查询的请求标识；重试前核实状态。若修复服务，增加幂等约束，不能只延长超时。'],
['模型端点真实不可达时，GenAI 返回 HTTP 200 和“Chat is currently unavailable…”文本。<br>'+ev('petclinic-failures-results.json'),src('petclinic','genai/PetclinicChatClient.java','catch (Exception')+' 捕获全部异常后返回 String，成功与异常共用 200。','使用准确的错误状态与结构化错误类型。友好提示可保留，不能替代机器可判断的失败信号。'],
['同一就诊日期 2026-10-20：上海时区创建响应为20日、重新查询为19日；UTC 查询仍为20日。<br>'+ev('petclinic-dates-results.json'),src('petclinic','visits/model/Visit.java','TemporalType.TIMESTAMP')+' 实体用 Date/TIMESTAMP，HSQLDB 列却是 DATE，两者混用；数据库往返与时区解释产生差异。已确认是时区相关的确定性问题，未将它归因于模型。','日期业务优先使用 LocalDate / DATE，并保留多时区往返测试。单改显示格式不能证明持久化语义已修正。'],
['自然语言注册（没有指定工具名）实际产生一条主人记录；另有指定工具的注册、添加宠物测试。<br>'+ev('petclinic-failures-results.json'), '通过业务 API 读回记录和归属；不只检查回答是否说“成功”。自然语言用例与强约束工具用例分别记载。','可作为首条 AI→工具→业务状态样本；单次 smoke 不提供成功概率、回答质量分布或泛化保证。']])
pet_body+='<h3>版本变化：旧 ID 问题已修复，主人路径校验仍缺失</h3>'+p('旧版 <code>1d76b00d</code> 在 URL 指向宠物 A、请求体 <code>id</code> 指向宠物 B 时实际修改 B。最新上游 <code>e8b747ab</code> 删除请求体 ID，并使用路径中的 <code>petId</code>，本次构建后实测修改 A、保持 B 不变。'+src('petclinic-current','web/PetResource.java','processUpdateForm')+'；'+ev('petclinic-versions-results.json','新旧运行对照')+'。')+p('两个版本都接受 <code>/owners/999999/pets/&lt;实际宠物ID&gt;</code> 并返回 204；真实记录也被更新。原因是路径仍为 <code>/owners/*/pets/{petId}</code>，主人段没有绑定或校验。应绑定 ownerId，并校验宠物归属；这属于资源关联完整性缺口。本次没有据此宣称已证明生产系统的权限绕过。')
sections.append(section('petclinic','Petclinic：已跑通的链路与边界问题',pet_body))
travel=p('六个进程分别是 cars / flights / hotels 的业务服务和 MCP Server。通过 <code>initialize → notifications/initialized → tools/list → tools/call</code> 调用原始工具；工具再调用真实 REST 和内存仓库。发现工具数为 Cars 11、Flights 7、Hotels 9。<strong>测试客户端明确选择工具，不能代表中央 Agent 自主选择工具已经跑通。</strong>')
travel+=table(['检查','本轮结果','原因与建议'],[
['三领域创建、读回和取消','酒店、租车、航班均完成 MCP 写入并通过 REST 读回；取消后状态为 CANCELLED。酒店/车辆 available 在预订后为 false，取消后恢复 true。','说明 MCP→REST→状态链可用。业务身份、真实库存或支付不在该示例的验收范围。'],
['酒店倒置日期与空住客','入住 2027-02-10、退房 2027-02-01、guests=[]，HTTP 201、CONFIRMED，总价 450（一晚）。',src('travel','hotels/bookings/BookingsService.java','numberOfNights <= 0')+' 将非正天数压成1，入口没有拒绝空住客。应先校验日期与人数，删除掩盖非法日期的默认一天分支。'],
['租车倒置日期与空驾驶人','取车 2027-02-10、还车 2027-02-01、drivers=[]，HTTP 201、CONFIRMED，总价45（一天）。',src('travel','cars/bookings/BookingsService.java','numberOfDays <= 0')+' 存在同类分支。保留合法一日租期的规则，但不要自动把负时长改成合法订单。'],
['空航班与空旅客','flightNumbers=[]、passengers=[]，HTTP 201、CONFIRMED、金额0。',src('travel','flights/bookings/BookingsService.java','validateFlightsExist')+' 对空集合没有迭代，空价格求和为0。应拒绝空集合，并校验真实领域条件。'],
['不同日期的同一房间','已有2月预订后，4月的不重叠预订仍失败，HTTP 500。','全局 available 布尔值不区分日期区间，IllegalArgumentException 又没有映射为明确业务错误。作为简化样本可保留并标注；若宣称真实订房，则需按日期检查占用，不能靠扩大默认值掩盖。'],
['进程重启后的预订','Flights 重启前2条预订，重启后0条。',src('travel','flights/bookings/BookingsRepository.java','ConcurrentHashMap')+' 存储仅在进程内。后续重复实验需要重新建立业务状态；Agent 的 MongoDB 记忆不能替代预订事实源。']])
travel+=p(ev('travel-results.json','完整 HTTP/MCP 请求与响应')+' · '+ev('travel-test.log','6 个 smoke 用例')+' · '+ev('travel-upstream-tests.json','118 个上游测试结果')+'。上游测试通过与上述问题并不矛盾：现有测试覆盖正常调用和若干错误分支，没有验证这里新增的全部输入条件。')
travel+='<h3>部署与中央 Agent 仍需单独处理</h3>'+p('原始 Compose 的 <code>FLIGHTS_API_BASE_URI</code> 指向 <code>flights-microserivce</code>，而服务名为 <code>flights-microservice</code>，存在拼写不一致。'+src('travel','compose.yaml','flights-microserivce')+'。本次用上游已有配置入口设置回环地址，运行的是原始六个 JAR，没有执行 Compose，也没有把该配置修正伪装成 Compose 验收。')+p('中央 Agent 的实际依赖是 Bedrock Converse、Bedrock embedding、MCP Client、MongoDB 聊天记忆及 Atlas 向量检索。'+src('travel','agent/pom.xml','bedrock-converse')+'。本次没有调用云账户，也没有把模型替换成固定答案。记忆记录器在主调用返回后继续抽取和存储记忆，这条调用关系已核对源码；实际记忆质量、隔离及其失败对回答的影响尚未验证。'+src('travel','memory/MemoryRecorderAdvisor.java','extractAndStoreMemories')+'。')
sections.append(section('travel','Travel：MCP 已跑通，预订语义仍很简化',travel))
q=json.loads((O/'evidence/quarkus-review.json').read_text())
quarkus=p('Quarkus 的价值在于把几种来源分得较清楚：FightService 根据等级和 Random 计算胜负，Narration 接收已确定的胜负再生成解说。<strong>LLM 不负责决定这条业务链中的胜者。</strong> '+src('heroes','fight/service/FightService.java','random.next')+'。') if any(r['path'].endswith('fight/service/FightService.java') for r in refs) else p('Quarkus 的价值在于把几种来源分得较清楚：FightService 根据等级和 Random 计算胜负，Narration 接收已确定的胜负再生成解说。LLM 不负责决定这条业务链中的胜者。'+ev('quarkus-review.json','逐项源码定位')+'。')
quarkus+=table(['路径','核对结果','对研究的影响'],[
['默认 / dev / test','默认 <code>enable-integration=false</code>；dev/test 将 OpenAI 兼容地址指向 WireMock。'+src('heroes','rest-narration/src/main/resources/application.properties','enable-integration=false'),'返回200、看到故事或上游测试通过，都不足以证明调用了真实模型。每次记录 profile、provider、端点和是否回放。'],
['Narration 内层 fallback',src('heroes','narration/service/NarrationService.java','narrateFallback')+' 返回固定故事，不使用 fight 参数，并宣称正义获胜。','当业务结果是反派获胜时，固定内容可与输入冲突。这是源码可证明的分支风险，本轮没有声称运行触发过它。最小处理是明确降级原因，避免生成无依据的胜负叙述。'],
['Fights 外层 fallback','调用 Narration 失败后返回明确的连接失败提示。详见 '+ev('quarkus-review.json')+'。','这种提示与伪造正常故事不同，不应因为都叫 fallback 就一并删除。'],
['WireMock 测试','固定故事与任意输入战斗并不绑定；部分测试断言预设文本相等。','能证明协议、映射和异常路径，不能证明模型遵从输入、内容安全或语义正确。']])
quarkus+=p('已检查最新上游 <code>e195d0a3</code> 与基线 <code>0d5a6a32</code>：Narration src/pom 与 Fights src 没有变化。本轮未运行的具体原因是缺少仓库要求的 Quarkus Dev MCP 工具、没有应用 JAR 或容器运行时，8087 也没有运行中的服务。仓库 '+a(q['runtime']['instructions']['url'],'AGENTS.md')+' 明确规定 “Do NOT run Maven/Gradle commands manually.”，因此没有绕过该要求。'+ev('quarkus-review.json','环境检查和完整源码审查记录')+'。')
sections.append(section('quarkus','Quarkus：保留为机制对照，不计入运行成功',quarkus))
sections.append(section('fallbacks','哪些兜底值得删除，哪些需要保留',p('删除依据应是是否掩盖事实或改变业务语义，不能仅按“fallback”“默认值”关键词处理。本轮保留原版研究对象，下面是后续修复的最小建议。')+table(['机制','建议','证据级别与理由'],[
['Petclinic：Visits 失败→空列表','删除静默转换；需要部分展示时增加明确状态。','已实测。故障与真实空结果被混淆。'],
['Petclinic：GenAI 异常→200文本','改为错误响应，保留可读提示。','已实测。HTTP 成功不代表模型调用成功。'],
['Travel：非正天数→1天','删除对非法日期的修正，入口拒绝非法区间。','已实测。错误输入生成正常订单。'],
['Quarkus：失败→固定胜利故事','移除无输入依据的故事，或输出明确降级标记。','源码证据。不能作为真实模型运行结果。'],
['Quarkus：明确的连接失败提示','保留；同时记录异常状态和来源。','源码证据。可用性处理没有伪造业务事实。'],
['Travel：单 available 标志 / 内存仓库','作为演示简化保留并注明；如扩大到真实预订再替换。','源码与实测。不需要为筛选任务引入复杂库存系统。'],
['测试端：把失败写成 pass','正常验收与缺陷复现分开解释。','本包的 observed_defect 用例通过表示复现成功；不会据此宣称上游业务正确。']])+p('SmartFix 的空对象、规则和离线合成路径，以及 OTel 的模型回放，仍是上版提出的扩展审查对象，本轮没有据此给出“全部删除”的结论。')))
sections.append(section('research','这些结果怎样支撑不确定性研究',p('最适合先做的两个观察点是：Petclinic 网关超时后，调用者对写入是否完成缺少知识；Visits 失败被转为空列表后，聚合结果失去来源与完整性信息。这些现象已有可对照的请求、时间、状态和代码路径。')+p('Travel 的倒置日期、空预订和 Petclinic 的 ID/日期问题则应先视为确定性的程序缺陷或示例限制。模型可能传入错误参数，但这次直接通过 REST 触发的结果不能证明模型一定会生成这些参数，更不能直接估计不确定性传播强度。')+table(['公开研究材料','本轮核对与用途','不能直接推得的结论'],[
[a('https://arxiv.org/abs/2602.21641','PSUM-SysMLv2 论文')+' / '+a('https://github.com/WSE-Lab/PSUM-SysMLv2/tree/be57fc25525c6f808fc7f0e3b35d6ed260cfc27d','作者配套仓库'),'固定提交 be57fc25；7 个案例目录、20 个 .sysml 文件，含 profile、语义元数据库与约束说明。可作为表达结构和证据关联的参考。','仓库没有提供从这批 Java/REST 业务源码自动提取不确定性模型的实现。README 的定制文本记法也不能未经解析就当作标准 SysML v2 文件已可加载。'],
[a('https://www.sciencedirect.com/science/article/abs/pii/S0164121219300561','UncerTest'),'模型驱动/搜索驱动的不确定性感知测试研究，强调模型、触发条件及运行判定。','本次标准库 smoke 未实现其测试生成、搜索或最小化算法，也未复现论文效果。'],
[a('https://aclanthology.org/2025.acl-long.302/','SAUP')+' / '+a('https://arxiv.org/abs/2506.17419','UProp'),'关注多步骤 Agent 中间步骤及前序决策影响。提示需要保留工具输入、输出及后续消费位置。','当前 HTTP/MCP 记录不等于所需概率或互信息量；没有输出论文分数。'],
[a('https://arxiv.org/abs/2508.03215','SysMBench'),'151 个从自然语言需求生成系统模型的场景，可提供一般建模评估参考。','不能直接充当本次业务仓库的运行轨迹或不确定性传播标签。']])+p('最小后续实现应先完成一条真实业务流程的“代码位置—接口—读写动作—运行证据”关联，再接 SysML v2 表达与解析检查。缺少概率、发生频率或因果识别证据时保持未知；不手工补一套看似完整的状态机，不把一次成功或失败换算成置信度。')))
rows=[]
for r in heads:
 rows.append([names.get(r['id'],'Petclinic Config'),a(r['remote'].removesuffix('.git')+'/tree/'+r['baseline'],r['baseline'][:12]),a(r['remote'].removesuffix('.git')+'/tree/'+r['head'],r['head'][:12]) if r['head'] else '查询失败','一致' if r['head']==r['baseline'] else '有更新'])
sections.append(section('versions','版本核对与报告修订',p('查询日期为2026-10-28。十个业务候选中有6个远端 HEAD 已变化；配置仓库未变。本轮保留旧版作为可比较基线，没有把旧测试结果套到所有新版本。Petclinic 单独构建并验证最新 Customers，Quarkus 单独核对关键业务源码差异。')+table(['仓库','上版固定提交','本次远端 HEAD','变化'],rows)+p(ev('upstream-heads.json','远端版本记录')+' · '+ev('petclinic-upstream-delta.json','Petclinic 完整差异')+' · '+ev('heroes-upstream-delta.json','Quarkus 完整差异'))+table(['旧报告需要补充的地方','本次调整'],[
['桌面文件只含首页，15个详情页未随附','改为完整单页，正文无需访问旧目录即可阅读。'],
['前三个样本的验证程度容易混淆','逐项标明真实进程、真实模型、MCP直调、源码审查和未运行范围。'],
['版本固定，但新上游修复未体现','增加 HEAD 核对和 Petclinic 新旧 HTTP 对照；已修复问题不继续写成当前缺陷。'],
['Travel 状态语义主要来自静态阅读','新增六服务 smoke、非法输入、取消恢复和重启检查。'],
['依赖会话描述才能知道怎么验证','将测试、启动方式、固定版本、输入与断言放入交付包。'],
['自动提取与模型生成尚未实现','维持未实现状态，不以手工整理的报告代替生成器验收。']])+p('本任务没有指定待修改 PR，也没有新增 PR；上游业务代码保持原样。新增内容集中在报告、来源索引、环境准备脚本和 tests/，以保留原始行为及版本对照。')))
checks=[('test_petclinic_live.py',3,'REST写入与聚合；模型指定工具写入；Visits停机与恢复','petclinic-test.log'),('test_petclinic_extended_live.py',2,'网关超时后的最终状态；AI加宠物、校验与兽医读取','petclinic-extended-test.log'),('test_petclinic_dates_live.py',1,'两个 JVM 时区的真实数据库日期往返','petclinic-dates-test.log'),('test_petclinic_versions_live.py',1,'旧版/新版 Pet ID 更新与残留主人路径问题','petclinic-versions-test.log'),('test_petclinic_failures_live.py',2,'自然语言自主选写入工具；真实模型端点不可达','petclinic-failures-test.log'),('test_travel_live.py',6,'MCP目录、三领域写读取消、非法输入、重启','travel-test.log')]
repro=p('测试使用原始应用进程与 HTTP/MCP。Petclinic 基线复用旧固定提交的构建产物，新版 Customers 和 Travel 本轮从源码构建；各 JAR 的哈希见 evidence/artifact-provenance.json。Petclinic 使用原生 HSQLDB，Travel 使用原生内存仓库。Petclinic 模型是本机 Ollama 的 qwen3-vl:8b，temperature=0.7，通过上游已有 OpenAI 兼容配置连接。本地模型与云模型的行为不作等价推断。')+table(['脚本','用例数','范围','结果证据'],[[a('tests/'+f,f),n,d,ev(log,'通过记录')] for f,n,d,log in checks])+p('首次 Travel 测试脚本误用了 DTO 的 id 字段，实际字段为 hotelId / roomId / carId，修正的是测试脚本；原始报错保留在 evidence/harness-first-attempt。另修正了 unittest 收集导入基类导致的重复执行，并保留旧记录。最终统计使用独立用例，不把重复运行增加为新增覆盖。')+p('所有测试只终止自己创建的应用。原始输入、HTTP状态、返回体、MCP工具结果、进程命令和时间记录在证据中。它们可证明本次环境下的行为，不代表统计性结论或生产验收。')+'<div class="callout">'+a('README-复现说明.txt','复现说明')+' · '+a('prepare_lab.py','环境准备脚本')+' · '+a('source-index.json','固定源码索引')+' · '+a('evidence-sha256.json','证据 SHA-256 清单')+'</div>'
repro+='<details><summary>本次复核的源码文件（固定提交与行号）</summary>'+table(['仓库','源码文件','固定提交'],[[H(r['repo']),a(r['url'],r['path']),r['sha'][:12]] for r in refs])+'</details>'
sections.append(section('reproduce','测试、来源与复现',repro))
css='''
:root{--ink:#172e35;--muted:#576b70;--teal:#12666a;--line:#d9e3e2;--paper:#fff;--bg:#f3f6f4}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:var(--ink);background:var(--bg);font:16px/1.82 system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}a{color:var(--teal);text-underline-offset:3px;overflow-wrap:anywhere}header{background:#143b40;color:#fff;padding:48px max(28px,calc((100vw - 1120px)/2));}header .eyebrow{font-size:12px;letter-spacing:2px;color:#b7d9d7}h1{font-size:36px;line-height:1.4;margin:14px 0}header p{max-width:900px;color:#d3e5e4;margin:14px 0}.chips{display:flex;gap:12px;flex-wrap:wrap;margin:25px 0 0}.chips span{border:1px solid #53777a;border-radius:4px;padding:5px 12px;font-size:13px}.shell{max-width:1180px;margin:auto;padding:32px 24px 60px;display:grid;grid-template-columns:180px minmax(0,1fr);gap:30px}aside{position:sticky;top:24px;align-self:start}aside a{display:block;padding:7px 8px;text-decoration:none;font-size:13px;border-left:2px solid var(--line);margin:3px 0}aside a:hover,aside a:focus{border-color:var(--teal);background:#e4eeeb}aside button{margin-top:20px;background:white;border:1px solid var(--line);padding:8px 12px;border-radius:4px;color:var(--teal);cursor:pointer}section{background:var(--paper);border:1px solid var(--line);border-radius:5px;padding:26px;margin-bottom:24px;scroll-margin-top:20px}.section-title{display:flex;align-items:baseline;gap:12px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:18px}.section-title span{font:12px ui-monospace,monospace;color:#789294}h2{font-size:23px;line-height:1.5;margin:0}h3{font-size:18px;margin:26px 0 10px}p{margin:13px 0}small{font-size:12px;color:var(--muted)}.table-wrap{overflow:auto;margin:20px 0;border-top:2px solid #97b7b3}table{width:100%;border-collapse:collapse;font-size:13px;line-height:1.75;table-layout:fixed}th,td{vertical-align:top;text-align:left;padding:13px 10px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}th{background:#eef4f2;font-weight:650}td:first-child{font-weight:500}code{background:#edf3f1;padding:1px 4px;border-radius:3px;font:12px/1.7 ui-monospace,monospace;overflow-wrap:anywhere}.callout{padding:16px;background:#eaf3ef;border-left:3px solid var(--teal);margin:20px 0}#reproduce>.table-wrap th:nth-child(1){width:34%}#reproduce>.table-wrap th:nth-child(2){width:8%}#reproduce>.table-wrap th:nth-child(3){width:44%}#reproduce>.table-wrap th:nth-child(4){width:14%}details{margin-top:24px}summary{cursor:pointer;color:var(--teal);font-weight:600}footer{font-size:12px;color:var(--muted);padding:0 6px}main{min-width:0}@media(max-width:850px){.shell{display:block;padding:20px 12px}aside{position:static;margin:0 0 20px;display:flex;flex-wrap:wrap;gap:4px}aside a{border:1px solid var(--line);padding:5px 8px;margin:0}aside button{margin:0}header{padding:30px 20px}h1{font-size:28px}section{padding:18px}h2{font-size:21px}table{font-size:12px}th,td{padding:10px 7px}}@media(max-width:500px){.table-wrap table{min-width:650px}.chips{gap:6px}.chips span{font-size:12px;padding:4px 7px}}@media print{body{background:white;font-size:11px}header{background:white;color:#172e35;padding:0}header p,header .eyebrow{color:#576b70}.shell{display:block;padding:0;max-width:none}aside{display:none}section{border:0;padding:12px 0;break-before:auto}h1{font-size:26px}h2{font-size:18px}table{font-size:10px}.table-wrap{overflow:visible}tr{break-inside:avoid}details:not([open]){display:none}a{color:inherit;text-decoration:none}}
'''
nav=[('decision','结论与运行范围'),('candidates','十个候选'),('petclinic','Petclinic 实测'),('travel','Travel 实测'),('quarkus','Quarkus 复核'),('fallbacks','兜底取舍'),('research','研究依据'),('versions','版本与修订'),('reproduce','测试与复现')]
page='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>REST / AI / 微服务：仓库调研与实测报告 · 2026-10-28</title><style>'+css+'</style></head><body><header><div class="eyebrow">REPOSITORY RESEARCH · RUNTIME EVIDENCE</div><h1>从源码筛选走向真实运行</h1><p>REST API、AI / Agent 与微服务仓库调研及实测报告<br>基于 2026-10-21 报告续研 · 本次核验：2026-10-28 · 独立单页版</p><div class="chips"><span>10 个业务候选</span><span>2 个系统取得本轮运行证据</span><span>15 个独立 smoke 用例</span><span>118 个上游测试</span></div></header><div class="shell"><aside aria-label="报告目录">'+''.join(a('#'+i,t) for i,t in nav)+'<button onclick="window.print()">打印 / 保存 PDF</button></aside><main>'+''.join(sections)+'<footer>本报告使用固定源码与实际运行记录；外部来源可点击，原始证据随包交付。未手工生成业务不确定性模型，未给缺失证据补入概率。</footer></main></div></body></html>'
(O/'restapi-uncertainty-research-2026-10-28.html').write_text(page)
print('Generated',len(page),'characters;',len(refs),'source references')
