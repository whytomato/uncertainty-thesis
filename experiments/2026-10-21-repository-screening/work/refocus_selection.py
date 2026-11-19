from pathlib import Path
import json,sys,shutil
out=Path('outputs');sys.path.insert(0,str(out))
from selection_scope import ASSESSMENTS
archive=out/'archive';archive.mkdir(exist_ok=True)
shutil.copy2(out/'top-three-analysis.json',archive/'experiment-proposals-2026-10-21.json')
# Keep previously proposed experiments as historical data, outside the active report.
p=out/'deep_analysis.py';s=p.read_text()
a=s.index('# Every proposal');b=s.index('def petclinic():',a);s=s[:a]+s[b:]
s=s.replace("+render_scenarios('petclinic')",'').replace("+render_scenarios('heroes')",'').replace("+render_scenarios('travel')",'')
s=s.replace("。P1 检查内容如何变为业务写入，P2 检查远端完成状态如何变得不可判定，P3 检查检索证据缺失如何影响回答。", "。选库时关注参数到业务写入的依赖，以及错误处理是否改变了结果含义。")
s=s.replace('对同一数据与提示词重复运行，才有条件描述输出变化；输入缺失与服务延迟需要另设组。','模型实际选择与结果分布需要额外证据，不能从工具声明直接推定。')
s=s.replace('这个项目适合研究生成内容和调用故障。如果研究重点是模型驱动业务写入，Travel 比它更直接。','OpenAPI、REST 客户端和异常处理为自动提取提供了明确位置。AI 对状态的影响范围也容易与普通业务代码区分。')
s=s.replace('按 UncerTest，需要同时证实故障条件和结果，而不是用 HTTP 成功替代生成成功。','UncerTest 提醒分析者分开保留故障条件与结果证据。')
s=s.replace('模型正常运行时的内容差异应单独统计。','源码本身无法给出模型正常生成时的内容分布。')
s=s.replace('实验必须一并控制。','自动分析时应保留这两种存储的区别。')
s=s.replace("return {'petclinic':petclinic, 'heroes':heroes, 'travel':travel}[key]() if key in SCENARIOS else ''", "return {'petclinic':petclinic, 'heroes':heroes, 'travel':travel}[key]() if key in {'petclinic','heroes','travel'} else ''")
a=s.index('def render_papers():')
s=s[:a]+'''def render_papers():
    index = json.loads((OUT/'paper-index.json').read_text())
    result = '<p class="lead">PSUM-SysML v2 为不确定性的表达提供参考。选库时关注源码能否支持来源、受影响元素与传播关系，并为这些判断保留证据。</p><p>下面保留此前五篇论文与当前选库任务的联系。这里只说明它们怎样帮助判断仓库是否适合研究，不展开实验方案；页码和原文版本保留在论文索引中。</p>'
    for p in index:
        result += f'<article class="flow" id="{p["id"]}"><h3>{p["short"]}</h3><p>{p["title"]}</p><p class="meta">{p["bibliography"]} · {p["locator"]}</p><p>{p["selection_relevance"]}</p><p>{p["selection_limit"]}</p><p><a href="{p["url"]}">原文</a></p></article>'
    return result + '<p><a href="paper-index.json">论文版本与位置</a> · <a href="deep-source-index.json">前三个仓库的源码依据</a></p>'
'''
p.write_text(s)
# Scope and selection judgments are shared by overview and detail pages.
p=out/'priority-ranking.json';r=json.loads(p.read_text())
r['basis']='面向从代码和仓库自动生成 SysML v2 不确定性模型的样本筛选；判断来自固定源码，尚未验证自动提取效果。'
r['criteria']=['业务微服务边界与跨进程调用有源码和部署依据','REST 契约、客户端、处理函数与数据结构可追溯','内部 AI、工具参数及后续状态或内容依赖明确','异常、兜底与状态条件可定位；动态行为和缺失证据能够区分']
for item in r['items']:
 a=ASSESSMENTS[item['id']];item.update(reason=a['reason'],research_question=a['extract'],extraction_boundary=a['boundary'],selection_role=a['role'])
