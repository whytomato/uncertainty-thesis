"""Build this week's offline report using the layout of the 18 November report."""
import base64
import json
from collections import Counter
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPERIMENTS = ROOT / "experiments"
NOV19 = EXPERIMENTS / "2026-11-19-十系统状态与不确定性"
ATLAS = NOV19 / "状态与不确定性"
EVIDENCE = ATLAS / "证据"
PRIOR = HERE.parent / "2026-11-18" / "不确定性模型研究进展报告.html"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def archived_html(path):
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def link(path, title):
    return f'<a href="../../../{path.relative_to(ROOT).as_posix()}">{escape(title)}</a>'


def table(headers, rows):
    head = "".join(f'<th scope="col">{v}</th>' for v in headers)
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def figure(key, kind, title, caption):
    path = ATLAS / "图源" / f"{key}-{kind}.svg"
    svg = base64.b64encode(path.read_bytes()).decode("ascii")
    return (f'<figure><button class="enlarge" type="button" aria-label="放大：{title}">'
            f'<img src="data:image/svg+xml;base64,{svg}" alt="{title}"></button>'
            f'<figcaption><b>{title}</b>　{caption}</figcaption></figure>')


def jumps(key, label):
    return f'<a href="#case-{key}">{label}</a>'


# Short descriptions for the overview, the new experiment and the outstanding business question.
CASES = {
    "immich": ("Immich", "搜图再入册", "立即搜的 4 张图均漏检，重搜后入册。", "按图片 ID 检查每次搜索的前 20 项，再读相册关联。12 张图各上传一次，只有首轮漏检才重试。", "页面提示、后台写入和搜索快照要分别取时。还需在新图片上按浏览器提示触发搜索。"),
    "onyx": ("Onyx", "跨项目删除", "本项目都已解绑，4 个文件中 2 个仍被另一项目引用并保留。", "用 4 个新文件，先固定当前项目已解绑，再查其他项目。首次删除前封存预测，删除后按同一文件 ID 核对。", "删前补查关联可以区分本批的两种结果。下一轮换文件，检查只能看到当前项目的调用方究竟能预判几次删除。"),
    "quarkus": ("Quarkus Super Heroes", "胜方与计分", "同一请求打了 32 场，每一场都只给胜方加 1。", "固定对战请求，对齐不同战斗 ID、胜方和计分读回。用相邻两次总分的差值定位本场加给了哪一边。", "本批记录有 30 场英雄胜、2 场反派胜。下一轮要沿事件 ID 测计分可见时间；这批次数不能给出胜率。"),
    "eshop": ("eShop", "订单发货", "从 Paid 发货产生新事件；已发货再调用，终态相同却抛出异常。", "在领域对象上重复调用发货方法。每次记录原状态、最终状态、新增事件及异常。", "把已知状态下的发货规则作为误报对照。要判断支付确认延迟是否影响实际发货，还需服务层订单和消息读回。"),
    "petclinic": ("Petclinic", "主人聚合档案", "18 次聚合查询都返回 200，其中 3 次正文为空。", "在验证序列中取出聚合操作，按执行前是否有选中的主人分组，再读 HTTP 状态和正文类型。", "正常接口也可能拿不到主人信息。证据到达 API 正文；页面上怎样显示这两种结果还要单测。"),
    "banking": ("Online Banking", "转账与余额", "A 转 B 成功和余额不足被拒，最后都可读到 A=0、B=25。", "限定两个账户和同一转账额。比较相同方向、不同起始余额时的响应及两个账户的读回。", "必须保留起始余额。下一轮需要独立的交易号，才好把资金变化和某一次请求对应起来。"),
    "otel": ("OTel Astronomy Shop", "购物车与订单", "原模型都记作 2+ 的购物车，在订单上分别记为 2、3、5 件。", "各取 2、3、5 件直接结账，再分别与清空后加 1 件再结账配对，按订单 ID 回查明细。", "若建模问题是结算数量，购物车要保留原数值。另一个未决点是购物车加购后用户字段出现两个值，需对齐读回时刻。"),
    "aks-store": ("AKS Store", "工作列表取单", "加入另一笔待取单后列表有了返回，但三种条件下都没有目标订单。", "将目标分别设为处理中、未知或已完成，先单独取单，再加入另一笔待取单，比较列表中的订单 ID。", "接口有返回不能判定目标进入处理。下一轮保留目标本身待取的正例，再追到处理者手中的 ID。"),
    "weknora": ("WeKnora", "文档解析与检索", "pending 时 3 次未命中；processing、finalizing 时共 9 次命中。", "对 3 个文档共查询 12 次，记录检索前后处理状态，核对返回的块是否含目标编号。", "已有块能被检索到。回答是否使用该块需要跟踪问答上下文；仅凭这批查询还接不上这一段。"),
    "wrenai": ("WrenAI", "已付款订单总额", "数值正确也可能选错订单；逐笔加 1 可以查出哪些行参与求和。", "先在原研究库中比较两条 SQL。23 日固定这两条查询，在本机 SQLite 上改变订单编号和金额，分别核对答案和参与求和的行。", "固定编号查询是人工编写的负对照。这次只检验执行语义；若研究模型生成的波动，要固定数据重新发出生成请求。"),
}

BRIEF = archived_html(PRIOR)
OLD = archived_html(NOV19 / "十系统业务流转" / "报告.html")
MODELS = read_json(ATLAS / "状态与边.json")
COMPARISON = read_json(EXPERIMENTS / "2026-11-23-ten-system-comparison" / "results.json")
CHECKS = read_json(EXPERIMENTS / "2026-11-23-field-checks" / "results.json")
NEW = EXPERIMENTS / "2026-11-23-business-interventions"
TRIALS = read_json(NEW / "results.json")
CONTRASTS = read_json(NEW / "contrasts.json")
CHALLENGE = read_json(NEW / "challenge.json")
UI = EXPERIMENTS / "2026-11-23-immich-ui"
GUARD = read_json(NEW / "guard-probe.json")
FOLLOW = read_json(NEW / "follow-outcome.json")
LABELS = ["本周进展", "Immich", "下游读回", "候选与反例", "轨迹验证", "研究与补测", "源码定位"]

