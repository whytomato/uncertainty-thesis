import json,pathlib
b=pathlib.Path('/Users/whytomato/Documents/Codex/2026-09-09/diao');w=b/'work/propagation-final';d=json.loads((b/'work/uncertainty-expanded/content.json').read_text())
def t(title,sub,table,bottom,sources,notes):return dict(title=title,sub=sub,table=table,bottom=bottom,sources=sources,notes=notes)
pce='https://pooyanjamshidi.github.io/resources/papers/uncertainty-propagation.pdf';fact='https://eprints.whiterose.ac.uk/109290/1/tacas2016_camera_ready.pdf'
d[1]['notes']+='\n\n补充测试方法（非直接传播验证）：\n'+d[2]['notes']+'\n'+'\n'.join(d[2]['sources']);d[1]['sources']+=d[2]['sources']
d[0]['title']='不确定性建模、测试与传播：研究主线'
d[0]['sub']='建模说明未知什么，测试收集证据；本版重点比较不确定性传播的三类实验。'
d[0]['table']=[['传播问题','从什么传播到什么','benchmark 检验什么'],['性能传播','负载、资源需求等参数不确定，\n影响响应时间、吞吐量等性能分布。\n被测对象可以是普通软件或微服务。','预测分布是否接近测量结果，\n以及达到相近精度需要多少样本。\n对应：性能传播论文的 3 个案例。'],['可靠性传播','组件或状态转换概率估计不准，\n影响系统可靠性、成本等属性\n在指定置信水平下的取值范围。','根据模型和观测计算置信区间，\n检查需求能否在指定置信水平下成立。\n对应：FACT 的 5 类模型案例。'],['决策传播','上游信息或决策不可靠，\n影响后续判断和任务最终结果。\nAgent 是这类问题的一种被测对象。','考虑依赖后能否更准确地识别失败，\n是否能提前预警，代价有多大。\n对应：编程、终端和问答任务。']]
d[0]['bottom']='三类实验都研究上游不确定性对整体结果的影响，但输出量与验收指标不同。';d[0]['sources']+=[pce,fact]
d[2]=t('性能传播：电商、JPetStore 与 WordCount','An Efficient Method for Uncertainty Propagation in Robust Software Performance Estimation · JSS 2018',[
['比较项','benchmark 与实验设置','验证内容与论文结论'],['研究对象','研究参数变化带来的性能不确定性。\n例如负载、资源需求或处理配置变化，\n最终影响响应时间与吞吐量。','估计的是性能指标的分布，\n包括均值和离散程度；\n不只给出一个平均性能预测。'],['3 个案例','电商：使用分层排队网络模型。\nJPetStore：在 Emulab 中运行与测量。\nWordCount：运行流处理程序。','分别覆盖架构模型、受控部署\n和运行系统；性能结果来自\n模型分析或实际测量。'],['怎样比较','用多项式混沌展开（PCE）估计分布；\n与直接采样结果及蒙特卡洛方法比较，\n改变样本数量，并加入测量噪声。','案例中能较准确估计性能分布，\n较蒙特卡洛减少采样成本；\nWordCount 吞吐量在少样本时较差。']],
'限制：需要描述输入参数的分布；离散输入、样本不足和噪声会影响精度。',[pce,'https://arxiv.org/abs/1801.04644'],
'作者Aldeida Aleti、Catia Trubiani、André van Hoorn、Pooyan Jamshidi。§4–9核对。3案例不是同一种实测环境：电商LQN模型；JPetStore以JMeter驱动在Emulab部署；WordCount流处理。每次实验固定一组参数，跨实验变化。JPetStore每次15分钟并剔除非稳态部分，记录View Product平均响应时间、吞吐量与资源利用率。WordCount Table12吞吐量误差随样本减少显著增大，1000样本约0.032，100样本0.30；不能泛称少样本总是准确。论文总体报告相对蒙特卡洛最高节省225小时，属特定实验，不推广为通用加速比例。输入分布及模型近似是假设，不能作为真实系统传播规律的先验真值。')
d[4]=t('可靠性传播：FACT 的 5 类模型案例','FACT: A Probabilistic Model Checker for Formal Verification with Confidence Intervals · TACAS 2016',[
['比较项','benchmark 与实验设置','验证内容与论文结论'],['研究对象','状态转换概率未知，\n但可以获得转换次数等观测。\n用参数化马尔可夫链描述系统。','将参数估计的不确定性，\n计入系统可靠性、性能、成本等\n属性的置信区间。'],['5 类案例','Web 应用、远程服务系统 TAS，\n低功耗无线总线 LWB、重传协议 BRP，\n以及地址选择协议 Zeroconf。','材料包含参数化模型、待验证属性\n及实验结果；这是模型验证案例集，\n不是 5 套生产系统的实测日志。'],['怎样判断','根据观测计算属性的置信区间，\n检查需求在指定置信水平下是否成立；\n同时报告表达式与区间计算耗时。','案例中，单点估计看似满足需求，\n在较高置信要求下却未必能确认。\n区间能暴露单点结果隐藏的不确定性。']],
'FACT 的结论受模型、观测与统计假设约束；它不提供任意实际系统的保证。',[fact,'https://eprints.whiterose.ac.uk/id/eprint/109290/'],
'作者Radu Calinescu、Kenneth Johnson、Colin Paterson。依据TACAS2016原文§5 Table1及结论，官方仓库可索引全文。案例Web/TAS/LWB/BRP/Z。输入是参数化马尔可夫链以及未知转换概率的观测；属性用PCTL及奖励形式表达。Table1包括Web 13参数、TAS6、LWB2、BRP4、Z4。结果报告代数表达式计算时间与CI合成时间。未运行工具或复现实验，未证实现存案例下载站点可用，故不声称全部数据现可下载。这里把参数统计不确定性到系统属性区间的计算归入传播方向，是调研分类，不声称论文标题使用propagation。')
d[6]['table'][1]=['性能分布变化','让用户负载或服务处理时间变化，\n保留负载设置、调用与端到端耗时；\n用不同实验记录输入与输出。','检验预测的响应时间分布\n是否接近实际测量；\n比较精度、采样数和测试成本。']
d[6]['table'][3]=['整体可靠性估计','从调用结果估计组件成功概率，\n保留样本数量和统计不确定性；\n检查组合模型是否符合实际流程。','计算系统成功概率的可信范围，\n结合独立运行结果检查估计，\n避免只报告一个成功率。']
d[6]['bottom']='以上为拟设计的电商实验：性能分布、可靠性区间、决策风险分别评价。';d[6]['sources']+=[pce,fact];d[6]['notes']+='\n新增性能与可靠性行是拟设计实验，非已实现功能；不假定服务独立，不把统计区间覆盖保证脱离模型条件使用。'
d[7]['table'][1][1]='先选一种研究量：性能分布、\n系统可靠性区间或决策失败风险。\n不将三种量混成一个不确定性分数。'
d[7]['table'][3][1]='依据研究量选择对照：直接采样、\n单点参数估计或仅用当前信息。\n保持任务与数据条件一致。'
d[7]['table'][3][2]='分别比较分布误差、区间性质\n或失败识别效果，并记录成本。\n不跨论文直接比较“准确率”。'
d[7]['bottom']='建模与测试论文提供实验思路；传播论文提供输出量、对照方法和评价依据。'
(w/'content.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));x=(b/'work/uncertainty-expanded/build.mjs').read_text().replace("W=B+'/work/uncertainty-expanded'","W=B+'/work/propagation-final'").replace('software-uncertainty-expanded-final.pptx','uncertainty-propagation-revised-8slides.pptx');(w/'build.mjs').write_text(x)