p.write_text(json.dumps(r,ensure_ascii=False,indent=2))
p=out/'build_report.py';s=p.read_text().replace('from deep_analysis import render_detail, render_papers, export_design','from deep_analysis import render_detail, render_papers, refs as deep_refs\nfrom selection_scope import ASSESSMENTS, render_fit, render_criteria, export_selection')
s=s.replace('ranking_reason=rank["reason"])','ranking_reason=rank["reason"], why=ASSESSMENTS[item["id"]]["extract"])')
s=s.replace('排序主要看业务服务如何拆分、REST 怎样连接这些服务，以及 AI 输出如何进入后续处理；结果是否方便核对也影响选择。判断依据是固定源码，不采用加权评分，已有实测数量也不决定顺位。仅有多个容器或前后端分离，还不足以认定为业务微服务。','筛选面向从仓库自动生成 SysML v2 不确定性模型。微服务边界、REST 契约、AI 调用与状态依赖越清楚，越适合作为首批分析样本。顺位依据固定源码，已有实测数量不决定选择；多个容器或前后端分离也不足以证明业务微服务架构。')
s=s.replace('排序理由与研究问题','选库理由与可提取线索')
s=s.replace('第 6—10 位可用于生成内容、兜底、异步状态和跨协议调用的对照实验。','第 6—10 位用于扩展多语言、生成内容、默认值、异步状态和跨协议结构。')
s=s.replace('表中的研究问题有待实验验证。本轮只改报告，没有新增实测。','表中列出的是源码分析线索，尚未验证自动提取与模型生成效果。')
s=s.replace('<h3>适合测试什么</h3>','<h3>可提取的代码关系</h3>')
s=s.replace("+ render_detail(r['id'])))", "+ render_detail(r['id']) + render_fit(r['id'], deep_refs)))")
a=s.index('parts.append(section("papers",');b=s.index('parts.append(section("changes",',a)
s=s[:a]+'''parts.append(section("papers", "论文与选库依据", render_papers()))
export_selection()
parts.append(section("method", "选库依据", render_criteria()))

'''+s[b:]
s=s.replace('53 个深读源码入口','53 个深读源码入口')
s=s.replace('<a href="top-three-analysis.json">10 个待执行实验方案</a>','<a href="repository-modeling.json">十个仓库的建模适用性</a>')
s=s.replace('本轮深入分析前三个系统的固定源码并核对五篇论文，没有构建、部署、调用模型或执行业务测试。','报告依据十个仓库的固定源码筛选研究样本，前三个保留详细调用与状态分析。')
s=s.replace('这份报告用于选库和设计实验。生产可靠性、模型总体准确率及全部业务流程是否可用，仍需专门评测。','这份报告用于选择自动生成不确定性模型的源码样本；尚未实现或验证自动提取与 SysML v2 生成。')
s=s.replace('("papers", "论文与实验设计",','("papers", "论文依据",').replace('("method", "实验方法",','("method", "选库依据",')
a=s.index("        intro = '");b=s.index('\n',a)
s=s[:a]+'''        intro = '<p class="lead">建议从 <strong>Petclinic 和 Quarkus Super Heroes</strong> 开始，再加入 <strong>Spring AI Travel Agent</strong>。前两者的服务、REST 接口与异常分支更明确；Travel 补充模型选择工具、预订状态和长期记忆。这些差异有助于选择从源码自动生成不确定性模型的样本。</p><p>研究目标是从代码和仓库资料识别不确定性来源、受影响元素及传播关系，再以 SysML v2 表达。报告保留十个仓库的语言、架构、AI 调用和源码证据；具体筛选条件见 <a href="research-method.html">选库依据</a>。</p><p>前三个的源码分析分别见 <a href="research-petclinic.html#deep-analysis">主人与宠物写入</a>、<a href="research-heroes.html#deep-analysis">解说与图片生成</a>、<a href="research-travel.html#deep-analysis">预订与长期记忆</a>。已有实测记录单独保留，本次不展开实验方法，也不预设自动生成结果已正确。</p>' '''.rstrip()+s[b:]
p.write_text(s)
# Keep bibliographic and original method notes; render concise selection-specific notes.
p=out/'paper-index.json';papers=json.loads(p.read_text())
notes={
 'psum':('关注来源、受影响的结构或行为元素，以及它们之间的传播关系。Petclinic 的工具参数到实体保存、Quarkus 的故障到兜底、Travel 的调用结果到记忆，提供了可追溯的代码材料。','SysML v2 是表达语言。论文的模型案例不能证明这些仓库已经能被自动提取；源码没有概率依据时，不应补出概率值。'),
 'uncertest':('保留状态、触发条件、结果和证据之间的区别，有助于判断仓库是否提供足够清楚的状态与条件代码。','运行时判定与测试生成属于后续工作。当前筛选不采用它的测试流程，也不将静态发现当作已经发生的行为。'),
 'hyppotest':('服务系统中的可控输入、可观察结果和接口关系，为选择服务边界明确的仓库提供参考。','论文中的概率模型与注入分布不直接作为仓库模型的输入，当前也不展开统计检验。'),
 'saup':('多步 Agent 的中间输入和观察结果提示我们：选库时要找到工具声明、调用结果及后续消费位置，不能只看最终回答接口。','步骤不确定性的量化需要额外数据。现有接口和源码不足以直接生成该论文的分数。'),
 'uprop':('前序决策会影响后续决策，因此 Travel 的工具与记忆依赖、Quarkus 的解说到图片依赖值得保留为建模线索。','依赖关系可以从代码提出，但实际轨迹与传播强度需要额外证据。这里不展开采样或互信息估计。')}
for q in papers:q['selection_relevance'],q['selection_limit']=notes[q['id']]
p.write_text(json.dumps(papers,ensure_ascii=False,indent=2))