# What actually ran in the component checks, and where the evidence stops.
FRESH = {
    "immich": ("索引任务", "编码中或等锁时切换模型，两次均跳过写入。配置稳定后对同一目标重跑，均写入。", "执行原任务方法；编码器、锁和配置可控，写入用真实 SQLite。没有计量线上搜索延迟。"),
    "onyx": ("文件删除与查询", "只被助手引用也会保留。无引用时，查询已返回 404，数据库行仍为 DELETING。", "执行原删除和查询函数。SQLite 和 ORM 实际提交，后台任务只登记、不消费。"),
    "quarkus": ("胜方判定", "等级差为 0 时会进入随机决胜分支；英雄高 3 级时所有枚举输入均由英雄胜。", "两方调整上限设为 3，枚举等级差、两次随机调整和备用硬币输入。126 行不是 126 场线上战斗。"),
    "eshop": ("已付款事件消费", "请求扣 5 件、库存仅 2 件时，实际扣 2 件，处理器照常调用保存。", "原事件处理与扣库存方法一起执行；保存端记录调用与快照，没有连接真实消息代理或订单库。"),
    "petclinic": ("就诊归入档案", "就诊表始终有 4 条。选择宠物 11 和 22 时分别归入 1 和 2 条；编号 99 的记录没有归给它们。", "原就诊表 DDL 在 H2 兼容模式执行，原网关匹配方法处理受控的就诊响应。未运行完整 Web 服务。"),
    "banking": ("转账与余额展示", "借方请求被拒时不会发贷方请求；借方被接受、贷方被拒时，两笔请求均已发出。", "原转账方法发送 HttpClient 请求，受控传输返回指定响应；另实测余额整理函数，无字段与明确为零都传出 0。没有测银行账本。"),
    "otel": ("结账后的商品补读", "下单网关已返回订单，再读商品失败，结账处理函数以异常结束，尚未写响应。", "原前端 API 处理函数实际执行，订单与商品依赖由夹具返回。这里只能定位处理函数边界。"),
    "aks-store": ("订单投递", "队列调用未完成时没有 201；投递确认后才设置 201。投递异常时函数未设置状态码。", "执行原下单路由，拦截消息边界检查订单 ID 和数量。没有由此判定最终入库或框架错误码。"),
    "weknora": ("答案与引用", "答案相同，结果可有引用也可无引用；已收答案却缺少完成事件时，客户端报错。", "原 MCP 客户端通过本机 HTTP 读取受控 SSE 流；另测表格解析。服务端检索和大模型生成未运行。"),
    "wrenai": ("金额与缺失数据", "一笔已付 7 元与一笔 7 元加一笔金额未知的订单，原查询都返回 7。", "在 SQLite 执行归档生成的原 SQL，检查 7 组输入和独立逐行加总。只检验执行语义。"),
}


def sheet(index, title, content, footer):
    return (f'<article class="sheet" id="page-{index}"><header><span>软件系统不确定性模型自动生成研究</span>'
            f'<span>{LABELS[index-1]}　{index:02} / {len(LABELS):02}</span></header><h1>{title}</h1>{content}'
            f'<footer>更新至 2026 年 11 月 25 日　·　{footer}</footer></article>')


def overview():
    rows = [(jumps(k, case[0]), FRESH[k][0], TRIALS["counts"][k], FRESH[k][1]) for k, case in CASES.items()]
    return sheet(1, "上传成功后，为什么还要再搜一次？", """
<p class="lead">老师上次问，同一个操作出现不同结果，后面的业务会怎么走？我从 Immich 的一个任务查起：上传一张红色方块图，搜 <code>red square</code>，再从结果里把它加入相册。</p>
<p>19 日的记录里，上传接口返回后立即搜的 4 张图，第一次都没出现在前 20 项。脚本没有发出加入相册的请求，随后查相册也没有这张图。用同一个词再搜，4 张都找到了，也都进了相册。另 8 张图分别等待 0.25 秒或 2 秒，第一次就完成。只看最后的相册，12 张全在，恰好把这次分歧漏掉了。<a href="#page-2">看第 2 张图的逐步记录</a></p>
<p>这回答了从上传回执起算时，首搜结果怎样改变入册动作。用户看到的还有两个时点：单张图片变绿、整批上传提示成功。界面代码的对照实验已经区分了这两个信号，真实页面在这两个时点发出首搜的命中情况仍待实测。</p>
<h2>这周怎样把观察写进模型</h2>
""" + table(["研究问题", "做了什么", "得到什么"], [
        ["状态是否改变后续操作？", "在十库的归档记录里核对动作、对象 ID 和后续读回。另给十库的业务代码或 SQL 输入新的条件。", 'Immich 首搜漏检会少发一次入册请求。eShop 首次发货和重复发货都可能以 Shipped 结束，只有首次产生新发货事件。<a href="#page-3">组件实验</a>'],
        ["从记录归纳出的条件，换一批对象还成立吗？", "逐组复查十库中筛出的 59 组候选。新建 56 份订单，重建 60 组宠物档案条件，另用 5 个文件执行删除。", 'eShop 的 28 组和 Petclinic 的 30 组，两边都符合原预测。Onyx 提供了反例：当前项目虽已解绑，助手仍可引用文件。<a href="../2026-11-25/review.html">逐组复查</a>'],
        ["能否让程序自己找出源码条件？", "在 7 个仓库用 23 种业务输出查找对应语句，再用 47 组受控输入核对执行路径。", '仅用输出定位时，8 种能唯一找到语句及其直接条件。加上执行轨迹后，找到了 11 个能区分结果的条件。<a href="#page-7">方法、分母和误判例子</a>'],
    ]) + """
<p>在 SysML v2 表达上，已有原型把 Immich 的两条动作流程连回 48 个事件。本周补上的证据有两类：什么结果会改变下一步，以及源码里哪条判断能解释这次分流。把两者连成跨服务的传播关系，还要核对同一对象在上下游的记录。</p>
<h2>十个仓库分别测了什么</h2>
""" + table(["系统与明细", "11 月 23 日测试环节", "输入组合数", "观察结果"], rows) + """
<p class="small">17–18 日核对了 78 个状态和 305 条已知转移。19 日保留了服务或领域层读回，并在三库执行 537 条验证序列。上表只数 23 日的组件或 SQL 输入，其中 126 种是 Quarkus 枚举的随机输入，其他九库合计 51 种。另有 Immich 四种上传条件、五种浏览器采集情形和 Onyx 的 16 个新文件。24 日补查两步响应和 Petclinic 的 12 组改名实验，25 日完成候选复查和七库源码定位。</p>
<p class="sources">""" + link(ROOT/"src/find_business_contrasts.py", "候选提取程序") + "　" + link(NEW/"guard-probe.json", "Onyx 引用条件与删前预测") + "　" + link(EXPERIMENTS/"2026-11-23-immich-search/search.sysml", "Immich 动作模型") + "</p>",
    "十库明细可按系统查阅。59 组候选、23 种输出和 47 组输入来自不同实验，分别计数。")


