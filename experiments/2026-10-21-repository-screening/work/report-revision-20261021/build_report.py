"""Render the research deliverable from pinned source and recorded live evidence."""
import hashlib
import html
import json
import pathlib
import shutil
import re
from system_details import SYSTEMS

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
    dict(id="petclinic", name="Spring Petclinic Microservices", priority="首选：跨服务状态与 Agent 写入",
         function="宠物诊所的主人、宠物、就诊记录和兽医管理。",
         architecture="Customers、Visits、Vets、GenAI 是独立进程；Gateway 聚合 REST；Config 与 Eureka 提供配置和发现。",
         chain="POST /chatclient → LLM → addOwnerToPetclinic → Customers REST → 数据库；另有 GET /api/gateway/owners/{id} → Customers + Visits。",
         why="业务对象简单，读写结果可独立核对，既能测普通 REST 聚合，也能测模型选择工具后产生的业务状态。",
         limit="此次使用原生 HSQLDB 和本地模型。兽医 RAG 的预生成向量、Visits 工具缺失、默认聊天上下文隔离均须另查；未覆盖全部功能。",
         test="已实测 REST、两个 AI 写入工具、下游恢复及网关聊天；发现网关返回 503 后仍发生写入。浏览器与 RAG 未验收。",
         sources=[("ApiGatewayController.java", "详情聚合与空列表降级"), ("PetclinicTools.java", "四个 AI 工具"),
                  ("AIDataProvider.java", "工具到业务服务"), ("PetclinicChatClient.java", "聊天入口与异常处理")]),
    dict(id="aks-store", name="AKS Store Demo", priority="首选：轻量 AI → REST → 商品状态",
         function="宠物用品电商：商品管理、下单、队列处理；AI 辅助生成商品描述和图片。",
         architecture="Rust 商品服务、Python AI 服务、JavaScript 订单服务、Go 订单处理服务；订单另依赖 RabbitMQ 和 DocumentDB。",
         chain="POST /ai/generate/description → AI 服务 /generate/description → 真实模型；客户端随后 POST / 保存商品，再 GET /{id} 核对。",
         why="模型输出与业务写入分开，容易记录输入、输出和最终商品字段。源码原生支持本地兼容模型，无需为实验另写业务服务。",
         limit="已运行商品、AI、商店、管理端、订单、RabbitMQ、Makeline 和 MongoDB。采用原生进程及 Vite 开发服务器，未验证生产 nginx、DocumentDB、Azure 或图片生成。商品仍为内存状态。描述生成路径没有自主 Agent。",
         test="后端已走通 AI 商品到订单完成及持久化；浏览器下单成功，但点击完成后页面与数据库状态不一致，验收失败。",
         sources=[("src/product-service/src/app.rs", "商品与 AI REST 入口"), ("src/ai-service/routers/description_generator.py", "真实模型调用"),
                  ("src/product-service/src/routes/products.rs", "商品写入与导入"), ("src/product-service/src/routes/ai.rs", "HTTP 代理", "async fn proxy_post")]),
    dict(id="travel", name="Spring AI Travel Agent", priority="第三个建议部署：Agent／MCP／REST",
         function="航班、酒店、租车查询与预订、修改、取消。",
         architecture="中央 Spring AI Agent + 三个 MCP Server + 三个业务微服务；业务状态存于内存，Agent 长短期记忆另有 MongoDB 配置。",
         chain="GET /api/v1/agent → 模型 → createFlightBooking 等 MCP 工具 → POST /api/v1/bookings → 业务预订状态。",
         why="五个候选中 Agent 到 MCP 再到业务 REST 的层次最清楚；适合比较模型答复、工具结果和实际预订状态是否一致。",
         limit="仅核查源码，未运行。当前为 Java 25、Bedrock Claude 和 MongoDB 向量记忆配置；业务预订只是示例，航班存在即 CONFIRMED，没有真实航司出票或付款确认。",
         test="未部署。明确准备条件：修正 Compose 的 flights-microserivce 拼写；准备 Java 25、MongoDB 与 Bedrock 模型访问。不能用函数 mock 宣称旅行系统跑通。",
         sources=[("AgentController.java", "Agent 入口"), ("BookingsTools.java", "MCP 工具"), ("BookingsApi.java", "共享 REST 契约"),
                  ("BookingsService.java", "确认与取消逻辑"), ("BookingsRepository.java", "原生内存状态"), ("compose.yaml", "部署拼写问题")]),
    dict(id="otel", name="OpenTelemetry Astronomy Shop", priority="扩展：多协议传播与可观测性",
         function="购物车、结算、支付、发货，以及购物 Agent。",
         architecture="多语言业务微服务；Agent 工具调用前端 REST，内部结算主要走 gRPC，也有消息和观测组件。",
         chain="POST /prompt → Agent checkout 工具 → POST /api/checkout → gRPC PlaceOrder → 支付、配送。",
         why="链路追踪和跨服务调用现成，适合把工具输入输出、HTTP 结果、gRPC 错误与业务步骤对齐。",
         limit="仅核查当前固定源码。不是纯 REST 内部架构，部署较重；默认 USE_VCR=True，必须关闭回放并记录真实模型配置才能测模型行为。支付配送为演示业务。",
         test="本轮未部署。旧报告的合成后端／工具测试不计入跑通数量。",
         sources=[("src/agent/src/agents/agents.py", "Agent 装配"), ("src/agent/src/agents/llm.py", "默认录制回放"),
                  ("src/shared/tools.py", "checkout HTTP 工具"), ("src/frontend/pages/api/checkout.ts", "HTTP 到 gRPC"),
                  ("src/checkout/main.go", "支付后配送顺序")]),
    dict(id="eshop", name="dotnet/eShop", priority="扩展：AI 购物与异步库存订单",
         function="商品、购物车、订单、库存、付款和可选购物助手。",
         architecture="Catalog、Basket、Ordering 等业务服务；Aspire 启动，PostgreSQL／pgvector、Redis、RabbitMQ；AI 为可选能力。",
         chain="ChatState 的 SearchCatalog / AddToCart 工具 → 商品检索或购物车服务；订单 REST 与库存确认、付款后扣减通过事件衔接。",
         why="可以把 AI 选商品、加购物车与后续订单状态分开验证；适合分析读到的库存和实际扣减之间的状态变化。",
         limit="仅核查当前固定源码；AI 默认不启用，Ollama 开关当前写在 AppHost 代码中。系统较重，Basket 含 gRPC，事件总线不是 REST；不能说聊天 Agent 能完成支付。",
         test="本轮未部署，旧 EF InMemory 测试不计入跑通数量。",
         sources=[("AppHost.cs", "部署与 AI 开关"), ("ChatState.cs", "实际聊天工具"), ("CatalogAI.cs", "向量模型"),
                  ("OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs", "库存校验"),
                  ("OrderStatusChangedToPaidIntegrationEventHandler.cs", "付款后扣减")]),
]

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

parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>不确定性测试选库：5 个业务系统与实测结果</title>
<style>{css}</style></head><body><main>
<div class="meta">2026-10-20 · 基于 2026-10-14 旧报告继续调研 · 源码固定到提交 · 实测使用本地真实模型</div>
<h1>不确定性测试：5 个业务系统，先从两条已验证的链开始</h1>
<p class="lead"><strong>建议先用 Petclinic 和 AKS Store 开展实验；第三个选 Spring AI Travel Agent。</strong><br>
Astronomy Shop 和 eShop 用来扩展协议、服务数量和异步状态变化。下面的推荐是本轮候选中的选择，不代表穷尽所有开源项目后的排名。</p>
<nav><a href="#selection">五个推荐</a><a href="#live">实际运行</a><a href="#findings">问题与兜底</a><a href="#method">实验怎么做</a><a href="#changes">相对旧报告</a><a href="#reproduce">复现与证据</a></nav>
"""]

rows = "".join(f"""<tr><td>{repo_link(r['id'], r['name'])}<br><small>{r['priority']}</small></td>
<td>{r['function']}</td><td>{r['architecture']}</td><td>{r['test']}</td></tr>""" for r in recommendations)
parts.append(section("selection", "五个推荐仓库",
    "<p>优先要求仓库已有明确业务对象、可追踪的跨进程接口和可核对的业务结果；内部 AI／Agent 必须能追到实际代码。多容器、SDK、工作流编辑器本身不足以满足这个筛选条件。</p>"
    '<div class="table"><table><thead><tr><th>仓库与用途</th><th>现成业务</th><th>服务边界与协议</th><th>本轮证据</th></tr></thead><tbody>' + rows + "</tbody></table></div>"
    "<p>这五个都是参考应用或演示业务系统。它们适合作为可控研究对象，但不等于生产系统，也不能把演示付款、内存预订当作外部机构已完成交易。</p>"))

for r in recommendations:
    src = " · ".join(link(r["id"], *entry) for entry in r["sources"])
    license_name = "Apache-2.0" if r["id"] in ["petclinic", "otel"] else "MIT"
    detail = SYSTEMS[r["id"]]
    service_rows = []
    for name, language, role, path in detail["services"]:
        source = ROOT / "work/repos" / r["id"] / path
        assert source.exists(), source
        kind = "tree" if source.is_dir() else "blob"
        url = repos[r["id"]]["remote"].removesuffix(".git") + f"/{kind}/{repos[r['id']]['commit']}/{path}"
        service_rows.append(f'<tr><td><a href="{url}">{name}</a></td><td>{language}</td><td>{role}</td></tr>')
    architecture = f'<p>{detail["summary"]}</p><h3>服务与实现语言</h3><div class="table"><table><thead><tr><th>服务 / 组件</th><th>语言与框架</th><th>职责和数据</th></tr></thead><tbody>{"".join(service_rows)}</tbody></table></div><p class="meta">{detail["versions"]}</p>'
    architecture += '<h3>具体调用关系</h3>'
    for title, chain, protocol, explanation in detail["flows"]:
        architecture += f'<article class="flow"><h4>{title} <small>{protocol}</small></h4><div class="chain">{html.escape(chain)}</div><p>{explanation}</p></article>'
    architecture += f'<h3>数据存储</h3><p>{detail["storage"]}</p><h3>适合测试什么</h3>'
    parts.append(section(r["id"], r["name"], architecture +
        f'<p><strong>{r["priority"]}</strong>。{r["why"]}</p><div class="chain">{html.escape(r["chain"])}</div>'
        f'<h3>实际覆盖与限制</h3><p>{r["test"]}</p><p>{r["limit"]}</p><p>{src}</p><small>固定提交：{repos[r["id"]]["commit"]} · 主仓库许可：{license_name}</small>'))

pe, ae = events("petclinic"), events("aks")
assert any(e["kind"] == "assertion_passed" and "database" in e["case"] for e in pe)
assert any(e["kind"] == "assertion_passed" and "product save" in e["case"] for e in ae)
generation = next(e for e in ae if e["kind"] == "assertion_passed" and "product save" in e["case"])
pet_model = next(e for e in pe if e["kind"] == "http" and e["url"].endswith("/chatclient"))
ak_times = [e["seconds"] for e in ae if e["kind"] == "http" and e["url"].endswith("/ai/generate/description") and e["status"] == 200]
parts.append(section("live", "运行结果", f"""
<p class="lead">15 项业务测试中，14 项通过，1 项失败：AKS 管理页面显示订单已完成，数据库却仍记录为处理中。通过项中有些测试专门用于复现错误，不代表系统行为正确。报告分页与链接检查另有 1 项，通过。</p>
<p>测试在 Apple Silicon / macOS、24 GiB 内存的机器上运行。Petclinic 使用 JDK 21，各服务独立启动；AKS 商品服务使用 Rust，AI 服务使用 Python 3.12。模型为本机已有的 Ollama <code>qwen3-vl:8b</code>（Q4_K_M），监听 <code>127.0.0.1:11435</code>。测试调用实际模型和下游服务，未使用回放、固定回答或替身。</p>
<h3>Petclinic：6 项测试通过</h3>
<p>共启动 7 个服务：Config、Eureka、Gateway、Customers、Visits、Vets、GenAI。通过 Gateway 创建主人、宠物和就诊记录，再查询聚合结果；直接调用 GenAI 时，模型能新增主人，也能把宠物添加到指定主人名下，结果均由业务接口读回核对。无效主人数据返回 400，兽医接口能读到种子数据。</p>
<p>停掉 Visits 后，聚合接口仍返回 200，已有就诊记录却变成空列表；重启服务后记录恢复。另一次实验对比 Asia/Shanghai 和 UTC，确认日期偏移出在服务自身的日期处理。</p>
<p>经过 Gateway 的聊天请求在 10.014 秒后返回 503，但约 34 秒时，轮询已查到新增主人。网关报错后，后端仍可能完成写入。直接调用 GenAI 的两个写入工具虽已通过，默认聊天界面是否可用还没有验证。</p>
<p>未测范围：浏览器聊天、兽医向量检索、MySQL、并发多用户和 OpenAI 云模型。本地负载和模型推理都会影响耗时，这些记录不作为性能基准。</p>
<h3>AKS：8 项后端测试通过</h3>
<div class="chain">管理端 HTTP → 商品服务 → AI 服务 → 本地 LLM → 保存商品 → 商店 HTTP → 订单服务 → RabbitMQ → Makeline → MongoDB → 状态更新 → 重启 Makeline 后回读</div>
<p>启动的 6 个应用进程为 Rust Product、Python AI、Node Order、Go Makeline，以及 Vue 商店和管理端。依赖服务包括 RabbitMQ 4.3.5、MongoDB 8.0.14 和本地模型。前端使用仓库原有的 Vite 开发服务器，数据库使用项目支持的 MongoDB API 配置，未按 Compose 部署 nginx 和 DocumentDB。</p>
<p>模型生成的商品描述经管理端保存后，商店能读到同一商品。订单 <code>4627</code> 经队列写入数据库，再通过管理端 HTTP 接口更新为 Complete=2。重启 Makeline 后，读回结果完全一致。</p>
<p>消费者停机时，下单仍返回 201，重启后订单成功入库。相同订单提交两次则产生了两个不同订单号，本次未观察到幂等去重。</p>
<p>异常测试发现：AI 参数错误返回 422，停掉 AI 服务后返回 500；批量导入返回 400 时，部分商品已经保存。非法订单号在 Makeline 返回 400，经 Vite 管理端代理后却变成了 200。</p>
<p>同一输入生成 3 次商品描述，得到 {generation['distinct_outputs']} 个不同文本，分别耗时 {', '.join(map(str, ak_times))} 秒。文字保存后能原样读回，但内容仍需核实。例如，输入只有“cotton、dog toy”标签，一条输出却宣称不会造成噎塞风险，没有输入依据。3 次结果能说明本次输出有差异，还不足以估计概率分布、失败率或可靠性。</p>
<h3>浏览器下单成功，完成订单验收失败</h3>
<p>在浏览器中将生成商品 Research Rope 加入购物车并下单，管理端出现订单 <code>8999</code>。点击 Complete Order 后，页面显示 Completed；独立查询 Makeline，返回的却是 <code>status=1</code>。Go 服务将 Processing 定义为 1、Complete 定义为 2，因此验收断言 <code>1 == 2</code> 失败，日志已保留。</p>
<p>前后端对状态值的定义不一致。Vue 在完成操作中写入 1，又把所有非零状态显示为 Completed。列表还有一处错误：它用不存在的 <code>id</code> 字段查找要移除的订单，结果首项消失，刚处理的订单仍留在列表中。修正时应统一状态值，并改用 <code>orderId</code> 查找订单。</p>
<figure><img src="evidence/aks-browser-completed.png" alt="管理端显示订单 8999 Completed，独立后端查询实际状态为 Processing" style="max-width:100%;border:1px solid #dce5e6"><figcaption class="meta">页面显示 Completed；独立接口查询得到的数据库状态仍为 Processing。</figcaption></figure>
<p>后端 API 测试通过，浏览器完成订单这一步仍未通过。生产 nginx 镜像、DocumentDB / Azure、图片生成、实际支付配送，以及商品重启后是否保留，均未测试。</p>
<h3>原始记录</h3>
<p><a href="evidence/petclinic-test.log">Petclinic 测试结果</a> · <a href="evidence/aks-test.log">AKS 测试结果</a> ·
<a href="evidence/petclinic-results.json">Petclinic 请求／响应</a> · <a href="evidence/aks-results.json">AKS 请求／响应</a></p>
<p>日期 A/B：<a href="evidence/petclinic-dates-test.log">测试结果</a> · <a href="evidence/petclinic-dates-results.json">两个时区的实际响应</a>。</p>
<p>扩展实测：<a href="evidence/petclinic-extended-test.log">Petclinic 2 项</a> · <a href="evidence/petclinic-extended-results.json">网关与工具写入记录</a> · <a href="evidence/aks-orders-test.log">AKS 订单 4 项</a> · <a href="evidence/aks-orders-results.json">订单请求响应</a> · <a href="evidence/aks-browser-acceptance-test.log">浏览器验收失败</a> · <a href="evidence/aks-browser-acceptance-results.json">页面操作后的真实状态</a>。</p>
"""))

findings = [
    ("Petclinic", "已实测", "网关约 10 秒返回 503，模型继续调用工具，随后新增主人。",
     "网关超时限制与长耗时模型执行分离；HTTP 响应失败没有取消或撤销后端业务写入。",
     "记录操作 ID 与最终状态，写入工具提供幂等约束。延长超时只能改善等待体验，不能解决重试后的重复写入。", link("petclinic", "ApiGatewayApplication.java", "10 秒限制")),
    ("AKS Store", "浏览器 + REST 实测，验收失败", "页面完成订单后显示 Completed，后端却保存 Processing=1；列表还移除了另一条订单。",
     "Vue 完成操作写 status=1，并把非零均显示为 Completed；Go 定义 Complete=2。列表定位使用未定义的 id，两个 undefined 会被当成相等。",
     "统一枚举值与显示映射，用 orderId 定位；保留本次失败验收，修复后用同样流程验证。", link("aks-store", "OrderDetailView.vue", "页面写入状态") + " · " + link("aks-store", "orders.go", "Go 枚举") + " · " + link("aks-store", "src/stores/index.ts", "列表定位")),
    ("AKS Store", "已实测，仅 Vite 开发部署", "Makeline 更新非法订单号返回 400，管理端 HTTP 代理仍返回 200。",
     "Vite 中间件在 fetch 完成后直接设置成功状态，没有检查 response.ok。商店下单代理有同类代码，但本次未单独注入其下游 4xx。",
     "检查下游状态并传播结构化错误；生产 nginx 路径须另测，不能外推。", link("aks-store", "src/store-admin/vite.config.ts", "管理端代理") + " · " + link("aks-store", "src/store-front/vite.config.ts", "商店代理")),
    ("Petclinic", "已实测，时区 A/B", "创建就诊返回 2026-10-20，但随后读取为 2026-10-19；仅将 JVM 时区从 Asia/Shanghai 改为 UTC 后，读取恢复为 2026-10-20。",
     "同一业务日期使用 java.util.Date、@Temporal(TIMESTAMP) 与 SQL DATE；带时区的瞬间值与无时区日期语义混用。A/B 已把问题定位到该服务自身日期持久化／序列化路径，不是网关合并或模型输出。",
     "根本修正应统一为 LocalDate 与 SQL DATE；统一 UTC 可作诊断对照，不能替代日期语义修正。这是确定性数据错误，不应包装成模型随机性。", link("petclinic", "Visit.java", "实体映射") + " · " + link("petclinic", "schema.sql", "SQL 类型")),
    ("Petclinic", "已实测", "Visits 停止后，原本存在的就诊记录变为空列表，聚合接口仍返回 200；恢复服务后记录重新出现。",
     "ApiGatewayController 把任何 Visits 调用异常转换成 emptyVisitsForPets，丢掉“没有记录”和“获取失败”的区别。",
     "应改为显式下游不可用，或返回带完整性标志的部分结果；不要用空数组代表未知。本轮保留上游原状用于实验。", link("petclinic", "ApiGatewayController.java", "源码")),
    ("AKS Store", "已实测", "导入两个商品：第一条合法、第二条非法；接口返回 400，但第一条已经写入。",
     "add_products 在循环里逐条 insert，遇错直接返回，没有预校验整批或回滚。",
     "最小修正是先验证整批再修改内存状态，或者明确返回逐项成功结果；客户端不能把 400 理解成零写入。", link("aks-store", "src/product-service/src/routes/products.rs", "源码")),
    ("AKS Store", "源码确认", "ai/tuning/dataset 使用固定问答模板；AI /health 声明可生成描述，但不探测模型。",
     "模板数据与真实生成接口是两条路径；健康状态只反映服务响应。",
     "模板不用于模型随机性或效果实验；可保留作训练数据示例。健康检查和业务推理成功分别验收。", link("aks-store", "src/product-service/src/routes/ai.rs", "模板源码", "INTERACTIONS")),
    ("Petclinic", "源码确认", "聊天异常转成固定不可用文本；listVets 在 JSON 异常时返回空列表；向量文件存在时直接加载预生成数据。",
     "返回类型未完整携带错误来源，预生成向量与模型、兽医数据版本分别演进。",
     "聊天错误应用非 2xx 或结构化错误；兽医异常不应伪装成无匹配。预生成向量可保留，但必须固定来源和模型，不能直接拿本地聊天模型替代其 embedding。", link("petclinic", "PetclinicTools.java", "工具") + " · " + link("petclinic", "VectorStoreController.java", "向量")),
    ("旅行 Agent", "源码确认", "Compose 的 FLIGHTS_API_BASE_URI 指向 flights-microserivce；代码预订在验证航班存在后即 CONFIRMED。",
     "前者是服务名拼写错误；后者是简化业务假设，没有外部出票确认。",
     "部署前修正主机名。CONFIRMED 可作为示例业务状态研究，但不能解释成真实航班已出票，也不应为贴标签另造随机预订服务。", link("travel", "compose.yaml", "Compose") + " · " + link("travel", "BookingsService.java", "确认逻辑")),
    ("Astronomy Shop", "源码确认", "LLM 默认启用 VCR；工具把连接异常包装成文本；checkout 错误类型部分依赖字符串前缀判断。",
     "回放用于演示复现，错误在跨协议转换时丢失部分结构；当前前端已有支付失败 422 分支，不能沿用旧版本一概而论。",
     "回放保留为对照组，真实模型实验关闭 USE_VCR。分别记录 HTTP／gRPC／工具文本，不只判断最终回复是否流畅。", link("otel", "src/agent/src/agents/llm.py", "回放") + " · " + link("otel", "src/frontend/pages/api/checkout.ts", "错误转换")),
    ("eShop", "源码确认，未实测", "库存校验只处理查到的商品；未找到商品时不向检查列表加入拒绝项。付款后扣减不使用 RemoveStock 返回值。",
     "“所有已检查项没有失败”可能被当成“请求的所有商品均有库存”；检查与扣减又分处事件阶段。",
     "候选实验应包含缺失商品和并发订单，核对实际事件与库存；当前只确认代码路径，不能宣称已复现超卖。", link("eshop", "OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs", "库存校验")),
]
rows = "".join(f'<article class="flow"><h3>{name}：{symptom}</h3><p class="meta">{level}</p><p>{cause}</p><p>{fix}</p><p>{src}</p></article>'
               for name, level, symptom, cause, fix, src in findings)
parts.append(section("findings", "发现的问题、兜底和处理建议",
    "<p>不把所有降级都删掉。需要纠正的是把失败变成业务成功、把未知变成空值、或用回放替代真实推理后仍声称测到了模型行为。下面区分已发生的结果和仅由源码支持的风险。</p>"
    + rows +
    "<p>本轮任务是选库并跑通，未改写研究对象的业务实现。测试中的“通过”包含成功复现错误行为，不等于认定这些行为正确；后续验证修复时，应将观察断言改为目标行为断言。</p>"))

parts.append(section("method", "下一步实验只围绕可核对的事实",
    """<ol>
