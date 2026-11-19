from pathlib import Path
import json
p=Path('work/build_report.py');s=p.read_text()
s=s.replace('目前已完成的工作主要是十套系统的实测，以及 Petclinic 部分业务的行为模型学习。','目前已完成十套系统的核心业务实测，以及各自公开限定业务范围内的行为建模。')
a=s.index("'''<header><span>软件系统不确定性模型自动生成研究</span><span>目前进展")
b=s.index("'''<header><span>软件系统不确定性模型自动生成研究</span><span>后续计划",a)
d=json.loads(Path('/Users/whytomato/Documents/Codex/2026-11-16/new-chat/outputs/ten-system-behavior/delivery-result.json').read_text())
names=['Petclinic','Quarkus Super Heroes','Online Banking','eShop','OTel Astronomy Shop','AKS Store','Onyx','WeKnora','WrenAI','Immich']
rows=''.join(f"<tr><td>{name}</td><td class='num'>{x['states']}</td><td class='num'>{x['transitions']}</td><td class='num'>{x['covered_transitions']}/{x['transitions']}</td></tr>" for name,x in zip(names,d['systems']))
new="""'''<header><span>软件系统不确定性模型自动生成研究</span><span>目前进展　02 / 03</span></header>
<h1>十套系统已完成限定范围的行为建模</h1>
<p>前期完成59个限定业务实测场景，保留61份观测行为产物。后续进一步对十套系统学习状态与转移，并形成状态机、整体业务活动图和实测序列视图。两个阶段分别对应执行证据积累与行为关系学习。</p>
<table><thead><tr><th>系统</th><th class="num">状态</th><th class="num">转移</th><th class="num">验证覆盖转移</th></tr></thead><tbody>"""+rows+"""<tr><th>合计</th><th class="num">78</th><th class="num">305</th><th class="num">305/305</th></tr></tbody></table>
<h2>模型怎样产生，怎样验证</h2>
<p>Petclinic、eShop、Banking、AKS 使用 L* 主动学习，其余六套使用 Moore RPNI。操作输入、对象范围、计数抽象和异步等待边界明确记录；状态与转移由算法产生，没有手工补边或默认成功。</p>
<p>十套合计654条验证输入序列、8232步，其中427条为真正的新业务组合。Immich 的2条、9步读取补测只计一致性验证，不计新业务。305条转移均有训练与验证依据；56项默认回归检查通过。</p>
<h2>已完成的范围与研究缺口</h2>
<p>行为建模按各系统公开业务范围完成，不等于恢复全部产品功能或内部控制流。部分异步等待封装在一次操作内，计数抽象也可能隐藏原始变化，例如 OTel 数量2与3都映射为“2+”。后续研究需按问题保留更细的观测。</p>
<p class="small">不确定性识别、传播推断和主动补证方法尚未实现。研究应覆盖正常运行中的时间、内容及发生条件变化，不能只围绕报错。历史错误返回后状态变化可作线索，尚不支持唯一根因或发生概率。</p>
<footer>依据最新 ten-system-behavior 交付核对；本次报告修订未新增在线实测。</footer>''',
"""
s=s[:a]+new+s[b:]
s=s.replace('整理证据，补齐行为观测','复用已完成模型，补采研究所需观测')
s=s.replace('统一记录系统版本、操作序列、前后业务状态、实验条件和观察窗口。复用已有执行记录，对缺少前后状态或重复观测的场景重新实测。','复用十套已冻结模型及其验证证据。针对时间、内容和事件发生等问题，检查现有抽象是否保留必要差异；将异步等待过程拆开观测，只对研究所需的缺口补测。')
s=s.replace('可追溯的数据集、可重复执行的测试，以及明确适用范围的行为模型。','与原模型关联的新增观测、抽象修订说明及独立验证记录。')
s=s.replace('优先研究错误返回后状态变化、异步业务完成和依赖故障恢复。','兼顾正常运行中的完成时间、生成内容变化，以及错误返回后状态变化、依赖故障恢复。')
s=s.replace('十套样本实测归档（2026-11-09）的 final-overview.json 与 report-print.html；Petclinic 行为学习交付 README（2026-11-16，展示更新于11-17）。统计口径沿用归档，旧报告中的超时与根因措辞不作为已证实结论。','前期实测依据：2026-11-09 的 final-overview.json。行为建模依据：会话“规划行为建模与不确定性”的 ten-system-behavior/README.md、delivery-result.json。序列总数与新业务子集分列，覆盖率不代表全系统等价性。')
p.write_text(s)