def automation_page():
    return sheet(7, "给程序一条运行记录，它能找到哪行代码？", """
<p class="lead">在 eShop 里，订单发货成功会产生一个事件。程序可以从事件找到发出它的语句。要在状态图上写下“已付款才能发货”，还得找到执行这条语句前检查了什么，并看一份不满足条件的订单会怎样。</p>
<h2>先只给运行记录和源码</h2>
<p>七库定位实验覆盖 eShop、Immich、Onyx、WeKnora、Banking、AKS 和 OTel。按 23 种业务输出分别查找可能产生该输出的语句，再检查附近是否能读出直接条件。每种输出在下表只计一次。</p>
""" + table(["找到的证据", "输出种数", "模型里可以记下什么"], [
        ["唯一语句，且能读到直接条件", 8, "记下语句和源码里的判断，再用满足及不满足条件的输入检验。"],
        ["唯一语句，尚缺触发条件", 7, "保留输出出处，暂不填写分支条件。"],
        ["同一输出有多个候选出处", 2, "保留候选，继续查本次实际经过的语句。"],
        ["未找到出处", 6, "保留原始业务输出，源码位置留空。"],
    ]) + """
<h2>同一个返回值，会把程序带到哪里？</h2>
<p><b>Immich。</b>智能搜索关闭、资产隐藏、编码期间切换模型，都可能返回 <code>skipped</code>。如果遇到同名返回值就取第一个出处，五次判断只猜对一次。记录编码方法实际经过的分支后，三次实测分别找到了各自跳过的原因。它们解释的是这三次编码结果；此前 4 张图首次漏检的具体原因仍待核对。</p>
<p><b>Onyx。</b>删除结束后再查文件，有时会得到 404。把这次查询也交给定位器，它会把后面查询文件的判断当作删除原因。把轨迹截在删除响应返回处，定位才回到对项目和助手引用的判断。删除后的 404 仍有用，它用来核对结果。</p>
<p><b>eShop。</b>已付款订单实际走到状态检查，随后发出发货事件。另四种订单状态触发了领域异常。这一对照给出了两类可查的记录：哪种前态允许发货，哪种前态会被拦住。</p>
<h2>哪些步骤还需要人做</h2>
<p>第二轮共用了 47 组受控输入，沿实际执行路径找到了 11 个能区分结果的条件。47 数的是输入，11 数的是条件。人仍要选业务字段，指定从哪个函数或操作开始重放。对有两侧记录的条件，模型可以附上源码位置和各自的运行记录。若要说某个条件改变了下游服务，还缺下游对同一对象的独立读回。</p>
<p>下一步先拿 Onyx 检验这条关系：删除响应作为定位的截止点，用另一批文件核对引用条件，随后分别记录查询变为不可见和数据库行实际消失的时刻。Immich 则从页面提示触发首搜，按上传图片 ID 检查搜索结果、入册请求和相册关联。</p>
<p class="small">11 月 25 日定位实验的<a href="../2026-11-25/localization.html">七库报告</a>列出了每项判断。<a href="../../../experiments/2026-11-25-record-localization/results.json">逐项结果</a>、<a href="../../../src/locate_record_branch.py">定位程序</a>和<a href="../../../experiments/2026-11-25-record-localization/README.md">复算说明</a>均已归档。</p>
""", "23 种输出衡量仅凭记录能定位到哪一步；47 组受控输入用于核对实际执行分支。")


def intervention_page():
    rows=table(["同一目标的实验条件","索引任务返回","向量写入读回","随后再执行"],[
        ["模型名始终为 A，编码完成","Success","写入","—"],
        ["编码尚未返回，模型从 A 换为 B","Skipped","未写入","按 B 重跑，写入"],
        ["编码已返回，等待维度锁，模型名不变","Success","等锁期间未写入，释放后写入","—"],
        ["等锁期间从 A 换为 B","Skipped","释放锁后仍未写入","按 B 重跑，写入"]])
    return sheet(3,"索引、结账和扣库存分别执行到了哪一步","""
<p class="lead">这组实验运行仓库里的原方法。测试可以让编码器晚一点返回、让商品查询抛错，或给库存设一个初值，然后观察原代码还会执行哪些操作。</p>
<h2>Immich 写入向量前还要等锁</h2>
<p>执行定版的 <code>handleEncodeClip</code>。用可暂停的编码调用和维度锁控制先后次序，向量仓储写入由 SQLite 接收，每次按同一资产 ID 查询。除下表四组，还测了关闭智能搜索、无预览文件、编码报错，三组都没有写入。</p>
""" + rows + """
<p>这给历史首搜漏检增加了一个可以区分的内部条件：即使编码已经返回，任务也可能在等锁，甚至因模型已更换而跳过写入。19 日的搜索没有记录模型切换或维度锁，不能把这两项当成当时四张图漏检的原因。下一次联机测试需同时记录任务开始、模型名、写入确认和首次检索。</p>
<h2>OTel：已经取得订单，也可能无法生成前端响应</h2>
<p>让下单网关返回同一份含 2 件商品的订单。商品资料可取时，处理函数返回 200、数量为 2。只改商品补读，让它抛错，调用顺序仍是“下单 → 取得订单 → 查商品”，但函数抛出异常，没有写响应。同一份订单结果走出了两条客户端路径。最终网关状态码、订单库是否提交，都需要接入真实服务核实。</p>
<h2>eShop：收到付款事件后，是否足额扣库？</h2>
<p>让原事件处理器调用原 <code>RemoveStock</code>。要 2 件、库存 5 件时，保存端收到 3；要 5 件、库存 2 件时，保存端收到 0，处理器并未因少扣 3 件而抛错。若库存起初就是 0，方法抛出领域异常，保存端没有被调用。三个条件使“处理完付款事件”和“足额扣库”可以分别验收。</p>
<p class="sources">""" + "　".join(jumps(k,CASES[k][0]+" 逐次输入与输出") for k in ["immich","otel","eshop"])+"</p>",
    "锁、ML、网关及保存端均为实验边界；组件的调用顺序和条件分支来自定版源码。")