<li><strong>固定实验对象。</strong>同时固定主仓库、配置仓库、依赖、模型摘要、提示词与初始数据。先重置状态再比较；同一对话的连续请求与新对话重复实验分开记录。</li>
<li><strong>三处取证。</strong>保存调用方请求与可见响应、服务／工具执行记录、最终业务状态。模型说“成功”必须由数据库或后续查询确认，HTTP 200 也不能代替业务完整性。</li>
<li><strong>一次只改变一个条件。</strong>先测真实正常链，再分别改变下游存活状态、输入是否完整、模型温度或重复请求。人工停服务是受控故障，不是自然故障概率样本。</li>
<li><strong>先记录差异，再解释。</strong>文本不同未必业务结果不同；200 空数组可能来自无数据，也可能来自失败；400 可能仍产生部分写入。记录观察者、时点和待确认命题，不预填人工“不确定性真值”。</li>
</ol><p>第一组建议用 Petclinic 的“下游不可用 → 聚合空值 → 调用方判断”及 AKS 的“生成文本 → 商品字段”和“批量失败 → 部分状态”。旅行 Agent 用作新增业务领域；Astronomy Shop 与 eShop 扩展协议和异步处理。三个电商不能按完全独立业务领域统计。</p>"""))

parts.append(section("changes", "相对旧报告的调整",
    """<div class="table"><table><thead><tr><th>原结果</th><th>本轮决定与理由</th></tr></thead><tbody>
