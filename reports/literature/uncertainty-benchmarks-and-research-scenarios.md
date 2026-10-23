# 不确定性测试、建模与传播：文献及非医疗研究场景
本文件对应16页PPT。1–8页为核心比较，9–12页为拟研究场景，13–16页为补充文献。场景扩展尚未实现或实测。

## 1. 你的两篇论文与 Agent 研究的关系
核心文献比较见 1–8 页；非医疗研究场景见 9–12 页；其余文献见 13–16 页。
论文方向 | 研究对象 | 实验回答的问题
PSUM-SysML v2；你的建模论文 | 系统模型中的不确定性；及来源、影响和关系 | 这些信息能否被表达、；追踪和分析？
UncerTest；你的测试论文 | 不确定环境下的；CPS 行为与测试用例 | 怎样生成更有效、；数量更少的测试？
PropUQ / RUPA 等；新调研的 Agent 论文 | Agent 消息、工具反馈；和多步执行过程 | 考虑历史和依赖关系后，；能否更准地发现失败？
共同主题是不确定性；研究目标和验收标准不同，不能只比较一个“准确率”。

新调研共13篇，其中6篇核心文献明确涉及历史或模块间不确定性传播。未核实新论文直接采用PSUM或UncerTest；此处是研究问题层面的比较，不表示已有方法集成。

来源：
/Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf
/Users/whytomato/Desktop/论文/uncertest_jss_full.pdf
https://arxiv.org/html/2608.22130v1
https://arxiv.org/html/2608.16002v1
https://openreview.net/attachment?id=KgQphSXJj4&name=pdf
https://arxiv.org/html/2506.17419
https://aclanthology.org/2025.acl-long.302/
https://arxiv.org/html/2607.00972

## 2. 你的两篇论文：benchmark 与结论
前者用系统模型检验表达能力；后者让测试在不确定条件下运行。
比较项 | PSUM-SysML v2 | UncerTest
benchmark | 7 个案例：1 个构造案例；加 6 个公开 SysML 模型 | GeoSports + 自动化仓库；共 5 个用例；仓库设备含仿真
怎样评测 | 检查完整性、表达能力；以及案例适用性 | 触发不确定环境，比较生成；与缩减策略发现行为的能力
论文结论 | 支持显式表达与追踪；；案例支持其建模适用性 | 所提策略能发现更多；不确定行为并缩减测试
PSUM 讨论传播分析，但未用这些案例验证数值传播预测；UncerTest 使用 UncerTum 模型。

原文题名：Integrating PSUM-Based Uncertainty Modeling into SysML v2；Uncertainty-wise Test Case Generation and Minimization for Cyber-Physical Systems。PSUM共7案例，评价completeness/expressiveness/applicability。UncerTest中GeoSports1用例、Automated Warehouse4用例。仓库由真实软件与设备模拟器/仿真器组成，不等同全套实物实验。UncerTest使用UncerTum的Belief Test Ready Models，不是PSUM-SysML v2。其结论不是对所有CPS的普遍保证。

来源：
/Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf
/Users/whytomato/Desktop/论文/uncertest_jss_full.pdf

## 3. PropUQ-MAS：多 Agent 写 Python 函数
2026.08 · 直接研究 Agent 间不确定性传播 · arXiv:2608.22130
研究对象 | 有角色分工的多 Agent 协作系统，；重点是下游采纳上游错误消息后的风险。
benchmark | MBPP-Plus：需求、参考函数、测试。；原题示例：求两个列表的共有元素。
实验设置 | 主实验 4 个 Agent，比较 3 种通信结构；；检查最终答案，也检查可验证的中间答案。
论文结论 | 下游即使很自信，也可能继承上游错误。；加入传播信息后，中间和最终错误更容易识别。
结论边界 | 验证的是风险识别能力，不能直接推断；生成代码的正确率必然提高。
公开 MBPP-Plus 当前有 378 条；论文未单列实际抽样数。论文与代码链接见备注。