def contrast_page():
    counts=[]
    for k,r in CONTRASTS.items():
        if not r["number"]:
            continue
        later=r["later"]
        counts.append([CASES[k][0],r["number"],r["heldout"].get("both_confirmed",0),
                       "无该库后批序列" if later is None else f'{later.get("both_confirmed",0)} / {r["number"]}'])
    rows=table(["系统","候选对照数","旧留出两边均吻合","19 日另批两边均吻合"],counts)
    challenged=table(["其他项目引用","助手引用数","原轨迹推断：有关联","删前读引用的判断","实际响应：有关联"],
        [[r["projects"],r["assistants"],*["是" if r[f] else "否" for f in ["learned","sourceGuard","observed"]]] for r in CHALLENGE["cases"]])
    return sheet(4,"从轨迹提出候选，再用新输入找反例","""
<p class="lead">程序先找两组执行同一动作的记录。动作发生前，两组已记录的字段只有一项不同。如果每组都只出现过一种响应，而两组响应又不同，就记下这个字段，并留下两组输入、输出和原记录的位置。</p>
<p>轨迹中原样复制到下一步的状态字段不计为动作输出。验证时整条动作串与学习样本完全相同的序列剔除，两边都出现且没有相反读回才算吻合，缺一边就记证据不足。不同序列仍可能共享局部片段。</p>
""" + rows + """
<p>十库中共提出 59 条候选，旧留出轨迹有 49 条两边均吻合。其余七库没有满足当前筛选条件的成对记录。例如 Banking 的两个余额同时变化，无法凭该组轨迹分别归因。另用 19 日三库的 528 条序列复核，eShop 与 Petclinic 共 58 条候选中有 56 条吻合、2 条缺证；Banking 没有候选可验。</p>
<p>25 日按这 59 组原预测逐一准备新输入。eShop 用 56 个订单跑完 28 组，Petclinic 重建 60 个条件跑完 30 组，两边预测均吻合。Petclinic 本轮执行的是业务函数，HTTP 响应另从归档核对。Onyx 的 1 组遇到反例。<a href="../2026-11-25/review.html">查看原预测和本轮读回</a></p>
<h2>Onyx：一条通过旧验证的判断，被新文件推翻</h2>
<p>学习记录中，文件已处理、已存在时，只有“当前项目仍关联”这个字段不同，删除响应就不同。在原留出集，已解绑的 3 次均响应无关联，仍关联的 4 次均响应有关联。现在固定当前项目一律已解绑，改用新文件，改变其他项目或助手是否引用，执行原删除函数，再用新数据库会话查询。</p>
""" + challenged + """
<p>换了这 5 个文件，旧判断只答对 1 个。唯一没有任何引用的文件进入删除队列，查询接口已返回 404。此时再查数据库，这行还在，状态是 DELETING。后台任务何时把它清掉，本轮没有测。</p>
<p>再换 16 个文件，按源码里的条件先做判断，再调用删除函数。查全部项目引用就能判定其中 12 个。剩下 4 个都没有项目引用，再查助手才分得开，其中 3 个仍被使用，1 个可以进入删除队列。16 次判断都和删除响应一致。</p>
<p class="sources">""" +link(ROOT/"src/find_business_contrasts.py","候选提取与验证代码")+"　"+link(NEW/"challenge.json","新文件的逐项挑战结果")+"</p>",
    "候选只表明给定观测范围内的条件差异；5 个定向用例检验这条规则的适用边界。")


def case_study():
    trials = table(["这次改变了什么", "先看哪一步", "继续做同一件事，得到什么"], [
        ["暂停搜索队列，3 轮", "三轮都搜不到目标，搜索路径均未入册。", "仍暂停队列，用上传 ID 直接加到另一相册，3 轮均成功。"],
        ["同批恢复队列后再搜", "读到向量后，3 轮都命中同一目标。", "从搜索结果选择图片，3 轮目标相册均有成员。"],
        ["另用 12 张新图，改变首搜时刻", "立即搜 4 张均未命中；等 0.25 秒和 2 秒各 4 张，均首搜命中。", "4 张漏检图首轮均未关联，重搜后均入册。其余 8 张首轮即入册。"]])
    return sheet(2, "Immich 上传后，哪一步受搜索结果影响？", """
<p class="lead">上传一张红色方块图，立刻搜 <code>red square</code>，再从结果里选中它加入相册。如果第一遍没搜到，图片还能加进去吗？实验保留了上传返回的图片 ID，用它把同一张图直接加入另一个相册作对照。</p>
""" + figure("immich","probe","图 1　取得上传回执后的两条实测路径","探针用 red square 搜索。首屏前 20 项含目标 ID 才发出加入请求。两条路径最终都能读到关联，中间的相册状态和请求次数不同。")
      + trials + """
<h2>第 2 张图在什么时候进了相册？</h2>
<p>第 2 次上传，事件 19 的搜索结果没有目标；事件 22 在数据库读到向量；事件 24 查到相册未关联。脚本在上传响应后约 0.685 秒重搜，事件 26 命中，到事件 32 已查到相册关联。事件 22 晚于查询，无法据此判定事件 19 用到的快照中已有向量。</p>
<aside><b>从哪个“成功”开始计时？</b> 旧实验从服务器回执开始。现在用 v3.3.6 的上传代码补测了四种情况：从相册上传时，回执已到、成功计数已加一，单图仍等相册调用返回才变绿；同批还有文件在传时，红图变绿后整批通知仍未出现；另一文件失败时，面板退出只报错误。下一轮要分别从红图变绿和整批成功通知发出首搜，按目标 ID 读回相册。两个页面时点的真实首搜命中数均待测。</aside>
""" + '<p class="sources">'+jumps('immich','两批实验、状态图及对应记录')+'</p>', "图件取自 19 日归档；队列干预与改变首搜时刻属于两批实验。")


