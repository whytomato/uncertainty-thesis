"""Render the research deliverable from pinned source and recorded live evidence."""
import hashlib
import html
import json
import pathlib
import shutil
import re
from system_details import SYSTEMS
from additional_candidates import NEW_RECOMMENDATIONS
from deep_analysis import render_detail, render_papers, export_design

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
refs = json.loads((OUT / "source-index.json").read_text())
repos = {r["id"]: r for r in json.loads((OUT / "repositories.json").read_text())}


def link(repo, filename, label, term=None):
    matches = [r for r in refs if r["repo"] == repo and r["path"].endswith(filename)
               and (term is None or r["term"] == term)]
    assert len(matches) == 1, (repo, filename, matches)
    return f'<a href="{html.escape(matches[0]["url"])}">{html.escape(label)}</a>'


def repo_link(key, title):
    return f'<a href="{repos[key]["remote"].removesuffix(".git")}">{title}</a>'


def events(key):
    return json.loads((OUT / f"evidence/{key}-results.json").read_text())


def section(key, title, text):
    return f'<section id="{key}"><h2>{title}</h2>{text}</section>'


pet = "spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/"
recommendations = [
    dict(id="petclinic", name="Spring Petclinic Microservices",
         function="宠物诊所的主人、宠物、就诊记录和兽医管理。",
         architecture="Customers、Visits、Vets、GenAI 是独立进程；Gateway 聚合 REST；Config 与 Eureka 提供配置和发现。",
         chain="POST /chatclient → LLM → addOwnerToPetclinic → Customers REST → 数据库；另有 GET /api/gateway/owners/{id} → Customers + Visits。",
         why="主人、宠物和就诊记录容易核对，可以用来检查 REST 聚合结果，以及模型调用工具后是否真正写入。",
         limit="测试使用原生 HSQLDB 和本地模型。兽医 RAG、缺少 Visits 工具的影响、默认聊天的上下文隔离尚待验证。",
         test="已实测 REST、两个 AI 写入工具、下游恢复及网关聊天；发现网关返回 503 后仍发生写入。浏览器与 RAG 未验收。",
         sources=[("ApiGatewayController.java", "详情聚合与空列表降级"), ("PetclinicTools.java", "四个 AI 工具"),
                  ("AIDataProvider.java", "工具到业务服务"), ("PetclinicChatClient.java", "聊天入口与异常处理")]),
    dict(id="aks-store", name="AKS Store Demo",
         function="宠物用品电商：商品管理、下单、队列处理；AI 辅助生成商品描述和图片。",
         architecture="Rust 商品服务、Python AI 服务、JavaScript 订单服务、Go 订单处理服务；订单另依赖 RabbitMQ 和 DocumentDB。",
         chain="POST /ai/generate/description → AI 服务 /generate/description → 真实模型；客户端随后 POST / 保存商品，再 GET /{id} 核对。",
         why="生成描述和保存商品分两次请求完成，便于核对输入、生成文字和保存后的字段。项目自带本地兼容模型配置，可直接用于实验。",
         limit="已运行商品、AI、商店、管理端、订单、RabbitMQ、Makeline 和 MongoDB。采用原生进程及 Vite 开发服务器，未验证生产 nginx、DocumentDB、Azure 或图片生成。商品仍为内存状态。描述生成路径没有自主 Agent。",
         test="后端已走通 AI 商品到订单完成及持久化，并验证数据库和队列恢复。浏览器完成订单时，页面与数据库状态不一致，验收失败。",
         sources=[("src/product-service/src/app.rs", "商品与 AI REST 入口"), ("src/ai-service/routers/description_generator.py", "真实模型调用"),
                  ("src/product-service/src/routes/products.rs", "商品写入与导入"), ("src/product-service/src/routes/ai.rs", "HTTP 代理", "async fn proxy_post")]),
    dict(id="travel", name="Spring AI Travel Agent",
         function="航班、酒店、租车查询与预订、修改、取消。",
         architecture="中央 Spring AI Agent + 三个 MCP Server + 三个业务微服务；业务状态存于内存，Agent 长短期记忆另有 MongoDB 配置。",
         chain="GET /api/v1/agent → 模型 → createFlightBooking 等 MCP 工具 → POST /api/v1/bookings → 业务预订状态。",
         why="Agent、MCP 和业务 REST 的分工明确，适合核对模型答复、工具结果和预订状态。",
         limit="已分析源码。运行需要 Java 25、Bedrock Claude 和 MongoDB 向量记忆；只要航班存在，代码就会确认预订，不包含航司出票和付款确认。",
         test="未部署；需修正 Compose 中 flights-microserivce 的拼写，并准备 Java 25、MongoDB 和 Bedrock 模型权限。函数 mock 不计为系统实测。",
         sources=[("AgentController.java", "Agent 入口"), ("BookingsTools.java", "MCP 工具"), ("BookingsApi.java", "共享 REST 契约"),
                  ("BookingsService.java", "确认与取消逻辑"), ("BookingsRepository.java", "原生内存状态"), ("compose.yaml", "部署拼写问题")]),
    dict(id="otel", name="OpenTelemetry Astronomy Shop",
         function="购物车、结算、支付、发货，以及购物 Agent。",
         architecture="多语言业务微服务；Agent 工具调用前端 REST，内部结算主要走 gRPC，也有消息和观测组件。",
         chain="POST /prompt → Agent checkout 工具 → POST /api/checkout → gRPC PlaceOrder → 支付、配送。",
         why="已有链路追踪，可对照工具输入输出、HTTP 响应、gRPC 错误和业务步骤。",
         limit="已分析源码。服务较多，内部使用多种协议；USE_VCR=True 默认启用回放，测试真实模型时需关闭并记录模型配置。支付和配送均为演示。",
         test="未部署。旧报告的合成后端与工具测试不计入系统实测。",
         sources=[("src/agent/src/agents/agents.py", "Agent 装配"), ("src/agent/src/agents/llm.py", "默认录制回放"),
                  ("src/shared/tools.py", "checkout HTTP 工具"), ("src/frontend/pages/api/checkout.ts", "HTTP 到 gRPC"),
                  ("src/checkout/main.go", "支付后配送顺序")]),
    dict(id="eshop", name="dotnet/eShop",
         function="商品、购物车、订单、库存、付款和可选购物助手。",
         architecture="Catalog、Basket、Ordering 等业务服务；Aspire 启动，PostgreSQL／pgvector、Redis、RabbitMQ；AI 为可选能力。",
         chain="ChatState 的 SearchCatalog / AddToCart 工具 → 商品检索或购物车服务；订单 REST 与库存确认、付款后扣减通过事件衔接。",
         why="适合分别核对 AI 选品、加购物车和订单状态，并观察库存查询与实际扣减之间的变化。",
         limit="已分析源码。AI 默认关闭，Ollama 开关写在 AppHost 中。部署所需组件较多；Basket 使用 gRPC，异步流程通过事件总线传递，聊天工具不包含支付。",
         test="未部署。旧 EF InMemory 测试不计入系统实测。",
         sources=[("AppHost.cs", "部署与 AI 开关"), ("ChatState.cs", "实际聊天工具"), ("CatalogAI.cs", "向量模型"),
                  ("OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs", "库存校验"),
                  ("OrderStatusChangedToPaidIntegrationEventHandler.cs", "付款后扣减")]),
]