<tr><td>Dify、RAGFlow、Conductor、EdgeX 等平台</td><td>移出前五。它们也是软件系统，但尚需另建具体业务流程，不符合本轮优先研究现成业务系统的目的；不以“有 REST、有 AI”直接入选。</td></tr>
<tr><td>Petclinic、Astronomy Shop、eShop</td><td>保留，并重新拉取、固定源码。Petclinic 增加真实运行；另外两项仍明确为源码分析，更新配置和错误处理信息。</td></tr>
<tr><td>Eventuate Saga</td><td>保留为无 AI 的跨服务状态基线，退出本轮前五；所查业务链没有内部 AI／Agent。</td></tr>
<tr><td>Traccar、Home Assistant、Open-Meteo、OwnTracks</td><td>适合设备或环境数据研究，但与当前微服务内部 AI 调用的交集较小，暂不优先。</td></tr>
<tr><td>Medplum、HAPI FHIR、τ²-bench、已有 healthcare</td><td>分别存在独立业务微服务未证明、脚手架、模拟工具环境或已用于研究设计等边界，不用来凑齐五个新候选。</td></tr>
<tr><td>新增 AKS Store 与旅行 Agent</td><td>都有已经实现的业务、跨进程 API 和真实模型接入代码；分别补充低成本 AI 业务切片和清楚的 Agent／MCP／REST 调用链。</td></tr>
</tbody></table></div><p>旧报告的主要问题是筛选口径太宽，把“可提供研究材料”和“适合直接开展业务实验”混在了一张推荐清单里。本轮将前五限定到后者，并把未运行、模拟数据、协议边界直接写在推荐项中。</p>"""))

version_rows = "".join(f"<tr><td>{r['id']}</td><td><code>{r['commit']}</code></td><td>{repo_link(r['id'], '仓库')}</td></tr>"
                       for r in repos.values())
parts.append(section("reproduce", "复现材料与验收边界",
    f"""<p><a href="reproduce.txt">环境、构建与复现命令</a> · <a href="tests/test_petclinic_live.py">Petclinic smoke</a> ·