完整题名：PropUQ-MAS: Propagation-Aware Uncertainty Quantification for LLM Multi-Agent Systems。§4及Appendix C。另用GSM8K、MedQA。论文可验证中间输出实验采用decentralized结构；未能直接验证的推理步骤另用300条MedQA并由LLM评分，不能说所有中间节点都有测试真值。378为2026-09-10所读HuggingFace公开版本行数，不能等同论文固定版本/实际样本数。仓库声明EMNLP2026主会录用。仓库注明重放时多父节点的采纳分数会归一化，与论文直接使用分数存在差异。
原版benchmark细节：
[["一条数据", "函数需求、参考代码、可执行测试。\n原题示例：找出两个列表的共有元素。"], ["实验怎么搭", "主实验用 4 个 Agent。比较串行接力、\n多个专家汇总、彼此交换消息三种结构。"], ["怎样判断对错", "运行生成代码的测试；可独立验证的\n中间答案也检查，比较本地分数与传播分数。"], ["规模与公开性", "MBPP-Plus 当前公开版本有 378 条。\n论文未单列该任务抽样数；数据和代码已公开。"]]
结论依据：§4.1、§4.2、§4.6及§5。理论边独立性和采纳概率代理存在限制；未宣称模型完全校准或有因果传播真值。

来源：
https://arxiv.org/html/2608.22130v1
https://github.com/yaokunliu/PropUQ-MAS
https://huggingface.co/datasets/evalplus/mbppplus

## 4. RUPA：在终端里完成真实任务
2026.08 · 直接研究多步依赖中的不确定性传播 · arXiv:2608.16002
研究对象 | 一个 LLM Agent 的长执行过程：；推理、工具调用、环境反馈之间的依赖。
benchmark | Terminal-Bench-2：终端环境与验收测试；；另用 τ-2 对话任务、GAIA 综合助手任务。
实验设置 | 6 种模型。只给部分执行过程预测失败，；并删掉依赖图或传播模块，检查效果变化。
论文结论 | 步骤间的依赖提供了额外的失败线索。；考虑这些关系能更早识别失败、改善动作选择。
结论边界 | 去掉传播模块后效果下降，支持其作用；；尚不能据此证明每条依赖边都有因果意义。
Terminal-Bench-2 原始集有 89 题；RUPA 未单列实际有效轨迹数。

完整题名：From Sequence to Structure: Relational Uncertainty Propagation for LLM Agents。读取2026-08-17 v1。§5.1、§5.3、Appendix A.2。Terminal-Bench-2是软件工程相关部分；τ-2为对话工具交互，GAIA为综合助手任务。评测包括AUROC/AUPRC/F1、轨迹前缀早期检测、根据不确定性选择候选动作。89来自Terminal-Bench原始论文。公开仓库提供Harbor执行脚本、逐步前缀评测脚本和核心trajectory_tau.py。论文的传播模型是依赖图风险估计，不能据此称每条边都有人工标注的因果传播真值。
原版benchmark细节：
[["一条数据", "Terminal-Bench-2 的每题包含任务说明、\n独立终端环境、人工参考解和验收测试。"], ["实验怎么搭", "Agent 连续执行命令，记录操作和反馈。\n只看部分执行过程，尝试提前预测最终失败。"], ["怎样判断对错", "用环境测试判定是否完成任务；比较\n完整过程和部分过程的失败识别能力。"], ["规模与公开性", "原始 Terminal-Bench-2 有 89 个任务。\nRUPA 测 6 种模型，另测 τ-2、GAIA；代码公开。"]]
结论依据：§5.3/5.4与Table4。MiniMax-M2.7跨三benchmark消融：完整AUROC0.718，去传播0.689，去图0.678。AUROC用于衡量正确/错误轨迹区分能力，不能把数值当任务成功率。

来源：
https://arxiv.org/html/2608.16002v1
https://github.com/icip-cas/RUPA
https://arxiv.org/abs/2601.11868

