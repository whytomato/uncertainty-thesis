"""Build a teacher-facing report only from this week's frozen evidence."""
from pathlib import Path
import html,json,re
O=Path(__file__).resolve().parent;E=O/'evidence'
S=json.loads((E/'summary.json').read_text());V=json.loads((E/'version-refresh.json').read_text())
def esc(x):return html.escape(str(x))
def link(path,label):return f'<a href="{esc(path)}">{esc(label)}</a>'
def table(head,rows):return '<div class="table-wrap"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def source(repo,suffix,needle,label='源码'):
 data=json.loads((E/f'{repo}-source-facts.json').read_text());row=next(x for x in data['files'] if x['file'].endswith(suffix))
 lines=(E/'sources'/repo/row['file']).read_text().splitlines();line=next(i for i,s in enumerate(lines,1) if needle in s)
 remote={'petclinic':'spring-petclinic/spring-petclinic-microservices','travel':'dominikcebula/spring-ai-travel-agent','heroes':'quarkusio/quarkus-super-heroes'}[repo]
 return link(f'https://github.com/{remote}/blob/{data["repository_commit"]}/{row["file"]}#L{line}',label+f' · L{line}')
def obs(version,case):return next(x for x in S['observations'][version] if x['case']==case)
def duration(file):return re.search(r'Ran \d+ tests in ([\d.]+)s',(E/file).read_text()).group(1)
base=obs('baseline','lost_response_after_committed_write');fixed=obs('fixed','lost_response_after_committed_write')
intro='老师您好，本周继续做了源码提取和真实服务对照。Petclinic 中复现了成功响应丢失后自动重试造成重复写入的问题；Travel 中又发现同一辆车或同一间房会被并发预订多次，最多一次确认了 16 单。隔离副本中的修改已经通过对照测试，Travel 原有 118 项业务测试也全部通过。接口提取已能将 Travel 的 27 条共享契约追到控制器，并与运行时清单逐项对应；Quarkus 补入生成接口后得到 15 条实现候选，但本周还没有重跑其完整业务链。目前可以保留源码、调用和状态变化的证据，尚未自动生成不确定性传播模型。'
(O/'teacher-update.txt').write_text(intro+'\n')
parts=[]
def sec(id,title,body):parts.append(f'<section id="{id}"><h2>{title}</h2>{body}</section>')
sec('progress','这周推进到哪里',f'''<p>{intro}</p>
{table(['工作','本周完成','结果的范围'],[
['资料调研','补读 RESTler、Schemathesis 和 OpenTelemetry 官方资料，核对 JDK 语法树与 Gateway 重试文档。','本周阅读和方法比较；没有把这些资料称为本周新发表研究，也未复现其完整实验。'],
['源码提取','首轮扫描三个仓库的 206 个 Java 文件；追加直接接口绑定和指定生成目录扫描。','保留文件、行号、哈希、接口注解、调用表达式和异常处理线索。'],
['实际运行','Petclinic 原版与修改版各 4 项 smoke；Travel 原版与修改版各 3 项 smoke，另有 118 项业务回归。','真实 REST/MCP 服务；包括重复写入、并发抢订、停机、重启和状态读回。'],
['研究产物','新的报告、提取工具、最小补丁和可复跑测试。','尚未完成跨模块语义解析、自动传播推断或 SysML v2 模型生成。']])}
<p class="note">报告截至 2026 年 11 月 3 日，实测在当天执行。本周工作与 10 月 28 日报告分开归档。上周 Travel 中央 Agent、Atlas、Quarkus Kafka 和模型解说的结果不计入本周测试数量。</p>''')
sec('method','调研后采用的方法',f'''<p>本周先把“源码中存在什么”与“运行中发生了什么”分开记录。源码能指出接口声明、调用表达式和降级分支；请求记录与数据库读回可以验证某次故障下的行为。把两类材料对上后，才有依据讨论故障沿哪些环节影响了结果。</p>
{table(['资料','读到的方法或边界','本周采用的做法'],[
[link('https://www.microsoft.com/en-us/research/publication/restler-stateful-rest-api-fuzzing/','RESTler · ICSE 2019'),'根据接口规范推断请求之间的资源依赖，再用执行反馈指导请求序列。','测试先创建主人、宠物和就诊记录，再验证读取、故障与恢复。没有运行 RESTler 本身。'],
[link('https://schemathesis.readthedocs.io/en/stable/reference/checks/','Schemathesis · Checks'),'检查响应状态和结构，也提供创建后读取等跨请求检查。','除 HTTP 状态外，核对真实保存的记录数和 ID。这里的业务断言是本次测试写明的，并非工具自动推导。'],
[link('https://opentelemetry.io/docs/concepts/sampling/','OpenTelemetry · Sampling'),'未被采样的 span 不会被处理和导出。','由此推断，缺少追踪不能单独证明调用未发生。本周用代理的后台响应收据和数据库读回交叉核对，未部署 Collector。'],
[link('https://docs.oracle.com/en/java/javase/25/docs/api/jdk.compiler/com/sun/source/util/JavacTask.html','JavacTask · JDK 25'),'parse 返回语法树，analyze 才执行后续语义分析。','原型只做语法提取，不把按变量名找到的候选目标写成已解析调用关系。']])}
<p>这些材料支持本周的技术选择，尚不能说明该原型优于现有研究。当前也没有足够数据估计故障概率、传播强度或模型置信度。阅读日期和来源记录见 {link('evidence/research-restler.json','RESTler 笔记')}、{link('evidence/research-schemathesis.json','Schemathesis 笔记')}、{link('evidence/research-otel.json','OpenTelemetry 笔记')}。</p>''')
sec('extract','源码提取原型：先输出可核对的事实',f'''<p>原型使用 JDK 编译器的语法树，不依靠正则搜索拼装调用关系，也没有让模型补写缺失信息。输入是仓库源码，输出是 JSON：每条事实带有源码位置和 SHA-256。无法直接求值的路径保留为 unresolved；没有填入默认概率或人工指定的传播边。</p>
{table(['仓库 / 本周版本','Java 文件','提取到的 HTTP 声明','如何理解'],[
['Petclinic · <code>'+S['source_extraction']['petclinic']['commit'][:12]+'</code>','53','15 个服务端注解声明','一个声明可以包含多个 HTTP 方法，因此不是简单的接口数量。三个运行模块另做了对照。'],
['Travel · <code>'+S['source_extraction']['travel']['commit'][:12]+'</code>','86','1 个服务端声明、27 个共享接口契约','HttpExchange 契约可被控制器实现和客户端使用，不能直接算作 28 个服务端入口。'],
['Quarkus · <code>'+S['source_extraction']['heroes']['commit'][:12]+'</code>','67','3 个服务端声明、5 个客户端契约','一些服务端接口由 OpenAPI 生成，首轮 src/main/java 扫描没有覆盖它们；追加结果见下文。']])}
<p>在 Petclinic 中，原型能定位 <code>cb.run(...)</code> 的降级回调和 10 秒超时配置表达式，并保留原始代码。它目前给出的是需要继续核对的线索，尚未分析异步回调的执行顺序，也没有做跨方法数据流分析。{source('petclinic','/ApiGatewayController.java','return cb.run','降级回调')}；{source('petclinic','/ApiGatewayApplication.java','timeoutDuration','超时配置')}。</p>
<p>提取结果与实际运行的 Actuator 清单逐项对照后，网关、Customers、Visits 三个模块中的 <strong>14 个注解式 HTTP 方法与路径组合全部一致</strong>，没有发现多提取或漏提取的项目。这个分母只覆盖已声明的测试范围：另有一个函数式前端路由被明确排除，YAML 转发规则、继承接口和生成代码也不在其中。不能据此宣称整个仓库的接口识别率达到 100%。{link('evidence/mapping-comparison.json','查看逐项对照结果')}</p>
<p>试跑也暴露了原型自己的问题：最初的路径拼接把无方法路径的 <code>/owners</code> 写成 <code>/owners/</code>；最初只识别 Mapping 注解，漏掉了 Travel 的 Exchange 契约。现已修正，并用 6 项回归检查覆盖路径数组、重载、注释与字符串干扰、动态路径、语法错误和共享接口。Quarkus 客户端声明也已单独标记。注解仍按语法名称识别；追加的绑定器会解析显式导入和直接实现关系，尚未进行完整编译器符号解析。</p>
<p>{link('tools/SourceFacts.java','提取器源码')} · {link('tests/test_source_facts.py','6 项回归测试')} · {link('evidence/petclinic-source-facts.json','Petclinic 事实')} · {link('evidence/travel-source-facts.json','Travel 事实')} · {link('evidence/heroes-source-facts.json','Quarkus 事实')}</p>''')
sec('retry','新增实测：一次请求为什么写入两条记录',f'''<p>Petclinic 网关原配置对 POST 启用了重试。为判断它会不会重复写入，本次在网关和真实 Customers 服务之间放置了一个转发代理。代理把请求交给 Customers，读到真实的 201 成功响应后，主动关闭回传连接；后续请求照常转发。这是可控的传输故障注入，后台保存逻辑和数据库均未替换。</p>
<div class="sequence"><span>客户端发送一次 POST</span><b>→</b><span>后台保存 ID {base['persisted_ids'][0]}</span><b>→</b><span>代理丢弃成功响应</span><b>→</b><span>网关自动重试</span><b>→</b><span>后台再保存 ID {base['persisted_ids'][1]}</span></div>
{table(['同一个故障条件','原版网关','修改版网关'],[
['客户端主动提交次数','1','1'],['代理丢弃成功响应次数','1','1'],
['真实后台保存次数',str(base['backend_writes']),str(fixed['backend_writes'])],
['数据库读回 ID',esc(base['persisted_ids']),esc(fixed['persisted_ids'])],
['客户端最终状态','201','503'],['返回信息','第二条新增记录','明确说明结果未知，可能已完成，应先核对再重试']])}
<p>原版的两个后台响应都是 201，随后直接读取 Customers，确实查到两个不同 ID。修改版把重试方法改为 GET 后，在同一注入条件下只保存一条，客户端收到 503。因而这里验证的是：POST 自动重试会放大已经发生的写入，限制重试能阻止本次自动重复。</p>
<p>另一个问题藏在提示语里：原先所有 503 都建议“稍后重试”。但修改版的这次请求实际上已经保存成功，所以 POST 提示改为“结果未知，可能已完成，请先核对”。返回 503 不能作为写入失败的证据。当前补丁也没有实现幂等键或持久化操作凭据，用户再次提交仍可能新增记录；需要自动重试写操作时，应另行设计和验证业务幂等性。</p>
<p>{link('evidence/live-baseline-final/events.json','原版 HTTP、后台收据和读回')} · {link('evidence/live-fixed-release/events.json','修改版记录')} · {link('evidence/sources/petclinic/spring-petclinic-api-gateway/src/main/resources/application.yml','原始网关配置')}。{link('https://docs.spring.io/spring-cloud-gateway/reference/5.0/spring-cloud-gateway-server-webflux/gatewayfilter-factories/retry-factory.html','Gateway 官方文档')}说明了按方法、状态码及异常重试的机制。文档当前为 5.0.4，本次实际 JAR 为 5.0.0，结论以本次运行记录为准。</p>''')
sec('empty','复核旧问题：空列表到底意味着什么',f'''<p>上周已观察到 Visits 停机后被降级为空列表。本周补上正常空值的对照，并在修改前后重复测试。先建立一个没有就诊记录的宠物，确认返回 200 和空列表；新增一条就诊记录后，再读取聚合接口，确认这条记录可见。</p>
{table(['场景','原版','修改版'],[
['确实没有就诊记录','200，visits=[]','200，visits=[]'],
['新建记录后读取','200，能读回新建 ID','200，能读回新建 ID'],
['Visits 停机，连续读取 3 次','3 次均为 200，原有 4 条记录显示为 0 条','3 次均为 503，不返回伪装成完整数据的 pets 列表'],
['Visits 恢复','200，恢复读到 4 条记录','200，恢复读到 4 条记录']])}
<p>问题来自聚合控制器：下游查询异常后，回调直接生成一个正常的空 Visits 对象。这样，调用方看到的空列表就同时可能表示“没有记录”和“根本没查到”。补丁删除了这条空数据降级分支，保留原断路器，并将失败转换为明确的 503。</p>
<p>这个最小方案会在 Visits 故障时让整个聚合请求失败，客户基本资料也不会作为部分结果返回。对当前研究样例，这是更容易核对的行为。如果产品以后需要保留部分页面，应新增明确的字段可用性契约，而不能继续用空数组代替未知数据。{source('petclinic','/ApiGatewayController.java','emptyVisitsForPets','原版回调')}。</p>''')
sec('tests','Petclinic 测试记录与修改范围',f'''{table(['测试','结果','性质'],[
['原版真实服务 smoke','4/4 通过，'+duration(S['baseline_log'])+' 秒','通过表示复现预定现象，包含原版缺陷；不表示原版业务正确。'],
['最终修改版真实服务 smoke','4/4 通过，'+duration(S['fixed_log'])+' 秒','包含真实新增、读回、响应丢失、停机恢复和接口清单采集。'],
['网关仓库测试','10/10 通过，0 失败、0 错误、0 跳过','保留原有测试，调整故障断言并新增 POST 结果未知提示检查；包含模拟依赖和局部集成。'],
['提取器回归','6/6 通过','合成源码的解析行为检查，不计作业务实测。'],
['接口清单对照','14/14 匹配','三模块、注解式服务端接口范围内的源码与运行时交叉核对。']])}
<p>原版与修改版各跑一次同样的 4 项最终 smoke，是 4 个场景的版本对照，不是 8 个不同业务场景。首次原版探索运行及一次失败启动另行留档，没有计入上表。</p>
<p>修改发生在本周新建的隔离副本中：3 个生产文件分别调整 POST 重试范围、就诊异常响应和 POST 失败提示；2 个仓库测试文件固化新行为。补丁共 25 行新增、12 行删除，没有增加业务框架或人工模型，也没有创建或提交 PR。真实 smoke 位于交付目录的 tests/，不依赖当前会话里的约定。</p>
<p>排查过程中，尝试用命令行只覆盖过滤器列表的第二项时，Spring 属性绑定失败，网关未启动。随后直接修改隔离副本中的一行 YAML 并重新构建，最终测试通过。这次失败属于配置覆盖方式的问题，不能算成业务失败或成功运行。{link('evidence/live-fixed-test.log','失败启动记录')}。</p>
<p>{link('patches/petclinic-failure-transparency.patch','完整最小补丁')} · {link('tests/test_petclinic_week_live.py','真实 smoke')} · {link('evidence/live-baseline-final-test.log','原版最终结果')} · {link('evidence/live-fixed-release-test.log','修改版最终结果')} · {link('evidence/gateway-final-tests-build.log','网关测试与构建')} · {link('evidence/source-facts-test.log','提取器回归结果')}</p>
<p class="note">运行环境为 macOS arm64、JDK 21.0.12.1+1、Spring Boot 4.0.1、Gateway 5.0.0；提取器使用 JDK 25.0.5+8。服务使用真实 HSQLDB 内存数据库、原 Config Server 和静态服务发现。未启动 Eureka、模型或容器，因此本周结论不包含注册中心、LLM 输出或生产部署验收。运行耗时仅用于追溯测试，没有当作性能指标。</p>''')
sec('versions','三个仓库的本周版本核对',f'''{table(['仓库','11 月 3 日核对的公共 HEAD','本周覆盖'],[
['Petclinic','<code>'+V['petclinic']['head']+'</code>','与上次新版对照相同；本周的原版基线和隔离修改版均以此为基础。'],
['Travel','<code>'+V['travel']['head']+'</code>','上游版本未变。本周追加运行三个 REST 服务及三个 MCP 服务，完成并发、重启与源码对照；中央 Agent 和记忆链本周未重跑。'],
['Quarkus','<code>'+V['quarkus']['head']+'</code>',f"相对上周实测基线有 {V['quarkus']['changed_file_count']} 个文件变化；rest-fights/src/main 与 rest-narration/src/main 的差异为空。本周没有重跑其完整业务链。"]])}
<p>Travel 的共享 API 注解已沿直接实现关系绑定并与运行时对照；Quarkus 的 FightResource 实现了生成的 FightsResource，构建又配置了 OpenAPI 生成步骤。这解释了仅扫描手写 Java 时为什么会漏掉部分入口。文件没有变化也不能证明新部署环境的行为完全相同。{source('travel','/api/bookings/BookingsApi.java','@HttpExchange','Travel 共享契约')}；{source('heroes','/rest/FightResource.java','implements FightsResource','Quarkus 实现类')}；{link('evidence/sources/heroes/rest-fights/pom.xml','Quarkus 构建配置')}；{link('evidence/version-refresh.json','版本核对记录')}。</p>''')
sec('travel-concurrency','追加实测：同一库存被确认了多次',f'''<p>这次启动 Travel 原项目的 cars、hotels、flights 三个 REST 服务和三个 MCP 服务，直接调用业务接口，不使用语言模型。对租车和酒店各取 5 个可用资源，每轮同时发送 16 个相同预订请求，共 10 轮、160 次请求，再查询服务中保存的订单。</p>
{table(['观察项','原版最终对照','修改版最终对照'],[
['出现重复确认的轮次','7/10；确认数分别为 16、1、1、2、5、16、2、1、2、6','0/10；每轮恰好 1 单确认'],
['一轮请求的结果','最多 16 个 201，后台也有 16 个不同订单','1 个 201，其余 15 个 409 冲突'],
['取消一单后的库存','首轮取消 1 单后显示可用，另外 15 单仍为 CONFIRMED','每轮取消唯一订单后，再预订成功'],
['现有业务回归','本次没有重复运行原版全套 Maven 测试','118/118，0 失败、0 错误、0 跳过']])}
<p>根因在预订服务：读取可用状态、标记占用和保存订单分别执行。订单用了 ConcurrentHashMap，也只能保护单次 Map 操作，不能保证这几个步骤不可分割。取消任意一单又会直接释放库存，所以重复订单会继续影响后续请求。</p>
<p>实验补丁在 cars 和 hotels 中用同一个服务实例的锁串行执行创建、修改和取消，并同步库存 Map 的读写，保留原列表顺序。库存不可用返回 409。共修改 4 个生产文件，21 行新增、17 行删除。这个方案适合当前单进程、内存存储的样例；没有解决多实例协调、持久化或按日期分配库存，也没有宣称它是生产级预订系统。</p>
<p>原版通过 smoke 表示按预期采集到缺陷；160 是并发请求数，不是 160 个独立测试用例。7/10 是这次主动并发条件下的观察，不能作为生产故障概率。第一次探索曾观察到 8/10，单独留档；表中统一使用最终对照轮次。</p>
<p>{link('patches/travel-concurrency.patch','Travel 补丁')} · {link('tests/test_travel_extension_live.py','3 项真实 smoke')} · {link('evidence/extension/travel-baseline/travel-extension-results.json','原版请求与订单读回')} · {link('evidence/extension/travel-fixed/travel-extension-results.json','修改版请求与读回')} · {link('evidence/extension/travel-maven-tests.log','118 项 Maven 回归')}</p>''')
sec('mcp-error','追加排查：故障信息在 MCP 转换层丢失',f'''<p>通过真实 MCP 创建一笔机票订单后，停止其 REST 服务，再用原会话查询订单。原版没有返回可识别的工具故障，而是出现 JSON-RPC 内部错误：<code>text must not be null</code>。继续沿调用路径检查，发现 mcp-annotations 0.8.0 会取最深层异常的 message，直接写入文本内容；该异常的 message 为 null 时，错误格式化过程再次抛错，遮住了原来的故障。</p>
<p>查到上游已有同类 {link('https://github.com/spring-ai-community/mcp-annotations/issues/107','issue #107')}，读取时仍为 Open。这是本次在 Travel 实际依赖路径中的复现，不能写成首次发现。实验使用官方 v0.8.0 源码，仅修正同步和异步两个错误转换点：消息缺失或空白时写入异常类名，始终保留 <code>isError=true</code>。没有补写业务结果。</p>
<p>修改后，同一停机场景返回 <code>java.nio.channels.ClosedChannelException</code>，没有再发生文本格式错误。8 个针对性检查覆盖同步与异步路径中的无消息、空消息、普通消息和嵌套异常，全部通过。这 8 项检查直接调用依赖库的转换方法；真实进程测试覆盖的是同步 MCP 路径。</p>
<p>第一次修改版 smoke 有两项失败：并发拒绝被原项目作为 500 返回，以及测试把最深层异常误限定为 ConnectException。前者改为 409；后者按实际读取到的关闭通道异常修正断言。最终 3/3 通过，早期失败也保留。依赖实验将两个修改后的类编译到独立 JAR 副本，并记录输入和输出哈希，未修改全局依赖缓存；这是本地验证补丁，没有发布上游版本，也没有完成依赖库全套测试。</p>
<p>{link('patches/mcp-error-message.patch','依赖修复补丁')} · {link('tests/McpErrorRegression.java','8 个错误转换检查')} · {link('evidence/extension/mcp-regression.log','检查结果')} · {link('evidence/extension/first-fixed-test.log','首次修改版失败记录')} · {link('evidence/extension/travel-fixed-test.log','最终真实测试')} · {link('evidence/extension/artifact-provenance.json','实验构件哈希')}</p>''')
sec('restart','重启核对：会话可用不等于订单还在',f'''<p>保持 flights MCP 进程和会话不变，只停止并重新启动它连接的 REST 服务。重启后，原订单查询返回 HTTP 404；经 MCP 查询也明确失败，但同一会话仍能列出新进程中的初始订单。这说明协议连接恢复和业务状态保留是两件事。</p>
<p>源码中的订单存储位于进程内 Map，重启会重新初始化。此次测试验证了这个后果，没有给研究样例临时加数据库掩盖它。对论文实验，应把“订单曾被确认”“进程重启后查不到”保留为两条带时间的证据；不能因为后一次查询失败，就改写前一次的成功记录。</p>
<p>本周未重新调用中央 Agent、记忆检索或模型解说，因此上述结论只覆盖 REST 与 MCP 链路。{link('evidence/extension/summary.json','追加结果汇总')}记录了停机返回、重启后的 404 和同会话列表调用。</p>''')
sec('binding','提取器追加：契约绑定与生成接口',f'''<p>在原有语法树结果上增加一个保守的绑定步骤：先按包名和 imports 找到直接实现的接口，再比较方法名和参数类型。遇到同名歧义、泛型替换、动态路径或实现类另有映射注解时，保留 unresolved，不猜一个入口。每个候选同时记录契约和实现类的位置与哈希。</p>
{table(['范围','追加结果','证据边界'],[
['Travel 三个 REST 服务','27 条契约绑定；与 Actuator 的类、方法名、HTTP 方法、路径 27/27 一致','只覆盖这三个业务服务；中央 Agent 不在这个分母中。另有 2 个外部 Advisor 接口未解析。'],
['Quarkus fights 与 narration','15 条实现候选：FightResource 7、HelloFightResource 5、NarrationResource 2、HelloNarrationResource 1','复用了上周实际构建的生成文件；选定 POM、配置、OpenAPI 输入逐字节相同。本周未重新生成或做运行时验证。'],
['绑定器回归','6/6 通过','同名接口、重载不匹配、泛型、歧义导入、映射覆盖，以及故意删除候选后的漏项检测。'],
['原提取器回归','6/6 通过','更新输出后重新执行，保持原有路径和语法错误检查。']])}
<p>Quarkus 仍有 10 处实现关系未解析，包括本次未纳入的 HeroesResource、VillainsResource 和外部框架接口。15 条候选不能代表整个 Quarkus 仓库，也不能与 Petclinic 的 14 个运行时匹配项混加成统一识别率。</p>
<p>{link('tools/bind_contracts.py','绑定器')} · {link('tests/test_contract_bindings.py','绑定回归')} · {link('evidence/extension/travel-binding-comparison.json','Travel 逐项运行时对照')} · {link('evidence/extension/heroes-bindings.json','Quarkus 候选与未解析项')} · {link('evidence/extension/quarkus-generated-provenance.json','生成代码来源及输入校验')}</p>''')
sec('decision','对不确定性模型研究的影响',f'''<p>本周最直接的发现，是接口返回和真实状态可以相互矛盾：201 可能只展示第二次写入，掩盖第一次写入；503 可能发生在保存成功之后；200 空列表也可能来自依赖故障。因此，后续提取不能只识别异常类型和状态码，还需要保留“操作是否执行”“哪些数据被替换”“结果是否已确认”的证据。</p>
<p>这几种情况是本周人工分析测试证据得出的研究结论，尚未由提取器自动推导。直接接口绑定和部分生成代码已补入；下一步需处理多层继承、泛型替换、配置路由，并把一次请求的调用记录、后台写入和最终返回关联起来。这样可以验证候选传播关系是否有运行证据，而不必先填一张人工关系表。</p>
<p>暂不把几次可控注入转换成概率分布。本次能确认的是指定条件下发生了什么，不能据此估计真实网络的丢包率、生产环境的重复写入率，也不能证明已经识别全部不确定性。SysML v2 仍是后续表达这些模型的语言，本周尚未生成或通过解析器验证 .sysml 文件。</p>
<p>仓库选择仍以 Petclinic 为初步自动提取样例：本周已经能对照其中一部分源码和运行事实。Travel 用于补充共享接口、工具调用与记忆，Quarkus 用于检验生成接口、超时和降级配置。优先补齐这几个已经遇到的缺口，再扩大候选仓库数量。</p>''')
sec('local-test','在自己的电脑上查看和测试（11 月 4 日补充）',f'''<p>三个项目的源码都保存在这台 Mac 上，报告、原始日志和修改补丁也在本地。下面的路径以 <code>/Users/whytomato/Documents/Codex/2026-10-28/zai</code> 为根目录。11 月 3 日的实测结果保持原日期，本节补充本机操作说明。</p>
{table(['内容','本地目录','用途'],[
['Travel 现有工作副本','<code>work/repos/travel</code>','含中央 Agent 和业务服务；中央 Agent 有前次本地修改，不能把整个目录称为干净原版。业务服务原版对照使用这里已有的 JAR。'],
['Travel 实验修改版','<code>work/week-2026-11-03/travel-fixed</code>','包含并发预订补丁和用于验证 MCP 修复的独立 JAR。'],
['Petclinic 对照版本','<code>work/week-2026-11-03/petclinic-baseline</code><br><code>work/week-2026-11-03/petclinic-fixed</code>','分别用于复现原版问题、检查修改后的行为，均有已构建 JAR。'],
['Quarkus','<code>work/repos/heroes</code><br><code>work/week-2026-11-03/heroes-current</code>','前者是此前实测工作副本，后者是本周核对源码的版本。完整运行依赖数据库、Kafka 等配套服务，本节入口没有包装成一条命令启动。'],
['报告和证据','<code>outputs/weekly-2026-11-03</code>','report.html 是报告，evidence 是冻结记录，tests 是测试源码，patches 是补丁。']])}
<p>打开“终端”，复制下面两行即可运行 Travel 修改版测试。入口会使用本机已有 JDK 和 JAR，不必先安装 Docker、配置模型密钥或重新构建。</p>
<pre><code>cd /Users/whytomato/Documents/Codex/2026-10-28/zai
python3 outputs/weekly-2026-11-03/run_local_test.py travel-fixed</code></pre>
<p>测试会启动六个本地服务，检查接口清单、并发预订和停机重启，正常结束会显示 <code>Ran 3 tests</code> 和 <code>OK</code>，随后停止自己启动的服务。并发测试共发出 160 次请求；修改版要求每轮只有一单成功，其余返回 409。它还会检查取消后能重新预订。</p>
{table(['想看什么','在同一个终端执行','怎么理解结果'],[
['Travel 原版问题','<code>python3 outputs/weekly-2026-11-03/run_local_test.py travel-baseline</code>','采集原版的并发与停机表现；原版显示 OK 代表测试完成，不能据此认定没有缺陷。并发结果可能随调度变化。'],
['Petclinic 修改版','<code>python3 outputs/weekly-2026-11-03/run_local_test.py petclinic-fixed</code>','4 项真实测试；检查丢失响应后没有自动重复写入、下游停机时明确失败。'],
['Petclinic 原版问题','<code>python3 outputs/weekly-2026-11-03/run_local_test.py petclinic-baseline</code>','复现 POST 重试重复写入和 Visits 故障变成空列表。'],
['接口提取工具','<code>python3 outputs/weekly-2026-11-03/run_local_test.py extractor</code>','执行提取器与契约绑定的两组检查，各 6 项；不启动业务服务。'],
['报告材料是否完整','<code>python3 outputs/weekly-2026-11-03/run_local_test.py report</code>','检查文件哈希、报告链接和冻结证据，不重新执行业务实验。']])}
<p>每次真实测试都生成一个新的 <code>work/week-2026-11-03/manual-…</code> 目录，终端会打印绝对路径。先看 <code>console.log</code>；Travel 的请求与业务结果在 <code>travel-extension-results.json</code>，Petclinic 在 <code>events.json</code>。各服务还有单独日志。历史报告里的 evidence 不会被这次运行覆盖。</p>
<p>同一项目的原版和修改版请顺序运行，避免端口冲突。Travel 使用 39200/39201、39300/39301、39400/39401；Petclinic 使用 29180、29181、29182、29183、29188。端口被占用时测试会报错，不会关闭已有程序。可以在命令末尾加 <code>--check</code>，只检查本地文件是否齐全。测试中途会主动停止部分服务来检查故障行为，因此不适合把测试时的服务当作持续可用的网页演示。</p>
<p>{link('run_local_test.py','查看统一入口')} · {link('README-复现说明.txt','完整准备与复现说明')}。如果要修改源码，需重新编译对应 JAR 后再跑真实服务测试；这些入口直接运行已有 JAR，不会自动编译源文件。</p>''')
sec('artifacts','交付与复现',f'''<p>{link('README-复现说明.txt','复现说明')}给出两种版本的准备、运行、提取和清理命令。{link('prepare_week.py','准备脚本')}会创建独立目录并校验提交，不覆盖未知修改。本机已通过该脚本分别准备原版和修改版，两者均构建成功；修改版 diff 与交付补丁一致。{link('evidence/prepare-baseline.log','原版准备日志')}、{link('evidence/prepare-fixed.log','修改版准备日志')}可核对准备过程。{link('evidence/summary.json','机器可读结果')}汇总本周测试；{link('manifest-sha256.json','文件校验清单')}用于核对交付包。</p>
<p>所有本次启动的 Java 服务和故障代理已经停止，Petclinic 五个测试端口均无监听；Travel 另六个端口的关闭记录见 {link('evidence/extension/cleanup.json','追加清理检查')}。{link('evidence/cleanup.json','清理检查')}。测试生成的合成业务数据位于内存数据库；报告和原始记录保存在 evidence/，重新测试不会改写这份冻结结果。</p>''')
css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f4f3ef;color:#222b32;font:16px/1.85 system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}header,main,footer{max-width:1080px;margin:auto}header{padding:56px 40px 28px;border-bottom:2px solid #244c55}.eyebrow{font-size:13px;letter-spacing:.13em;color:#536b70}h1{font-size:36px;line-height:1.35;letter-spacing:-.02em;margin:14px 0}header p{color:#59666b;margin:0}nav{display:flex;flex-wrap:wrap;gap:8px 22px;margin-top:24px;font-size:14px}a{color:#1c6474;text-decoration-thickness:1px;text-underline-offset:3px;overflow-wrap:anywhere}main{padding:0 40px}section{padding:30px 0;border-bottom:1px solid #d8dcd9;scroll-margin-top:20px}h2{font-size:24px;line-height:1.5;margin:0 0 16px;color:#244c55}p{margin:14px 0}.note{font-size:14px;color:#5b6265;border-left:3px solid #8ca6a8;padding:5px 16px;background:#edf0ed}.table-wrap{overflow-x:auto;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.75;background:#fff}th,td{border:1px solid #d7dfdc;padding:12px 15px;text-align:left;vertical-align:top}th{background:#e4ece9;color:#284d51;font-weight:600}td:first-child{min-width:130px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#e9edeb;padding:14px 18px;border-radius:4px}code{font:12px/1.8 ui-monospace,monospace;overflow-wrap:anywhere;background:#e9edeb;padding:2px 4px}.sequence{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:22px 0;padding:18px;background:#e8eeeb;font-size:14px}.sequence span{flex:1;min-width:110px}.sequence b{color:#9d5c36}footer{padding:24px 40px 48px;font-size:13px;color:#626d70}@media(max-width:700px){header,main,footer{padding-left:20px;padding-right:20px}header{padding-top:32px}h1{font-size:28px}h2{font-size:21px}th,td{padding:9px}.sequence{display:block}.sequence span{display:block}.sequence b{display:block;transform:rotate(90deg);width:16px;margin:3px 0}}@media print{body{background:white;font-size:11pt}header,main,footer{max-width:none;padding-left:0;padding-right:0}header{padding-top:0}nav{display:none}section{break-inside:auto}table{font-size:9pt}tr{break-inside:avoid}a{color:inherit}h2{break-after:avoid}.note{background:none}}'''
nav=''.join(link('#'+id,label) for id,label in [('progress','本周进度'),('extract','自动提取'),('retry','重复写入'),('empty','空值与故障'),('tests','Petclinic 测试'),('travel-concurrency','Travel 并发'),('mcp-error','MCP 故障'),('restart','重启核对'),('binding','契约绑定'),('decision','研究判断'),('local-test','自己动手测试'),('artifacts','复现材料')])
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>本周调研与实测报告 · 2026-11-03</title><style>{css}</style></head><body><header><div class="eyebrow">REST API · 不确定性模型研究</div><h1>源码事实提取与故障结果核对</h1><p>本周调研与实测报告 · 截至 2026 年 11 月 3 日</p><nav>{nav}</nav></header><main>{''.join(parts)}</main><footer>基线版本、HTTP 原始记录、测试脚本和源码快照均随报告保存。未观测或未实现的内容在正文中单独说明。</footer></body></html>'''
(O/'report.html').write_text(page)
print('Built',O/'report.html',len(page),'characters')
