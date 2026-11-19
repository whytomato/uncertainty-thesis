"""Report prose for the continued live verification, kept separate from old evidence."""
from pathlib import Path
import json,html
O=Path(__file__).resolve().parent

def link(path,label):return '<a href="'+html.escape(path,quote=True)+'">'+html.escape(label)+'</a>'
def table(headers,rows):
 return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+h+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def evidence(path,label):return link('evidence/'+path,label)

def travel_continuation():
 return '''<h3>中央 Agent 与真实记忆链</h3>
<p>新增测试从自然语言请求进入中央 Agent，由模型自行选择工具，再从业务 REST 读回订单状态。聊天历史与长期记忆另外验证：前者重启 Agent 后继续读取，后者直接检查 Atlas 检索结果是否真正进入模型请求。两个检查不能互相替代。</p>'''+table(['检查','实际结果','判断'],[
 ['预订与取消','模型实际调用 createFlightBooking 和 cancelFlightBooking；REST 分别读回 CONFIRMED、CANCELLED。两个完整请求用时 11.012 秒、8.005 秒。','以 REST 读回的 CONFIRMED / CANCELLED 为依据，回答中的“成功”只作补充。'],
 ['重启后的聊天历史','写入“安静的经济型酒店、经济型租车”偏好，重启中央 Agent 后仍能正确复述；对应请求均为 HTTP 200。','MongoDB 保存的是聊天记录；它不能证明已重启的业务服务仍保留订单。'],
 ['长期记忆检索','修复前 Atlas 检索得分 1.0，实际模型提示词却没有记忆，测试失败；修复后同样得分 1.0，提示词包含真实检索内容，四项测试全部通过（59.3 秒）。','原方法丢弃了返回的新 Prompt。修复后将新 Prompt 放回 ChatClientRequest，继续调用后续 advisor；没有手写记忆或替换模型回答。'],
 ['记忆抽取超时','早期本地配置下，订单 196A7985 已写为 CONFIRMED；后置记忆抽取耗尽 2048 token，随后出现 HTTP 超时重试。','输出限制来自本轮配置，不能写成 Bedrock 原版必现缺陷。原代码把抽取放在业务工具之后，说明请求失败与订单未创建不是同一件事。']
 ])+'''<p>最初尝试给 qwen3-vl:8b 设置 think=false；实际请求确实包含该字段，模型仍返回 thinking。维护者说明该系列有 thinking 与 instruct 两类模型，需选择对应变体。因此最后改用<a href="https://ollama.com/library/qwen3-vl:8b-instruct">qwen3-vl:8b-instruct</a>，移除无效开关类和额外构建插件，仅保留可选 provider 配置。<a href="https://github.com/ollama/ollama/issues/14798">维护者对模型变体的说明</a>。最终一轮记录到 12 次对话模型调用和 14 次经代理的 embedding 调用；另有一次测试端直接 embedding 探针。最终模型响应没有 thinking 字段内容。模型、JAR 和补丁各自记录哈希，失败运行另存，避免把几个版本的结果混在一起。</p>
<p>偏好复述通过不代表整段回答都已做语义验收。该回答还附带“尚未产生预订”的说法，没有限定是本轮请求；实际传入的历史包含此前的预订和取消。这是表述范围有歧义，不能据此认定聊天历史丢失，也不宜把这段回答标成全面正确。<a href="evidence/travel-agent-continuation/semantic-observations.json">原回答与上下文核对</a>。</p>
<p>原始记忆代码使用 Spring AI 1.1.4。该版本的 augmentSystemMessage 返回新 Prompt，不会就地修改原对象。<a href="https://github.com/dominikcebula/spring-ai-travel-agent/blob/cd0e920d9cf7e842bf54cde6d8ed30bdc14fb3b8/agent/src/main/java/com/dominikcebula/spring/ai/agent/memory/MemoryRetrievalAdvisor.java">原仓库的调用位置</a>。最小修复是接住返回值并传给下一层；检索阈值保持原样。<a href="https://github.com/spring-projects/spring-ai/blob/v1.1.4/spring-ai-model/src/main/java/org/springframework/ai/chat/prompt/Prompt.java">Spring AI 固定版本源码</a>。</p>'''+ '<p>'+evidence('travel-agent-continuation/summary.json','Travel 结果汇总')+' · '+link('patches/travel-local-agent.patch','完整最小补丁')+' · '+link('tests/test_travel_agent_live.py','四项真实 smoke 测试')+' · '+link('README-Travel中央Agent复现.txt','中央 Agent 复现说明')+'</p>'

