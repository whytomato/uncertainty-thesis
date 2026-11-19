import json,pathlib
b=pathlib.Path('/Users/whytomato/Documents/Codex/2026-09-09/diao');w=b/'work/agent-propagation-short';old=json.loads((b/'work/agent-propagation-v3/content.json').read_text())
def t(title,sub,table,bottom,refs=[],notes=''):
 return dict(title=title,sub=sub,table=table,bottom=bottom,sources=refs,notes=notes)
def refs(sl): return list(dict.fromkeys(s for d in sl for s in d['sources']))
def notes(sl):return '\n\n'.join(d['title']+'\n'+d.get('notes','') for d in sl)
d=[]
d.append(t('你的两篇论文与新文献','都研究不确定性，但实验目标不同。',[
['文献','研究对象与 benchmark','主要结论'],['PSUM-SysML v2','系统建模；7 个案例\n检查表达能力与适用性','支持表达和追踪不确定性；\n未验证数值传播预测'],['UncerTest','CPS 测试；运动监测与仓库\n2 个系统、5 个用例','所提策略发现更多\n不确定行为，并缩减测试'],['新调研 Agent 论文','编程、终端操作、检索问答\n记录多步执行与最终结果','传播信息常有助于识别失败；\n效果取决于任务和信号']],
'下面重点看 benchmark、研究结论和可复用场景；完整题名与来源见每页备注。',refs(old[:2]),notes(old[:2])))
d.append(t('软件工程：3 篇传播研究','已有编程和终端任务可复用，评分目标各不相同。',[
['论文','研究对象 / benchmark','论文结论'],['PropUQ-MAS\n2026.08 预印本','多 Agent 写函数\nMBPP-Plus：需求与执行测试','考虑上游消息后，\n更容易识别中间及最终错误'],['RUPA\n2026.08 预印本','长过程终端 Agent\nTerminal-Bench-2：环境与测试','依赖关系有助于提前预警；\n去掉传播模块后效果下降'],['Coding Self-Correction\n2026 ICLR Workshop','仓库修复 Agent\nSWE-Rebench：问题与补丁验收','作者报告通过率最高 +15.6\n个百分点；耗时为 1.2–3 倍']],
'前两篇主要测风险识别；第三篇测重试收益，全文受限，样本量尚未核实。',refs(old[2:5]),notes(old[2:5])))
d.append(t('多步决策：另外 3 篇传播研究','这些工作复用任务集，再增加逐步风险记录和评测。',[
['论文','研究对象 / benchmark','论文结论'],['UProp · 2025.06','连续决策；OS 144 题\n另抽问答 500 + 200 题','后期继承风险往往占主导；\n按风险选答案改善 OS 表现'],['SAUP · ACL 2025','检索 Agent；HotpotQA 2,000\nStrategyQA 229，另测 MMLU','结合步骤情境汇总风险，\n比单步信号更能识别错误'],['Bayesian RAG\n2026.07 预印本','规划、评估、生成模块\n两套问答集各 200 题','HotpotQA 中汇总更好；\nStrategyQA 中单模块更好']],
'存在传播评测，但这些任务集通常没有逐条传播边的因果真值。',refs(old[5:7]),notes(old[5:7])))
d.append(t('另外 7 篇：补充测试与建模视角','这些文献不统一归为“传播 benchmark”；用途需要分开。',[
['文献','研究对象 / benchmark','主要结论'],['Agentic UQ /\nProper Scoring Rules','Agent 置信度；家务、购物、\n研究任务及问答等','反思有收益也有成本；\n概率评测应覆盖整个过程'],['Overconfidence /\nUA-ChatDev','代码修复 100 题 /\n软件需求 1,200 条','Agent 易过度自信；\n开发流程改进并非所有指标提高'],['ClarifyCodeBench /\nUnderSpecBench','缺失需求 419 题 /\nDevOps 指令 2,208 条','澄清能力不等于编程能力；\n指令含糊时易发生越界操作'],['Three-Valued Scoring','需求配置；37 个项目描述\n配形式化功能模型','35/37 无结构错误；\n仍不代表需求语义正确']],
'这 7 篇均为 2026 年工作；逐篇结论、限制和完整名称放在备注。',refs(old[12:]),notes(old[12:])))
d.append(t('现有电商微服务：4 个候选实验','沿用你提到的电商系统。下列模块与链路需对照原架构，尚未核实已实现。',[
['实验问题','改变什么信息','看什么结果'],['库存判断','查询显示有货，\n实际可售量已经变化','下单、承诺发货时\n是否发现并保留这份疑问'],['支付结果不明','支付实际成功，\n但调用方未收到确认','是否误报失败、重复付款；\n风险判断是否随查证更新'],['物流状态冲突','订单与物流返回\n互相矛盾的进度','客服或售后是否据此\n作出错误退款、补发决定'],['优惠规则缺失','省略优惠适用条件，\n保留可核对的完整规则','定价或客服 Agent 是否\n把未经确认的优惠当成事实']],
'研究重点是系统在信息不足时怎样判断；仅注入超时并统计错误率，属于故障测试。',[],
'这是基于用户确认存在电商微服务架构提出的实验候选，不是对现有代码的事实描述。尚未找到该架构文件，因此库存、支付、物流、优惠是否存在及依赖关系均待核对。每个候选需独立保存真实业务状态、系统可见信息、下游决策与风险估计。若底座不包含Agent，不预设微服务天然输出置信度；需定义待估计的业务失败概率并基于真实日志验证。不得把人为传播权重当真值。'))
d.append(t('更多 Agent 场景：按可验收任务选择','已有 benchmark 可作为任务底座；角色拆分和传播测试需另加。',[
['场景','现成底座','值得研究的问题'],['售后与退换货','τ²-bench Retail\n规则、工具、数据库目标','信息缺失时，错误判断\n是否影响退款或换货'],['通信故障排查','τ²-bench Telecom\n用户与 Agent 共同操作','用户执行情况不明确时，\n后续诊断是否越走越偏'],['旅行规划','TravelPlanner\n1,225 个需求、约束检查','预算或检索信息有误，\n是否影响后续行程决定'],['代码协作与运维','MBPP-Plus / Terminal-Bench-2\n可执行任务与测试','上游建议未经验证，\n是否影响代码或系统操作']],
'优先选能自动判定结果的任务；这些扩展方向不是原论文已经证明的结论。',old[8]['sources']+old[3]['sources'],old[8]['notes']+'\nTelecom依据tau2官方仓库：双方可操作共享环境。此处仅建议研究用户操作的不完全可见性，未声称原始任务内置此扰动。'))
d.append(t('更多微服务场景：作为独立验证系统','电商之外，可用不同业务结构检查方法是否仍然有效。',[
['场景 / 底座','已有系统提供什么','可测试的问题'],['酒店预订\nDeathStarBench','查询、推荐、预订\n及负载生成脚本','房态信息过时，\n是否导致错误预订判断'],['火车票交易\nTrain Ticket','座位、订单、支付等服务\n自动查询与调用追踪','跨服务状态不一致，\n是否影响改签或订单判断'],['电商公开对照\nOnline Boutique','商品、购物车、结账等\n可运行示例服务','同一信息扰动在另一套\n电商实现上是否产生类似影响']],
'这些底座通常还要补业务判定与风险评分；不是现成的不确定性传播标注集。',old[9]['sources'],old[9]['notes']))
d.append(t('建议：先做现有电商，再扩展 Agent','先利用已有系统减少搭建工作；具体起点取决于原架构是否含相应流程。',[
['阶段','最小实验','产出'],['第一步：一条交易流程','优先检查“支付结果不明”\n或“库存信息过时”是否可测','输入、真实状态、扰动位置、\n调用记录与业务结果'],['第二步：验证传播估计','同任务比较只看当前信息\n与考虑历史依赖的风险分数','风险判断是否更准、\n能否更早发现失败'],['第三步：加入 Agent','让客服或操作 Agent\n使用这些服务返回的信息','检验服务信息的不确定性\n是否影响 Agent 决策'],['第四步：换系统验证','选择酒店预订或 τ² 任务\n复用相同评价原则','检查结论能否超出\n电商和 Healthcare 场景']],
'不用先搭庞大系统，也不预设传播规律；用受控对照与独立业务验收检验假设。',refs([old[3],old[8],old[9]]),
'本页是未实施的研究建议，非已验证论文创新。任务结果与概率准确性需分开评估，概率可用Brier/ECE等适用指标，失败排序可用AUROC，记录成本与提前量。不能把任务成功率、排序效果与校准等同。共享外部因素、重试与并发均可能混淆依赖，因此受控扰动只提供干预证据，不自动给出每条边的因果真值。'))
(w/'content.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
s=(b/'work/agent-propagation-v2/build.mjs').read_text().replace('agent-propagation-v2','agent-propagation-short').replace('agent-uncertainty-research-findings.pptx','uncertainty-research-short.pptx').replace('explicitTotalSlideCount:11','explicitTotalSlideCount:8')
s='\n'.join(x for x in s.splitlines() if not x.startswith('const refs='));(w/'build.mjs').write_text(s)
