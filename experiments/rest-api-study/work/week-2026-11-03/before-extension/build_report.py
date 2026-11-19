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
intro='老师您好，本周我在上次跑通仓库的基础上，开始验证源码中的接口和故障处理逻辑能否自动提取，并与真实运行结果对照。在 Petclinic 中复现了一个新问题：后台已经保存数据，但成功响应丢失后，网关会自动重试，导致一次请求新增两条记录。我也验证了停止 POST 自动重试、明确报告查询失败的修改方案。源码提取目前完成了一个小范围原型，三个服务模块的 14 个注解式 HTTP 操作与运行时清单一致；完整的不确定性传播关系和 SysML v2 模型还没有生成。'
(O/'teacher-update.txt').write_text(intro+'\n')
parts=[]
def sec(id,title,body):parts.append(f'<section id="{id}"><h2>{title}</h2>{body}</section>')
sec('progress','这周推进到哪里',f'''<p>{intro}</p>
{table(['工作','本周完成','结果的范围'],[
['资料调研','补读 RESTler、Schemathesis 和 OpenTelemetry 官方资料，核对 JDK 语法树与 Gateway 重试文档。','本周阅读和方法比较；没有把这些资料称为本周新发表研究，也未复现其完整实验。'],
['源码提取','在三个固定版本仓库上运行同一提取器，扫描 206 个 Java 源文件。','保留文件、行号、哈希、接口注解、调用表达式和异常处理线索。'],
['实际运行','Petclinic 原版与修改版各运行 4 项 smoke；修改版网关 10 项原有及补充测试通过。','真实服务和内存数据库；包含主动注入的响应丢失、停机和恢复。'],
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
['Quarkus · <code>'+S['source_extraction']['heroes']['commit'][:12]+'</code>','67','3 个服务端声明、5 个客户端契约','一些服务端接口由 OpenAPI 生成，本次 src/main/java 扫描没有覆盖它们。']])}
<p>在 Petclinic 中，原型能定位 <code>cb.run(...)</code> 的降级回调和 10 秒超时配置表达式，并保留原始代码。它目前给出的是需要继续核对的线索，尚未分析异步回调的执行顺序，也没有做跨方法数据流分析。{source('petclinic','/ApiGatewayController.java','return cb.run','降级回调')}；{source('petclinic','/ApiGatewayApplication.java','timeoutDuration','超时配置')}。</p>
<p>提取结果与实际运行的 Actuator 清单逐项对照后，网关、Customers、Visits 三个模块中的 <strong>14 个注解式 HTTP 方法与路径组合全部一致</strong>，没有发现多提取或漏提取的项目。这个分母只覆盖已声明的测试范围：另有一个函数式前端路由被明确排除，YAML 转发规则、继承接口和生成代码也不在其中。不能据此宣称整个仓库的接口识别率达到 100%。{link('evidence/mapping-comparison.json','查看逐项对照结果')}</p>
<p>试跑也暴露了原型自己的问题：最初的路径拼接把无方法路径的 <code>/owners</code> 写成 <code>/owners/</code>；最初只识别 Mapping 注解，漏掉了 Travel 的 Exchange 契约。现已修正，并用 6 项回归检查覆盖路径数组、重载、注释与字符串干扰、动态路径、语法错误和共享接口。Quarkus 客户端声明也已单独标记。注解仍按语法名称识别，没有解析 imports 或继承层次，这一限制写入了输出。</p>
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
sec('tests','测试记录与修改范围',f'''{table(['测试','结果','性质'],[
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
['Travel','<code>'+V['travel']['head']+'</code>','上游版本未变。本周运行提取器并核对源码；上周记忆传递修复仍是本地补丁。'],
['Quarkus','<code>'+V['quarkus']['head']+'</code>',f"相对上周实测基线有 {V['quarkus']['changed_file_count']} 个文件变化；rest-fights/src/main 与 rest-narration/src/main 的差异为空。本周没有重跑其完整业务链。"]])}
<p>Travel 的共享 API 注解需要沿接口实现关系继续解析；Quarkus 的 FightResource 实现了生成的 FightsResource，构建又配置了 OpenAPI 生成步骤。这解释了仅扫描手写 Java 时为什么会漏掉部分入口。文件没有变化也不能证明新部署环境的行为完全相同。{source('travel','/api/bookings/BookingsApi.java','@HttpExchange','Travel 共享契约')}；{source('heroes','/rest/FightResource.java','implements FightsResource','Quarkus 实现类')}；{link('evidence/sources/heroes/rest-fights/pom.xml','Quarkus 构建配置')}；{link('evidence/version-refresh.json','版本核对记录')}。</p>''')
sec('decision','对不确定性模型研究的影响',f'''<p>本周最直接的发现，是接口返回和真实状态可以相互矛盾：201 可能只展示第二次写入，掩盖第一次写入；503 可能发生在保存成功之后；200 空列表也可能来自依赖故障。因此，后续提取不能只识别异常类型和状态码，还需要保留“操作是否执行”“哪些数据被替换”“结果是否已确认”的证据。</p>
<p>这几种情况是本周人工分析测试证据得出的研究结论，尚未由提取器自动推导。下一步应先补齐接口契约继承、生成代码和配置层的提取，再把一次请求的调用记录、后台写入和最终返回关联起来。这样可以验证候选传播关系是否有运行证据，而不必先填一张人工关系表。</p>
<p>暂不把几次可控注入转换成概率分布。本次能确认的是指定条件下发生了什么，不能据此估计真实网络的丢包率、生产环境的重复写入率，也不能证明已经识别全部不确定性。SysML v2 仍是后续表达这些模型的语言，本周尚未生成或通过解析器验证 .sysml 文件。</p>
<p>仓库选择仍以 Petclinic 为初步自动提取样例：本周已经能对照其中一部分源码和运行事实。Travel 用于补充共享接口、工具调用与记忆，Quarkus 用于检验生成接口、超时和降级配置。优先补齐这几个已经遇到的缺口，再扩大候选仓库数量。</p>''')
sec('artifacts','交付与复现',f'''<p>{link('README-复现说明.txt','复现说明')}给出两种版本的准备、运行、提取和清理命令。{link('prepare_week.py','准备脚本')}会创建独立目录并校验提交，不覆盖未知修改。本机已通过该脚本分别准备原版和修改版，两者均构建成功；修改版 diff 与交付补丁一致。{link('evidence/prepare-baseline.log','原版准备日志')}、{link('evidence/prepare-fixed.log','修改版准备日志')}可核对准备过程。{link('evidence/summary.json','机器可读结果')}汇总本周测试；{link('manifest-sha256.json','文件校验清单')}用于核对交付包。</p>
<p>所有本次启动的 Java 服务和故障代理已经停止，五个测试端口均无监听。{link('evidence/cleanup.json','清理检查')}。测试生成的合成业务数据位于内存数据库；报告和原始记录保存在 evidence/，重新测试不会改写这份冻结结果。</p>''')
css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f4f3ef;color:#222b32;font:16px/1.85 system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}header,main,footer{max-width:1080px;margin:auto}header{padding:56px 40px 28px;border-bottom:2px solid #244c55}.eyebrow{font-size:13px;letter-spacing:.13em;color:#536b70}h1{font-size:36px;line-height:1.35;letter-spacing:-.02em;margin:14px 0}header p{color:#59666b;margin:0}nav{display:flex;flex-wrap:wrap;gap:8px 22px;margin-top:24px;font-size:14px}a{color:#1c6474;text-decoration-thickness:1px;text-underline-offset:3px;overflow-wrap:anywhere}main{padding:0 40px}section{padding:30px 0;border-bottom:1px solid #d8dcd9;scroll-margin-top:20px}h2{font-size:24px;line-height:1.5;margin:0 0 16px;color:#244c55}p{margin:14px 0}.note{font-size:14px;color:#5b6265;border-left:3px solid #8ca6a8;padding:5px 16px;background:#edf0ed}.table-wrap{overflow-x:auto;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.75;background:#fff}th,td{border:1px solid #d7dfdc;padding:12px 15px;text-align:left;vertical-align:top}th{background:#e4ece9;color:#284d51;font-weight:600}td:first-child{min-width:130px}code{font:12px/1.8 ui-monospace,monospace;overflow-wrap:anywhere;background:#e9edeb;padding:2px 4px}.sequence{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:22px 0;padding:18px;background:#e8eeeb;font-size:14px}.sequence span{flex:1;min-width:110px}.sequence b{color:#9d5c36}footer{padding:24px 40px 48px;font-size:13px;color:#626d70}@media(max-width:700px){header,main,footer{padding-left:20px;padding-right:20px}header{padding-top:32px}h1{font-size:28px}h2{font-size:21px}th,td{padding:9px}.sequence{display:block}.sequence span{display:block}.sequence b{display:block;transform:rotate(90deg);width:16px;margin:3px 0}}@media print{body{background:white;font-size:11pt}header,main,footer{max-width:none;padding-left:0;padding-right:0}header{padding-top:0}nav{display:none}section{break-inside:auto}table{font-size:9pt}tr{break-inside:avoid}a{color:inherit}h2{break-after:avoid}.note{background:none}}'''
nav=''.join(link('#'+id,label) for id,label in [('progress','本周进度'),('extract','自动提取'),('retry','重复写入'),('empty','空值与故障'),('tests','测试结果'),('decision','研究判断'),('artifacts','复现材料')])
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>本周调研与实测报告 · 2026-11-03</title><style>{css}</style></head><body><header><div class="eyebrow">REST API · 不确定性模型研究</div><h1>源码事实提取与故障结果核对</h1><p>本周调研与实测报告 · 截至 2026 年 11 月 3 日</p><nav>{nav}</nav></header><main>{''.join(parts)}</main><footer>基线版本、HTTP 原始记录、测试脚本和源码快照均随报告保存。未观测或未实现的内容在正文中单独说明。</footer></body></html>'''
(O/'report.html').write_text(page)
print('Built',O/'report.html',len(page),'characters')