## 5. 代码修复：不确定时重新尝试
2026 · ICLR Workshop on Agents in the Wild · Uncertainty-Aware Self-Correction for Coding Agents
研究对象 | 在代码仓库中修复问题的 Coding Agent，；重点是修复过程中累积的不确定性。
benchmark | SWE-Rebench：项目问题、代码仓库、；修复补丁及任务验收。
实验设置 | 比较普通执行和高不确定步骤重新采样，；评测 3 种模型的任务通过率与时间开销。
论文结论 | 作者报告：选择性重试可提高修复通过率，；最高增加 15.6 个百分点，但执行时间也增加。
结论边界 | 作者报告时间为原来的 1.2–3.0 倍。；本次未核实抽样数，提升幅度仅作作者报告。
ICLR 2026 Workshop 论文；公开全文直连受限，结论依据可访问的摘要。

完整题名：Uncertainty-Aware Self-Correction for Coding Agents。Jason Almeida等，ICLR2026 Workshop on Agents in the Wild。公开索引可核实摘要及附录片段，但OpenReview全文直接读取被403/429阻挡。本页不把样本图100个横轴点推断成主实验样本量，也不声称已复现。摘要说明用API信号与启发式行动权重替代SAUP的学习语义距离，累计步级不确定性触发重新采样。未将其提高pass@1的幅度作为跨论文比较依据。
原版benchmark细节：
[["一条数据", "使用 SWE-Rebench 的仓库级修复任务。\nAgent 需要查看项目、修改代码并提交补丁。"], ["实验怎么搭", "在连续修复过程中记录不确定性。\n比较普通执行与高不确定步骤重新采样。"], ["怎样判断对错", "检查任务最终是否通过，同时比较\n轨迹不确定性与额外执行时间。"], ["范围与限制", "评测 GPT-5、Claude Opus 4.5、DeepSeek V3.2。\n本次未能核实具体任务抽样数。"]]
摘要原报告：mean trajectory uncertainty减少6–20% relative，pass@1最多+15.6 absolute percentage points，latency1.2–3.0×。没有将附录最优搜索结果95.5%与主实验提升混用。

来源：
https://openreview.net/attachment?id=KgQphSXJj4&name=pdf

## 6. UProp：Linux 命令任务也能测传播
2025.06 · 直接研究前序决策带来的不确定性 · arXiv:2506.17419
研究对象 | LLM 连续作出决策的过程，区分当前步骤；自身的不确定性与从前面决策继承的部分。
benchmark | AgentBench-OS 144 题：连续执行 Linux 命令；；另抽 HotpotQA 500 题、StrategyQA 200 题。
实验设置 | 对多步决策采样，比较当前分数与传播分数；；同时观察每一步继承风险所占比例。
论文结论 | 实验中，前期自身不确定性较多，；后期继承的不确定性往往占主导。
实际意义 | 只看最后一步会漏掉前面带来的风险；；按传播分数选择答案，也改善了 OS 任务表现。
结论限于论文实验；采样会增加耗时，样本不足也会影响不确定性估计。

完整题名：UProp: Investigating the Uncertainty Propagation of LLMs in Multi-Step Agentic Decision-Making。2025-06-20预印本。Appendix B.1/B.2提供任务和数量。OS成功按预期答案/目标判断；QA使用ReAct和Wikipedia。方法分解当前决策内部不确定性与从前序决策继承的外部不确定性。本页仅给实验设计，不讲信息论推导。不同论文的HotpotQA抽样大小和切分不同，不应直接对比AUROC数字。
原版benchmark细节：
[["一条数据", "AgentBench-OS：一项 Linux 操作目标，\nAgent 连续发命令，系统返回终端结果。"], ["原文任务例子", "查询没有主目录的用户数量；\n按要求改变目录中文件的访问权限。"], ["实验怎么搭", "对多步决策进行采样，比较只看当前步骤\n与考虑前面决策的风险分数。"], ["样本与判断", "OS 测试集 144 题；另抽 HotpotQA 500 题、\nStrategyQA 200 题。看是否完成及能否预警失败。"]]
结论依据：§4.4/4.5与Figure3/4，§6 Limitations。后期外部风险占比为实验现象，不是所有系统的普遍定律。