recommendations.extend(NEW_RECOMMENDATIONS)
ranking = json.loads((OUT / "priority-ranking.json").read_text())
rank_by_id = {item["id"]: item for item in ranking["items"]}
assert set(rank_by_id) == {item["id"] for item in recommendations}
recommendations.sort(key=lambda item: rank_by_id[item["id"]]["rank"])
for item in recommendations:
    rank = rank_by_id[item["id"]]
    item.update(rank=rank["rank"], priority=f"第 {rank['rank']} 位 · {rank['tier']} · {rank['topic']}",
                ranking_reason=rank["reason"])


css = """
:root{color-scheme:light;--ink:#243641;--muted:#5a6e75;--line:#dce5e6;--accent:#136568}
*{box-sizing:border-box}body{margin:0;background:#f5f7f6;color:var(--ink);font:15px/1.75 system-ui,-apple-system,"PingFang SC",sans-serif}
main{max-width:1300px;margin:auto;padding:28px 26px 60px}h1{font-size:30px;line-height:1.4}h2{font-size:22px;margin:0 0 16px}h3{font-size:18px;margin:20px 0 8px}
a{color:var(--accent);text-underline-offset:3px}.meta,small{color:var(--muted);font-size:12px}
nav{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0}nav a{padding:7px 12px;background:white;border:1px solid var(--line);border-radius:5px;text-decoration:none}
section{background:white;border:1px solid var(--line);border-radius:8px;padding:24px;margin:20px 0;scroll-margin-top:16px}
.lead{border-left:4px solid var(--accent);padding:12px 18px;background:#eaf3ef;font-size:17px}
.table{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:850px;font-size:14px}th,td{text-align:left;vertical-align:top;padding:12px 10px;border-bottom:1px solid var(--line)}th{background:#eef4f2}td:first-child{min-width:150px}
.chain{padding:12px;background:#f3f6f5;border-radius:4px;font-family:ui-monospace,monospace;font-size:13px;overflow-wrap:anywhere}
.badge{display:inline-block;background:#eaf3ef;padding:3px 8px;border-radius:4px;font-size:12px;margin-left:6px}
code{font-size:13px;overflow-wrap:anywhere}li{margin:8px 0}details{margin:14px 0}summary{cursor:pointer;font-weight:600}
@media(max-width:650px){main{padding:18px 12px}section{padding:16px}h1{font-size:25px}}
@media(max-width:900px){table{min-width:0;table-layout:fixed;font-size:13px}th,td{padding:10px 7px;overflow-wrap:anywhere}td:first-child{min-width:0}}
@media print{nav{display:none}body{background:white}main{padding:0}section{border:0;padding:10px 0}table{min-width:0;font-size:11px}tr{break-inside:avoid}}
"""

parts = []
rows = []
for r in recommendations:
    q = rank_by_id[r["id"]]
    rows.append(f'<tr data-candidate="{r["id"]}"><td><strong>{q["rank"]}. {repo_link(r["id"], r["name"])}</strong><br><small>{q["tier"]} · {r["function"]}</small><br><a href="research-{r["id"]}.html">语言、架构与证据 →</a></td>'
                f'<td>{q["microservices"]}<p>{q["rest"]}</p></td><td>{q["internal_ai"]}</td>'
                f'<td>{q["reason"]}<p>{q["research_question"]}</p></td></tr>')
parts.append(section("selection", "十个系统的统一排序",
    "<p>排序主要看业务服务如何拆分、REST 怎样连接这些服务，以及 AI 输出如何进入后续处理；结果是否方便核对也影响选择。判断依据是固定源码，不采用加权评分，已有实测数量也不决定顺位。仅有多个容器或前后端分离，还不足以认定为业务微服务。</p>"
    '<div class="table"><table><thead><tr><th>顺位与系统</th><th>微服务与 REST 调用</th><th>内部 AI 怎样参与</th><th>排序理由与研究问题</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"
    "<p>第 6—10 位可用于生成内容、兜底、异步状态和跨协议调用的对照实验。这些都是参考或演示应用，内存订单、预订状态和模拟支付的具体含义见各详情页。</p>"
    '<p><a href="priority-ranking.json">统一排序与逐项源码依据</a>。表中的研究问题有待实验验证。本轮只改报告，没有新增实测。</p>'))