def results_page():
    rows = []
    for horizon, label in [("1", "已知下一步动作"), ("2", "已知连续两个动作")]:
        groups = [s[horizon] for s in COMPARISON["validation"].values()]
        totals = Counter()
        for g in groups:
            totals.update(g["with_state"])
        rows.append([label, sum(g["windows"] for g in groups),
                     sum(g["actions_only"].get("unique_match", 0) for g in groups),
                     totals["unique_match"], totals["unseen"], totals["ambiguous_match"]])
    sql = []
    for group, amounts in [("distinct_sums", "30、80"), ("equal_sums", "30、70")]:
        cases = [r for r in CHECKS["sql_checks"]["cases"] if r["scenario"] == group]
        row = [amounts, len(cases)]
        for q in ["generated", "fixed_ids"]:
            money = sum(r["values"][q] == r["expected"] for r in cases)
            orders = sum(set(r["contributors"][q]) == {"P40","P60"} for r in cases)
            row.append(f"{money} / {orders}")
        sql.append(row)
    return sheet(5, "给出前一状态后，哪些结果还能分清？", """
<p class="lead">23 日用同一批记录做了两次判断。第一次只告诉程序接下来要做什么，第二次再给它看操作前最后一次读到的状态。只有当学习记录指向唯一一种完整输出，并且和验证时实际看到的一样，才算匹配。</p>
""" + table(["验证条件","窗口数","仅动作匹配","加状态匹配","加状态仍未见","仍有多种结果"], rows) + """
<p>单步增加了 984 个唯一匹配。两步的改善小得多，605 个动作与状态组合在学习记录里从未出现。OTel 还留下一个反例：购物车为 0、用户字段为空、已完成订单为 0，同样加一件商品，数量都到 1，用户字段却既出现过 empty，也出现过 selected。</p>
<h2>把单个字段遮住再算一次</h2>
<p>十库共遮了 28 个字段，每次只从输入去掉一项，保持验证窗口和检查的输出相同。eShop 遮掉订单状态，单步唯一匹配从 135 降到 0。Immich 遮掉相册关联，从 93 降到 37；遮掉“向量已落库”，仍为 93。旧上传操作等待过向量，这组轨迹回答不了刚上传时的可见性。</p>
<p class="small">窗口可重叠，且包含状态回读。Petclinic 占 1,142 个单步窗口中的 624 个。这些数衡量已记录输出能否被区分，不能当作线上预测准确率。</p>
<h2>WrenAI 算对了金额，选中的订单也对吗？</h2>
<p>保留 19 日的两条 SQL。一条由 WrenAI 生成，按已付款状态求和；另一条是固定取编号 1、2 的人工对照。两笔付款单为 40、60，各搭配两笔取消单。每组穷举 24 种编号排列，逐笔将金额加 1 后还原，检查哪两笔订单真的使总额改变。</p>
""" + table(["两笔取消单金额","排列数","生成 SQL：金额对 / 订单对","固定编号：金额对 / 订单对"],sql) + """
<p>取消单为 30 和 70 时，两张取消单也刚好合计 100。固定编号查询有 4 次完全选错仍报出正确金额。逐笔加 1 才能看到，改变已付款订单的金额时，这 4 次的答案根本不动。</p>
<p class="sources">""" + jumps("wrenai","两条 SQL 与 48 次排列的逐例结果") + "　" + jumps("otel","OTel 业务记录与字段遮蔽结果") + "</p>",
    "两项实验均于 23 日在本机执行。SQL 固定，未重新调用生成模型。")


def research_page():
    onyx = figure("onyx","probe","图 2　Onyx 首次删除的两个结果","文件在当前项目中均已解绑。预测在删除前写下，保留或删除通过操作后的文件读回判定。")
    return sheet(6, "从实测转移到有证据的传播关系", """
<p class="lead">18 日留下的问题是，状态图里有两条路径时，怎么判断它们对业务有什么影响？这周在 Onyx 里追到了决定删除结果的引用，在 Petclinic 里追到了改名后真正改变的档案字段。Immich 还有一个时间点要补测。</p>
<section class="topic"><h2>Onyx 删除前还要查谁在用文件</h2>
<p>19 日服务实验只比较了项目间的引用。23 日补测发现，项目引用全空时，助手仍可能保留文件；两类引用均空时，查询接口又会先于物理删除返回 404。下一轮要让完整后台任务实际运行，分别取“请求处理结束”“查询不可见”“物理行消失”三个时点。若只给当前项目状态，先保留未知。</p></section>
""" + '<div class="compact-figure">'+onyx+'</div>' + """
<section class="topic"><h2>同样的两个动作，第二步读到了什么？</h2>
<p>固定前后两个动作，检查第一步响应不同时，第二步返回哪些业务字段。十库学习轨迹中有 421 个符合条件的窗口，按系统和动作组合归为 73 组，组内均只见过一种第一步响应。改看留出轨迹，找到 25 组可作对照的动作组合。再拿另一批 516 条完整动作序列逐组复核，11 组看到了所有上游分支且下游输出在原集合内，13 组缺分支，1 组出现新输出。</p>
<p>新增输出来自 Petclinic。宠物改名返回 204 后，档案仍显示新名字，另一批记录却多出两种宠物数与就诊次数的组合。11 月 24 日又用原改名及聚合方法补做 12 组：给目标宠物改名的 6 组全都读回新名，就诊数仍分别是 0、1、3；另 6 组请求不存在的宠物，原函数抛错，再读已有宠物仍是旧名。这一轮对齐了名字、就诊记录与具体宠物 ID。</p></section>
<section class="topic"><h2>Immich 还要从页面提示出现时再测一次</h2>
<p>先分开测 Immich 的用户界面和 API。界面批次以页面出现成功提示为起点，记录发出搜索、返回目标 ID 和相册读回。API 批次用新图交替执行直接搜、先查向量再搜。若前读已有向量仍漏检，就能排除该次“请求发出时还没写入向量”；若只在后读看到，保留两种顺序。额外读取也可能改变时序，两组分别报告。</p></section>
""" + table(["下一次交付","拿什么验收"],[
        ["带截止时刻的案例记录","每条判断注明观察者、对象 ID、可用证据、后续动作与独立读回。未来记录只供核查。"],
        ["传播关系的首次对照评价","固定案例，比较仅看调用、看字段依赖、再看分支条件三种方法，逐条列出错报、漏报和未决。"],
        ["独立验证与成本","同一对象的重试归在一组，用新对象验证；记录额外请求和等待时间。跨仓库评价留待规则冻结后进行。"]]) + """
<div class="sources"><p>文献怎样进入实验：PSUM 的无人机示例区分“收到就绪信号”与“资源确实就绪”，这里对应上传回执与可检索。UncerTest 分开检查来源和结果，因此搜后读到向量只作事后证据。</p>"""
        + link(ROOT/"papers/modeling/psum-sysml-v2.pdf","PSUM，示例 3，页 25–27") + "　" + link(ROOT/"papers/testing/uncertest-jss.pdf","UncerTest，页 12–13") + "　" + link(ROOT/"docs/下一阶段研究与实验设计.md","十库下一轮实验设计") + "</div>",
    "两步结果来自历史记录复算，跨批剔除了完整动作序列相同的用例。共享动作片段仍可能重叠。")