来源：
https://arxiv.org/html/2506.17419

## 7. 问答类传播实验：SAUP 与 Bayesian RAG
两篇都直接研究传播；实验任务是检索问答，作为软件工程之外的补充。
比较项 | SAUP · ACL 2025 | Bayesian RAG · 2026.07
研究对象 | 单个检索 Agent 的；多步推理与行动过程 | 规划、评估、生成模块；组成的 Agentic RAG 流程
benchmark | HotpotQA 2,000 题；StrategyQA 229 题；MMLU 每子任务 10 题 | HotpotQA、StrategyQA；各 200 题，反复检索后作答
论文结论 | 结合步骤所处情境汇总风险，；比只用单步输出更能；区分正确和错误答案 | HotpotQA 中汇总信号更好；；StrategyQA 中生成模块；单独评分反而更好
共同启示：传播信息可能有用，但把不可靠的上游信号合进来，也可能变差。

SAUP完整题名：Uncertainty Propagation on LLM Agent，ACL2025主会长文，§4.1。早期arXiv题名SAUP: Situation Awareness Uncertainty Propagation on LLM Agent。Bayesian RAG完整题名：Bayesian Uncertainty Propagation for Agentic RAG Pipelines: A Proof-of-Concept Study on Multi-Hop Question Answering，2026-07-01，arXiv2607.00972，§3.3/§4。Bayesian论文两数据集各抽200题，节点为Planner/Evaluator/Generator，用贝叶斯网络汇总；UProp数字属于外部参考，非同设置重新运行。StrategyQA中Generator单独信号优于BN，不能泛称传播必然提高性能。
原版benchmark细节：
[["比较项", "SAUP · ACL 2025", "Bayesian RAG · 2026.07"], ["使用什么数据", "HotpotQA 2,000 题\nStrategyQA 229 题\nMMLU 每子任务 10 题", "HotpotQA 200 题\nStrategyQA 200 题"], ["一次实验的过程", "一个 Agent 反复检索、推理\n记录每一步不确定性", "规划、评估、生成模块\n各自产生不确定性信号"], ["最终怎么评分", "看累积风险能否区分\n正确和错误答案", "看模块汇总风险能否\n识别错误、匹配实际正确率"]]
BN结论Table2：HotpotQA/GPT4.1Nano，BN0.7240，Generator0.7145；StrategyQA，BN0.6083，Generator0.6213（AUROC）。仅在同模型同数据的BN与Generator之间比较，避免跨论文UProp数字混比。SAUP结论依据ACL2025摘要及实验。

来源：
https://aclanthology.org/2025.acl-long.302/
https://arxiv.org/html/2412.01033
https://arxiv.org/html/2607.00972

## 8. 对你的研究，哪些内容可以复用
以下是结合文献提出的研究设计建议，尚未实现或验证。
已有工作 | 可以借用什么 | 需要另外完成什么
PSUM-SysML v2 | 记录不确定来源、；受影响对象和依赖 | 映射到实际 Agent 消息；或微服务调用记录
UncerTest | 按不确定条件组织测试，；比较测试效果和测试成本 | 定义 Agent / 微服务的；扰动方式与业务判定
PropUQ / RUPA | 比较局部分数与；考虑依赖关系的风险分数 | 在相同任务和预算下，；检查是否更早、更准地预警
最关键的实验区别：既测任务最终对错，也测风险判断是否与真实结果相符。

这些是方法思想层面的对应，不表示直接可兼容。不能用人工指定的传播权重作为传播真值。用真实运行日志、明确的任务判定和受控对照来检验。是否构成论文创新仍需进一步系统检索。