for r in recommendations:
    src = " · ".join(link(r["id"], *entry) for entry in r["sources"])
    license_name = repos[r["id"]].get("license") or ("Apache-2.0" if r["id"] in ["petclinic", "otel"] else "MIT")
    detail = SYSTEMS[r["id"]]
    service_rows = []
    for name, language, role, path in detail["services"]:
        source = ROOT / "work/repos" / r["id"] / path
        assert source.exists(), source
        kind = "tree" if source.is_dir() else "blob"
        url = repos[r["id"]]["remote"].removesuffix(".git") + f"/{kind}/{repos[r['id']]['commit']}/{path}"
        service_rows.append(f'<tr><td><a href="{url}">{name}</a></td><td>{language}</td><td>{role}</td></tr>')
    architecture = f'<p class="lead">{r["priority"]}</p><p>{rank_by_id[r["id"]]["reason"]}</p><p>{detail["summary"]}</p><h3>服务与实现语言</h3><div class="table"><table><thead><tr><th>服务 / 组件</th><th>语言与框架</th><th>职责和数据</th></tr></thead><tbody>{"".join(service_rows)}</tbody></table></div><p class="meta">{detail["versions"]}</p>'
    if detail.get('microservices'):
        architecture += f'<h3>微服务依据</h3><p>{detail["microservices"]}</p>'
    architecture += '<h3>具体调用关系</h3>'
    for title, chain, protocol, explanation in detail["flows"]:
        architecture += f'<article class="flow"><h4>{title} <small>{protocol}</small></h4><div class="chain">{html.escape(chain)}</div><p>{explanation}</p></article>'
    architecture += f'<h3>入口示例</h3><div class="chain">{html.escape(r["chain"])}</div><h3>数据存储</h3><p>{detail["storage"]}</p><h3>适合测试什么</h3>'
    parts.append(section(r["id"], r["name"], architecture +
        f'<p>{r["why"]}</p>'
        f'<h3>已测内容与未测范围</h3><p>{r["test"]}</p><p>{r["limit"]}</p><p>{src}</p><small>固定提交：{repos[r["id"]]["commit"]} · 主仓库许可：{license_name}</small>' + render_detail(r['id'])))

