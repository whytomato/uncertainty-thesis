"""Render the evidence and counts in results.json as a self-contained reading view."""
from collections import Counter
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = ROOT/"reports/progress/2026-11-25/localization.html"
DATA = json.loads((HERE/"results.json").read_text(encoding="utf-8"))
GROUPS = DATA["groups"]
RUNS = DATA["replays"]
STATES = {"guarded_site":"唯一位置，有 if","site_only":"唯一位置，无直接 if",
          "multiple_sites":"多个位置","no_site":"无匹配"}
NAMES = {"eshop":"eShop","onyx":"Onyx","immich":"Immich","otel":"OpenTelemetry Demo",
         "banking":"Banking","aks-store":"AKS Store","weknora":"WeKnora"}


def val(x):
    return escape(json.dumps(x,ensure_ascii=False) if not isinstance(x,str) else x)


def link(path, title):
    return f'<a href="../../../{escape(path,quote=True)}">{escape(title)}</a>'


def table(head,rows):
    return ('<div class="scroll"><table><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+
            '</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>'
            for row in rows)+'</tbody></table></div>')


def summary():
    rows=[]
    for s,name in NAMES.items():
        groups=[g for g in GROUPS if g["system"]==s]
        states=Counter(g["state"] for g in groups)
        trials=[r for r in RUNS if r["system"]==s]
        rows.append([name,sum(g["count"] for g in groups),len(groups),*[states[k] for k in STATES],
                     len(trials),sum(bool(r["corroborated_lines"]) for r in trials)])
    rows.append(["合计",*[sum(r[i] for r in rows) for i in range(1,len(rows[0]))]])
    return table(["仓库","归档观测","不同输出",*STATES.values(),"新执行","执行支持候选位置"],rows)


def evidence():
    details=[]
    for system,name in NAMES.items():
        rows=[]
        for g in GROUPS:
            if g["system"]!=system: continue
            sites=[]
            for c in g["candidates"]:
                guards=" → ".join(f'L{x["line"]} <code>{escape(x["condition"])}</code> ({x["arm"]})' for x in c["guards"])
                sites.append(link(c["file"],f'{Path(c["file"]).name} L{c["line"]}')+(" · "+guards if guards else ""))
            witness=g["witnesses"][0]
            rows.append([val(g["value"]),g["count"],STATES[g["state"]],"<br>".join(sites) or "—",
                         link(witness["file"],f'第 {witness["row"]} 条 · {witness["field"]}')])
        details.append(f"<details><summary>{name}</summary>"+table(["运行输出","次数","判定","源码与条件","首条记录"],rows)+"</details>")
    return "".join(details)


def contrasts():
    rows=[]
    for c in DATA["branch_contrasts"]:
        name=Path(c["source"]).name
        line=(ROOT/c["source"]).read_text(encoding="utf-8-sig").splitlines()[c["line"]-1].strip()
        rows.append([NAMES[c["system"]],c["action"],link(c["source"],f'{name} L{c["line"]}')+"<br><code>"+escape(line)+"</code>",
            val(c["true_outputs"]),val(c["false_outputs"]),f'{len(c["true_runs"])} / {len(c["false_runs"])} / {len(c["unclassified"])}'])
    return table(["系统","动作","条件起始行","真侧观测","假侧观测","真 / 假 / 未归类"],rows)


def replays():
    rows=[]
    for r in RUNS:
        rows.append([r["id"],NAMES[r["system"]],val(r["input"]),val(r["observation"]),STATES[r["static_state"]],
                     ", ".join(map(str,r["corroborated_lines"])) or "—"])
    return table(["编号","系统","受控输入","用于检索的观测","仅凭输出","本次执行支持的行"],rows)


