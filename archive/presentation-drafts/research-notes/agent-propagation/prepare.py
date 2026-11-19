import json
from pathlib import Path
W=Path('work/agent-propagation')
S={
'prop':'https://arxiv.org/html/2608.22130v1',
'propcode':'https://github.com/yaokunliu/PropUQ-MAS',
'mbpp':'https://huggingface.co/datasets/evalplus/mbppplus',
'rupa':'https://arxiv.org/html/2608.16002v1',
'rupacode':'https://github.com/icip-cas/RUPA',
'tb':'https://arxiv.org/abs/2601.11868',
'self':'https://openreview.net/attachment?id=KgQphSXJj4&name=pdf',
'uprop':'https://arxiv.org/html/2506.17419',
'saup':'https://aclanthology.org/2025.acl-long.302/',
'saupfull':'https://arxiv.org/html/2412.01033',
'bn':'https://arxiv.org/html/2607.00972',
'auq':'https://arxiv.org/html/2601.15703',
'proper':'https://arxiv.org/html/2605.24756',
'over':'https://arxiv.org/html/2602.06948',
'chat':'https://arxiv.org/html/2607.02186v1',
'clarify':'https://github.com/fangz-cs/ClarifyCodeBench',
'under':'https://arxiv.org/html/2607.02294v1',
'model':'https://arxiv.org/html/2607.26220v1'
}
ds=[]
def slide(title,sub,rows=None,table=None,bottom='',keys=[],notes=''):
 ds.append(dict(title=title,sub=sub,rows=rows,table=table,bottom=bottom,sources=[S[k] for k in keys],notes=notes))