def record_details(key):
    file_key = "onyx-first" if key == "onyx" else key
    path = EVIDENCE / f"{file_key}-probe.jsonl"
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    business = COMPARISON["business"][key]
    picks = sorted({v["example_line"] for outcomes in business.values() for v in outcomes.values()})
    examples = "".join(f'<details><summary>探针第 {i} 行</summary><pre>{escape(json.dumps(records[i-1],ensure_ascii=False,indent=2))}</pre></details>' for i in picks)
    return ('<details><summary>补测的原始读回（每种结果各取一条）</summary>' + examples + '</details>',
            link(path,"全部探针记录") + "　" + link(EVIDENCE/f"{file_key}-原始记录摘录.json","原始事件摘录"))


def case_appendix(key):
    name, task, _, method, limit = CASES[key]
    prior = OLD.select_one(f"section#{key}")
    early = prior.select("p")
    previous_path = prior.select_one("details table")
    diagram = figure(key,"probe",f"{name} 业务对照图","点击放大。图中只画归档业务路径，读回对象和操作见下方记录。")
    fields = CHECKS["field_checks"][key]
    result = COMPARISON["validation"][key]
    rows = []
    for field, counts in fields["without_field"].items():
        rows.append([escape(field), counts.get("unique_match",0), counts.get("ambiguous_match",0),
                     counts.get("unseen",0), counts.get("incompatible",0)])
    ftable = table(["从输入遮掉的字段","唯一匹配","多种候选","学习未见","输出不符"],rows)
    earlier_note = early[2].get_text(" ",strip=True)
    edges = MODELS[key]["probeEdges"]
    path_table = table(["起点","操作与条件","实际后继"],[[escape(x[f]) for f in ["start","action","end"]] for x in edges])
    raw, source = record_details(key)
    fresh=[r for r in TRIALS["cases"] if r["system"]==key]
    results_dump=escape(json.dumps(fresh,indent=2,ensure_ascii=False))
    bits = [f'<article class="sheet appendix" id="case-{key}" hidden><header><span>十系统实验明细</span><span>{escape(name)}</span></header>',
            f'<h1>{escape(name)}：{task}</h1><h2>23 日新增 · {FRESH[key][0]}</h2>',
            f'<p class="lead">{FRESH[key][1]}</p><p>{FRESH[key][2]}</p>',
            f'<details><summary>查看本轮 {len(fresh)} 种输入及逐次输出</summary><pre>{results_dump}</pre></details>',
            '<p class="sources">'+link(NEW/"README.md","实验步骤与运行环境")+"　"+link(NEW/"results.json","逐次运行结果")+"　"+
            "　".join(link(ROOT/r["path"],Path(r["path"]).name) for r in TRIALS["sources"][key])+'</p>',
            f'<h2>此前的业务问题</h2><p>{escape(early[0].get_text(strip=True))}</p>',
            '<h2>前一轮怎样测</h2>', f'<p>{escape(early[1].get_text(strip=True))}</p><p>{escape(earlier_note)}</p>',
            '<details><summary>展开当时的操作、响应和后续读回</summary>', str(previous_path), '</details>',
            '<h2>随后补测了什么</h2>',f'<p>{method}</p><p><b>{CASE_RESULTS[key]}</b></p>', diagram,
            '<details><summary>图上每条业务路径</summary>',path_table,'</details>',raw,
            '<h2>23 日用该库轨迹复算</h2>',
            f'<p>在 {fields["windows"]} 个单步窗口中，仅给动作时唯一匹配 {result["1"]["actions_only"].get("unique_match",0)} 个，加上前一状态后为 {fields["full"].get("unique_match",0)} 个。两步共 {result["2"]["windows"]} 个窗口，加状态后唯一匹配 {result["2"]["with_state"].get("unique_match",0)} 个。</p>', ftable]
    two = FOLLOW[key]
    bits.extend(["<h2>同样的两个动作，能比较两种上游响应吗？</h2>",
                 f'<p>保留前后两步都含显式业务输出、且有前态可查的窗口。学习记录符合 {two["eligibleWindows"].get("training",0)} 个，留出记录符合 {two["eligibleWindows"].get("heldout",0)} 个。固定两个动作，留出记录有 {len(two["heldoutDesignTargets"])} 组看到了不止一种第一步响应。只有状态快照的步骤在此项不计。</p>',
                 '<p class="sources">'+link(NEW/"follow-outcome.json","十库逐组结果和原记录定位")+'</p>'])
    if key == "petclinic":
        rename = read_json(NEW/"pet-rename.json")["cases"]
        bits.extend(["<h2>改名后读回的哪些字段会变？</h2><p>从历史反例出发，交叉改变档案中宠物数量（1 或 2）、11 号宠物已有就诊数（0、1、3）、请求对象（11 号或不存在的 99 号）。每次重置数据库，另加其他编号的就诊记录，执行原改名方法，再用新连接读库、执行原网关聚合。下表折叠两种档案规模，逐次结果可下载。</p>",
                     table(["请求对象","组数","11 号名字的读回","11 号就诊数的读回"],[
                         [label,len(group), "、".join(sorted({r["readName"] for r in group})),
                          "、".join(map(str,sorted({r["readVisits"] for r in group})))]
                         for id_,label in [(11,"11 号（存在）"),(99,"99 号（不存在）")]
                         for group in [[r for r in rename if r["requestPet"]==id_]]]),
                     "<p>相同就诊数下，成功改名只改变本次核对的名字；另一个宠物的就诊没有串入目标。拒绝分支记录的是组件异常。HTTP 404 属于历史服务记录，本轮 H2 实验未启 Web 层。</p>",
                     '<p class="sources">'+link(NEW/"pet-rename.json","12 组输入及读回")+'　'+link(NEW/"pet_rename.py","原方法与数据库实验")+'</p>'])
    if key == "immich":
        runs = read_json(UI / "signals.json")["runs"]
        labels = {"single":"只上传红图","upload-to-album":"从相册上传红图","batch-second-pending":"第二张图随后成功","batch-second-error":"第二张图随后失败"}
        rows = []
        for run in runs:
            stages = {e["point"]:e for e in run["events"]}
            rows.append([labels[run["mode"]], "已完成" if ["red.png","done"] in stages["target-DONE"]["cards"] else "未完成",
                         "仍打开" if stages["target-removal-timer-executed"]["panelOpen"] else "可以退出",
                         "、".join(stages["after-panel-outro-callback"]["notifications"])])
        bits.extend(["<h2>从用户看到的哪个信号开始测？</h2><p>执行原上传函数、文件状态存储和面板退出回调。传输响应、移除计时器和过渡结束时点由实验控制。下表看同一张红图完成之后，整个面板还会怎样变化。</p>",
                     table(["输入","红图状态","移除红图卡片后","面板退出回调发出的通知"], rows),
                     "<p>如果另一个文件失败，错误卡片一直留在面板里。本例手动清除后才触发退出和错误通知。因而即便红图上传成功，等待整批成功通知的实验也可能永远等不到。</p>",
                     "<p>另在 Edge 和本机受控 HTTP 页面上走完五种输入。命中才入册；返回其他图片时相册为空；接口 503 和响应缺 ID 分别留为搜索错误；整批提示未出现时没有发送搜索。真实 Immich 服务的 UI 命中数仍待测。</p>",
                     '<p class="sources">'+link(UI/"signals.json","四组状态记录")+'　'+link(UI/"browser-smoke.json","五组浏览器记录")+'　'+link(UI/"README.md","浏览器首搜与相册读回方法")+'</p>'])
    if key == "onyx":
        rows = []
        for name, label in [("neither","两项都未知"),("projectOnly","只查全部项目"),("assistantOnly","只查全部助手"),("both","先查项目，需要时再查助手")]:
            t = GUARD["totals"][name]
            rows.append([label,t["correct"],t["unknown"],t["wrong"],t["relationshipReads"]])
        bits.extend(["<h2>删除前要读哪些字段？</h2><p>程序在删除函数里找到返回 has_associations 的分支，回溯两个列表的来源，得到“项目非空或助手非空”。对 16 个新文件，将两类关联数各取 0 至 3，先在独立数据库会话读取允许访问的关系并给出判断，再调用原删除函数，检查响应、查询可见性和任务登记。</p>",
                     table(["删前允许读取","与响应相符","保留未知","判断错误","判断时读取关系次数"],rows),
                     "<p>只知道项目为空时，4 个条件都要保留未知，其中 3 个仍有助手引用。两类都能查时，先查项目，只有项目为空的 4 个文件还要查助手。共读 20 次；逐个文件总是查两项需要 32 次。这里按预测器请求的关系字段计数，不能折算成原服务 SQL 次数或延时。</p>",
                     '<p class="sources">'+link(NEW/"guard-probe.json","16 个新文件的预测及读回")+'　'+link(NEW/"guard_probe.py","从源码提取分支并运行实验")+'</p>'])
    if key == "wrenai":
        values = CHECKS["sql_checks"]
        bits.extend(["<h2>本机订单排列与逐笔加 1 的结果</h2><p>P 表示付款，C 表示取消，字母后的数字是金额。每种排列的已付总额都为 100。贡献订单由逐行加 1 后重新执行 SQL 得到。</p>",
                     "<details><summary>查看实际执行的两条 SQL</summary><pre>" + escape("\n\n".join(q+"\n"+sql for q,sql in values["sql"].items()))+"</pre></details>",
                     "<details><summary>展开 48 种排列及实际贡献订单</summary>",
                     table(["编号 1–4 的订单","生成值","贡献订单","对照值","贡献订单"],[
                         ["、".join(r["by_id"]),r["values"]["generated"],"、".join(r["contributors"]["generated"]),r["values"]["fixed_ids"],"、".join(r["contributors"]["fixed_ids"])] for r in values["cases"]]),"</details>"])
    bits.extend(['<h2>结论到哪里为止</h2>',f'<p>{limit}</p>',
                 f'<details><summary>原模型的 {len(MODELS[key]["knownStates"])} 个状态和 {len(MODELS[key]["knownEdges"])} 条已知转移</summary>',
                 figure(key,"full",name+" 已知状态与转移","图太密时可直接下看状态和转移表，每条边列出归档验证位置。"),
                 str(prior.select("details table")[1]),str(prior.select("details table")[2]),'</details>',
                 '<p class="sources">'+source+'　'+link(EXPERIMENTS/"2026-11-23-field-checks/results.json","全量字段与 SQL 结果")+'　'+link(ROOT/"src/weekly_state_checks.py","复算代码")+'</p>',
                 '<footer><a href="#page-1">返回十库总表</a></footer></article>'])
    return "".join(bits)