def quarkus_continuation():
 return '''<p>本轮构建并启动原 rest-fights 和 rest-narration，补齐 MongoDB、Kafka、Apicurio Registry 及真实本地模型。创建战斗与请求解说是原应用的两次 REST 调用，由测试客户端按顺序衔接；没有新增一条替代原流程的接口。</p>'''+table(['检查','实际结果','判断'],[
 ['构建及原测试','Narration 的 21 个单元/组件测试和 7 个打包集成测试通过；Fights 原测试 103 项，其中 100 项通过、3 项按上游标记跳过。','Narration 的 28 项使用 WireMock。Fights 原测试使用测试替身及独立数据库；真实 Kafka 和模型链由新增 smoke 验证，三组结果分开统计。'],
 ['战斗、持久化与事件','原 POST 裁定反派获胜，MongoDB 读回一致；实际消费 Kafka 事件，从 Apicurio 取 Schema 后按 Avro 解码，ID、胜者、败者与持久化结果一致。','胜负由原 FightService 计算；事件必须从 Kafka 实际消费并解码，不能只检查日志里有“发送”。'],
 ['真实模型解说','独立 Narration 两次真实请求均返回 200，用时 42.556 秒、52.293 秒。第一条明确描述反派获胜；第二条胜负表达较含蓄。','两条都包含双方姓名且不是固定 fallback；这只是传输与有限内容核验，不宣称格式、语义质量全部合格。'],
 ['Fights 到 Narration','原默认 30 秒预算触发 4 次模型请求，最终约 120 秒后返回固定 fallback。部署预算改为 180 秒后，仅调用模型一次，113.681 秒返回真实解说；文本明确承认反派获胜。','记录原始 30 秒预算与调整后的结果。模型响应速度与应用超时必须配套，不能把 fallback 文本当作模型成功。'],
 ['禁用模型 / provider 不可达','两种情况都返回 HTTP 200 和固定正义获胜故事。反派获胜输入与该故事冲突，语义断言按已知缺陷记为 expected failure。','测试通过复现分支，不表示内容正确；基础设施或启动失败不计入预期失败。'],
 ['关闭降级后的故障响应','按当前构建产物配置关闭两层 fallback 后，provider 不可达时 Narration 返回 HTTP 500，Fights 也返回 HTTP 500；没有固定胜利文本。','这一最小处理已经实测。Narration 必须使用实际生成类的方法配置，具体键保存在复现脚本中，换版本需要重新核对。'],
 ['外层 fallback 的纠正','旧报告只读 FightConfig 的 Java 默认值，认为外层返回连接失败提示。实际 application.properties 覆盖成同一类固定正义胜利故事。','应结合有效配置判断。内外层都需移除无依据的胜负描述；最小方式是显露错误或明确标记解说不可用。']
 ])+'''<h3>阻碍怎样处理</h3><p>安装了独立 Lima/Docker 环境；构建下载遇到 TLS 错误后重试。Fights 的 protoc 多平台依赖在 Quarkus 内部并发解析时争用同一 Maven 锁，默认等待 30 秒不足；将构建参数 aether.syncContext.named.time 调到 300 后构建成功。Fights 原测试还把英文校验文案写死，在中文 JVM 下出现两项断言失败；测试环境固定 en_US 后通过，应用语言配置未改。没有为此改业务代码。MongoDB 新镜像又因内核版本识别问题拒绝启动；核对 VM 的 uname 与 version_signature 后，改用已验证可运行的官方 Atlas Local 镜像中的 mongod，单独建库、单独端口，并重新验证持久化和事件链。<a href="https://jira.mongodb.org/browse/SERVER-136848">MongoDB 对内核版本误判的记录</a>。启动日志还提示原 image-model.timeout 配置未识别；图像生成未测，不能把该值当成已生效的超时保障。</p>
<p>仓库要求用 Quarkus Dev MCP 启动，但当前工具集没有该能力。用户明确要求排除阻碍继续实跑后，本次改用现有 Maven 构建并直接运行产物。该流程差异留在记录中，不再把缺少工具当成停止验证的理由。</p>'''+ '<p>'+evidence('quarkus-continuation/summary.json','Quarkus 结果汇总')+' · '+link('tests/test_quarkus_live.py','Narration smoke')+' · '+link('tests/test_quarkus_fight_live.py','完整链 smoke')+' · '+link('README-Quarkus复现.txt','Quarkus 复现说明')+'</p>'

def continuation_reproduction():
 return '''<h3>新增中央链验证如何统计</h3><p>新增 Travel 中央 Agent 4 项测试，修复后完整重跑全部通过；Quarkus 新增 6 项用例，5 项分别通过，1 项按已知错误胜负降级记为预期失败。合计 25 个不同的 smoke 用例；这是覆盖项数量，不是 25 个正确业务场景。原有 15 项 smoke 和 Travel 118 项上游测试保留原统计；重复执行、失败后重跑、provider 适配尝试不另算新增覆盖。Quarkus 的 28 项 WireMock 测试与真实模型请求分开记录。</p>
<p>新增测试包含真实 Atlas Search、MongoDB、Kafka 和模型调用。云 Bedrock、网页聊天、Quarkus 图像生成、全套 UI 及统计性质量评估仍未验证。API 链通过不替代这些验收。</p>'''+ '<p>'+link('README-Travel中央Agent复现.txt','Travel 中央 Agent')+' · '+link('README-Quarkus复现.txt','Quarkus 完整链')+' · '+link('prepare_travel_agent.py','Travel 补丁与构建')+' · '+link('prepare_quarkus_lab.py','Quarkus 构建')+'</p>'