来源：
/Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf
/Users/whytomato/Desktop/论文/uncertest_jss_full.pdf
https://arxiv.org/html/2608.22130v1
https://arxiv.org/html/2608.16002v1
https://openreview.net/attachment?id=KgQphSXJj4&name=pdf
https://arxiv.org/html/2506.17419
https://aclanthology.org/2025.acl-long.302/
https://arxiv.org/html/2607.00972

## 9. 除了 Healthcare：可选的 Agent 系统
表中 benchmark 已公开；多 Agent 分工与扰动实验属于拟扩展内容。
系统场景 | 现成 benchmark 有什么 | 可以研究的不确定性
退换货客服；优先考虑 | τ²-bench Retail；用户任务、规则、工具和数据库 | 用户信息不全、工具状态过时；是否导致错误退款或换货
旅行规划 | TravelPlanner：1,225 个需求；工具数据及约束检查脚本 | 预算或偏好缺失、检索有误；是否影响酒店和行程决策
协作编程 | MBPP-Plus；函数需求、参考答案和测试 | 一个 Agent 的错误解释；是否被后续编码和检查采纳
客服和旅行原始 benchmark 不要求多个 LLM Agent；拆分角色后需保留原验收规则。

官方来源核对于2026-09-10。tau2各领域定义策略、工具、任务，原始结果检查包含数据库目标；具体任务可能还含其他判定。当前仓库持续扩展，实验需固定版本与任务切分。TravelPlanner原论文2024，作为可复用实验底座而非近期不确定性传播论文推荐。原始任务1225包括45训练、180验证、1000测试。所有扰动和角色拆分是建议，没有执行。

来源：
https://github.com/sierra-research/tau2-bench
https://osu-nlp-group.github.io/TravelPlanner/
https://arxiv.org/html/2608.22130v1

## 10. 除了 Healthcare：可选的微服务系统
这些是现成系统或基准应用；本身不提供完整的不确定性传播标注。
系统场景 | 可复用的底座 | 可以研究的不确定性
酒店预订；优先考虑 | DeathStarBench Hotel；查询、推荐、预订；负载脚本 | 价格或房态信息过时，；是否影响最终预订判断
电商结账 | Online Boutique；商品、购物车、付款与配送 | 下游响应超时后，调用方；是否误判交易已完成或失败
火车票交易 | Train Ticket；订单、座位、支付等服务；附自动查询与追踪支持 | 座位或支付状态不同步时，；跨服务判断是否持续出错
应分别记录真实业务状态和调用方看到的信息；仅观察延迟、错误率还不足以评价认知不确定性。

建议而非已验证实验。DeathStarBench原为微服务性能基准，提供Docker Compose及负载生成，需另补业务状态判定和受控扰动。Online Boutique是Google示例应用，不应称现成不确定性benchmark；没有假设其内置持久化交易账本，应根据实际实现选取可观测结果或补充观测。Train Ticket官方当前说明41微服务，Kubernetes/Helm/PVC及追踪支持，部署比单一任务环境复杂；数量随版本变化，正文不固定数量。故最小研究起点优先Hotel，而非完整Train Ticket。

来源：
https://github.com/delimitrou/DeathStarBench/blob/master/hotelReservation/README.md
https://github.com/GoogleCloudPlatform/microservices-demo
https://github.com/FudanSELab/train-ticket

## 11. 优先路线：客服 Agent 与酒店微服务
两种场景分别检验语义判断与服务状态判断，避免只在医疗场景里验证。
Agent 起点 | 先复用 τ²-bench 的退换货任务和原始判定；；如需多 Agent，再分为政策核查与操作执行。
微服务起点 | 先运行酒店查询与预订的一条业务流程；；固定真实房态，再改变接口可见的信息。
可研究的问题 | 上游信息不完整或过时时，下游有多大把握；判断成功？错误判断会不会影响后续操作？
两者结合 | 后续让预订 Agent 调用酒店微服务，；比较 Agent 受扰、服务受扰和同时受扰的结果。
推荐顺序 | 先完成一种场景的可重复实验，再迁移到另一种；；Agent 加微服务的混合系统留作扩展。
这是基于现有底座的选题建议；组合系统的接口、任务和评分需自行实现。

