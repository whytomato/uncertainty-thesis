import json
from pathlib import Path
W=Path('work/agent-propagation-v2')
ds=json.loads(Path('work/agent-propagation/content.json').read_text())
# Preserve all original detail in the notes before reorganizing visible text.
for d in ds:
 d['notes']+='\n原版benchmark细节：\n'+json.dumps(d.get('rows') or d.get('table'),ensure_ascii=False)
ds[0]['sub']='2025–2026 年，13 篇论文。逐篇区分研究对象、benchmark、实验设置和结论。'
ds[0]['bottom']='研究对象是被分析的系统或行为；benchmark 是用来验证方法的任务与数据。'
ds[1]['rows']=[
['研究对象','有角色分工的多 Agent 协作系统，\n重点是下游采纳上游错误消息后的风险。'],
['benchmark','MBPP-Plus：需求、参考函数、测试。\n原题示例：求两个列表的共有元素。'],
['实验设置','主实验 4 个 Agent，比较 3 种通信结构；\n检查最终答案，也检查可验证的中间答案。'],
['论文结论','下游即使很自信，也可能继承上游错误。\n加入传播信息后，中间和最终错误更容易识别。'],
['结论边界','验证的是风险识别能力，不能直接推断\n生成代码的正确率必然提高。']]
ds[1]['bottom']='公开 MBPP-Plus 当前有 378 条；论文未单列实际抽样数。论文与代码链接见备注。'
ds[1]['notes']+='\n结论依据：§4.1、§4.2、§4.6及§5。理论边独立性和采纳概率代理存在限制；未宣称模型完全校准或有因果传播真值。'
ds[2]['rows']=[
['研究对象','一个 LLM Agent 的长执行过程：\n推理、工具调用、环境反馈之间的依赖。'],
['benchmark','Terminal-Bench-2：终端环境与验收测试；\n另用 τ-2 对话任务、GAIA 综合助手任务。'],
['实验设置','6 种模型。只给部分执行过程预测失败，\n并删掉依赖图或传播模块，检查效果变化。'],
['论文结论','步骤间的依赖提供了额外的失败线索。\n考虑这些关系能更早识别失败、改善动作选择。'],
['结论边界','去掉传播模块后效果下降，支持其作用；\n尚不能据此证明每条依赖边都有因果意义。']]
ds[2]['bottom']='Terminal-Bench-2 原始集有 89 题；RUPA 未单列实际有效轨迹数。'
ds[2]['notes']+='\n结论依据：§5.3/5.4与Table4。MiniMax-M2.7跨三benchmark消融：完整AUROC0.718，去传播0.689，去图0.678。AUROC用于衡量正确/错误轨迹区分能力，不能把数值当任务成功率。'
ds[3]['rows']=[
['研究对象','在代码仓库中修复问题的 Coding Agent，\n重点是修复过程中累积的不确定性。'],
['benchmark','SWE-Rebench：项目问题、代码仓库、\n修复补丁及任务验收。'],
['实验设置','比较普通执行和高不确定步骤重新采样，\n评测 3 种模型的任务通过率与时间开销。'],
['论文结论','作者报告：选择性重试可提高修复通过率，\n最高增加 15.6 个百分点，但执行时间也增加。'],
['结论边界','作者报告时间为原来的 1.2–3.0 倍。\n本次未核实抽样数，提升幅度仅作作者报告。']]
ds[3]['bottom']='ICLR 2026 Workshop 论文；公开全文直连受限，结论依据可访问的摘要。'
ds[3]['notes']+='\n摘要原报告：mean trajectory uncertainty减少6–20% relative，pass@1最多+15.6 absolute percentage points，latency1.2–3.0×。没有将附录最优搜索结果95.5%与主实验提升混用。'
ds[4]['rows']=[
['研究对象','LLM 连续作出决策的过程，区分当前步骤\n自身的不确定性与从前面决策继承的部分。'],
['benchmark','AgentBench-OS 144 题：连续执行 Linux 命令；\n另抽 HotpotQA 500 题、StrategyQA 200 题。'],
['实验设置','对多步决策采样，比较当前分数与传播分数；\n同时观察每一步继承风险所占比例。'],
['论文结论','实验中，前期自身不确定性较多，\n后期继承的不确定性往往占主导。'],
['实际意义','只看最后一步会漏掉前面带来的风险；\n按传播分数选择答案，也改善了 OS 任务表现。']]
ds[4]['bottom']='结论限于论文实验；采样会增加耗时，样本不足也会影响不确定性估计。'
ds[4]['notes']+='\n结论依据：§4.4/4.5与Figure3/4，§6 Limitations。后期外部风险占比为实验现象，不是所有系统的普遍定律。'
ds[5]['table']=[
['比较项','SAUP · ACL 2025','Bayesian RAG · 2026.07'],
['研究对象','单个检索 Agent 的\n多步推理与行动过程','规划、评估、生成模块\n组成的 Agentic RAG 流程'],
['benchmark','HotpotQA 2,000 题\nStrategyQA 229 题\nMMLU 每子任务 10 题','HotpotQA、StrategyQA\n各 200 题，反复检索后作答'],
['论文结论','结合步骤所处情境汇总风险，\n比只用单步输出更能\n区分正确和错误答案','HotpotQA 中汇总信号更好；\nStrategyQA 中生成模块\n单独评分反而更好']]
ds[5]['bottom']='共同启示：传播信息可能有用，但把不可靠的上游信号合进来，也可能变差。'
ds[5]['notes']+='\nBN结论Table2：HotpotQA/GPT4.1Nano，BN0.7240，Generator0.7145；StrategyQA，BN0.6083，Generator0.6213（AUROC）。仅在同模型同数据的BN与Generator之间比较，避免跨论文UProp数字混比。SAUP结论依据ACL2025摘要及实验。'
ds[6]['sub']='按研究对象选择实验载体，再用论文结论判断它能支持什么。'
ds[6]['table'][0]=['研究对象','benchmark','论文结论支持的用途']
ds[6]['table'][1][2]='识别上游错误被下游继承\nPropUQ-MAS'
ds[6]['table'][2][2]='提前发现长过程中的失败\nRUPA'
ds[6]['table'][3][2]='用不确定性触发修复重试\nCoding Self-Correction'
ds[6]['table'][4][2]='验证累积风险估计\nUProp / SAUP / Bayesian RAG'
ds[6]['bottom']='风险分数更准确、任务通过率更高、概率更可信，是不同结论，不能相互替代。'
ds[7]['table']=[
['比较项','Agentic UQ','Proper Scoring Rules'],
['研究对象','长任务中 Agent 的\n不确定性记忆与反思行为','Agent 每一步报告的\n最终成功概率及其评分方式'],
['benchmark','ALFWorld 家务模拟\nWebShop 网页购物\nDeepResearch Bench 100 题','StrategyQA / HotpotQA\nτ2-Bench 工具交互\nWebShop 网页购物'],
['论文结论','有针对性的反思与记忆扩展\n改善任务表现和概率校准；\n过度反思会增加开销','只看最终分数或排序不够。\n必须检查每一步的概率\n是否符合最终结果']]
ds[7]['bottom']='前者提出 Agent 方法，后者提出评测方法；两者主要使用通用 Agent 任务。'
ds[7]['notes']+='\nAUQ结论依据§5和Cost-Efficiency：反思阈值过高有收益递减及开销上升。TPS严格适当性有完整观察/删失假设条件，不可表述为无条件恢复真实概率。'
ds[8]['table']=[
['比较项','Agentic Overconfidence','UA-ChatDev'],
['研究对象','代码修复 Agent 在开始前、\n过程中和结束后的自信程度','设计、编码、测试 Agent\n共同生成软件的流程'],
['benchmark','SWE-bench Pro\n随机抽 100 个修复任务','SRDD：1,200 个软件需求\n教育、办公、生活等 5 类'],
['论文结论','Agent 普遍高估成功率。\nGPT 完成后预测成功 73%，\n实际通过率只有 35%','完整性、需求一致性提高；\n但运行成功率 84.0–85.9%，\n低于 ChatDev 的 88.0%']]
ds[8]['bottom']='UA-ChatDev 正文称“所有指标更好”，但表 I 不支持；这里按实验表保留相反结果。'
ds[8]['notes']+='\nUA-ChatDev TableI：ChatDev C=.560/E=.880/K=.802/Q=.395；Gemma2 .767/.840/.929/.596；Qwen2.5 .818/.859/.927/.649。作者整体Q提升结论有表格支持，但“all evaluation metrics”错误。这里不把跨系统差异单独归因于传播。Agentic Overconfidence GPT结果来自100任务同模型比较，不能推广所有Agent。'
ds[9]['sources'].append('https://arxiv.org/abs/2607.00711')
ds[9]['table']=[
['比较项','ClarifyCodeBench','UnderSpecBench'],
['研究对象','LLM 面对不完整编程需求时\n识别歧义与主动追问的能力','Coding Agent 面对含糊\nDevOps 指令时的执行行为'],
['benchmark','419 题：人工删去必要信息\n配关键问题、标准回答\n及原题的隐藏测试','69 类任务 × 32 个指令版本\n共 2,208 提示；环境固定，\n改变指令明确程度'],
['论文结论','会写代码不等于会问清需求。\n歧义变多后，澄清表现下降；\n更多推理未必改善追问','指令不清时，Agent 常直接猜。\n5 组配置中，55.8–67.8%\n执行记录违反至少一种边界']]
ds[9]['bottom']='这是需求歧义与行为测试，不能据此声称已经测量了不确定性传播。'
ds[9]['notes']+='\nClarify结论依据论文摘要和实验归纳，Code能力与澄清能力脱钩、reasoning增加对澄清收益有限、多歧义性能下降。UnderSpec结果为五种Agent×模型组合的运行违反边界比例，不是任务条数比例或所有CodingAgent普遍失效率。'
ds[10]['rows']=[
['研究对象','LLM 将自然语言需求转换为功能选择时，\n哪些决定有依据、尚未确定或违反约束。'],
['benchmark','11 类应用，共 37 个项目描述，\n配已有的 OOMRAM 形式化功能模型。'],
['实验设置','LLM 选择功能，符号检查器检查必选项\n与冲突约束，并将反馈交给 LLM 修正。'],
['论文结论','Llama 3.1 8B 实验中，35/37 个案例\n最终无结构错误；24.7% 的决定属未确定选择。'],
['结论边界','结构检查可以约束需求输出，\n但无结构错误不等于理解了用户的真实意图。']]
ds[10]['bottom']='这是需求建模实验；“未确定”表示合法但需求未明确要求，不能直接等同错误。'
ds[10]['notes']+='\n结果来自该论文摘要及结论中的Llama3.1 8B设置；另有Nemotron结果，不能混合分母。24.7%是所有决策中的Indeterminacy比例，不是案例失败率。'
W.joinpath('content.json').write_text(json.dumps(ds,ensure_ascii=False,indent=2))
b=Path('work/agent-propagation/build.mjs').read_text().replace("W=B+'/work/agent-propagation'","W=B+'/work/agent-propagation-v2'")
b=b.replace('agent-uncertainty-propagation-benchmarks.pptx','agent-uncertainty-research-findings.pptx')
b=b.replace('193+k*101','181+k*83').replace('255,74,28','255,72,26').replace('875,80,28','875,78,26')
W.joinpath('build.mjs').write_text(b)
md=['# 不确定性研究：研究对象、benchmark 与论文结论','核对日期：2026-09-10。13篇研究论文，11页PPT。结论来自作者实验，不代表本次独立复现。']
for i,d in enumerate(ds):
 md+=['',f'## 第{i+1}页：{d["title"]}',d['sub']]
 for k,v in d.get('rows') or []:md+=[f'- **{k}**：'+v.replace('\n','')]
 if d.get('table'):
  t=d['table'];md+=['',' | '.join(t[0]),' | '.join(['---']*len(t[0]))]+[' | '.join(c.replace('\n','；') for c in r) for r in t[1:]]
 md+=['',d['bottom'],'',d['notes']]+[f'- [来源 {j+1}]({u})' for j,u in enumerate(d['sources'])]
Path('outputs/agent-uncertainty-research-findings.md').write_text('\n'.join(md))
