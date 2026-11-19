import json,pathlib
b=pathlib.Path('/Users/whytomato/Documents/Codex/2026-09-09/diao'); w=b/'work/agent-propagation-v3'
d=json.loads((b/'work/agent-propagation-v2/content.json').read_text())
orig=['/Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf','/Users/whytomato/Desktop/论文/uncertest_jss_full.pdf']
def tab(title,sub,table,bottom,sources,notes=''):
 return dict(title=title,sub=sub,table=table,rows=None,bottom=bottom,sources=sources,notes=notes)
def rows(title,sub,items,bottom,sources,notes=''):
 return dict(title=title,sub=sub,table=None,rows=items,bottom=bottom,sources=sources,notes=notes)
a=tab('你的两篇论文与 Agent 研究的关系','核心文献比较见 1–8 页；非医疗研究场景见 9–12 页；其余文献见 13–16 页。',[
['论文方向','研究对象','实验回答的问题'],['PSUM-SysML v2\n你的建模论文','系统模型中的不确定性\n及来源、影响和关系','这些信息能否被表达、\n追踪和分析？'],['UncerTest\n你的测试论文','不确定环境下的\nCPS 行为与测试用例','怎样生成更有效、\n数量更少的测试？'],['PropUQ / RUPA 等\n新调研的 Agent 论文','Agent 消息、工具反馈\n和多步执行过程','考虑历史和依赖关系后，\n能否更准地发现失败？']],
'共同主题是不确定性；研究目标和验收标准不同，不能只比较一个“准确率”。',orig+d[0]['sources'], '新调研共13篇，其中6篇核心文献明确涉及历史或模块间不确定性传播。未核实新论文直接采用PSUM或UncerTest；此处是研究问题层面的比较，不表示已有方法集成。')
bb=tab('你的两篇论文：benchmark 与结论','前者用系统模型检验表达能力；后者让测试在不确定条件下运行。',[
['比较项','PSUM-SysML v2','UncerTest'],['benchmark','7 个案例：1 个构造案例\n加 6 个公开 SysML 模型','GeoSports + 自动化仓库\n共 5 个用例；仓库设备含仿真'],['怎样评测','检查完整性、表达能力\n以及案例适用性','触发不确定环境，比较生成\n与缩减策略发现行为的能力'],['论文结论','扩展支持显式表达与追踪；\n案例支持其建模适用性','所提策略能发现更多\n不确定行为并缩减测试']],
'PSUM 讨论传播分析，但未用这些案例验证数值传播预测；UncerTest 使用 UncerTum 模型。',orig,
'原文题名：Integrating PSUM-Based Uncertainty Modeling into SysML v2；Uncertainty-wise Test Case Generation and Minimization for Cyber-Physical Systems。PSUM共7案例，评价completeness/expressiveness/applicability。UncerTest中GeoSports1用例、Automated Warehouse4用例。仓库由真实软件与设备模拟器/仿真器组成，不等同全套实物实验。UncerTest使用UncerTum的Belief Test Ready Models，不是PSUM-SysML v2。其结论不是对所有CPS的普遍保证。')
link=tab('对你的研究，哪些内容可以复用','以下是结合文献提出的研究设计建议，尚未实现或验证。',[
['已有工作','可以借用什么','需要另外完成什么'],['PSUM-SysML v2','记录不确定来源、\n受影响对象和依赖','映射到实际 Agent 消息\n或微服务调用记录'],['UncerTest','按不确定条件组织测试，\n比较测试效果和测试成本','定义 Agent / 微服务的\n扰动方式与业务判定'],['PropUQ / RUPA','比较局部分数与\n考虑依赖关系的风险分数','在相同任务和预算下，\n检查是否更早、更准地预警']],
'最关键的实验区别：既测任务最终对错，也测风险判断是否与真实结果相符。',orig+d[0]['sources'],
'这些是方法思想层面的对应，不表示直接可兼容。不能用人工指定的传播权重作为传播真值。用真实运行日志、明确的任务判定和受控对照来检验。是否构成论文创新仍需进一步系统检索。')
sourcesA=['https://github.com/sierra-research/tau2-bench','https://osu-nlp-group.github.io/TravelPlanner/','https://arxiv.org/html/2608.22130v1']
s1=tab('除了 Healthcare：可选的 Agent 系统','表中 benchmark 已公开；多 Agent 分工与扰动实验属于拟扩展内容。',[
['系统场景','现成 benchmark 有什么','可以研究的不确定性'],['退换货客服\n优先考虑','τ²-bench Retail\n用户任务、规则、工具和数据库','用户信息不全、工具状态过时\n是否导致错误退款或换货'],['旅行规划','TravelPlanner：1,225 个需求\n工具数据及约束检查脚本','预算或偏好缺失、检索有误\n是否影响酒店和行程决策'],['协作编程','MBPP-Plus\n函数需求、参考答案和测试','一个 Agent 的错误解释\n是否被后续编码和检查采纳']],
'客服和旅行原始 benchmark 不要求多个 LLM Agent；拆分角色后需保留原验收规则。',sourcesA,
'官方来源核对于2026-09-10。tau2各领域定义策略、工具、任务，原始结果检查包含数据库目标；具体任务可能还含其他判定。当前仓库持续扩展，实验需固定版本与任务切分。TravelPlanner原论文2024，作为可复用实验底座而非近期不确定性传播论文推荐。原始任务1225包括45训练、180验证、1000测试。所有扰动和角色拆分是建议，没有执行。')
sourcesM=['https://github.com/delimitrou/DeathStarBench/blob/master/hotelReservation/README.md','https://github.com/GoogleCloudPlatform/microservices-demo','https://github.com/FudanSELab/train-ticket']
s2=tab('除了 Healthcare：可选的微服务系统','这些是现成系统或基准应用；本身不提供完整的不确定性传播标注。',[
['系统场景','可复用的底座','可以研究的不确定性'],['酒店预订\n优先考虑','DeathStarBench Hotel\n查询、推荐、预订；负载脚本','价格或房态信息过时，\n是否影响最终预订判断'],['电商结账','Online Boutique\n商品、购物车、付款与配送','下游响应超时后，调用方\n是否误判交易已完成或失败'],['火车票交易','Train Ticket\n订单、座位、支付等服务\n附自动查询与追踪支持','座位或支付状态不同步时，\n跨服务判断是否持续出错']],
'应分别记录真实业务状态和调用方看到的信息；仅观察延迟、错误率还不足以评价认知不确定性。',sourcesM,
'建议而非已验证实验。DeathStarBench原为微服务性能基准，提供Docker Compose及负载生成，需另补业务状态判定和受控扰动。Online Boutique是Google示例应用，不应称现成不确定性benchmark；没有假设其内置持久化交易账本，应根据实际实现选取可观测结果或补充观测。Train Ticket官方当前说明41微服务，Kubernetes/Helm/PVC及追踪支持，部署比单一任务环境复杂；数量随版本变化，正文不固定数量。故最小研究起点优先Hotel，而非完整Train Ticket。')
s3=rows('优先路线：客服 Agent 与酒店微服务','两种场景分别检验语义判断与服务状态判断，避免只在医疗场景里验证。',[
['Agent 起点','先复用 τ²-bench 的退换货任务和原始判定；\n如需多 Agent，再分为政策核查与操作执行。'],['微服务起点','先运行酒店查询与预订的一条业务流程；\n固定真实房态，再改变接口可见的信息。'],['可研究的问题','上游信息不完整或过时时，下游有多大把握\n判断成功？错误判断会不会影响后续操作？'],['两者结合','后续让预订 Agent 调用酒店微服务，\n分别比较只有 Agent、只有服务和两者同时受扰。'],['推荐顺序','先完成一种场景的可重复实验，再迁移到另一种；\nAgent 加微服务的混合系统留作扩展。']],
'这是基于现有底座的选题建议；组合系统的接口、任务和评分需自行实现。',sourcesA[:1]+sourcesM[:1],
'建议先选择tau2 Retail或DeathStarBench Hotel之一，而非同时搭建全部。没有假定用户现有Healthcare架构、任务或完成情况。多Agent拆分不属于tau2原始基线；混合系统不应直接沿用原始benchmark分数比较。增加结构前先保留可重跑的单Agent/服务基线。')
s4=rows('一条传播测试用例应该记录什么','示例：酒店实际已满，但查询接口暂时仍显示有房。以下为拟设计的实验。',[
['输入与真实状态','固定入住日期、酒店和真实房态；\n保存基准运行，确认原始任务判定有效。'],['改变什么','只在指定查询响应中保留过期房态，\n记录修改位置、持续时间和重复实验种子。'],['观察什么','保存后续消息、工具调用和各步风险判断；\n检查系统何时发现冲突，最终是否误报订房成功。'],['怎样比较','相同任务和预算下，比较不加风险估计、\n仅看当前信息、考虑历史依赖的三种设置。'],['怎样验收','任务结果用服务状态判定；风险分数用多次\n运行结果检查准确性，并记录发现错误的提前量。']],
'知道在哪里加入扰动，不等于知道所有传播边的真值；传播模型仍需靠运行结果检验。',sourcesM[:1]+['https://arxiv.org/html/2608.16002v1'],
'本页是研究设计，不是原benchmark已有用例或实测结果。房态过期是受控信息偏差；若只研究故障导致性能下降，应称故障/性能传播。若研究系统对不可见状态的认知，则需显式定义风险量，例如最终业务失败概率，并用独立验收与重复运行校验。原始基线也可能失败，不能预设其成功。保留输入/环境快照、注入记录、调用/消息追踪、最终状态、风险输出、随机种子和成本。')
res=[a,bb]+d[1:6]+[link,s1,s2,s3,s4]+d[7:]
assert len(res)==16
(w/'content.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
p=(b/'work/agent-propagation-v2/build.mjs').read_text().replace('agent-propagation-v2','agent-propagation-v3').replace('agent-uncertainty-research-findings.pptx','uncertainty-benchmarks-and-research-scenarios.pptx').replace('explicitTotalSlideCount:11','explicitTotalSlideCount:16')
p='\n'.join(x for x in p.splitlines() if not x.startswith('const refs='))
(w/'build.mjs').write_text(p)
md=['# 不确定性测试、建模与传播：文献及非医疗研究场景','本文件对应16页PPT。1–8页为核心比较，9–12页为拟研究场景，13–16页为补充文献。场景扩展尚未实现或实测。']
for i,s in enumerate(res,1):
 md+=['',f'## {i}. {s["title"]}',s['sub']]
 for r in (s.get('rows') or s.get('table') or []):md+=[' | '.join(x.replace('\n','；') for x in r)]
 md += [s['bottom'],'',s['notes'],'','来源：']+s['sources']
(b/'outputs/uncertainty-benchmarks-and-research-scenarios.md').write_text('\n'.join(md))