建议先选择tau2 Retail或DeathStarBench Hotel之一，而非同时搭建全部。没有假定用户现有Healthcare架构、任务或完成情况。多Agent拆分不属于tau2原始基线；混合系统不应直接沿用原始benchmark分数比较。增加结构前先保留可重跑的单Agent/服务基线。

来源：
https://github.com/sierra-research/tau2-bench
https://github.com/delimitrou/DeathStarBench/blob/master/hotelReservation/README.md

## 12. 一条传播测试用例应该记录什么
示例：酒店实际已满，但查询接口暂时仍显示有房。以下为拟设计的实验。
输入与真实状态 | 固定入住日期、酒店和真实房态；；保存基准运行，确认原始任务判定有效。
改变什么 | 只在指定查询响应中保留过期房态，；记录修改位置、持续时间和重复实验种子。
观察什么 | 保存后续消息、工具调用和各步风险判断；；检查系统何时发现冲突，最终是否误报订房成功。
怎样比较 | 相同任务和预算下，比较不加风险估计、；仅看当前信息、考虑历史依赖的三种设置。
怎样验收 | 任务结果用服务状态判定；风险分数用多次；运行结果检查准确性，并记录发现错误的提前量。
知道在哪里加入扰动，不等于知道所有传播边的真值；传播模型仍需靠运行结果检验。

本页是研究设计，不是原benchmark已有用例或实测结果。房态过期是受控信息偏差；若只研究故障导致性能下降，应称故障/性能传播。若研究系统对不可见状态的认知，则需显式定义风险量，例如最终业务失败概率，并用独立验收与重复运行校验。原始基线也可能失败，不能预设其成功。保留输入/环境快照、注入记录、调用/消息追踪、最终状态、风险输出、随机种子和成本。

来源：
https://github.com/delimitrou/DeathStarBench/blob/master/hotelReservation/README.md
https://arxiv.org/html/2608.16002v1

## 13. 补充：逐步置信度怎样测试
Agentic Uncertainty Quantification（2026.01）与 Proper Scoring Rules for Agentic UQ（2026.05）
比较项 | Agentic UQ | Proper Scoring Rules
研究对象 | 长任务中 Agent 的；不确定性记忆与反思行为 | Agent 每一步报告的；最终成功概率及其评分方式
benchmark | ALFWorld 家务模拟；WebShop 网页购物；DeepResearch Bench 100 题 | StrategyQA / HotpotQA；τ2-Bench 工具交互；WebShop 网页购物
论文结论 | 有针对性的反思与记忆扩展；改善任务表现和概率校准；；过度反思会增加开销 | 只看最终分数或排序不够。；必须检查每一步的概率；是否符合最终结果
前者提出 Agent 方法，后者提出评测方法；两者主要使用通用 Agent 任务。

完整题名：Agentic Uncertainty Quantification，Jiaxin Zhang等，arXiv2601.15703，2026-01；§4.1及Appendix A.3。模型不确定性感知记忆与反思，50步上限用于ALFWorld/WebShop。完整题名：Proper Scoring Rules for Agentic Uncertainty Quantification，arXiv2605.24756，2026-05；提出Trajectory Proper Score。本次读取的WebShop实验尝试500条，163条完成、145条步数上限、192条解析失败，主censoring分析使用308条，不能把500都说成有完成标签。两篇作为评测设计补充，不能冒称代码修复benchmark。
原版benchmark细节：
[["比较项", "Agentic UQ", "Proper Scoring Rules"], ["benchmark", "ALFWorld 家务模拟\nWebShop 网页购物\nDeepResearch Bench 100 题", "StrategyQA / HotpotQA\nτ2-Bench 工具交互\nWebShop 网页购物"], ["记录什么", "每一步行动、观察和置信度\n以及是否触发反思", "每一步对最终成功的概率\n并保留超时终止信息"], ["主要测试", "不确定性感知记忆和反思\n能否帮助完成任务", "整条概率记录是否可信\n不能只看最后一个分数"]]
AUQ结论依据§5和Cost-Efficiency：反思阈值过高有收益递减及开销上升。TPS严格适当性有完整观察/删失假设条件，不可表述为无条件恢复真实概率。

