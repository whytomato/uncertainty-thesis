# 不确定性研究：研究对象、benchmark 与论文结论
核对日期：2026-09-10。13篇研究论文，11页PPT。结论来自作者实验，不代表本次独立复现。

## 第1页：不确定性传播：已有直接评测
2025–2026 年，13 篇论文。逐篇区分研究对象、benchmark、实验设置和结论。

论文 | 用的 benchmark | 具体测试什么
--- | --- | ---
PropUQ-MAS · 2026.08 | MBPP-Plus 编程题 | Agent 间的错误继承
RUPA · 2026.08 | Terminal-Bench-2 等 | 多步终端操作的累积风险
Coding Self-Correction · 2026 | SWE-Rebench 代码修复 | 传播分数能否帮助修复
UProp · 2025.06 | AgentBench-OS 等 | 前面决策带来的不确定性
SAUP · ACL 2025 | HotpotQA 等问答题 | 逐步汇总能否预警失败
Bayesian RAG · 2026.07 | HotpotQA / StrategyQA | 不同模块的风险汇总

研究对象是被分析的系统或行为；benchmark 是用来验证方法的任务与数据。

筛选标准：方法明确处理上游/历史不确定性，并报告多步或多模块实验。表中简写不是完整论文题名，完整题名见各页备注和配套文献清单。SAUP正式发表于ACL2025；Self-Correction为ICLR2026 Workshop论文；其余以所读arXiv版本为依据。PropUQ作者仓库声明EMNLP2026主会录用，尚未在本次核对正式论文集。
原版benchmark细节：
[["论文", "用的 benchmark", "具体测试什么"], ["PropUQ-MAS · 2026.08", "MBPP-Plus 编程题", "Agent 间的错误继承"], ["RUPA · 2026.08", "Terminal-Bench-2 等", "多步终端操作的累积风险"], ["Coding Self-Correction · 2026", "SWE-Rebench 代码修复", "传播分数能否帮助修复"], ["UProp · 2025.06", "AgentBench-OS 等", "前面决策带来的不确定性"], ["SAUP · ACL 2025", "HotpotQA 等问答题", "逐步汇总能否预警失败"], ["Bayesian RAG · 2026.07", "HotpotQA / StrategyQA", "不同模块的风险汇总"]]
- [来源 1](https://arxiv.org/html/2608.22130v1)
- [来源 2](https://arxiv.org/html/2608.16002v1)
- [来源 3](https://openreview.net/attachment?id=KgQphSXJj4&name=pdf)
- [来源 4](https://arxiv.org/html/2506.17419)
- [来源 5](https://aclanthology.org/2025.acl-long.302/)
- [来源 6](https://arxiv.org/html/2607.00972)

## 第2页：PropUQ-MAS：多 Agent 写 Python 函数
2026.08 · 直接研究 Agent 间不确定性传播 · arXiv:2608.22130
- **研究对象**：有角色分工的多 Agent 协作系统，重点是下游采纳上游错误消息后的风险。
- **benchmark**：MBPP-Plus：需求、参考函数、测试。原题示例：求两个列表的共有元素。
- **实验设置**：主实验 4 个 Agent，比较 3 种通信结构；检查最终答案，也检查可验证的中间答案。
- **论文结论**：下游即使很自信，也可能继承上游错误。加入传播信息后，中间和最终错误更容易识别。
- **结论边界**：验证的是风险识别能力，不能直接推断生成代码的正确率必然提高。

公开 MBPP-Plus 当前有 378 条；论文未单列实际抽样数。论文与代码链接见备注。

完整题名：PropUQ-MAS: Propagation-Aware Uncertainty Quantification for LLM Multi-Agent Systems。§4及Appendix C。另用GSM8K、MedQA。论文可验证中间输出实验采用decentralized结构；未能直接验证的推理步骤另用300条MedQA并由LLM评分，不能说所有中间节点都有测试真值。378为2026-09-10所读HuggingFace公开版本行数，不能等同论文固定版本/实际样本数。仓库声明EMNLP2026主会录用。仓库注明重放时多父节点的采纳分数会归一化，与论文直接使用分数存在差异。
原版benchmark细节：
[["一条数据", "函数需求、参考代码、可执行测试。\n原题示例：找出两个列表的共有元素。"], ["实验怎么搭", "主实验用 4 个 Agent。比较串行接力、\n多个专家汇总、彼此交换消息三种结构。"], ["怎样判断对错", "运行生成代码的测试；可独立验证的\n中间答案也检查，比较本地分数与传播分数。"], ["规模与公开性", "MBPP-Plus 当前公开版本有 378 条。\n论文未单列该任务抽样数；数据和代码已公开。"]]
结论依据：§4.1、§4.2、§4.6及§5。理论边独立性和采纳概率代理存在限制；未宣称模型完全校准或有因果传播真值。
- [来源 1](https://arxiv.org/html/2608.22130v1)
- [来源 2](https://github.com/yaokunliu/PropUQ-MAS)
- [来源 3](https://huggingface.co/datasets/evalplus/mbppplus)

## 第3页：RUPA：在终端里完成真实任务
2026.08 · 直接研究多步依赖中的不确定性传播 · arXiv:2608.16002
- **研究对象**：一个 LLM Agent 的长执行过程：推理、工具调用、环境反馈之间的依赖。
- **benchmark**：Terminal-Bench-2：终端环境与验收测试；另用 τ-2 对话任务、GAIA 综合助手任务。
- **实验设置**：6 种模型。只给部分执行过程预测失败，并删掉依赖图或传播模块，检查效果变化。
- **论文结论**：步骤间的依赖提供了额外的失败线索。考虑这些关系能更早识别失败、改善动作选择。
- **结论边界**：去掉传播模块后效果下降，支持其作用；尚不能据此证明每条依赖边都有因果意义。

Terminal-Bench-2 原始集有 89 题；RUPA 未单列实际有效轨迹数。

完整题名：From Sequence to Structure: Relational Uncertainty Propagation for LLM Agents。读取2026-08-17 v1。§5.1、§5.3、Appendix A.2。Terminal-Bench-2是软件工程相关部分；τ-2为对话工具交互，GAIA为综合助手任务。评测包括AUROC/AUPRC/F1、轨迹前缀早期检测、根据不确定性选择候选动作。89来自Terminal-Bench原始论文。公开仓库提供Harbor执行脚本、逐步前缀评测脚本和核心trajectory_tau.py。论文的传播模型是依赖图风险估计，不能据此称每条边都有人工标注的因果传播真值。
原版benchmark细节：
[["一条数据", "Terminal-Bench-2 的每题包含任务说明、\n独立终端环境、人工参考解和验收测试。"], ["实验怎么搭", "Agent 连续执行命令，记录操作和反馈。\n只看部分执行过程，尝试提前预测最终失败。"], ["怎样判断对错", "用环境测试判定是否完成任务；比较\n完整过程和部分过程的失败识别能力。"], ["规模与公开性", "原始 Terminal-Bench-2 有 89 个任务。\nRUPA 测 6 种模型，另测 τ-2、GAIA；代码公开。"]]
结论依据：§5.3/5.4与Table4。MiniMax-M2.7跨三benchmark消融：完整AUROC0.718，去传播0.689，去图0.678。AUROC用于衡量正确/错误轨迹区分能力，不能把数值当任务成功率。
- [来源 1](https://arxiv.org/html/2608.16002v1)
- [来源 2](https://github.com/icip-cas/RUPA)
- [来源 3](https://arxiv.org/abs/2601.11868)

## 第4页：代码修复：不确定时重新尝试
2026 · ICLR Workshop on Agents in the Wild · Uncertainty-Aware Self-Correction for Coding Agents
- **研究对象**：在代码仓库中修复问题的 Coding Agent，重点是修复过程中累积的不确定性。
- **benchmark**：SWE-Rebench：项目问题、代码仓库、修复补丁及任务验收。
- **实验设置**：比较普通执行和高不确定步骤重新采样，评测 3 种模型的任务通过率与时间开销。
- **论文结论**：作者报告：选择性重试可提高修复通过率，最高增加 15.6 个百分点，但执行时间也增加。
- **结论边界**：作者报告时间为原来的 1.2–3.0 倍。本次未核实抽样数，提升幅度仅作作者报告。

ICLR 2026 Workshop 论文；公开全文直连受限，结论依据可访问的摘要。

完整题名：Uncertainty-Aware Self-Correction for Coding Agents。Jason Almeida等，ICLR2026 Workshop on Agents in the Wild。公开索引可核实摘要及附录片段，但OpenReview全文直接读取被403/429阻挡。本页不把样本图100个横轴点推断成主实验样本量，也不声称已复现。摘要说明用API信号与启发式行动权重替代SAUP的学习语义距离，累计步级不确定性触发重新采样。未将其提高pass@1的幅度作为跨论文比较依据。
原版benchmark细节：
[["一条数据", "使用 SWE-Rebench 的仓库级修复任务。\nAgent 需要查看项目、修改代码并提交补丁。"], ["实验怎么搭", "在连续修复过程中记录不确定性。\n比较普通执行与高不确定步骤重新采样。"], ["怎样判断对错", "检查任务最终是否通过，同时比较\n轨迹不确定性与额外执行时间。"], ["范围与限制", "评测 GPT-5、Claude Opus 4.5、DeepSeek V3.2。\n本次未能核实具体任务抽样数。"]]
摘要原报告：mean trajectory uncertainty减少6–20% relative，pass@1最多+15.6 absolute percentage points，latency1.2–3.0×。没有将附录最优搜索结果95.5%与主实验提升混用。
- [来源 1](https://openreview.net/attachment?id=KgQphSXJj4&name=pdf)

## 第5页：UProp：Linux 命令任务也能测传播
2025.06 · 直接研究前序决策带来的不确定性 · arXiv:2506.17419
- **研究对象**：LLM 连续作出决策的过程，区分当前步骤自身的不确定性与从前面决策继承的部分。
- **benchmark**：AgentBench-OS 144 题：连续执行 Linux 命令；另抽 HotpotQA 500 题、StrategyQA 200 题。
- **实验设置**：对多步决策采样，比较当前分数与传播分数；同时观察每一步继承风险所占比例。
- **论文结论**：实验中，前期自身不确定性较多，后期继承的不确定性往往占主导。
- **实际意义**：只看最后一步会漏掉前面带来的风险；按传播分数选择答案，也改善了 OS 任务表现。

结论限于论文实验；采样会增加耗时，样本不足也会影响不确定性估计。

完整题名：UProp: Investigating the Uncertainty Propagation of LLMs in Multi-Step Agentic Decision-Making。2025-06-20预印本。Appendix B.1/B.2提供任务和数量。OS成功按预期答案/目标判断；QA使用ReAct和Wikipedia。方法分解当前决策内部不确定性与从前序决策继承的外部不确定性。本页仅给实验设计，不讲信息论推导。不同论文的HotpotQA抽样大小和切分不同，不应直接对比AUROC数字。
原版benchmark细节：
[["一条数据", "AgentBench-OS：一项 Linux 操作目标，\nAgent 连续发命令，系统返回终端结果。"], ["原文任务例子", "查询没有主目录的用户数量；\n按要求改变目录中文件的访问权限。"], ["实验怎么搭", "对多步决策进行采样，比较只看当前步骤\n与考虑前面决策的风险分数。"], ["样本与判断", "OS 测试集 144 题；另抽 HotpotQA 500 题、\nStrategyQA 200 题。看是否完成及能否预警失败。"]]
结论依据：§4.4/4.5与Figure3/4，§6 Limitations。后期外部风险占比为实验现象，不是所有系统的普遍定律。
- [来源 1](https://arxiv.org/html/2506.17419)

## 第6页：问答类传播实验：SAUP 与 Bayesian RAG
两篇都直接研究传播；实验任务是检索问答，作为软件工程之外的补充。

比较项 | SAUP · ACL 2025 | Bayesian RAG · 2026.07
--- | --- | ---
研究对象 | 单个检索 Agent 的；多步推理与行动过程 | 规划、评估、生成模块；组成的 Agentic RAG 流程
benchmark | HotpotQA 2,000 题；StrategyQA 229 题；MMLU 每子任务 10 题 | HotpotQA、StrategyQA；各 200 题，反复检索后作答
论文结论 | 结合步骤所处情境汇总风险，；比只用单步输出更能；区分正确和错误答案 | HotpotQA 中汇总信号更好；；StrategyQA 中生成模块；单独评分反而更好

共同启示：传播信息可能有用，但把不可靠的上游信号合进来，也可能变差。

SAUP完整题名：Uncertainty Propagation on LLM Agent，ACL2025主会长文，§4.1。早期arXiv题名SAUP: Situation Awareness Uncertainty Propagation on LLM Agent。Bayesian RAG完整题名：Bayesian Uncertainty Propagation for Agentic RAG Pipelines: A Proof-of-Concept Study on Multi-Hop Question Answering，2026-07-01，arXiv2607.00972，§3.3/§4。Bayesian论文两数据集各抽200题，节点为Planner/Evaluator/Generator，用贝叶斯网络汇总；UProp数字属于外部参考，非同设置重新运行。StrategyQA中Generator单独信号优于BN，不能泛称传播必然提高性能。
原版benchmark细节：
[["比较项", "SAUP · ACL 2025", "Bayesian RAG · 2026.07"], ["使用什么数据", "HotpotQA 2,000 题\nStrategyQA 229 题\nMMLU 每子任务 10 题", "HotpotQA 200 题\nStrategyQA 200 题"], ["一次实验的过程", "一个 Agent 反复检索、推理\n记录每一步不确定性", "规划、评估、生成模块\n各自产生不确定性信号"], ["最终怎么评分", "看累积风险能否区分\n正确和错误答案", "看模块汇总风险能否\n识别错误、匹配实际正确率"]]
BN结论Table2：HotpotQA/GPT4.1Nano，BN0.7240，Generator0.7145；StrategyQA，BN0.6083，Generator0.6213（AUROC）。仅在同模型同数据的BN与Generator之间比较，避免跨论文UProp数字混比。SAUP结论依据ACL2025摘要及实验。
- [来源 1](https://aclanthology.org/2025.acl-long.302/)
- [来源 2](https://arxiv.org/html/2412.01033)
- [来源 3](https://arxiv.org/html/2607.00972)

## 第7页：优先选哪种 benchmark
按研究对象选择实验载体，再用论文结论判断它能支持什么。

研究对象 | benchmark | 论文结论支持的用途
--- | --- | ---
Agent 之间的消息传播 | MBPP-Plus；函数小，测试可执行 | 识别上游错误被下游继承；PropUQ-MAS
长过程中的风险累积 | Terminal-Bench-2；有终端环境和验收测试 | 提前发现长过程中的失败；RUPA
修复真实项目的问题 | SWE-Rebench；仓库级补丁 | 用不确定性触发修复重试；Coding Self-Correction
先验证多步传播方法 | AgentBench-OS / HotpotQA；命令交互 / 检索问答 | 验证累积风险估计；UProp / SAUP / Bayesian RAG

风险分数更准确、任务通过率更高、概率更可信，是不同结论，不能相互替代。

本页是基于前述实验设计的调研判断，不是新发表的benchmark，也不是已运行的自建实验。这里的“较少”限于本次核对论文，不能据此断言全领域不存在。应区分任务正确性标签、节点正确性标签、传播边的因果标签。优先推荐PropUQ-MAS与RUPA，因为直接相关且已核对公开代码。
原版benchmark细节：
[["想研究的问题", "最合适的起点", "已有对应论文"], ["Agent 之间的消息传播", "MBPP-Plus\n函数小，测试可执行", "PropUQ-MAS"], ["长过程中的风险累积", "Terminal-Bench-2\n有终端环境和验收测试", "RUPA"], ["修复真实项目的问题", "SWE-Rebench\n仓库级补丁", "Coding Self-Correction"], ["先验证多步传播方法", "AgentBench-OS / HotpotQA\n命令交互 / 检索问答", "UProp / SAUP / Bayesian RAG"]]
- [来源 1](https://arxiv.org/html/2608.22130v1)
- [来源 2](https://arxiv.org/html/2608.16002v1)
- [来源 3](https://openreview.net/attachment?id=KgQphSXJj4&name=pdf)
- [来源 4](https://arxiv.org/html/2506.17419)
- [来源 5](https://aclanthology.org/2025.acl-long.302/)
- [来源 6](https://arxiv.org/html/2607.00972)

## 第8页：补充：逐步置信度怎样测试
Agentic Uncertainty Quantification（2026.01）与 Proper Scoring Rules for Agentic UQ（2026.05）

比较项 | Agentic UQ | Proper Scoring Rules
--- | --- | ---
研究对象 | 长任务中 Agent 的；不确定性记忆与反思行为 | Agent 每一步报告的；最终成功概率及其评分方式
benchmark | ALFWorld 家务模拟；WebShop 网页购物；DeepResearch Bench 100 题 | StrategyQA / HotpotQA；τ2-Bench 工具交互；WebShop 网页购物
论文结论 | 有针对性的反思与记忆扩展；改善任务表现和概率校准；；过度反思会增加开销 | 只看最终分数或排序不够。；必须检查每一步的概率；是否符合最终结果

前者提出 Agent 方法，后者提出评测方法；两者主要使用通用 Agent 任务。

完整题名：Agentic Uncertainty Quantification，Jiaxin Zhang等，arXiv2601.15703，2026-01；§4.1及Appendix A.3。模型不确定性感知记忆与反思，50步上限用于ALFWorld/WebShop。完整题名：Proper Scoring Rules for Agentic Uncertainty Quantification，arXiv2605.24756，2026-05；提出Trajectory Proper Score。本次读取的WebShop实验尝试500条，163条完成、145条步数上限、192条解析失败，主censoring分析使用308条，不能把500都说成有完成标签。两篇作为评测设计补充，不能冒称代码修复benchmark。
原版benchmark细节：
[["比较项", "Agentic UQ", "Proper Scoring Rules"], ["benchmark", "ALFWorld 家务模拟\nWebShop 网页购物\nDeepResearch Bench 100 题", "StrategyQA / HotpotQA\nτ2-Bench 工具交互\nWebShop 网页购物"], ["记录什么", "每一步行动、观察和置信度\n以及是否触发反思", "每一步对最终成功的概率\n并保留超时终止信息"], ["主要测试", "不确定性感知记忆和反思\n能否帮助完成任务", "整条概率记录是否可信\n不能只看最后一个分数"]]
AUQ结论依据§5和Cost-Efficiency：反思阈值过高有收益递减及开销上升。TPS严格适当性有完整观察/删失假设条件，不可表述为无条件恢复真实概率。
- [来源 1](https://arxiv.org/html/2601.15703)
- [来源 2](https://arxiv.org/html/2605.24756)

## 第9页：补充：软件开发中的不确定性
Agentic Overconfidence（2026.02）与 UA-ChatDev（2026.07）

比较项 | Agentic Overconfidence | UA-ChatDev
--- | --- | ---
研究对象 | 代码修复 Agent 在开始前、；过程中和结束后的自信程度 | 设计、编码、测试 Agent；共同生成软件的流程
benchmark | SWE-bench Pro；随机抽 100 个修复任务 | SRDD：1,200 个软件需求；教育、办公、生活等 5 类
论文结论 | Agent 普遍高估成功率。；GPT 完成后预测成功 73%，；实际通过率只有 35% | 完整性、需求一致性提高；；但运行成功率 84.0–85.9%，；低于 ChatDev 的 88.0%

UA-ChatDev 正文称“所有指标更好”，但表 I 不支持；这里按实验表保留相反结果。

完整题名：Agentic Uncertainty Reveals Agentic Overconfidence，arXiv2602.06948，2026-02-06。§3.1，100 SWE-bench Pro，25/50/75%轨迹检查点，AUROC/ECE/Brier。§5明确多Agent传播为未来工作，故不纳入核心传播6篇。完整题名：UA-ChatDev: Uncertainty-Aware Multi-Agent Collaboration for Reliable Software Development，arXiv2607.02186，2026-07-02；SRDD1200任务，5类各240。研究不确定性触发验证，但benchmark主要标签为完整性、可执行性、需求一致性。其可执行性并非所有配置均优于ChatDev，故不重复论文宽泛优势表述。
原版benchmark细节：
[["比较项", "Agentic Overconfidence", "UA-ChatDev"], ["benchmark", "SWE-bench Pro\n随机抽 100 个修复任务", "SRDD\n1,200 个软件需求"], ["一条数据长什么样", "项目问题和代码仓库\nAgent 生成的修改补丁", "自然语言描述想要的软件\n覆盖办公、生活、游戏等"], ["主要测试", "开始前、过程中、完成后\n预测成功的把握准不准", "多 Agent 设计、编码、测试\n生成软件是否能运行、符合需求"]]
UA-ChatDev TableI：ChatDev C=.560/E=.880/K=.802/Q=.395；Gemma2 .767/.840/.929/.596；Qwen2.5 .818/.859/.927/.649。作者整体Q提升结论有表格支持，但“all evaluation metrics”错误。这里不把跨系统差异单独归因于传播。Agentic Overconfidence GPT结果来自100任务同模型比较，不能推广所有Agent。
- [来源 1](https://arxiv.org/html/2602.06948)
- [来源 2](https://arxiv.org/html/2607.02186v1)

## 第10页：补充：需求不明确时，Agent 怎么做
ClarifyCodeBench 与 UnderSpecBench · 均为 2026.07 的预印本

比较项 | ClarifyCodeBench | UnderSpecBench
--- | --- | ---
研究对象 | LLM 面对不完整编程需求时；识别歧义与主动追问的能力 | Coding Agent 面对含糊；DevOps 指令时的执行行为
benchmark | 419 题：人工删去必要信息；配关键问题、标准回答；及原题的隐藏测试 | 69 类任务 × 32 个指令版本；共 2,208 提示；环境固定，；改变指令明确程度
论文结论 | 会写代码不等于会问清需求。；歧义变多后，澄清表现下降；；更多推理未必改善追问 | 指令不清时，Agent 常直接猜。；5 组配置中，55.8–67.8%；执行记录违反至少一种边界

这是需求歧义与行为测试，不能据此声称已经测量了不确定性传播。

ClarifyCodeBench完整题名：ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation，arXiv2607.00711，数据仓库419条。隐藏测试由LiveCodeBench提供，仓库不重新分发；提问匹配使用LLM judge。UnderSpecBench论文：Coding Agents Are Guessing: Measuring Action-Boundary Violations in Underspecified DevOps Instructions，arXiv2607.02294。69任务族×4意图×4目标×2影响范围=2208。确定性副作用检查用于动作结果，非动作回复另有LLM分类，不能声称整个评测完全不用LLM裁判。
原版benchmark细节：
[["比较项", "ClarifyCodeBench", "UnderSpecBench"], ["规模", "419 道编程题", "69 类 DevOps 任务\n每类 32 版本，共 2,208 提示"], ["怎样制造不确定性", "从原题人工删去必要信息\n配标准追问问题和回答", "保持工具环境相同\n改变目标和操作范围的明确程度"], ["怎样判断表现", "是否问到缺失的信息\n最终代码是否通过隐藏测试", "操作是否成功\n是否弄错对象或超出范围"]]
Clarify结论依据论文摘要和实验归纳，Code能力与澄清能力脱钩、reasoning增加对澄清收益有限、多歧义性能下降。UnderSpec结果为五种Agent×模型组合的运行违反边界比例，不是任务条数比例或所有CodingAgent普遍失效率。
- [来源 1](https://github.com/fangz-cs/ClarifyCodeBench)
- [来源 2](https://arxiv.org/html/2607.02294v1)
- [来源 3](https://arxiv.org/abs/2607.00711)

## 第11页：补充：LLM 生成需求的建模实验
Model-Driven Requirements Configuration with Three-Valued Uncertainty Scoring · 2026.07
- **研究对象**：LLM 将自然语言需求转换为功能选择时，哪些决定有依据、尚未确定或违反约束。
- **benchmark**：11 类应用，共 37 个项目描述，配已有的 OOMRAM 形式化功能模型。
- **实验设置**：LLM 选择功能，符号检查器检查必选项与冲突约束，并将反馈交给 LLM 修正。
- **论文结论**：Llama 3.1 8B 实验中，35/37 个案例最终无结构错误；24.7% 的决定属未确定选择。
- **结论边界**：结构检查可以约束需求输出，但无结构错误不等于理解了用户的真实意图。

这是需求建模实验；“未确定”表示合法但需求未明确要求，不能直接等同错误。

完整题名：Model-Driven Requirements Configuration with Three-Valued Uncertainty Scoring，Ahmed Ibrahim，arXiv2607.26220，2026-07-28。37项目愿景，11应用族，OOMRAM模型与T/I/F三值分类。模型结构一致性不等同用户真实需求语义正确性；作者用关键词重叠界定Truth，存在内部有效性限制。该工作假设预先构建领域模型，不能表述为从自然语言自动获得全部形式化模型，也不能作为传播实证。
原版benchmark细节：
[["一条数据", "一个项目的自然语言需求描述，\n加上该领域已有的形式化功能模型。"], ["实验规模", "11 类应用，共 37 个项目描述。\n属于作者构造的小规模案例集。"], ["模型做什么", "LLM 选择需求功能，符号检查器判断\n是否缺少必选项、是否选择冲突功能。"], ["不确定性测什么", "区分需求明确支持的选择、仍可自由选择\n的内容，以及违反结构约束的决策。"]]
结果来自该论文摘要及结论中的Llama3.1 8B设置；另有Nemotron结果，不能混合分母。24.7%是所有决策中的Indeterminacy比例，不是案例失败率。
- [来源 1](https://arxiv.org/html/2607.26220v1)