from pathlib import Path
import json
B=Path('/Users/whytomato/Documents/Codex/2026-09-09/diao')
r={
'black':'https://eprints.whiterose.ac.uk/id/eprint/120345/1/selecting-effective-black.pdf',
'icst':'https://cs.unibg.it/gargantini/research/papers/ICST_2021_uncert.pdf',
'metric':'https://cs.unibg.it/gargantini/research/papers/issre2018_special_issue_stvr20.pdf',
'ifm':'https://cs.unibg.it/gargantini/research/papers/ifm2019.pdf',
'icse':'https://michalis.famelis.info/wp-content/uploads/2009/12/icse121.pdf',
're':'https://www.cs.toronto.edu/~chechik/pubs/re12.pdf',
'mbt':'https://github.com/SELab-unimi/mbt-module',
'ustore':'https://github.com/SELab-unimi/ustore-exemplar',
'zenodo':'https://doi.org/10.5281/zenodo.4095279'}
def s(title,sub,rows,bottom,keys,notes):return dict(title=title,sub=sub,rows=rows,bottom=bottom,sources=[r[k] for k in keys],notes=notes)
d=[dict(title='软件工程不确定性测试与建模：6 篇论文',sub='4 篇测试研究、2 篇建模研究。聚焦它们实际使用的评估材料',table=[['论文（简称）','研究内容','实验对象'],['黑盒测试，ICST 2017','用模型的不确定性选择测试输入','8 个 Java 程序单元'],['感知不确定性的测试，ICST 2021','测试并估计未知行为概率','3 个业务案例、9 个合成模型'],['METRIC，STVR 2020','测试模型中的概率假设','TAS 服务系统的模拟实验'],['HYPpOTesT，iFM 2019','测试 Web 服务的未知质量参数','U-Store 电商应用'],['Partial Models，ICSE 2012','描述尚未决定的设计方案','UMLet 修复案例、随机模型'],['需求不确定性，RE 2012','表达尚未确定的需求','会议调度需求模型']],bottom='每篇的完整标题、案例内容和来源见后续页面。',sources=list(r.values())),
s('① 黑盒测试：8 个真实 Java 程序单元','Uncertainty-Driven Black-Box Test Data Generation · ICST 2017',[
['用了哪些程序','Commons Math 3.6 中 6 个单元，JodaTime 2.9.3 中 2 个单元'],
['具体测什么','数学函数、积分计算，以及日期间隔和周数换算'],
['测试材料长什么样','函数输入、原有单元测试，以及用 Major 1.6 生成的错误版本'],
['怎样比较','各方法从相同测试集开始，比较 60 轮后发现的错误版本数量']],
'不确定性来自“推断模型对程序行为不了解”。程序自身不必随机运行。',['black'],
'Table III、Section VI。8项：BesselJ.value、Binomial.binomialCoefficientDouble、DerivativeStructure.asinh、Gamma.regularizedGammaQ、Erf.erf、RombergIntegrator、Period.toStandardWeeks、Days.daysBetween。Table IV用DerivativeSin标签，与Table III不同，此处保留Table III。基线Random和ART。每轮生成1000候选，选择5项。论文旧材料链接尚未确认可访问。'),
s('② 模型测试：3 个业务案例和 9 个合成模型','Uncertainty-aware Exploration in Model-based Testing · ICST 2021',[
['业务案例','SafeHome 家庭安防、TAS 远程服务、电商 Web 应用'],
['模型有多大','论文报告：9–12 个状态、20–21 条转换，未知概率参数 4–7 个'],
['合成实验怎么构造','9 种模型规模，250–10,000 条转换。不确定转换占 20%、50%、80%'],
['测试怎么安排','业务案例每次预算 2,000 个测试，每种策略对每个案例重复 100 次']],
'评估概率估计误差、故障发现率和估计范围。论文提供代码及实验数据链接。',['icst','mbt','zenodo'],
'Section VI、Table II。先验设balanced/unbalanced。业务案例是文献规范的MDP实现，不是3套生产业务日志。当前仓库master与论文数目存在差异，见最后一页；不能直接认定当前文件为论文原始版本。'),
s('③ METRIC：TAS 远程服务系统的模拟实验','Model-based Hypothesis Testing of Uncertain Software Systems · STVR 2020',[
['案例是什么','TAS：组合医疗分析、药房、告警等远程服务的软件流程'],
['材料包含什么','行为模型、概率假设、Java 模拟程序及测试连接代码'],
['怎样设置不确定性','人为控制真实概率与初始猜测的差距，以及对初始猜测的信心'],
['实验规模','采样量 200–4,000，比较估计误差和测试成本。策略比较重复 1,000 次']],
'这是以 TAS 为背景的可控模拟实验。论文提供模型生成器和模拟器的仓库地址。',['metric'],
'Sections4、6、7，Listing1、TableIII。初始相对误差0.4/0.8/1.6，先验区间宽度0.15/0.10/0.05。论文地址：https://github.com/SELab-unimi/mdp-generator 和 https://github.com/SELab-unimi/mdp-simulator-monitored。未完整运行。与ICST2021复用TAS背景，不能计成新业务领域。'),
s('④ HYPpOTesT：可操作的电商网站 U-Store','HYPpOTesT: Hypothesis Testing Toolkit for Uncertain Service-based Web Applications · iFM 2019',[
['系统由什么组成','6 个服务：前端、用户、购物车、商品目录、配送和支付'],
['材料包含什么','Web 应用源码、行为模型、测试工具与结果。配送和支付使用模拟组件'],
['怎样设置不确定性','给服务设置失败率和随机延迟，再让 Selenium 操作网站收集结果'],
['实验怎么比较','用相同的 5,000 个测试预算，比较随机、历史和不确定性感知策略']],
'适合研究 Web 服务的不确定性测试。原文称为初步验证，实验范围主要是一个应用。',['ifm','ustore'],
'Table1、Sections2和4。单参数收敛演示约8000 tests，与比较实验5000 tests不同。参数由作者操控，不是从生产环境采集的不确定性数据。'),
s('⑤ 不完整模型：UMLet 缺陷修复与随机模型','Partial Models: Towards Modeling and Reasoning with Uncertainty · ICSE 2012',[
['真实软件案例','UMLet 图形建模工具：修复粘贴图形被其他图形遮住的问题'],
['评估材料','从代码提取类图和顺序图，再构造多个可选择的模型修复方案'],
['案例规模','顺序图 12 个对象、53 条消息。分析切片含 6 个项目类和 5 个库类'],
['另有合成实验','代表模型大小为 30 / 240 / 930 / 2,550 个元素，改变备选方案数量']],
'这里研究“设计尚未决定”的不确定性。评估对象是备选模型和约束，不是运行日志。',['icse'],
'SectionsV–VI，TablesII–III，Fig7。备选具体模型代表数量5/50/100/200。模型元素指节点和边，不是代码行数。真实项目共214类但只取切片，不得把整个项目规模当成实际实验规模。旧实验结果页面本次未确认可访问。'),
s('⑥ 需求建模：会议调度系统的需求案例','Managing Requirements Uncertainty with Partial Models · RE 2012',[
['案例是什么','会议调度：组织者、参与者、调度器之间的任务与依赖关系'],
['材料长什么样','需求目标图、UML 模型，以及模型之间的对应关系'],
['不确定内容','哪些角色执行任务、需要哪些信息、哪些模型元素还没有确定'],
['论文如何展示','用同一案例展示需求细化前后的模型，并检查细化是否有效']],
'这篇提供方法演示案例，没有成规模的独立测试集。适合参考建模方式。',['re'],
'原文Figures1–7、SectionsIII–VI及Conclusion。i*与UML模型，MAVO注记。不可声称工业验证或大型benchmark；未确认独立可执行数据包。与ICSE2012属于部分模型研究路线，但案例不同。'),
s('可以从哪些 benchmark 开始','按评估材料选择：真实程序、Web 应用、行为模型或需求模型',[
['函数级测试','ICST 2017 的 Commons Math / JodaTime：程序和错误版本'],
['Web 系统测试','iFM 2019 的 U-Store：网站、服务故障设置和自动化操作'],
['模型测试策略比较','ICST 2021：业务模型加合成模型，论文提供代码和结果数据'],
['设计与需求建模','ICSE 2012 的 UMLet 修复案例；RE 2012 的会议调度案例']],
'版本提醒：当前 SafeHome 样例是 9 状态、18 转换，与 ICST 2021 原文规模不同。',['black','icst','ifm','icse','re','mbt'],
'本次下载仓库提交e2a3c81c5c9bb83d8640090aae47fe9f9a0229c0中的safehome.jmdp、tas.jmdp、webapp.jmdp，统计9/18、12/21、11/21（状态/转换），均通过同一状态动作的概率和为1的静态检查。没有运行Java/R完整实验。SafeHome来源于较早文献，但本次纳入的是其他作者的ICST2021论文，不是用户提供的UncerTest。')]
(B/'work/se-research/content.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
src=(B/'work/benchmark-focus/build.mjs').read_text()
a=src.index('const ds=[');b=src.index('const p=Presentation.create',a)
src=src[:a]+"const ds=JSON.parse(await fs.readFile(W+'/content.json','utf8'));\n"+src[b:]
src=src.replace("W=B+'/work/benchmark-focus'","W=B+'/work/se-research'").replace('explicitTotalSlideCount:7','explicitTotalSlideCount:8').replace('outputs/paper-benchmarks.pptx','outputs/software-uncertainty-testing-modeling.pptx').replace('let widths=c===4?[200,230,230,500]:[330,570,260]','let widths=c===4?[200,230,230,500]:[370,395,395]')
(B/'work/se-research/build.mjs').write_text(src)
text='# 软件工程不确定性测试与建模：其他论文及 benchmark\n\n排除用户提供的 UncerTest 与 PSUM-SysMLv2，按直接研究不确定性测试或建模、且能核查评估材料的标准筛选。检索与材料检查日期：2026-09-10。这里不是穷尽式系统综述。\n\n'
for x in d[1:7]:
 text+='## '+x['title']+'\n\n'+x['sub']+'\n\n'
 for k,v in x['rows']:text+='- **'+k+'**：'+v+'\n'
 text+='\n'+x['bottom']+'\n\n'+x['notes']+'\n\n来源：'+', '.join('[原文或材料]('+u+')' for u in x['sources'])+'\n\n'
text+='## 复用证据与限制\n\n'+d[7]['notes']+'\n\n测试研究中的 TAS、SafeHome、电商背景有复用，六篇文章不等于六套完全独立的 benchmark。RE 2012 是说明案例，不应称为大规模基准。论文所用材料以原文实验章节为准，当前仓库中的其他样例不能自动计入论文实验。\n'
(B/'outputs/software-uncertainty-benchmark-notes.md').write_text(text)
