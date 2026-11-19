from pathlib import Path
p = Path('outputs/sysmlv2-uncertainty-thesis-report.html')
s = p.read_text()
start = s.index('<main class="wrap page">')
end = s.index('</main>', start) + len('</main>')
body = '''<main class="wrap page">
<div class="answer"><p><b>研究目标：</b>把一条真实工程功能链中的不确定性，自动整理成可加载的 SysML v2 模型。模型应交代来源、受影响的系统元素、传播路径、可用的量化信息，以及每个判断来自哪份资料。SysML v2 是输出模型的语言；PSUM 为“不确定性”提供概念参照。<sup><a href="#s1">[1]</a></sup><sup><a href="#s2">[2]</a></sup></p></div>
<section id="scope"><div class="head"><span class="n">01</span><h2>研究问题怎么收窄</h2></div>
<p>“给任意仓库生成完整系统模型”范围太大，仓库里也常缺少系统边界和需求依据。论文以一条可追踪的功能链为单位，例如传感器测量如何影响状态估计，或网络重连如何影响消息交付。输入可以只有代码和文档；有配置、测试或数据时再补充证据。已有 SysML v2 系统模型可以帮助定位元素，但不设为必需条件。</p>
<div class="two"><div class="box"><h3>输入中的普通功能关系</h3><p class="chain">传感器测量 <span class="arrow">→</span> EKF 更新 <span class="arrow">→</span> 状态估计</p><p class="mini">这说明系统做了什么，尚未说明哪里存在不确定性。</p></div><div class="box good"><h3>期望得到的不确定性模型</h3><p class="chain">测量误差 / 协方差 R <span class="arrow">→</span> EKF 更新 <span class="arrow">→</span> 估计协方差 P</p><p class="mini">还需表示过程噪声 Q、相关参数、证据来源，以及资料未说明的假设。此处是内容示意，不是 SysML v2 代码。</p></div></div>
<p><a href="https://github.com/cra-ros-pkg/robot_localization">robot_localization</a> 的 EKF 实现及说明文件可以支持这个例子。模型中的“传播”先指有方向的影响关系；若代码或数据给出了计算依据，再补充方程、参数或数值检验。没有依据就不写具体概率，也不擅自假设各误差独立。<sup><a href="#s8">[8]</a></sup></p>
<div class="callout">论文的主要问题是：<strong>怎样让 LLM 从零散资料中找出可信的传播关系，并用 SysML v2 准确表达？</strong>语法能通过检查，只说明文件可加载；还要验证关系本身是否成立。</div>
</section>
<section id="literature"><div class="head"><span class="n">02</span><h2>已有研究做到哪里</h2></div>
<p>目前已有两条相近的研究线，交叉处还有空间。PSUM 给出不确定性、证据和测量等概念，Zhang 等把这些概念用于 SysML v2，并在七个已有模型上人工标注了 115 个不确定元素；论文展示的是表达能力，也将自动建模列为后续工作。<sup><a href="#s2">[2]</a></sup><sup><a href="#s3">[3]</a></sup></p>
<p>另一条线研究用 LLM 生成 SysML v2。已有工作采用检索、Agent 和语法反馈；近期的检查器循环研究在 604 次提示与模型组合中，把工具符合性通过率从一次生成的 51.16% 提到 100%。但检查器无法判断“测量误差会不会影响这个输出”，也不能证明模型里的概率有来源。把检索、多个 Agent、自动修语法重新组合，单独作为创新点已经不够。<sup><a href="#s4">[4]</a></sup><sup><a href="#s5">[5]</a></sup><sup><a href="#s6">[6]</a></sup></p>
<p>本方案因此把评价重点放在<strong>不确定性关系的证据和正确性</strong>，同时保留 SysML v2 工具检查。PSUM-SysMLv2 的写法可以借鉴，但现阶段只称“与 PSUM 概念对齐”：正式符合 PSUM 还涉及 XMI 导入导出及 SMM 等要求。<sup><a href="#s2">[2]</a></sup></p>
</section>
<section id="cases"><div class="head"><span class="n">03</span><h2>哪些公开资料适合做案例</h2></div>
<p>适合研究这个问题的资料，至少要能把一个输入或事件追到下游结果。资料越多越好并不成立：代码、文档和数据彼此无关，反而无法给传播边建立金标准。</p>
<div class="table-wrap"><table><thead><tr><th>资料</th><th>可承担的任务</th><th>判断与限制</th></tr></thead><tbody>
<tr><td><a href="https://github.com/WSE-Lab/PSUM-SysMLv2">PSUM-SysMLv2 七个案例</a><sup><a href="#s3">[3]</a></sup></td><td>学习不确定性在属性、动作、状态转移和消息上的表达；可做“已有模型补充标注”的辅助任务。</td><td>有原模型和扩展模型，却没有完整的代码／需求／数据配对。<span class="tag">建模参考</span>，不能直接当主评测集。</td></tr>
<tr><td><a href="https://github.com/cra-ros-pkg/robot_localization">robot_localization</a><sup><a href="#s8">[8]</a></sup></td><td>EKF 的测量、过程噪声和估计结果形成可追踪的数值关系；代码、说明和配置可组成输入包。</td><td>适合首个主案例。缺少现成 SysML v2 金标准，且单一滤波案例不能证明跨领域能力。</td></tr>
<tr><td><a href="https://github.com/eclipse-paho/paho.mqtt.python">Eclipse Paho MQTT Python</a><sup><a href="#s9">[9]</a></sup></td><td>项目文档明确谈到重连、会话和 QoS 消息丢失或重复，可检验“事件发生与否”的定性不确定性。</td><td>适合与 EKF 互补；没有可直接使用的概率或完整 SysML 模型，代码链和测试仍需逐项核实。</td></tr>
<tr><td><a href="https://github.com/PTBresearch/PyDynamic">PyDynamic</a><sup><a href="#s10">[10]</a></sup></td><td>FIR 滤波的不确定度传播适合数值一致性核对。</td><td>系统级需求和行为关系较弱，放在辅助实验，不作为论文唯一主场景。</td></tr>
<tr><td><a href="https://arxiv.org/abs/2508.03215">SysMBench</a> 与生成轨迹<sup><a href="#s5">[5]</a></sup><sup><a href="#s7">[7]</a></sup></td><td>测试普通 SysML v2 生成能力，或训练语法修复基线。</td><td>没有不确定性来源与传播边的金标准，不能报告为本课题的语义准确率。</td></tr>
</tbody></table></div>
<p>还可考察 PX4 的 EKF 文档与代码，但项目体量大，尚未完成一条链的资料核对。它目前只是候选，不预先写进正式测试集。<sup><a href="#s11">[11]</a></sup>案例选择也应覆盖“资料不足”：有的仓库只说会失败，却没有概率、触发条件或影响范围。这种样本应允许模型标记未知，而非让 LLM 补全。</p>
</section>
<section id="dataset"><div class="head"><span class="n">04</span><h2>数据集需要自己做什么</h2></div>
<p>上述公开资源没有同时提供工程资料、对应的 SysML v2 不确定性模型和逐条证据，因此需要自建小规模评测集。它不是把几份仓库丢进提示词：每个样本都应限定一个系统边界和一条功能链，保存固定版本的资料，避免模型根据测试时才出现的“答案”反推输入。</p>
<div class="steps"><div class="step"><b>样本输入</b><h3>原始资料包</h3><p>固定仓库提交、文件和行号；收集相关需求、代码、配置、测试与数据。没有的模态写“缺失”。</p></div><div class="step"><b>人工标注</b><h3>关系与证据</h3><p>标来源、受影响元素、有方向的传播边、条件和证据；分开记录未知及资料冲突。</p></div><div class="step"><b>参考输出</b><h3>SysML v2 模型</h3><p>人工写出可加载的参考模型，并保留其元素到证据的对应表。</p></div><div class="step"><b>质量控制</b><h3>复核与隔离</h3><p>测试集双人独立标注后裁决；按系统划分训练、开发和测试，检索库排除测试答案。</p></div></div>
<p>建议先做 <strong>15–30 条功能链</strong>的可审计数据集，其中保留若干信息不足或资料相互矛盾的样本。这个数是工作量规划，并非现有数据量；扩大样本前先看标注一致性和覆盖的系统类型。可加入人工构造的扰动做压力测试，但最终效果仍要在真实工程资料上报告。若测试集只有机器人定位和 FIR 滤波，就只能宣称在数值型案例上有效；加入消息交付等行为型案例后，才谈跨类型表现。</p>
<div class="warn">标注不能直接照搬论文已有的扩展模型，也不能先写金标准再倒过来编“输入需求”。那样会把目标答案泄漏给生成任务。</div>
</section>
<section id="method"><div class="head"><span class="n">05</span><h2>方法怎么和 LLM 结合</h2></div>
<p>采用一个可复现的生成流程。模型先读限定范围内的原始证据，输出结构化候选；程序按规则检查候选后再生成 SysML v2 文本。是否封装成 Agent 属于工程实现，不是论文必须成立的前提。</p>
<ol><li><strong>定位功能链。</strong>根据目标功能检索代码调用、文档段落、配置项和测试断言，记录文件版本与位置。先限定范围，再交给 LLM 阅读。</li><li><strong>抽取不确定性事实。</strong>LLM 给出“来源—受影响对象—影响方式—条件”的候选关系，并附原文证据。把“原文明确写出”“由多处资料推得”“资料不足”分开，数值和独立性假设另列。</li><li><strong>审查关系。</strong>检查元素是否存在、边是否有方向、证据是否支持这条边；遇到文档与代码冲突时保留冲突。对没有证据的参数、分布和概率拒绝填值。</li><li><strong>生成与检查模型。</strong>把通过审查的内容映射成 SysML v2 元素及元数据，生成 <code>.sysml</code>，调用固定版本的解析／加载工具。语法错误可反馈修复；语义错误需回到证据重新判断。</li></ol>
<p>实现时优先复用 SysML v2 正式语法和可加载的元数据写法。论文中若展示扩展标记或示意代码，要和真正通过工具检查的 <code>.sysml</code> 区分开。数值型案例可另做方程或运行结果核对；行为型案例检查触发条件和后果，不强求概率值。<sup><a href="#s1">[1]</a></sup><sup><a href="#s3">[3]</a></sup></p>
</section>
<section id="innovation"><div class="head"><span class="n">06</span><h2>可能的创新点与验证办法</h2></div>
<p class="thesis">主要贡献应落在<strong>有证据约束的传播关系生成</strong>。它比“把普通需求翻译成 SysML v2”多了一步：判断资料能否支持某条不确定性关系，并在证据不足时保留空缺。论文需要证明这一步确实减少了错误关系，而不是只让文件更容易通过语法检查。</p>
<div class="two"><div class="box"><h3>优先研究</h3><p>跨代码、文档和配置抽取来源与有方向的影响边；在生成的 SysML v2 元素旁保存证据索引。比较有无证据约束时的关系准确率和无依据断言比例。</p></div><div class="box"><h3>配套贡献</h3><p>发布带资料版本、传播边、未知与冲突标签的人工评测集。如果标注质量不足，数据集只能用于案例研究，不能把规模本身写成创新。</p></div></div>
<p>可选扩展是把已知方程或观测数据接到模型验证中，检查模型声明的方向与数值变化是否一致。它需要足够的真实数据和明确的计算假设。若这部分条件不具备，论文仍以“正确生成不确定性模型”为主，不承诺自动算出全部传播结果。</p>
<div class="table-wrap"><table><thead><tr><th>比较对象</th><th>回答什么问题</th><th>主要指标</th></tr></thead><tbody>
<tr><td>直接让 LLM 生成模型</td><td>一次生成能做到什么程度？</td><td>工具可加载率、元素和传播边的准确率</td></tr>
<tr><td>检索示例 + 语法修复</td><td>通用 SysML v2 生成技术带来多少收益？</td><td>同上，另计修复次数和成本</td></tr>
<tr><td>证据抽取 + 关系审查 + 模型生成</td><td>专门处理不确定性后，关系错误是否减少？</td><td>有方向的边 P／R／F1、证据准确率、无依据断言率、未知判断质量</td></tr>
</tbody></table></div>
<p>三个方法使用相同的底座模型、资料范围和预算。再去掉“证据审查”或某一类输入，观察性能变化。测试按系统划分，报告每个领域的结果；如果只有总体分数，机器人案例的优势可能掩盖行为型案例的失败。人工裁决传播边时，应说明哪些关系在资料中可直接确认，哪些只能作合理推断。</p>
</section>
<section id="plan"><div class="head"><span class="n">07</span><h2>研究推进与边界</h2></div>
<p>先固定 SysML v2 工具版本和建模约定，在一条 EKF 链上完成“资料—标注—可加载模型—证据核对”的全程实做；随后加入 MQTT 等行为型案例，形成按系统隔离的评测集。方法与对照都跑完后，再决定是否需要数值传播检验或更复杂的 Agent 调度。论文本体可按问题界定、相关研究、建模方法、数据集、实验和失败案例展开。</p>
<div class="verdict"><p>预期交付是一个能从指定工程资料生成 <strong>SysML v2 不确定性模型</strong>的原型、一套带证据的测试样本，以及对语法正确、关系正确和资料不足时表现的分开报告。研究结论的适用范围，由实际覆盖的系统和功能链决定。</p></div>
</section>
<details id="sources"><summary>资料来源（展开）</summary><ol>
<li id="s1"><a href="https://www.omg.org/spec/SysML/2.0/Language/PDF">OMG，SysML v2 2.0 Language Specification</a>。语法及元数据机制。</li>
<li id="s2"><a href="https://www.omg.org/spec/PSUM/1.0/PDF">OMG，PSUM 1.0</a>。不确定性、证据、测量及符合性要求。</li>
<li id="s3"><a href="https://arxiv.org/html/2602.21641v1">Zhang 等，Uncertainty Modeling for SysML v2</a>；<a href="https://github.com/WSE-Lab/PSUM-SysMLv2">配套模型仓库</a>。七个案例及 115 个标注元素。</li>
<li id="s4"><a href="https://researchportal.uc3m.es/display/act577497">Cibrián 等，2025，工业场景的 SysML v2 Agent 生成</a>。</li>
<li id="s5"><a href="https://arxiv.org/abs/2607.14162">LaVoie 等，2026，检查器驱动的 SysML v2 生成与修复</a>。</li>
<li id="s6"><a href="https://arxiv.org/abs/2506.21608">Bouamra 等，2025，SysTemp 多 Agent 模板方法</a>。</li>
<li id="s7"><a href="https://arxiv.org/abs/2508.03215">SysMBench 论文</a>；<a href="https://github.com/cmuchancel/NL-to-SysMLv2-via-Conformance-Driven-Refinement">生成轨迹仓库</a>。属于普通 SysML v2 生成任务。</li>
<li id="s8"><a href="https://github.com/cra-ros-pkg/robot_localization">robot_localization</a>。已检查 EKF 源码、文档、配置及测试；候选输入仍需逐链标注。</li>
<li id="s9"><a href="https://github.com/eclipse-paho/paho.mqtt.python">Eclipse Paho MQTT Python</a>。README 描述会话、重连与消息交付限制；作为候选，待核对代码和测试。</li>
<li id="s10"><a href="https://github.com/PTBresearch/PyDynamic">PyDynamic</a>。已检查 FIR 不确定度传播源码、示例及测试。</li>
<li id="s11"><a href="https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf">PX4 EKF 文档</a>；<a href="https://github.com/PX4/PX4-Autopilot">PX4 仓库</a>。仅做候选筛查。</li>
</ol><p class="foot">案例选择和样本数量是研究计划；方法效果、跨领域表现与模型工具验收需由后续实验确认。</p></details>
</main>'''
s = s[:start] + body + s[end:]
p.write_text(s)
