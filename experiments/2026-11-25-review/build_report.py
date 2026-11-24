"""Publish the 59 frozen candidate rows and their observed comparison arms."""
import json
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
data = json.loads((HERE/"review.json").read_text(encoding="utf-8"))["systems"]
dest = ROOT/"reports/progress/2026-11-25"
dest.mkdir(exist_ok=True)
e=lambda value:escape(str(value))
def pretty(obj):
    return '<pre>'+escape(json.dumps(obj,ensure_ascii=False,indent=2))+'</pre>'
def fact(c,a):
    if c["id"].startswith("eshop"):
        x=a["execution"]
        out=x["output"]
        return f'{e(x["before"])} → {e(x["after"])}。'+("抛出 "+e(out["exception"]) if out["exception"] else "方法返回")+ "。事件 "+e(", ".join(out["events"]) or "无")+"。"
    if c["id"].startswith("onyx"):
        return "；".join(f'项目 {v["projects"]}、助手 {v["assistants"]}，查询 {e(v["getFile"])}，登记任务 {v["queued"]} 个' for v in a["executions"])
    out=a["execution"]["output"]
    terminal={"object":"返回主人档案","empty":"完成时没有主人对象","created":"新宠物已保存","not_found":"抛出缺少主人的异常"}[out["terminal"]]
    if "aggregate" in out:
        v=out["aggregate"]
        terminal+=f'。宠物数 {v["pet_count"]}，选中宠物名 {e(v["selected_pet_name"] or "无")}，就诊数 {e(v["selected_pet_visits"] if v["selected_pet_visits"] is not None else "无选中宠物")}'
    return terminal
labels={"matched":"两边均吻合","counterexample":"找到反例","both_confirmed":"两边均吻合","incomplete":"缺一边","None":"未执行"}
fieldnames={"status":"订单状态","owner_present":"主人是否存在","owner_pet_count":"主人的宠物数","selected_pet_name":"选中宠物名",
            "selected_pet_visit_count":"选中宠物的就诊次数","selected_linked":"当前项目是否引用文件"}
intro="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>59 组候选逐条复查 · 11 月 25 日</title><style>
*{box-sizing:border-box}body{font:16px/1.7 system-ui,'Microsoft YaHei',sans-serif;color:#172b36;background:#f2f5f5;margin:0}main{max-width:1060px;margin:auto;background:white;padding:clamp(20px,5vw,60px)}h1{font-size:clamp(26px,4vw,42px);line-height:1.2}h2{margin-top:2em}a{color:#155878}summary{cursor:pointer;padding:8px 0}details{border-top:1px solid #d3dddf}pre{font-size:13px;white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f7f7;padding:1em}th,td{border-bottom:1px solid #d3dddf;padding:.5em;text-align:left;vertical-align:top}table{border-collapse:collapse;width:100%}.scroll{overflow:auto}small{color:#485f68}article{margin:0 0 1.2em}.lead{font-size:19px}nav a{margin-right:1em}@media print{main{max-width:none;padding:0}details{break-inside:avoid}nav{display:none}}</style>
<main><small>毕业设计组会 · 2026 年 11 月 25 日</small><h1>59 组候选逐条复查</h1>
<p class="lead">上次从十库旧记录里筛出了 59 组条件。这次冻结这份名单，按每组的两种前态给原业务代码新输入，再比较实际输出。58 组在本轮组件条件下两边吻合，Onyx 的一组出现反例。</p>
<nav><a href="#eshop">eShop 28 组</a><a href="#petclinic">Petclinic 30 组</a><a href="#onyx">Onyx 1 组</a><a href="../2026-11-23/weekly.html">返回十库周报</a></nav>
<h2>这次实际执行了什么</h2>
<div class=scroll><table><tr><th>系统</th><th>新输入</th><th>本轮能核对的结果</th></tr>
<tr><td>eShop</td><td>56 份新订单。用原构造函数创建订单，调用原领域方法使它进入指定前态，再执行被检验的动作。</td><td>28 组的新增事件与异常类别都符合候选。旧留出记录缺一边的 10 组，这次两边都执行了。消息消费和库存服务未参与。</td></tr>
<tr><td>Petclinic</td><td>60 次重建 H2 数据，运行原客户服务和网关方法。数量为 2+ 的条件具体放入 4 条，并另放一条其他编号的就诊。</td><td>30 组的新增宠物结果或档案字段符合预期。另用原 HTTP 记录校对状态码和正文，60 个条件都有对应事件。本轮组件实验没有重新启动 Web 服务。</td></tr>
<tr><td>Onyx</td><td>5 个新文件，改变当前项目、其他项目和助手是否引用；执行原删除方法，用新数据库会话查询。</td><td>当前项目已解绑时，其他项目或一个助手单独引用都足以阻止删除。两类引用全空时才登记删除任务。后台物理删除未执行。</td></tr></table></div>
<h2>为什么不能把 58/59 当成准确率</h2><p>这些候选由同一批旧轨迹筛出，共用部分状态和动作。组件实验能说明给定前态下的程序行为，尚未检验任意输入，也没有独立标注整库里所有应当找到的关系。其余七库在原筛选条件下没有成对样本，各库的业务实验仍在十库周报中。</p>
<h2>两条缺证记录具体缺什么</h2><p>Petclinic 后一批记录里，<code>add_pet</code> 和 <code>aggregate</code> 有两组缺少“主人不存在、已选编号没有就诊”这一边。新组件实验分别得到找不到主人的异常、空的聚合结果。较早独立一致性批次的第 2 条序列保留了原 HTTP 记录：事件 17 返回 404 和对象正文，事件 20 返回 200 和空正文。另一边是主人存在但没有宠物，此时聚合返回一个宠物数为 0 的主人对象。</p>
<p><a href="../../../experiments/2026-11-25-review/review.json">本轮逐条结果 JSON</a> · <a href="../../../experiments/2026-11-25-review/README.md">实验方法和复算命令</a></p>"""
parts=[intro]
for system in ("eshop","petclinic","onyx"):
    rows=data[system]
    parts.append(f'<section id="{system}"><h2>{e(system)} · {len(rows)} 组</h2>')
    for c in rows:
        field=c["field"]
        parts.append(f'<details id="{c["id"]}"><summary>{c["id"]}　{e(c["action"])}　{e(fieldnames[field])}　<b>{labels[c["verdict"]]}</b></summary>')
        for i,a in enumerate(c["arms"],1):
            parts.append(f'<article><b>条件 {i}</b>　{e(fieldnames[field])} = {e(a["before"][field])}<p>{fact(c,a)}</p>')
            if a.get("archivedHTTP"):
                for w in a["archivedHTTP"]:
                    p="../../../experiments/2026-11-16/petclinic-behavior/evidence/"+w["run"]+"/http.jsonl"
                    parts.append(f'<p><a href="{p}">历史 HTTP</a>　序列 {w["query"]}，前态事件 {e(w["beforeEvents"])}，动作事件 {w["actionEvent"]}，HTTP {w["response"]["status"]}。</p>')
            parts.append('<details><summary>前态、原预测和本次读回</summary>'+pretty(a)+'</details></article>')
        parts.append('</details>')
    parts.append('</section>')
parts.append('</main></html>')
(dest/"review.html").write_text("".join(parts),encoding="utf-8")