pe, ae = events("petclinic"), events("aks")
assert any(e["kind"] == "assertion_passed" and "database" in e["case"] for e in pe)
assert any(e["kind"] == "assertion_passed" and "product save" in e["case"] for e in ae)
generation = next(e for e in ae if e["kind"] == "assertion_passed" and "product save" in e["case"])
pet_model = next(e for e in pe if e["kind"] == "http" and e["url"].endswith("/chatclient"))
ak_times = [e["seconds"] for e in ae if e["kind"] == "http" and e["url"].endswith("/ai/generate/description") and e["status"] == 200]
parts.append(section("live", "运行结果", f"""
<p class="lead">10 月 20 日完成 15 项业务测试，14 项通过，1 项失败。10 月 21 日补测 5 个场景，最后一次运行均通过；Petclinic 首轮的 2 项失败／错误记录另行保留。部分测试的目标是复现错误，因此通过数量不代表系统正确率。</p>
<p>测试在 Apple Silicon / macOS、24 GiB 内存的机器上运行。Petclinic 使用 JDK 21，各服务独立启动；AKS 商品服务使用 Rust，AI 服务使用 Python 3.12。模型为本机已有的 Ollama <code>qwen3-vl:8b</code>（Q4_K_M），监听 <code>127.0.0.1:11435</code>。测试调用实际模型和下游服务，未使用回放、固定回答或替身。</p>
<h3>10 月 21 日 · 故障与恢复实验</h3>
<div class="table"><table><thead><tr><th>场景</th><th>实际结果</th><th>判断</th></tr></thead><tbody>
<tr><td>AKS 数据库停机、恢复</td><td>停掉 MongoDB 后，Makeline /health 仍为 200，查询订单却返回 500；期间接受的订单 80857 在数据库重启后入库。</td><td>已复现故障并确认恢复；健康检查未反映数据库故障。</td></tr>
<tr><td>AKS 错误格式订单</td><td>items 传入字符串，订单接口返回 201；Go 消费者随后记录 cannot unmarshal string 并拒绝消息。</td><td>已复现；接口接受请求后，消费者仍可能无法处理订单。</td></tr>
<tr><td>AKS 队列重启</td><td>停掉消费者，确认队列有 1 条待处理消息；正常停止、重启 RabbitMQ，再启动消费者，订单 52015 入库。</td><td>重启后订单入库；未测试进程崩溃或磁盘故障。</td></tr>
</tbody></table></div>
<p>这三项测试使用实际数据库和消息队列，不涉及新的 AI 推理测试。<a href="evidence/aks-recovery-test.log">3 项测试日志</a> · <a href="evidence/aks-recovery-results.json">完整请求与状态</a> · <a href="evidence/aks-recovery-makeline.log">消费者日志</a>。</p>
<p>Petclinic 首轮两项均未通过。网关返回 503 后，继续观察 180 秒仍未查到新增主人；脚本在这里断言失败，未发出第二次请求。随后停止、重启 Customers，网关也未在 90 秒内恢复。但 GenAI 日志显示，首次请求约 263 秒后才开始调用工具，此时第二项停机实验已经开始。两个实验相互干扰，既无法判断是否重复写入，也不足以说明服务无法恢复。<a href="evidence/petclinic-retry-first-attempt/petclinic-retry-test.log">失败日志</a> · <a href="evidence/petclinic-retry-first-attempt/petclinic-retry-results.json">请求与进程时序</a> · <a href="evidence/petclinic-retry-first-attempt/genai.log">模型工具调用记录</a>。</p>
<p>复测时先单独停止、重启 Customers，网关从 500 恢复到 200，能正常读到主人 ID 6。再连续发送两次相同的新增主人请求，两次均返回 503。第二次响应后继续查询 240 秒，只查到 1 条主人记录（ID：11），通过了观察窗口内的数量检查。后台仍可能继续写入，重试是否幂等还没有得到验证。</p><p><a href="evidence/petclinic-retry-followup-test.log">复测日志</a> · <a href="evidence/petclinic-retry-followup-results.json">两次请求与写入查询</a> · <a href="evidence/petclinic-retry-followup-genai.log">GenAI 日志</a>。首轮失败／错误和复测分别保存，测试场景数不重复计算。</p>
<h3>10 月 20 日 · Petclinic：6 项测试通过</h3>
<p>共启动 7 个服务：Config、Eureka、Gateway、Customers、Visits、Vets、GenAI。通过 Gateway 创建主人、宠物和就诊记录，再查询聚合结果；直接调用 GenAI 时，模型能新增主人，也能把宠物添加到指定主人名下，结果均由业务接口读回核对。无效主人数据返回 400，兽医接口能读到种子数据。</p>
<p>停掉 Visits 后，聚合接口仍返回 200，已有就诊记录却变成空列表；重启服务后记录恢复。另一次实验对比 Asia/Shanghai 和 UTC，确认日期偏移出在服务自身的日期处理。</p>
<p>经过 Gateway 的聊天请求在 10.014 秒后返回 503，但约 34 秒时，轮询已查到新增主人。网关报错后，后端仍可能完成写入。两个写入工具已通过直接调用 GenAI 的测试，默认聊天界面尚未验证。</p>
<p>未测范围：浏览器聊天、兽医向量检索、MySQL、并发多用户和 OpenAI 云模型。本地负载和模型推理都会影响耗时，这些记录不作为性能基准。</p>
<h3>10 月 20 日 · AKS：8 项后端测试通过</h3>
<div class="chain">管理端 HTTP → 商品服务 → AI 服务 → 本地 LLM → 保存商品 → 商店 HTTP → 订单服务 → RabbitMQ → Makeline → MongoDB → 状态更新 → 重启 Makeline 后回读</div>
<p>启动的 6 个应用进程为 Rust Product、Python AI、Node Order、Go Makeline，以及 Vue 商店和管理端。依赖服务包括 RabbitMQ 4.3.5、MongoDB 8.0.14 和本地模型。前端使用仓库原有的 Vite 开发服务器，数据库使用项目支持的 MongoDB API 配置，未按 Compose 部署 nginx 和 DocumentDB。</p>
<p>模型生成的商品描述经管理端保存后，商店能读到同一商品。订单 <code>4627</code> 经队列写入数据库，再通过管理端 HTTP 接口更新为 Complete=2。重启 Makeline 后，读回结果完全一致。</p>
<p>消费者停机时，下单仍返回 201，重启后订单成功入库。相同订单提交两次则产生了两个不同订单号，本次未观察到幂等去重。</p>
<p>异常测试发现：AI 参数错误返回 422，停掉 AI 服务后返回 500；批量导入返回 400 时，部分商品已经保存。非法订单号在 Makeline 返回 400，经 Vite 管理端代理后却变成了 200。</p>
<p>用同一输入生成 3 次商品描述，得到 {generation['distinct_outputs']} 个不同文本，分别耗时 {', '.join(map(str, ak_times))} 秒。文字保存后能原样读回，但内容仍需核实。例如，输入只有“cotton、dog toy”标签，一条输出却宣称不会造成噎塞风险，没有输入依据。这 3 次输出存在差异，样本量尚不足以估计概率分布、失败率或可靠性。</p>
<h3>浏览器下单成功，完成订单验收失败</h3>
<p>在浏览器中将生成商品 Research Rope 加入购物车并下单，管理端出现订单 <code>8999</code>。点击 Complete Order 后，页面显示 Completed；独立查询 Makeline，返回的却是 <code>status=1</code>。Go 服务将 Processing 定义为 1、Complete 定义为 2，因此验收断言 <code>1 == 2</code> 失败，日志已保留。</p>
<p>列表还用不存在的 <code>id</code> 查找订单，导致首项消失、刚处理的订单仍留在列表。应使用 <code>orderId</code>；状态值不一致的代码原因和修正建议见问题分析页。</p>
<figure><img src="evidence/aks-browser-completed.png" alt="管理端显示订单 8999 Completed，独立后端查询实际状态为 Processing" style="max-width:100%;border:1px solid #dce5e6"><figcaption class="meta">页面显示 Completed；独立接口查询得到的数据库状态仍为 Processing。</figcaption></figure>
<p>后端 API 测试通过，浏览器完成订单的验收失败。生产 nginx 镜像、DocumentDB / Azure、图片生成、实际支付配送，以及商品重启后是否保留，均未测试。</p>
<h3>原始记录</h3>
<p><a href="evidence/petclinic-test.log">Petclinic 测试结果</a> · <a href="evidence/aks-test.log">AKS 测试结果</a> ·
<a href="evidence/petclinic-results.json">Petclinic 请求／响应</a> · <a href="evidence/aks-results.json">AKS 请求／响应</a></p>
<p>日期 A/B：<a href="evidence/petclinic-dates-test.log">测试结果</a> · <a href="evidence/petclinic-dates-results.json">两个时区的实际响应</a>。</p>
<p>扩展实测：<a href="evidence/petclinic-extended-test.log">Petclinic 2 项</a> · <a href="evidence/petclinic-extended-results.json">网关与工具写入记录</a> · <a href="evidence/aks-orders-test.log">AKS 订单 4 项</a> · <a href="evidence/aks-orders-results.json">订单请求响应</a> · <a href="evidence/aks-browser-acceptance-test.log">浏览器验收失败</a> · <a href="evidence/aks-browser-acceptance-results.json">页面操作后的真实状态</a>。</p>
"""))