CASE_RESULTS = {
    "immich":"未设等待的 4 张图首搜均未命中，重搜后均已关联；设定等待 0.25 秒或 2 秒的 8 张首轮即已关联。",
    "onyx":"删前查询到另一项目引用的 2 个文件，删后仍在；没有该引用的 2 个，删后均已消失。",
    "quarkus":"30 场英雄胜仅英雄加 1，2 场反派胜仅反派加 1。粗略记录“统计可见”会合并这两类结果。",
    "eshop":"21 次从 Paid 发货均进入 Shipped 并产生发货事件，另外 181 次拒绝发货且没有新事件，含 9 次重复发货。",
    "petclinic":"有选中主人的 15 次返回对象，无选中主人的 3 次返回空，两组都返回 HTTP 200。",
    "banking":"A 原有 25 时，9 次返回 201；A 为 0 时，5 次返回 400。两组操作后余额均为 A=0、B=25。",
    "otel":"直接结账组的订单行分别为 2、3、5 件，对照组三笔订单均为 1 件。六笔都按各自订单 ID 读回。",
    "aks-store":"三种目标状态下单独取单都返回空。加入另一笔待取单后，每次均只返回另一单。",
    "weknora":"pending 下 3 次未命中，processing 下 2 次、finalizing 下 7 次均命中。样本单位是 3 个文档上的 12 次查询。",
    "wrenai":"原数据上两条查询同报 200.75。新增已付订单后，生成查询为 207.75，固定编号对照仍为 200.75；再加入取消订单，正确值仍为 207.75。",
}

