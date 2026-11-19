import json,pathlib
b=pathlib.Path('/Users/whytomato/Documents/Codex/2026-09-09/diao');w=b/'work/uncertainty-first';a=json.loads((b/'work/agent-propagation-short/content.json').read_text());v=json.loads((b/'work/agent-propagation-v3/content.json').read_text());s=json.loads((b/'work/se-research/content.json').read_text())
def t(title,sub,table,bottom,src=[],notes=''):return dict(title=title,sub=sub,table=table,bottom=bottom,sources=src,notes=notes)
d=[t('软件工程中的不确定性：建模、测试与传播','研究主题是不确定性；Agent、微服务和 CPS 都是可选被测系统。',[
['研究问题','具体关注什么','benchmark 要能检验什么'],['建模','哪些信息未知、来源在哪里，\n影响哪些对象和关系','能否完整表达、追踪\n并检查模型约束'],['测试','怎样选择测试，发现未知行为\n或减少对系统行为的疑问','同等预算下，发现多少问题，\n参数估计是否更准确'],['传播','上游信息或参数的不确定性\n如何影响下游及整体结果','考虑依赖后的估计\n是否符合实际运行结果']],
'选文献先看研究问题和实验设计，再看被测系统是否适合迁移。',v[0]['sources'],v[0]['notes'])]
d.append(v[1]);d[1]['title']='两篇参考论文：建模与测试的起点';d[1]['bottom']='两篇分别支持建模和测试设计；不能把案例适用性直接当成传播预测效果。'
d.append(t('不依赖 Agent 的不确定性测试研究','两项基础工作：重点借鉴实验设计，年份明确保留。',[
['比较项','HYPpOTesT · iFM 2019','Uncertainty-aware MBT\nICST 2021'],['研究对象','Web 服务未知的质量参数\n如支付成功率','行为模型中未知的\n状态转换概率'],['benchmark','U-Store 电商：6 个服务\n可设失败率、随机延迟\n策略比较各用 5,000 次测试','安防、远程服务、电商模型\n加 9 个合成系统\n业务案例各用 2,000 次测试'],['论文结论','本案例中，针对不确定部分\n选择测试，参数估计更准确','Distance 策略在业务案例中\n估计误差更小、故障发现更多']],
'两篇主要验证测试选择与参数学习；不能直接称为已验证的传播 benchmark。',s[4]['sources']+s[2]['sources'],s[4]['notes']+'\n'+s[2]['notes']+'\n完整题名：HYPpOTesT: Hypothesis Testing Toolkit for Uncertain Service-based Web Applications；Uncertainty-aware Exploration in Model-based Testing。2026-09-10重新核对原文结论。HYPpOTesT为单应用初步验证，参数学习优于随机/历史策略；ICST2021并非所有条件下Distance都最优，部分合成设置Frequency更好。模型驱动方法依赖显式模型与先验，作为文献事实介绍，不表示建议照搬人工模型。'))
d.append(t('传播研究实例：Agent 是一种被测对象','保留近期工作，关注它们怎样验证传播估计。',[
['论文','被测对象 / benchmark','结论'],['PropUQ-MAS · 2026','多 Agent 编程\nMBPP-Plus：函数需求与测试','加入上游消息信息，\n更容易识别中间和最终错误'],['RUPA · 2026','长过程终端操作\nTerminal-Bench-2：环境与测试','依赖关系有助于提前预警；\n去掉传播模块后效果下降'],['UProp · 2025','多步决策\nOS 144 题及问答抽样','后期继承风险往往占主导；\n按风险选答案改善 OS 表现']],
'这些结论限于相应实验；另外 10 篇 Agent / LLM 文献及证据保留在备注。',list(dict.fromkeys(x for z in a[1:4] for x in z['sources'])), '\n\n'.join(z['notes'] for z in a[1:4])))
d.append(t('benchmark 的三种形态','有案例、任务集或可运行系统，并不等于已有传播真值。',[
['材料形态','现有例子','适合验证什么'],['模型与案例集','PSUM 的 7 个案例\nICST 2021 的业务与合成模型','表达能力，或与设定概率\n对照的参数估计精度'],['可运行系统','UncerTest 的 CPS 案例\nHYPpOTesT 的 U-Store','受控环境变化下的行为，\n测试发现能力与测试成本'],['任务与验收集','MBPP-Plus、Terminal-Bench-2\n以及客服任务 τ²-bench','最终任务对错；增加过程记录\n后可检验风险预警效果']],
'任务答案、运行日志和受控扰动各有用途，都不自动提供逐条传播边的因果标签。',v[1]['sources']+s[2]['sources']+s[4]['sources']+a[5]['sources'], '本页为调研归纳，三种材料可以重叠。模型中设定的概率可用于可控实验，但对真实系统的适用性仍需另行验证。τ²-bench为任务底座，不能据此认定已经测量传播。') )
d.append(t('可选被测系统：按不确定性选择','Healthcare 与电商可继续使用；其他系统用于检验不同来源和业务结构。',[
['不确定性来源','候选系统 / 底座','可观察的结果'],['状态不完整或过时','电商、酒店预订、火车票\nU-Store / DeathStarBench / Train Ticket','订单、预订或支付状态\n是否被错误判断'],['感知与环境变化','Healthcare、仓库、家庭安防\nUncerTest 案例 / SafeHome 模型','缺失或噪声信息是否导致\n后续控制与告警错误'],['需求与规则不明确','客服、旅行、需求配置\nτ² / TravelPlanner / ClarifyCodeBench','是否澄清缺失条件，\n结果是否满足可核对规则'],['多步决策与工具反馈','编程或运维 Agent\nMBPP-Plus / Terminal-Bench-2','上游判断是否影响后续操作，\n风险能否在失败前被识别']],
'这里按实验问题归类，不是严格分类；每个系统可能同时包含多种不确定性。',list(dict.fromkeys(a[5]['sources']+a[6]['sources']+v[1]['sources']+s[2]['sources']+s[4]['sources'])),a[5]['notes']+'\n'+a[6]['notes']+'\nHealthcare仅依据用户描述作为已有候选场景，不假定任何具体架构。仓库设备含仿真，SafeHome在所引ICST2021中是行为模型；这些案例不都等于现成实体系统。候选扰动与研究问题为建议，非原文已实现的全部设置。'))
d.append(a[4]);d[6]['title']='电商示例：把不确定性变成可测问题'
d.append(t('最小研究方案：用实验检验不确定性','先固定一条业务流程，不预设必须使用 Agent 或人工传播模型。',[
['步骤','实验安排','怎样判断有效'],['定义研究量','选库存信息过时或支付结果未知；\n明确要估计什么风险','真实业务状态与\n系统可见信息分开保存'],['构造可重复测试','同任务设置正常与受扰版本，\n记录消息、调用和实际结果','扰动位置、强度和预算可控；\n最终结果有独立验收'],['比较方法','对比仅用当前信息与\n使用历史依赖的估计','分别检查估计准确性、\n故障发现能力和测试成本'],['跨系统验证','先用已有电商或 Healthcare；\n再选 Agent 或另一套微服务','检验结论适用范围，\n不把单一系统效果泛化']],
'PSUM 参考表达方式，UncerTest 参考测试设计，传播论文参考评估方法。',v[7]['sources'],v[7]['notes']+'\n'+a[7]['notes']))
assert len(d)==8
(w/'content.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));x=(b/'work/agent-propagation-v2/build.mjs').read_text().replace('agent-propagation-v2','uncertainty-first').replace('agent-uncertainty-research-findings.pptx','software-uncertainty-first-8slides.pptx').replace('explicitTotalSlideCount:11','explicitTotalSlideCount:8');x='\n'.join(z for z in x.splitlines() if not z.startswith('const refs='));(w/'build.mjs').write_text(x)