findings = [
    ("Petclinic", "已实测", "网关约 10 秒返回 503，模型继续调用工具，随后新增主人。",
     "网关结束等待时，模型仍在执行；HTTP 请求失败没有取消或撤销后端写入。",
     "为操作记录 ID 和最终状态，并在写入工具中保证幂等。延长超时可以让客户端多等一会儿，但仍需处理重试可能造成的重复写入。", link("petclinic", "ApiGatewayApplication.java", "10 秒限制")),
    ("AKS Store", "浏览器 + REST 实测，验收失败", "页面完成订单后显示 Completed，后端却保存 Processing=1；列表还移除了另一条订单。",
     "Vue 完成操作写 status=1，并把非零均显示为 Completed；Go 定义 Complete=2。列表定位使用未定义的 id，两个 undefined 会被当成相等。",
     "统一枚举值与显示映射，用 orderId 定位；保留本次失败验收，修复后用同样流程验证。", link("aks-store", "OrderDetailView.vue", "页面写入状态") + " · " + link("aks-store", "orders.go", "Go 枚举") + " · " + link("aks-store", "src/stores/index.ts", "列表定位")),
    ("AKS Store", "已实测，仅 Vite 开发部署", "Makeline 更新非法订单号返回 400，管理端 HTTP 代理仍返回 200。",
     "Vite 中间件在 fetch 完成后直接设置成功状态，没有检查 response.ok。商店下单代理有同类代码，但本次未单独注入其下游 4xx。",
     "代理应检查下游状态并返回结构化错误；生产 nginx 的处理方式需要单独测试。", link("aks-store", "src/store-admin/vite.config.ts", "管理端代理") + " · " + link("aks-store", "src/store-front/vite.config.ts", "商店代理")),
    ("Petclinic", "已实测，时区 A/B", "创建就诊返回 2026-10-20，但随后读取为 2026-10-19；仅将 JVM 时区从 Asia/Shanghai 改为 UTC 后，读取恢复为 2026-10-20。",
     "同一业务日期使用 java.util.Date、@Temporal(TIMESTAMP) 与 SQL DATE；带时区的瞬间值与无时区日期语义混用。A/B 已把问题定位到该服务自身日期持久化／序列化路径，不是网关合并或模型输出。",
     "应统一使用 LocalDate 与 SQL DATE。UTC 可用于诊断对照，但没有解决日期类型混用；该问题属于确定性数据错误。", link("petclinic", "Visit.java", "实体映射") + " · " + link("petclinic", "schema.sql", "SQL 类型")),
    ("Petclinic", "已实测", "Visits 停止后，原本存在的就诊记录变为空列表，聚合接口仍返回 200；恢复服务后记录重新出现。",
     "ApiGatewayController 把任何 Visits 调用异常转换成 emptyVisitsForPets，丢掉“没有记录”和“获取失败”的区别。",
     "应返回下游不可用，或在部分结果中标明缺失的数据；空数组无法区分未知和无记录。实验保留上游实现。", link("petclinic", "ApiGatewayController.java", "源码")),
    ("AKS Store", "已实测", "导入两个商品：第一条合法、第二条非法；接口返回 400，但第一条已经写入。",
     "add_products 在循环里逐条 insert，遇错直接返回，没有预校验整批或回滚。",
     "可先验证整批再写入，或逐项返回结果。当前返回 400 时，客户端仍需核对已写入的数据。", link("aks-store", "src/product-service/src/routes/products.rs", "源码")),
    ("AKS Store", "源码确认", "ai/tuning/dataset 使用固定问答模板；AI /health 声明可生成描述，但不探测模型。",
     "模板数据与真实生成接口是两条路径；健康状态只反映服务响应。",
     "固定模板适合作为训练数据示例，不用于评估模型随机性或效果。健康检查通过后仍需验证推理请求。", link("aks-store", "src/product-service/src/routes/ai.rs", "模板源码", "INTERACTIONS")),
    ("Petclinic", "源码确认", "聊天异常转成固定不可用文本；listVets 在 JSON 异常时返回空列表；向量文件存在时直接加载预生成数据。",
     "返回结果没有完整保留错误来源，预生成向量、模型和兽医数据也可能使用不同版本。",
     "聊天和兽医查询应返回非 2xx 或结构化错误，避免异常被当成无匹配。预生成向量需记录来源和模型；更换聊天模型不会自动适配 embedding。", link("petclinic", "PetclinicTools.java", "工具") + " · " + link("petclinic", "VectorStoreController.java", "向量")),
    ("旅行 Agent", "源码确认", "Compose 的 FLIGHTS_API_BASE_URI 指向 flights-microserivce；代码预订在验证航班存在后即 CONFIRMED。",
     "前者是服务名拼写错误；后者是简化业务假设，没有外部出票确认。",
     "部署前需修正主机名。实验可以观察示例 CONFIRMED 状态，但不能把它当作实际出票，也不必另造随机预订服务来人为设定实验结果。", link("travel", "compose.yaml", "Compose") + " · " + link("travel", "BookingsService.java", "确认逻辑")),
    ("Astronomy Shop", "源码确认", "LLM 默认启用 VCR；工具把连接异常包装成文本；checkout 错误类型部分依赖字符串前缀判断。",
     "回放用于复现演示，跨协议转换会丢失部分错误结构。当前前端已单独处理支付失败并返回 422，与旧版本有区别。",
     "可保留回放作对照；真实模型实验关闭 USE_VCR，并分别记录 HTTP、gRPC 和工具文本。", link("otel", "src/agent/src/agents/llm.py", "回放") + " · " + link("otel", "src/frontend/pages/api/checkout.ts", "错误转换")),
    ("eShop", "源码确认，未实测", "库存校验只处理查到的商品；未找到商品时不向检查列表加入拒绝项。付款后扣减不使用 RemoveStock 返回值。",
     "“所有已检查项没有失败”可能被当成“请求的所有商品均有库存”；检查与扣减又分处事件阶段。",
     "建议用缺失商品和并发订单验证事件与库存。当前仅确认代码路径，尚未复现超卖。", link("eshop", "OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs", "库存校验")),
]
titles = ["网关超时后仍写入", "完成状态与数据库不符", "代理把 400 改为 200", "就诊日期偏移", "下游故障变成空列表", "导入失败后部分写入", "模板数据与健康检查", "聊天错误与预生成向量", "服务名拼写与示例确认", "模型回放与错误转换", "库存校验遗漏"]
findings.extend([
    ("AKS Store", "10 月 21 日实测", "MongoDB 停机时，健康接口返回 200，订单查询返回 500。",
     "dbReady 在数据库初始化成功后设为 true，后续健康检查只读该变量，没有再次检查数据库。",
     "分别报告进程是否存活、数据库是否就绪；就绪检查应反映当前连接状态。数据库恢复后，本次积压订单能够入库。",
     link("aks-store", "src/makeline-service/main.go", "初始化与健康检查", "var dbReady atomic.Bool")),
    ("AKS Store", "10 月 21 日实测", "格式错误的订单先得到 201，随后被消费者拒绝。",
     "订单路由直接序列化请求体并发布，未校验 items 结构；错误到 Go 消费者反序列化时才被发现。",
     "在入口校验订单结构；异步接收与处理结果分别查询。现有 201 只能证明该请求已被接口接受。",
     link("aks-store", "src/order-service/routes/root.js", "订单入口") + " · " + link("aks-store", "consumer.go", "消费者处理")),
])
titles.extend(["健康检查未反映数据库故障", "无效订单先被接受后被拒绝"])
findings.extend([
    ("Quarkus Super Heroes", "源码分析，未实测", "叙述服务有固定故事兜底，Fights 调用方也有降级；dev/test 配置将模型请求指向 WireMock。",
     "固定故事、模拟响应和真实模型是不同路径，正常返回文字不足以区分它们。",
     "后续实验应记录所用配置及是否发生降级，并用已确定的胜负核对叙述内容。",
     link("heroes", "NarrationService.java", "固定故事") + " · " + link("heroes", "rest-narration/src/main/resources/application.properties", "模型配置")),
    ("Online Banking Demo", "源码分析，未实测", "Compose 核心业务启用内存存储；未配置 Foundry 的聊天服务返回 503。",
     "启动业务进程、启用真实 Agent、验证持久化是三个独立条件。转账执行器还有借记和贷记两次 HTTP 调用。",
     "先核对账户查询和模型答复，再单独研究转账部分失败。尚未确认转账不一致。",
     link("banking", "docker-compose.yml", "运行配置") + " · " + link("banking", "TransferExecutor.cs", "两次交易请求")),
    ("SmartFix", "源码分析，未实测", "下游错误在编排中变成空对象，安全结果缺失时默认 ALLOWED；LLM 全部失败后会返回离线合成文字。",
     "call_service_endpoint 虽记录 ERROR，却返回空对象；调用方读取 decision 时提供 ALLOWED 默认值。生成服务另有 offline-fallback-synthesis 路径。",
     "调用失败应单独报告，不能默认安全放行。实验需核对 execution_mode 和工单记录，确认文字来自模型还是兜底、工单是否确实创建。",
     link("smartfix", "services/orchestrator/main.py", "错误与默认值") + " · " + link("smartfix", "services/llm/main.py", "离线合成")),
    ("Spring AI Shopping Agent", "源码分析，未实测", "createOrder 按请求中的 unitPrice 和 quantity 计算总额，已查路径没有向商品服务回查价格。",
     "价格取自商品目录的要求写在 Agent 提示词和工具说明中，订单服务直接接受请求中的价格。",
     "后续可对照商品目录、模型工具参数和落单金额；尚未复现错误金额或重复订单。",
     link("shopping", "OrdersService.java", "总额计算") + " · " + link("shopping", "AgentController.java", "价格提示词")),
    ("Online Boutique", "源码分析，未实测", "购物助手是可选组件，源码固定使用 gemini-1.5-flash 和 models/embedding-001。",
     "普通购物部署尚未验证 RAG；源码写出的模型名称也需要核对云端可用性。",
     "部署前核对模型与向量表配置；实验分别记录图片描述、检索结果及最终商品 ID，不将推荐直接算成订单完成。",
     link("boutique", "shoppingassistantservice.py", "RAG 代码") + " · " + link("boutique", "kustomize/components/shopping-assistant/shoppingassistantservice.yaml", "独立部署")),
])
titles.extend(["真实模型与固定叙述混用", "内存业务与云端 Agent 分开配置", "下游错误后仍继续执行", "订单信任工具传入的价格", "可选 RAG 与模型版本"])
finding_ids = {"Petclinic": "petclinic", "AKS Store": "aks-store", "旅行 Agent": "travel",
               "Astronomy Shop": "otel", "eShop": "eshop", "Quarkus Super Heroes": "heroes",
               "Online Banking Demo": "banking", "SmartFix": "smartfix",
               "Spring AI Shopping Agent": "shopping", "Online Boutique": "boutique"}