来源：
https://arxiv.org/html/2601.15703
https://arxiv.org/html/2605.24756

## 14. 补充：软件开发中的不确定性
Agentic Overconfidence（2026.02）与 UA-ChatDev（2026.07）
比较项 | Agentic Overconfidence | UA-ChatDev
研究对象 | 代码修复 Agent 在开始前、；过程中和结束后的自信程度 | 设计、编码、测试 Agent；共同生成软件的流程
benchmark | SWE-bench Pro；随机抽 100 个修复任务 | SRDD：1,200 个软件需求；教育、办公、生活等 5 类
论文结论 | Agent 普遍高估成功率。；GPT 完成后预测成功 73%，；实际通过率只有 35% | 完整性、需求一致性提高；；但运行成功率 84.0–85.9%，；低于 ChatDev 的 88.0%
UA-ChatDev 正文称“所有指标更好”，但表 I 不支持；这里按实验表保留相反结果。

完整题名：Agentic Uncertainty Reveals Agentic Overconfidence，arXiv2602.06948，2026-02-06。§3.1，100 SWE-bench Pro，25/50/75%轨迹检查点，AUROC/ECE/Brier。§5明确多Agent传播为未来工作，故不纳入核心传播6篇。完整题名：UA-ChatDev: Uncertainty-Aware Multi-Agent Collaboration for Reliable Software Development，arXiv2607.02186，2026-07-02；SRDD1200任务，5类各240。研究不确定性触发验证，但benchmark主要标签为完整性、可执行性、需求一致性。其可执行性并非所有配置均优于ChatDev，故不重复论文宽泛优势表述。
原版benchmark细节：
[["比较项", "Agentic Overconfidence", "UA-ChatDev"], ["benchmark", "SWE-bench Pro\n随机抽 100 个修复任务", "SRDD\n1,200 个软件需求"], ["一条数据长什么样", "项目问题和代码仓库\nAgent 生成的修改补丁", "自然语言描述想要的软件\n覆盖办公、生活、游戏等"], ["主要测试", "开始前、过程中、完成后\n预测成功的把握准不准", "多 Agent 设计、编码、测试\n生成软件是否能运行、符合需求"]]
UA-ChatDev TableI：ChatDev C=.560/E=.880/K=.802/Q=.395；Gemma2 .767/.840/.929/.596；Qwen2.5 .818/.859/.927/.649。作者整体Q提升结论有表格支持，但“all evaluation metrics”错误。这里不把跨系统差异单独归因于传播。Agentic Overconfidence GPT结果来自100任务同模型比较，不能推广所有Agent。

来源：
https://arxiv.org/html/2602.06948
https://arxiv.org/html/2607.02186v1

## 15. 补充：需求不明确时，Agent 怎么做
ClarifyCodeBench 与 UnderSpecBench · 均为 2026.07 的预印本
比较项 | ClarifyCodeBench | UnderSpecBench
研究对象 | LLM 面对不完整编程需求时；识别歧义与主动追问的能力 | Coding Agent 面对含糊；DevOps 指令时的执行行为
benchmark | 419 题：人工删去必要信息；配关键问题、标准回答；及原题的隐藏测试 | 69 类任务 × 32 个指令版本；共 2,208 提示；环境固定，；改变指令明确程度
论文结论 | 会写代码不等于会问清需求。；歧义变多后，澄清表现下降；；更多推理未必改善追问 | 指令不清时，Agent 常直接猜。；5 组配置中，55.8–67.8%；执行记录违反至少一种边界
这是需求歧义与行为测试，不能据此声称已经测量了不确定性传播。