<a href="tests/test_aks_live.py">AKS 商品 smoke</a> · <a href="tests/test_petclinic_extended_live.py">Petclinic 扩展 smoke</a> · <a href="tests/test_aks_orders_live.py">真实订单链 smoke</a> · <a href="tests/test_aks_browser_acceptance.py">浏览器结果验收</a> · <a href="tests/test_report_navigation.py">分页链接检查</a> · <a href="source-index.json">{len(refs)} 个固定源码证据入口</a> ·
<a href="repositories.json">仓库版本清单</a> · <a href="research-evidence.zip">完整证据包</a></p>
<div class="table"><table><thead><tr><th>对象</th><th>固定提交</th><th>来源</th></tr></thead><tbody>{version_rows}</tbody></table></div>
<p>下载、构建、启动和测试脚本均保存在交付目录，实际 HTTP 请求、响应、耗时和进程记录在 evidence 中。运行后停止测试创建的应用进程；不会停止原来占用端口的程序。首次端口冲突与契约校正记录保留在证据包中。</p>
<p>源码和实测结果足以支持本报告列出的现象，不支持推断生产可靠性、模型总体准确率、所有业务链可用或论文评测已完成。</p>
"""))
# Independent HTML pages work both from file:// and a static HTTP server.
# Preserve all evidence sections; navigation no longer requires reading a long page.
pages = [
    ("selection", "选库结论", "restapi-uncertainty-research.html", ["selection"]),
    ("petclinic", "Petclinic", "research-petclinic.html", ["petclinic"]),
    ("aks-store", "AKS Store", "research-aks-store.html", ["aks-store"]),
    ("travel", "旅行 Agent", "research-travel.html", ["travel"]),
    ("otel", "Astronomy Shop", "research-otel.html", ["otel"]),
    ("eshop", "eShop", "research-eshop.html", ["eshop"]),
    ("live", "实测记录", "research-live.html", ["live"]),
    ("findings", "问题分析", "research-findings.html", ["findings"]),
    ("method", "实验方法", "research-method.html", ["method"]),
    ("reproduce", "复现与来源", "research-evidence.html", ["reproduce", "changes"]),
]
sections = {re.search(r'<section id="([^"]+)"', p)[1]: p for p in parts[1:]}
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
        cards = "".join(
            f'<a class="card" href="{destinations[r["id"]]}"><h2>{r["name"]} →</h2><p>{SYSTEMS[r["id"]]["summary"]}</p></a>'
            for r in recommendations)
        intro = '<p class="lead">优先选择 <strong>Petclinic 和 AKS Store</strong>；需要 Agent → MCP → REST 链路时，再部署旅行 Agent。Astronomy Shop 与 eShop 用于扩展协议和异步处理实验。</p><p>五个候选都有独立业务服务，但内部协议不同：前三个以 REST 业务接口为主，后两个混合 gRPC 和消息。它们都是参考应用或演示系统。</p>'
        content = intro + '<div class="cards">' + cards + '</div>' + content
        content = content.replace('五个推荐仓库', '五个系统的比较')
    pager = '<nav class="pager" aria-label="上一页和下一页">'
    pager += f'<a rel="prev" href="{pages[index-1][2]}">← {pages[index-1][1]}</a>' if index else '<span></span>'
    pager += f'<a rel="next" href="{pages[index+1][2]}">{pages[index+1][1]} →</a>' if index+1 < len(pages) else '<span></span>'
    pager += '</nav>'
    legacy = json.dumps(destinations, ensure_ascii=False)
    document = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · REST / AI 微服务研究</title><style>{css}</style></head><body><main>
<header><div class="page-meta"><span>REST API · 微服务 · AI / Agent</span><span>2026-10-20 · {index+1} / {len(pages)}</span></div>
<h1>{title}</h1><p class="meta">源码固定到提交；运行结果按具体链路验收。服务名可打开对应版本的源码。</p></header>
{nav}{content}{pager}<footer class="meta">同目录保留源码索引、请求响应、测试脚本和复现说明。未运行项目的架构结论只依据源码。</footer>
</main><script>const destinations={legacy};const anchor=location.hash.slice(1);if(destinations[anchor] && !document.getElementById(anchor))location.replace(destinations[anchor]+"#"+anchor);</script></body></html>"""
    (OUT / filename).write_text(document)
(OUT / "candidate-analysis.json").write_text(json.dumps(recommendations, ensure_ascii=False, indent=2))
(OUT / "system-details.json").write_text(json.dumps(SYSTEMS, ensure_ascii=False, indent=2))
(OUT / "report-pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2))
print(f"Rendered {len(pages)} report pages")