ordered_findings = sorted(zip(titles, findings, strict=True), key=lambda pair: rank_by_id[finding_ids[pair[1][0]]]["rank"])
rows = "".join(f'<article class="flow"><h3>{name}：{title}</h3><p class="meta">{level}</p><p>{symptom}</p><p>{cause}</p><p>{fix}</p><p>{src}</p></article>'
               for title, (name, level, symptom, cause, fix, src) in ordered_findings)
parts.append(section("findings", "问题与修正建议",
    "<p>各项分析都标明依据：已实测的问题保留运行结果，源码分析保留尚未验证的范围。</p>"
    + rows +
    "<p>实验保留上游业务代码。复现错误的测试通过，只说明现象可重现；验证修复时应改为检查预期的正确行为。</p>"))

parts.append(section("papers", "论文与实验设计", render_papers()))
export_design()
parts.append(section("method", "实验安排",
    """<p>Petclinic 的实验从 REST 聚合和 AI 写入开始；Quarkus 记录模型调用、重试及固定故事降级；Travel Agent 核对工具选择和预订状态。Online Banking 可补充银行业务，Shopping Agent 可检查模型参数与订单金额。Travel 与 Shopping 出自同一作者、结构相近，适合作业务对照，不宜算成两种独立架构。</p>
<p>AKS、SmartFix、eShop、Astronomy Shop 和 Online Boutique 可补充专题实验。观察时应分清生成文字、默认值处理、远端操作的完成状态和模型采样差异。代码缺陷或兜底逻辑本身不能证明随机性。</p>
<p>每次实验固定仓库及配置提交、依赖、模型摘要、提示词和初始数据。重置状态后再比较，同一对话中的连续请求和新对话中的重复请求分别记录。</p>
<p>同时保存请求与响应、服务或工具执行记录、最终业务状态。模型回复成功或 HTTP 返回 200 后，仍要查询数据库或业务接口，确认操作完成且数据完整。</p>
<p>先确认正常流程，再一次改变一个条件，例如停掉下游、缺少输入字段、调整温度或重复请求。主动停服务用于测试故障处理，不用于估计自然故障概率。</p>
<p>记录观察者、时间、结果和待确认的问题。不同文本可能对应相同业务结果，空数组可能来自无数据或调用失败，返回 400 后也可能已有部分写入。结论从记录中得出，不预先指定“不确定性真值”。</p>
<p>前三个仓库已补充到具体 REST、工具参数和状态变化：<a href="research-petclinic.html#experiments">Petclinic 的 P1–P3</a>、<a href="research-heroes.html#experiments">Quarkus 的 H1–H3</a>、<a href="research-travel.html#experiments">Travel 的 T1–T4</a>。<a href="research-papers.html">论文与实验设计</a>说明这些方案怎样使用 PSUM、UncerTest、HYPpOTesT、SAUP 和 UProp，以及哪些前提尚未满足。</p>"""))

