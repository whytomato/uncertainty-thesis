from pathlib import Path
p = Path('outputs/sysmlv2-uncertainty-thesis-report.html')
s = p.read_text()
s = s.replace('<header class="top"><div class="wrap"><div class="eyebrow">硕士论文研究方案 · 2026-09-24</div><h1>从工程资料生成不确定性模型</h1><p>用 <strong>SysML v2</strong> 表达模型。研究从代码、需求、文档和数据中寻找不确定性来源、受影响对象及其传播关系，最终生成可检查的 <code>.sysml</code> 文件。</p><nav class="quick" aria-label="跳转到报告章节"><a href="#scope">研究问题</a><a href="#literature">已有研究</a><a href="#cases">案例判断</a><a href="#dataset">自建数据集</a><a href="#method">实现方法</a><a href="#innovation">创新与评测</a></nav></div></header>',
'''<header class="top"><div class="wrap"><div class="eyebrow">硕士论文研究方案 · 2026-09-24</div><h1>从工程资料生成不确定性模型</h1><p>输出用 SysML v2 表达，重点是找准不确定性的来源和传播关系。</p><nav class="quick" aria-label="跳转到报告章节"><a href="#scope">研究目标</a><a href="#literature">已有工作</a><a href="#data">资料与数据集</a><a href="#method">方法</a><a href="#evaluation">创新与验证</a></nav></div></header>''')
start = s.index('<main class="wrap page">')
end = s.index('</main>', start) + len('</main>')
body = '''<main class="wrap page">
<div class="answer"><p>研究要做的是：读懂一项功能的代码、需求或文档，找出哪里存在不确定性、它会影响什么，再生成一份 <code>.sysml</code> 模型。已有 SysML v2 系统模型可以作为输入，但不是前提。</p></div>
<section id="scope"><h2>要建的是什么模型</h2>
<p>模型里至少要写清三件事：不确定性从哪里来，落在哪个系统元素上，又可能传到哪里。每条判断都要能指回原始资料。资料只说“可能失败”，就不能擅自写出失败概率；资料没有说明影响范围，模型也应留下未知。</p>
<p>这里的“传播”先指有方向的影响关系。只有代码、公式或数据足以支持计算时，才进一步做数值传播。SysML v2 是生成模型的语言；PSUM 提供不确定性、证据、测量等概念，帮助确定模型该写什么。<sup><a href="#s1">[1]</a></sup><sup><a href="#s2">[2]</a></sup></p>
</section>
<section id="literature"><h2>已有工作留下了什么问题</h2>
<p>PSUM-SysMLv2 研究在七个已有模型中人工标注了 115 个不确定元素，证明这些内容可以用 SysML v2 表达，但没有解决怎样从原始工程资料自动找出它们。<sup><a href="#s3">[3]</a></sup></p>
<p>另一类研究让 LLM 生成 SysML v2，再用检查器修语法。已有实验把 604 次生成的工具符合性通过率提高到 100%；这个数字说明文件能被工具接受，无法证明文件里写的影响关系真实存在。检索、Agent 和语法修复也已有先例，不能单独算论文创新。<sup><a href="#s4">[4]</a></sup><sup><a href="#s5">[5]</a></sup></p>
</section>
<section id="data"><h2>资料怎么选，数据集怎么做</h2>
<p>现成资料各有用途。PSUM-SysMLv2 的七个案例适合参考建模写法，缺少完整的代码、需求和数据配对；SysMBench 可测普通 SysML v2 生成能力，没有不确定性传播标注。两者都不能直接充当本课题的主评测集。<sup><a href="#s3">[3]</a></sup><sup><a href="#s6">[6]</a></sup></p>
<p>真实项目可先挑两类：<a href="https://github.com/cra-ros-pkg/robot_localization">robot_localization</a> 的传感器误差与位置估计，适合研究数值关系；<a href="https://github.com/eclipse-paho/paho.mqtt.python">Paho MQTT Python</a> 文档中的断线重连与消息丢失、重复，适合研究行为上的不确定性。前者的相关源码、文档和测试已作初步检查；后者仍需逐项核对代码和测试。<sup><a href="#s7">[7]</a></sup><sup><a href="#s8">[8]</a></sup></p>
<p>因此需要自建评测集。建议先整理 15–30 条能从输入追到结果的功能过程，保存固定版本的代码、文档和配置；人工标出不确定性来源、受影响元素、传播关系、证据，以及资料不足或冲突的地方，再写对应的 SysML v2 参考模型。测试样本由两人独立标注后裁决，按项目隔离测试集。数量是工作量估计，能否扩大要看标注质量。</p>
</section>
<section id="method"><h2>LLM 具体做什么</h2>
<p>先从项目中找出与目标功能有关的文件和段落。LLM 阅读这些材料，提出“来源、受影响对象、传播方向”的候选关系，并给出证据位置。程序检查引用是否存在、关系是否自洽，再把保留下来的内容写成 SysML v2。最后用固定版本的工具检查生成文件能否加载，并人工核对关键关系。</p>
<p>语法报错可以交给工具反馈修复；证据不足时不能靠反复生成补出概率或假设。先把这条流程做好，再判断是否需要多 Agent。<sup><a href="#s1">[1]</a></sup></p>
</section>
<section id="evaluation"><h2>论文可能的贡献，怎样证明</h2>
<p>最有价值的创新点是<strong>有证据约束的不确定性传播关系生成</strong>：模型中的每条关系都能追溯到工程资料，找不到依据时允许保留未知。配套贡献是带证据和冲突标签的评测集。若只在一个项目上有效，就如实写成案例研究，不宣称通用方法。</p>
<p>实验比较三种做法：直接让 LLM 生成模型；加入示例检索和语法修复；再加入证据抽取与关系检查。使用相同的模型和输入预算，分别报告文件可加载率、来源和传播关系的准确率、证据是否支持模型、无依据断言比例，以及遇到资料不足时的表现。研究应先完成一条真实功能过程的端到端验证，再扩展到不同类型的项目。</p>
</section>
<details id="sources"><summary>资料来源（展开）</summary><ol>
<li id="s1"><a href="https://www.omg.org/spec/SysML/2.0/Language/PDF">OMG，SysML v2 语言规范</a>。</li>
<li id="s2"><a href="https://www.omg.org/spec/PSUM/1.0/PDF">OMG，PSUM 1.0</a>。文中只主张概念对齐；正式符合性另有 XMI、SMM 等要求。</li>
<li id="s3"><a href="https://arxiv.org/html/2602.21641v1">Zhang 等，Uncertainty Modeling for SysML v2</a>；<a href="https://github.com/WSE-Lab/PSUM-SysMLv2">模型仓库</a>。</li>
<li id="s4"><a href="https://arxiv.org/abs/2607.14162">LaVoie 等，检查器驱动的 SysML v2 生成与修复</a>。</li>
<li id="s5"><a href="https://researchportal.uc3m.es/display/act577497">Cibrián 等，工业场景的 SysML v2 Agent 生成</a>；<a href="https://arxiv.org/abs/2506.21608">Bouamra 等，SysTemp</a>。</li>
<li id="s6"><a href="https://arxiv.org/abs/2508.03215">SysMBench 论文</a>。</li>
<li id="s7"><a href="https://github.com/cra-ros-pkg/robot_localization">robot_localization 仓库</a>。</li>
<li id="s8"><a href="https://github.com/eclipse-paho/paho.mqtt.python">Eclipse Paho MQTT Python 仓库</a>。</li>
</ol></details>
</main>'''
s = s[:start] + body + s[end:]
p.write_text(s)