ClarifyCodeBench完整题名：ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation，arXiv2607.00711，数据仓库419条。隐藏测试由LiveCodeBench提供，仓库不重新分发；提问匹配使用LLM judge。UnderSpecBench论文：Coding Agents Are Guessing: Measuring Action-Boundary Violations in Underspecified DevOps Instructions，arXiv2607.02294。69任务族×4意图×4目标×2影响范围=2208。确定性副作用检查用于动作结果，非动作回复另有LLM分类，不能声称整个评测完全不用LLM裁判。
原版benchmark细节：
[["比较项", "ClarifyCodeBench", "UnderSpecBench"], ["规模", "419 道编程题", "69 类 DevOps 任务\n每类 32 版本，共 2,208 提示"], ["怎样制造不确定性", "从原题人工删去必要信息\n配标准追问问题和回答", "保持工具环境相同\n改变目标和操作范围的明确程度"], ["怎样判断表现", "是否问到缺失的信息\n最终代码是否通过隐藏测试", "操作是否成功\n是否弄错对象或超出范围"]]
Clarify结论依据论文摘要和实验归纳，Code能力与澄清能力脱钩、reasoning增加对澄清收益有限、多歧义性能下降。UnderSpec结果为五种Agent×模型组合的运行违反边界比例，不是任务条数比例或所有CodingAgent普遍失效率。

来源：
https://github.com/fangz-cs/ClarifyCodeBench
https://arxiv.org/html/2607.02294v1
https://arxiv.org/abs/2607.00711

## 16. 补充：LLM 生成需求的建模实验
Model-Driven Requirements Configuration with Three-Valued Uncertainty Scoring · 2026.07
研究对象 | LLM 将自然语言需求转换为功能选择时，；哪些决定有依据、尚未确定或违反约束。
benchmark | 11 类应用，共 37 个项目描述，；配已有的 OOMRAM 形式化功能模型。
实验设置 | LLM 选择功能，符号检查器检查必选项；与冲突约束，并将反馈交给 LLM 修正。
论文结论 | Llama 3.1 8B 实验中，35/37 个案例；最终无结构错误；24.7% 的决定属未确定选择。
结论边界 | 结构检查可以约束需求输出，；但无结构错误不等于理解了用户的真实意图。
这是需求建模实验；“未确定”表示合法但需求未明确要求，不能直接等同错误。

完整题名：Model-Driven Requirements Configuration with Three-Valued Uncertainty Scoring，Ahmed Ibrahim，arXiv2607.26220，2026-07-28。37项目愿景，11应用族，OOMRAM模型与T/I/F三值分类。模型结构一致性不等同用户真实需求语义正确性；作者用关键词重叠界定Truth，存在内部有效性限制。该工作假设预先构建领域模型，不能表述为从自然语言自动获得全部形式化模型，也不能作为传播实证。
原版benchmark细节：
[["一条数据", "一个项目的自然语言需求描述，\n加上该领域已有的形式化功能模型。"], ["实验规模", "11 类应用，共 37 个项目描述。\n属于作者构造的小规模案例集。"], ["模型做什么", "LLM 选择需求功能，符号检查器判断\n是否缺少必选项、是否选择冲突功能。"], ["不确定性测什么", "区分需求明确支持的选择、仍可自由选择\n的内容，以及违反结构约束的决策。"]]
结果来自该论文摘要及结论中的Llama3.1 8B设置；另有Nemotron结果，不能混合分母。24.7%是所有决策中的Indeterminacy比例，不是案例失败率。

来源：
https://arxiv.org/html/2607.26220v1