parts.append(section("changes", "筛选范围与未入选项目",
    """<div class="table"><table><thead><tr><th>项目</th><th>未优先选择的原因</th></tr></thead><tbody>
<tr><td>Dify、RAGFlow、Conductor、EdgeX 等平台</td><td>需要另建具体业务流程，暂不列入这十个业务系统。</td></tr>
<tr><td>Eventuate Saga</td><td>可作不含 AI 的跨服务状态对照；所查业务链没有 AI / Agent。</td></tr>
<tr><td>Traccar、Home Assistant、Open-Meteo、OwnTracks</td><td>适合设备或环境数据研究，与本次微服务内部 AI 调用的关系较弱。</td></tr>
<tr><td>Medplum、HAPI FHIR、τ²-bench、已有 healthcare</td><td>有的尚未确认独立业务服务，有的属于脚手架或模拟工具环境，另有项目已用于现有研究设计。</td></tr>
<tr><td>Relibank</td><td>服务划分符合方向，但所查提交未找到许可证文件或明确授权说明，暂不列为开源候选。</td></tr>
<tr><td>bank-app-demo</td><td>有服务拆分，所查估值到授信流程主要由前端串联、共用数据库；后端跨服务编排的研究价值弱于 Online Banking Demo。</td></tr>
</tbody></table></div><p>筛选依据是已有业务、跨进程调用和 AI 接入代码。各页列出语言、数据和协议；总览与 priority-ranking.json 保存统一排序。</p>"""))

version_rows = "".join(f"<tr><td>{r['id']}</td><td><code>{r['commit']}</code></td><td>{repo_link(r['id'], '仓库')}</td></tr>"
                       for r in repos.values())
parts.append(section("reproduce", "版本与复现材料",
    f"""<p><a href="reproduce.txt">环境、构建与复现命令</a> · <a href="tests/test_petclinic_live.py">Petclinic smoke</a> ·
<a href="tests/test_aks_recovery_live.py">数据库与队列故障测试</a> · <a href="tests/test_petclinic_retry_live.py">恢复与重试测试</a> · <a href="tests/test_aks_live.py">AKS 商品 smoke</a> · <a href="tests/test_petclinic_extended_live.py">Petclinic 扩展 smoke</a> · <a href="tests/test_aks_orders_live.py">真实订单链 smoke</a> · <a href="tests/test_aks_browser_acceptance.py">浏览器结果验收</a> · <a href="tests/test_report_navigation.py">分页链接检查</a> · <a href="source-index.json">{len(refs)} 个固定源码证据入口</a> ·
<a href="repositories.json">仓库版本清单</a> · <a href="research-evidence.zip">完整证据包</a></p>
<div class="table"><table><thead><tr><th>对象</th><th>固定提交</th><th>来源</th></tr></thead><tbody>{version_rows}</tbody></table></div>
<p>交付目录包含下载、构建、启动和测试脚本，evidence 保存 HTTP 请求响应、耗时和进程记录。测试结束后只关闭本次启动的应用；端口被占用时直接报错。证据包也保留了首次端口冲突和请求契约校正记录。</p>
<p>本轮深入分析前三个系统的固定源码并核对五篇论文，没有构建、部署、调用模型或执行业务测试。<a href="deep-source-index.json">53 个深读源码入口</a>、<a href="paper-index.json">论文原文位置与版本</a>、<a href="top-three-analysis.json">10 个待执行实验方案</a>和 <a href="tests/test_research_design.py">报告证据检查</a>已随报告保存。生成源码为 <a href="deep_analysis.py">deep_analysis.py</a>，采集脚本为 <a href="collect_deep_sources.py">collect_deep_sources.py</a>。</p>
<p>实测记录页保留此前两套系统的结果；<a href="selection-screening.json">筛选记录</a>和 <a href="priority-ranking.json">统一排序</a>保存判断依据。这份报告用于选库和设计实验。生产可靠性、模型总体准确率及全部业务流程是否可用，仍需专门评测。</p>
"""))
# Independent HTML pages work both from file:// and a static HTTP server.
# Preserve all evidence sections; navigation no longer requires reading a long page.
page_labels = {"petclinic": "Petclinic", "heroes": "Quarkus 英雄", "travel": "旅行 Agent",
               "banking": "银行 Demo", "shopping": "购物 Agent", "aks-store": "AKS Store",
               "smartfix": "SmartFix", "eshop": "eShop", "otel": "Astronomy Shop", "boutique": "Online Boutique"}