slide('不确定性传播：已有直接评测', '2025–2026 年文献，共 13 篇。前 7 页重点看传播实验，后 4 页补充相关测试与建模。',table=[
['论文','用的 benchmark','具体测试什么'],
['PropUQ-MAS · 2026.08','MBPP-Plus 编程题','Agent 间的错误继承'],
['RUPA · 2026.08','Terminal-Bench-2 等','多步终端操作的累积风险'],
['Coding Self-Correction · 2026','SWE-Rebench 代码修复','传播分数能否帮助修复'],
['UProp · 2025.06','AgentBench-OS 等','前面决策带来的不确定性'],
['SAUP · ACL 2025','HotpotQA 等问答题','逐步汇总能否预警失败'],
['Bayesian RAG · 2026.07','HotpotQA / StrategyQA','不同模块的风险汇总']
],bottom='常见做法：现有任务集，加上执行过程记录和不确定性评测。',keys=['prop','rupa','self','uprop','saup','bn'],notes='筛选标准：方法明确处理上游/历史不确定性，并报告多步或多模块实验。表中简写不是完整论文题名，完整题名见各页备注和配套文献清单。SAUP正式发表于ACL2025；Self-Correction为ICLR2026 Workshop论文；其余以所读arXiv版本为依据。PropUQ作者仓库声明EMNLP2026主会录用，尚未在本次核对正式论文集。')
slide('PropUQ-MAS：多 Agent 写 Python 函数','2026.08 · 直接研究 Agent 间不确定性传播 · arXiv:2608.22130',rows=[
['一条数据','函数需求、参考代码、可执行测试。\n原题示例：找出两个列表的共有元素。'],
['实验怎么搭','主实验用 4 个 Agent。比较串行接力、\n多个专家汇总、彼此交换消息三种结构。'],
['怎样判断对错','运行生成代码的测试；可独立验证的\n中间答案也检查，比较本地分数与传播分数。'],
['规模与公开性','MBPP-Plus 当前公开版本有 378 条。\n论文未单列该任务抽样数；数据和代码已公开。']
],bottom='最贴近“多 Agent + 编程 + 传播”；任务是小函数，规模不等于完整软件项目。',keys=['prop','propcode','mbpp'],notes='完整题名：PropUQ-MAS: Propagation-Aware Uncertainty Quantification for LLM Multi-Agent Systems。§4及Appendix C。另用GSM8K、MedQA。论文可验证中间输出实验采用decentralized结构；未能直接验证的推理步骤另用300条MedQA并由LLM评分，不能说所有中间节点都有测试真值。378为2026-09-10所读HuggingFace公开版本行数，不能等同论文固定版本/实际样本数。仓库声明EMNLP2026主会录用。仓库注明重放时多父节点的采纳分数会归一化，与论文直接使用分数存在差异。')
slide('RUPA：在终端里完成真实任务','2026.08 · 直接研究多步依赖中的不确定性传播 · arXiv:2608.16002',rows=[
['一条数据','Terminal-Bench-2 的每题包含任务说明、\n独立终端环境、人工参考解和验收测试。'],
['实验怎么搭','Agent 连续执行命令，记录操作和反馈。\n只看部分执行过程，尝试提前预测最终失败。'],
['怎样判断对错','用环境测试判定是否完成任务；比较\n完整过程和部分过程的失败识别能力。'],
['规模与公开性','原始 Terminal-Bench-2 有 89 个任务。\nRUPA 测 6 种模型，另测 τ-2、GAIA；代码公开。']
],bottom='适合研究终端开发任务；89 是原始集规模，论文未单列实际有效轨迹数。',keys=['rupa','rupacode','tb'],notes='完整题名：From Sequence to Structure: Relational Uncertainty Propagation for LLM Agents。读取2026-08-17 v1。§5.1、§5.3、Appendix A.2。Terminal-Bench-2是软件工程相关部分；τ-2为对话工具交互，GAIA为综合助手任务。评测包括AUROC/AUPRC/F1、轨迹前缀早期检测、根据不确定性选择候选动作。89来自Terminal-Bench原始论文。公开仓库提供Harbor执行脚本、逐步前缀评测脚本和核心trajectory_tau.py。论文的传播模型是依赖图风险估计，不能据此称每条边都有人工标注的因果传播真值。')
slide('代码修复：不确定时重新尝试','2026 · ICLR Workshop on Agents in the Wild · Uncertainty-Aware Self-Correction for Coding Agents',rows=[
['一条数据','使用 SWE-Rebench 的仓库级修复任务。\nAgent 需要查看项目、修改代码并提交补丁。'],
['实验怎么搭','在连续修复过程中记录不确定性。\n比较普通执行与高不确定步骤重新采样。'],
['怎样判断对错','检查任务最终是否通过，同时比较\n轨迹不确定性与额外执行时间。'],
['范围与限制','评测 GPT-5、Claude Opus 4.5、DeepSeek V3.2。\n本次未能核实具体任务抽样数。']
],bottom='明确把 SAUP 用到代码修复；属于 Workshop 论文，抽样细节仍需补核。',keys=['self'],notes='完整题名：Uncertainty-Aware Self-Correction for Coding Agents。Jason Almeida等，ICLR2026 Workshop on Agents in the Wild。公开索引可核实摘要及附录片段，但OpenReview全文直接读取被403/429阻挡。本页不把样本图100个横轴点推断成主实验样本量，也不声称已复现。摘要说明用API信号与启发式行动权重替代SAUP的学习语义距离，累计步级不确定性触发重新采样。未将其提高pass@1的幅度作为跨论文比较依据。')
slide('UProp：Linux 命令任务也能测传播','2025.06 · 直接研究前序决策带来的不确定性 · arXiv:2506.17419',rows=[
['一条数据','AgentBench-OS：一项 Linux 操作目标，\nAgent 连续发命令，系统返回终端结果。'],
['原文任务例子','查询没有主目录的用户数量；\n按要求改变目录中文件的访问权限。'],
['实验怎么搭','对多步决策进行采样，比较只看当前步骤\n与考虑前面决策的风险分数。'],
['样本与判断','OS 测试集 144 题；另抽 HotpotQA 500 题、\nStrategyQA 200 题。看是否完成及能否预警失败。']
],bottom='操作系统交互与软件工具使用相关；不是 GitHub 仓库修复 benchmark。',keys=['uprop'],notes='完整题名：UProp: Investigating the Uncertainty Propagation of LLMs in Multi-Step Agentic Decision-Making。2025-06-20预印本。Appendix B.1/B.2提供任务和数量。OS成功按预期答案/目标判断；QA使用ReAct和Wikipedia。方法分解当前决策内部不确定性与从前序决策继承的外部不确定性。本页仅给实验设计，不讲信息论推导。不同论文的HotpotQA抽样大小和切分不同，不应直接对比AUROC数字。')
slide('问答类传播实验：SAUP 与 Bayesian RAG','两篇都直接研究传播；实验任务是检索问答，作为软件工程之外的补充。',table=[
['比较项','SAUP · ACL 2025','Bayesian RAG · 2026.07'],
['使用什么数据','HotpotQA 2,000 题\nStrategyQA 229 题\nMMLU 每子任务 10 题','HotpotQA 200 题\nStrategyQA 200 题'],
['一次实验的过程','一个 Agent 反复检索、推理\n记录每一步不确定性','规划、评估、生成模块\n各自产生不确定性信号'],
['最终怎么评分','看累积风险能否区分\n正确和错误答案','看模块汇总风险能否\n识别错误、匹配实际正确率']
],bottom='这些数据原本没有“传播标签”；论文在运行过程中产生轨迹和风险记录。',keys=['saup','saupfull','bn'],notes='SAUP完整题名：Uncertainty Propagation on LLM Agent，ACL2025主会长文，§4.1。早期arXiv题名SAUP: Situation Awareness Uncertainty Propagation on LLM Agent。Bayesian RAG完整题名：Bayesian Uncertainty Propagation for Agentic RAG Pipelines: A Proof-of-Concept Study on Multi-Hop Question Answering，2026-07-01，arXiv2607.00972，§3.3/§4。Bayesian论文两数据集各抽200题，节点为Planner/Evaluator/Generator，用贝叶斯网络汇总；UProp数字属于外部参考，非同设置重新运行。StrategyQA中Generator单独信号优于BN，不能泛称传播必然提高性能。')
slide('优先选哪种 benchmark','按软件任务规模选择，传播分数之外还要有独立的对错判断。',table=[
['想研究的问题','最合适的起点','已有对应论文'],
['Agent 之间的消息传播','MBPP-Plus\n函数小，测试可执行','PropUQ-MAS'],
['长过程中的风险累积','Terminal-Bench-2\n有终端环境和验收测试','RUPA'],
['修复真实项目的问题','SWE-Rebench\n仓库级补丁','Coding Self-Correction'],
['先验证多步传播方法','AgentBench-OS / HotpotQA\n命令交互 / 检索问答','UProp / SAUP / Bayesian RAG']
],bottom='现有论文多用结果标签检验风险分数；逐条标注“谁把错误传给谁”的数据仍较少。',keys=['prop','rupa','self','uprop','saup','bn'],notes='本页是基于前述实验设计的调研判断，不是新发表的benchmark，也不是已运行的自建实验。这里的“较少”限于本次核对论文，不能据此断言全领域不存在。应区分任务正确性标签、节点正确性标签、传播边的因果标签。优先推荐PropUQ-MAS与RUPA，因为直接相关且已核对公开代码。')
slide('补充：逐步置信度怎样测试','Agentic Uncertainty Quantification（2026.01）与 Proper Scoring Rules for Agentic UQ（2026.05）',table=[
['比较项','Agentic UQ','Proper Scoring Rules'],
['benchmark','ALFWorld 家务模拟\nWebShop 网页购物\nDeepResearch Bench 100 题','StrategyQA / HotpotQA\nτ2-Bench 工具交互\nWebShop 网页购物'],
['记录什么','每一步行动、观察和置信度\n以及是否触发反思','每一步对最终成功的概率\n并保留超时终止信息'],
['主要测试','不确定性感知记忆和反思\n能否帮助完成任务','整条概率记录是否可信\n不能只看最后一个分数']
],bottom='前者研究动态不确定性管理，后者研究评分方法；任务以通用 Agent 为主。',keys=['auq','proper'],notes='完整题名：Agentic Uncertainty Quantification，Jiaxin Zhang等，arXiv2601.15703，2026-01；§4.1及Appendix A.3。模型不确定性感知记忆与反思，50步上限用于ALFWorld/WebShop。完整题名：Proper Scoring Rules for Agentic Uncertainty Quantification，arXiv2605.24756，2026-05；提出Trajectory Proper Score。本次读取的WebShop实验尝试500条，163条完成、145条步数上限、192条解析失败，主censoring分析使用308条，不能把500都说成有完成标签。两篇作为评测设计补充，不能冒称代码修复benchmark。')
slide('补充：软件开发中的不确定性','Agentic Overconfidence（2026.02）与 UA-ChatDev（2026.07）',table=[
['比较项','Agentic Overconfidence','UA-ChatDev'],
['benchmark','SWE-bench Pro\n随机抽 100 个修复任务','SRDD\n1,200 个软件需求'],
['一条数据长什么样','项目问题和代码仓库\nAgent 生成的修改补丁','自然语言描述想要的软件\n覆盖办公、生活、游戏等'],
['主要测试','开始前、过程中、完成后\n预测成功的把握准不准','多 Agent 设计、编码、测试\n生成软件是否能运行、符合需求']
],bottom='前者把多 Agent 传播列为未来工作；后者未提供逐条传播关系的标准标签。',keys=['over','chat'],notes='完整题名：Agentic Uncertainty Reveals Agentic Overconfidence，arXiv2602.06948，2026-02-06。§3.1，100 SWE-bench Pro，25/50/75%轨迹检查点，AUROC/ECE/Brier。§5明确多Agent传播为未来工作，故不纳入核心传播6篇。完整题名：UA-ChatDev: Uncertainty-Aware Multi-Agent Collaboration for Reliable Software Development，arXiv2607.02186，2026-07-02；SRDD1200任务，5类各240。研究不确定性触发验证，但benchmark主要标签为完整性、可执行性、需求一致性。其可执行性并非所有配置均优于ChatDev，故不重复论文宽泛优势表述。')
slide('补充：需求不明确时，Agent 怎么做','ClarifyCodeBench 与 UnderSpecBench · 均为 2026.07 的预印本',table=[
['比较项','ClarifyCodeBench','UnderSpecBench'],
['规模','419 道编程题','69 类 DevOps 任务\n每类 32 版本，共 2,208 提示'],
['怎样制造不确定性','从原题人工删去必要信息\n配标准追问问题和回答','保持工具环境相同\n改变目标和操作范围的明确程度'],
['怎样判断表现','是否问到缺失的信息\n最终代码是否通过隐藏测试','操作是否成功\n是否弄错对象或超出范围']
],bottom='两者适合需求歧义测试，不能作为已经评测“不确定性传播”的证据。',keys=['clarify','under'],notes='ClarifyCodeBench完整题名：ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation，arXiv2607.00711，数据仓库419条。隐藏测试由LiveCodeBench提供，仓库不重新分发；提问匹配使用LLM judge。UnderSpecBench论文：Coding Agents Are Guessing: Measuring Action-Boundary Violations in Underspecified DevOps Instructions，arXiv2607.02294。69任务族×4意图×4目标×2影响范围=2208。确定性副作用检查用于动作结果，非动作回复另有LLM分类，不能声称整个评测完全不用LLM裁判。')
slide('补充：LLM 生成需求的建模实验','Model-Driven Requirements Configuration with Three-Valued Uncertainty Scoring · 2026.07',rows=[
['一条数据','一个项目的自然语言需求描述，\n加上该领域已有的形式化功能模型。'],
['实验规模','11 类应用，共 37 个项目描述。\n属于作者构造的小规模案例集。'],
['模型做什么','LLM 选择需求功能，符号检查器判断\n是否缺少必选项、是否选择冲突功能。'],
['不确定性测什么','区分需求明确支持的选择、仍可自由选择\n的内容，以及违反结构约束的决策。']
],bottom='适合“需求建模 + LLM”；本实验不提供跨 Agent 的传播 benchmark。',keys=['model'],notes='完整题名：Model-Driven Requirements Configuration with Three-Valued Uncertainty Scoring，Ahmed Ibrahim，arXiv2607.26220，2026-07-28。37项目愿景，11应用族，OOMRAM模型与T/I/F三值分类。模型结构一致性不等同用户真实需求语义正确性；作者用关键词重叠界定Truth，存在内部有效性限制。该工作假设预先构建领域模型，不能表述为从自然语言自动获得全部形式化模型，也不能作为传播实证。')
W.joinpath('content.json').write_text(json.dumps(ds,ensure_ascii=False,indent=2))
old=Path('work/se-research/build.mjs').read_text()
old=old.replace("W=B+'/work/se-research'","W=B+'/work/agent-propagation'")
old=old.replace("software-uncertainty-testing-modeling.pptx","agent-uncertainty-propagation-benchmarks.pptx")
old=old.replace('explicitTotalSlideCount:8','explicitTotalSlideCount:11')
old=old.replace('h=i===1?330:400','h=400')
old=old.replace('[370,395,395]','[300,430,430]')
old=old.replace('fontSize:24','fontSize:23')
old=old.replace("d.sub.length>70?23:25","d.sub.length>70?21:24")
W.joinpath('build.mjs').write_text(old)
# Concise, auditable reference companion. Notes include evidence limits and exact titles.
md=['# LLM / Agent 不确定性传播 benchmark 调研','检索与核对日期：2026-09-10。共13篇研究论文，其中6篇直接研究并评测传播。原始benchmark论文/仓库另外列为来源，不计入13篇。','本次核对公开论文、实验章节及部分代码仓库和数据样例，未执行模型实验。已有论文并不等于有逐步传播真值的数据集。','## 核心判断','优先看 PropUQ-MAS 的 MBPP-Plus 实验、RUPA 的 Terminal-Bench-2 实验。代码修复方向有 Self-Correction/SWE-Rebench，但其全文获取受限，具体抽样数未核实。','核心6篇：PropUQ-MAS、RUPA、Uncertainty-Aware Self-Correction for Coding Agents、UProp、SAUP、Bayesian Uncertainty Propagation for Agentic RAG Pipelines。','补充7篇：Agentic Uncertainty Quantification、Proper Scoring Rules、Agentic Overconfidence、UA-ChatDev、ClarifyCodeBench、UnderSpecBench、Model-Driven Requirements Configuration。']
for i,d in enumerate(ds):
 md+=['',f'## PPT 第{i+1}页：{d["title"]}',d['sub']]
 for label,body in d.get('rows') or []:md += [f'- **{label}**：'+body.replace('\n','')]
 if d.get('table'):
  t=d['table'];md+=['',' | '.join(t[0]),' | '.join(['---']*len(t[0]))]+[' | '.join(c.replace('\n','；') for c in row) for row in t[1:]]
 md+=['',d['bottom'],'',d['notes'],'']
 md += [f'- [来源 {j+1}]({u})' for j,u in enumerate(d['sources'])]
Path('outputs/agent-uncertainty-propagation-sources.md').write_text('\n'.join(md))
print('Prepared',len(ds),'slides')