style="""*{box-sizing:border-box}body{margin:0;background:#f1f4f3;color:#192f37;font:16px/1.75 system-ui,'Microsoft YaHei',sans-serif}
main{max-width:1180px;margin:auto;background:white;padding:clamp(18px,4vw,55px)}h1{font-size:clamp(27px,4vw,40px);line-height:1.25}
h2{margin-top:2em}h3{font-size:1.08em}a{color:#145e69}summary{cursor:pointer;font-weight:600;padding:.6em 0}
details{border-top:1px solid #cbd5d4}table{border-collapse:collapse;width:100%;font-size:.9em}th,td{padding:.5em .65em;border-bottom:1px solid #ccd8d6;text-align:left;vertical-align:top}
th{background:#edf4f1}code{overflow-wrap:anywhere}.scroll{overflow:auto}.lead{font-size:1.15em;max-width:50em}nav a{margin-right:1.2em}
@media print{main{padding:0}nav{display:none}.scroll{overflow:visible}}"""
html=f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>从运行记录定位源码分支 · 七库实测</title><style>{style}</style></head><body><main>
<small>毕业设计实验 · 2026 年 11 月 25 日</small><h1>从运行记录定位源码分支</h1>
<p class="lead">Immich 三次运行都返回了 <code>skipped</code>，分别因为搜索关闭、资产隐藏、编码期间模型变化。单看这个词，程序在归档源码中找出四个返回点。记录本次执行走过的条件以后，三次都能分清。七库实验据此分开统计“在源码中找到候选”和“在一次执行中核对候选”。</p>
<nav><a href="#method">定位方法</a><a href="#coverage">七库结果</a><a href="#limits">失败例子</a><a href="#evidence">逐条证据</a></nav>
<h2 id="method">给程序什么，它能自己找到什么</h2>
<ol><li>提供运行记录、所属仓库的定版源码范围，以及记录中哪个字段是待解释的输出。程序只读这个值，不使用测试名字、预期分支、源文件名或行号选答案。来源是项目已归档的 52 个受支持源码文件，Onyx 只提供了一个文件。</li>
<li>按输出类型搜索能发出相同值的语句。Python 读取语法树，C#、JS、TS 识别有限的语句形式，包括领域事件、枚举返回、HTTP 状态和异常文本。再沿语法块回找包住输出的 <code>if</code>。直接返回、有多个候选、缺少匹配都单独保留。</li>
<li>在原业务组件上重放受控输入。Python 记录执行行，TypeScript 记录实际条件值和返回行，C# 对照条件值与实际业务输出，AKS 在回复回调读取调用位置。C# 与两套 TypeScript 组件逐次比较插桩前后的业务输出。</li>
<li>固定动作，把同一源码行取真与取假的运行分组。两侧都执行过，而且两侧观察到的输出集合没有交集，才列入下方分支对照。跳过该条件或同次运行走过两侧的样本单列。夹具和输出字段由实验者适配，记录对接和服务部署尚需人工完成。</li></ol>
<h2 id="coverage">七库实测结果</h2>{summary()}
<p>另一次隐藏仓库名，把十月归档里其他仓库的受支持源码也混入搜索池，共 {len(DATA["mixed_scope"]["source_sha256_lf"])} 个文件。23 组输出都保留了原候选，本批新增候选位置共 {sum(g["extra_sites"] for g in DATA["mixed_scope"]["groups"])} 处。这个对照检验了程序能否从混合归档里找到相同位置；归档仍只覆盖上游项目的部分文件。</p>
<p>按“仓库、观测类型、字段、输出值”去重。eShop 的 1,274 条中有 897 条事件列表为空；重复观测不能当作独立样本。末列统计新执行中有运行证据支持至少一个候选位置的次数。C# 的见证是条件实值与发出的事件或异常，其他系统核对执行行或调用行。其余运行也保留在附表。</p>
<h2>哪些条件值得写入模型</h2><p>Onyx 的四个文件分别没有引用、仅项目引用、仅助手引用、两者兼有。删除函数第 541 行比较项目列表和助手列表的长度。后三个文件返回仍有关联，保留原行；只有第一份返回无关联，登记删除任务，数据库状态变成 DELETING。四次都有独立会话读回。这个条件可以作为该版本组件模型里“保留文件或登记删除”的转移依据，后台物理删除仍缺观测。</p>
<p>eShop 发货事件在第 139 行，外面没有直接包住它的 if。固定发货动作，从五种订单状态调用原方法，程序在两侧运行里找到第 132 行。此前为 Paid 时条件为假，发出发货事件；其他四种前态条件为真，返回领域异常，事件列表为空。两侧执行给静态搜索补上了前置条件。</p>
<h2 id="limits">会失败在哪里</h2>
<ul><li><b>相同返回值来自多个位置。</b> Immich 的四个跳过点在第 71、91、100、113 行，第一个属于队列任务。另有两个 success 返回点。在五次编码测试里直接选第一个候选只命中一次；记录返回行后五次都能核对。归档记录中没有这些行号，不能据此倒推每个旧请求的实际路径。</li>
<li><b>返回行相同也可能有不同原因。</b> OpenTelemetry 三个受控错误都在第 47 行返回 500。其中两个先通过第 36 行的支付错误前缀判断，然后第 37 行为假；另一个在第 36 行就为假。即使确定返回行，历史 500 的原因仍需要错误详情或分支轨迹。</li>
<li><b>下游读回也可能完美区分结果。</b> Onyx 把删除和随后查询的轨迹拼在一起，第 595 行的查询条件也能分开四次删除响应。用带有目标响应字段的返回事件截断轨迹后，第 595 行消失，只剩第 541 行。未截断的对照完整保存在 JSON 中。</li>
<li><b>摘要丢掉了定位线索。</b> WeKnora 旧记录只存 <code>incomplete stream</code>，定位器返回空。用同样有答案、仅改变是否带完成事件的两组 SSE 输入重跑，保留原始异常 <code>SSE stream ended before complete event</code>，能命中并执行到第 584 行。它在 Python 的循环 else 内，目前只能自动报告抛错位置。</li>
<li><b>响应缺失本身没有源码坐标。</b> AKS 投递成功后能核对回复 201 的第 7 行；队列拒绝时回复为空。夹具看到了拒绝，但只给定位器空值仍找不到出错行。</li></ul>
<h2 id="evidence">证据与复核</h2><p>每个候选保留原文件、行号和记录位置。JSONL 按行计数，组件结果 JSON 按 cases 数组从 1 计数。</p>
{evidence()}<details><summary>两侧执行能区分输出的 {len(DATA["branch_contrasts"])} 个条件</summary>{contrasts()}</details>
<details><summary>本轮 {len(RUNS)} 次受控执行</summary>{replays()}</details>
<p>当前证据覆盖选定源码快照和受控组件输入。尚未评测整仓召回率、陌生仓库准确率或跨服务因果传播。本次输出可为 SysML v2 转移提供条件和见证，模型生成未纳入本实验。</p>
<p>{link("src/locate_record_branch.py","定位程序")} · {link("experiments/2026-11-25-record-localization/results.json","机器可读证据")} · {link("experiments/2026-11-25-record-localization/README.md","复算命令与依赖")}</p></main></body></html>"""
REPORT.parent.mkdir(parents=True,exist_ok=True)
REPORT.write_text(html,encoding="utf-8")