pages = [("selection", "选库结论", "restapi-uncertainty-research.html", ["selection"])]
pages += [(r["id"], f'{r["rank"]}. {page_labels[r["id"]]}', f'research-{r["id"]}.html', [r["id"]]) for r in recommendations]
pages += [
    ("live", "实测记录", "research-live.html", ["live"]),
    ("findings", "问题分析", "research-findings.html", ["findings"]),
    ("papers", "论文与实验设计", "research-papers.html", ["papers"]),
    ("method", "实验方法", "research-method.html", ["method"]),
    ("reproduce", "复现与来源", "research-evidence.html", ["reproduce", "changes"]),
]

sections = {re.search(r'<section id="([^"]+)"', p)[1]: p for p in parts}
destinations = {anchor: file for _, _, file, anchors in pages for anchor in anchors}
css += """
main{max-width:1120px}header{padding-top:10px}.page-meta{display:flex;justify-content:space-between;gap:12px;color:var(--muted);font-size:12px}
h1{margin:12px 0}.topnav{position:sticky;top:0;z-index:5;background:#f5f7f6ed;backdrop-filter:blur(12px);padding:12px 0;margin:18px 0 0}
nav a[aria-current="page"]{background:var(--accent);color:white;border-color:var(--accent)}
.pager{display:flex;justify-content:space-between;border-top:1px solid var(--line);padding-top:20px;margin-top:28px}
.pager a{max-width:45%}.flow{border-left:2px solid #c4d9d2;padding-left:16px;margin:24px 0}
h4{margin:0 0 8px;font-size:15px}h4 small{font-weight:400;margin-left:10px}
section>h2{font-size:21px}.flow p{margin:8px 0}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.card{display:block;background:white;border:1px solid var(--line);border-radius:8px;padding:20px;text-decoration:none}.card h2{font-size:19px;margin:0 0 9px}.card p{color:var(--ink);margin:0}
@media(max-width:650px){.topnav{position:static}nav a{font-size:13px;padding:6px 9px}th,td{font-size:12px}.page-meta{display:block}}
"""
for index, (key, title, filename, anchors) in enumerate(pages):
    nav = '<nav class="topnav" aria-label="报告分页">' + "".join(
        f'<a href="{f}"' + (' aria-current="page"' if k == key else '') + f'>{t}</a>'
        for k, t, f, _ in pages) + "</nav>"
    content = "".join(sections[a] for a in anchors)
    if key == "selection":
        intro = '<p class="lead">首选仍是 <strong>Petclinic</strong>。研究“AI 调用怎样影响业务状态”时，建议重点选 <strong>Petclinic + Spring AI Travel Agent</strong>；<strong>Quarkus Super Heroes</strong>适合补充生成内容、重试和降级的对照。Quarkus 的 AI 解说不会决定或写回对战胜负，不能与前两者的业务写入等同。</p><p>十个仓库保留微服务优先的统一顺位。前三个的详情页已补充 <a href="research-petclinic.html#deep-analysis">主人 / 宠物写入</a>、<a href="research-heroes.html#deep-analysis">解说到图片生成</a>、<a href="research-travel.html#deep-analysis">预订与长期记忆</a>，以及 <a href="research-papers.html">五篇论文对应的 10 个实验方案</a>。本轮只有源码与论文分析，没有新增实测。</p><p>需要扩到五个时，再加 Online Banking Demo 和 Spring AI Shopping Agent，分别补充业务查询和订单参数问题。各项目的语言、架构、限制与证据见详情页。</p>'

        content = intro + content
        content = content.replace('十个候选仓库', '十个系统的比较')
    pager = '<nav class="pager" aria-label="上一页和下一页">'
    pager += f'<a rel="prev" href="{pages[index-1][2]}">← {pages[index-1][1]}</a>' if index else '<span></span>'
    pager += f'<a rel="next" href="{pages[index+1][2]}">{pages[index+1][1]} →</a>' if index+1 < len(pages) else '<span></span>'
    pager += '</nav>'
    legacy = json.dumps(destinations, ensure_ascii=False)
    document = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · REST / AI 微服务研究</title><style>{css}</style></head><body><main>
<header><div class="page-meta"><span>REST API · 微服务 · AI / Agent</span><span>2026-10-21 · {index+1} / {len(pages)}</span></div>
<h1>{title}</h1><p class="meta">源码版本和运行记录见“复现与来源”。点击服务名可查看源码。</p></header>
{nav}{content}{pager}<footer class="meta">资料日期：2026-10-20—21。未部署的系统仅作源码分析。</footer>
</main><script>const destinations={legacy};const anchor=location.hash.slice(1);if(destinations[anchor] && !document.getElementById(anchor))location.replace(destinations[anchor]+"#"+anchor);</script></body></html>"""
    (OUT / filename).write_text(document)
(OUT / "candidate-analysis.json").write_text(json.dumps(recommendations, ensure_ascii=False, indent=2))
(OUT / "system-details.json").write_text(json.dumps({r["id"]: SYSTEMS[r["id"]] for r in recommendations}, ensure_ascii=False, indent=2))
(OUT / "report-pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2))
print(f"Rendered {len(pages)} report pages")