EXTRA_STYLE = """
nav{flex-wrap:wrap}nav a,.pager a{border:1px solid #b9c9d7;border-radius:5px;padding:7px 12px;text-decoration:none;background:#fff;color:#264969}
nav a[aria-current=page]{background:#254c70;color:white;border-color:#254c70}
nav select{font:inherit;color:#264969;background:#fff;border:1px solid #b9c9d7;border-radius:5px;padding:7px}
.enlarge{display:block;border:0;padding:0;width:100%;background:white}.enlarge img{width:100%;max-height:380px;object-fit:contain}
.compact-figure figure{display:flex;align-items:center;gap:12px}.compact-figure .enlarge{width:50%;flex-shrink:0}.compact-figure img{height:116px}
.compact-figure figcaption{margin:0}.table-wrap{max-width:100%;overflow:auto}pre{overflow-wrap:anywhere;white-space:pre-wrap;font-size:12px;background:#f3f6fa;padding:12px}
details{border-top:1px solid #dce5ed;padding:8px 0}summary{color:#285a83;cursor:pointer}details details{margin-left:16px}.appendix footer{padding-top:24px}
[hidden]{display:none!important}nav a:focus-visible,summary:focus-visible{outline:3px solid #ba7014}
@media(max-width:600px){nav{gap:5px}nav a,nav select,nav .print{font-size:12px;padding:6px 8px;margin-left:0}
.sheet{padding:20px 14px}.compact-figure figure{display:block}.compact-figure .enlarge{width:100%}
.compact-figure img{height:auto}td,th{overflow-wrap:anywhere}.zoom-bar{flex-wrap:wrap}.sheet header span{max-width:55%}}
@media print{main>.sheet,main>.sheet[hidden]{display:flex!important;height:auto;min-height:265mm;break-after:page}
main>#page-7{break-after:auto}main>.appendix,main>.appendix[hidden],nav,.pager,dialog{display:none!important}.table-wrap{overflow:visible}
.compact-figure img{height:27mm}.enlarge{border:0;padding:0}.sheet{page-break-inside:avoid}.sources{margin-top:6px}footer{padding-top:8px}}
"""

NAV_SCRIPT = """
const mainPages = Array.from(document.querySelectorAll('article[id^="page-"]'));
const cases = Array.from(document.querySelectorAll('.appendix'));
const picker = document.querySelector('#case-picker');
const prev = document.querySelector('#prev'), next = document.querySelector('#next');
function navigate() {
  const id = location.hash.slice(1);
  const target = [...mainPages, ...cases].find(a => a.id === id) || mainPages[0];
  const inCase = target.classList.contains('appendix');
  const list = inCase ? cases : mainPages;
  const index = list.indexOf(target);
  for (const article of [...mainPages, ...cases]) article.hidden = article !== target;
  for (const a of document.querySelectorAll('nav a')) {
    if (a.hash === '#' + target.id) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  picker.value = inCase ? target.id : '';
  prev.disabled = index === 0; next.disabled = index === list.length - 1;
  prev.onclick = () => location.hash = list[index-1].id;
  next.onclick = () => location.hash = list[index+1].id;
  document.querySelector('#status').textContent = (inCase ? '实验明细 ' : '正文 ') + (index+1) + ' / ' + list.length;
  if (dialog.open) dialog.close();
  window.scrollTo(0,0);
}
const dialog = document.querySelector('#figure-dialog'), zoomed = document.querySelector('#zoom-image'), range = document.querySelector('#zoom-range');
let fit = 1, limit = 1;
function zoom() {zoomed.style.width = Math.round(fit * Number(range.value)/100) + 'px';}
document.querySelectorAll('.enlarge').forEach(b => b.addEventListener('click', () => {
  const img = b.querySelector('img');
  zoomed.src = img.src; zoomed.alt = img.alt;
  document.querySelector('#zoom-title').textContent = img.alt;
  dialog.showModal();
  fit = Math.max(10,dialog.querySelector('.zoom-stage').clientWidth-12);
  limit = Math.ceil(100 * img.naturalWidth / fit);
  range.max = Math.max(400,limit*2); range.value = 100; zoom();
}));
range.oninput = zoom;
document.querySelector('#close-figure').onclick = () => dialog.close();
document.addEventListener('keydown', e => {
  if (dialog.open || ['SELECT','INPUT','TEXTAREA','BUTTON','SUMMARY'].includes(e.target.tagName)) return;
  if (e.key==='ArrowLeft' && !prev.disabled) prev.click();
  if (e.key==='ArrowRight' && !next.disabled) next.click();
});
window.addEventListener('hashchange',navigate);
picker.onchange = () => location.hash = picker.value || 'page-1';
navigate();
"""


def build():
    tabs = "".join(f'<a href="#page-{i}">{label}</a>' for i,label in enumerate(LABELS,1))
    options = "".join(f'<option value="case-{k}">{v[0]}</option>' for k,v in CASES.items())
    nav = (f'<nav aria-label="报告导航">{tabs}<select aria-label="十库实验明细" id="case-picker">'
           f'<option value="">十库实验明细</option>{options}</select><button class="print" onclick="window.print()">打印正文</button></nav>')
    content = overview() + case_study() + intervention_page() + contrast_page() + results_page() + research_page() + automation_page()
    appendix = "".join(case_appendix(k) for k in CASES)
    return (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>不确定性模型研究进展报告 · 2026年11月25日</title><style>{BRIEF.style.get_text()}{EXTRA_STYLE}</style></head>'
            f'<body>{nav}<main>{content}{appendix}</main>{BRIEF.select_one(".pager")}{BRIEF.dialog}<script>{NAV_SCRIPT}</script></body></html>')


if __name__ == "__main__":
    (HERE / "weekly.html").write_text(build(),encoding="utf-8")



