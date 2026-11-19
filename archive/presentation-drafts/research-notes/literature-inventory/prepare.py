import pathlib,json
b=pathlib.Path('/Users/whytomato/Documents/Codex/2026-09-09/diao');w=b/'work/literature-inventory';p=json.loads((b/'work/propagation-polished/content.json').read_text());v=json.loads((b/'work/agent-propagation-v3/content.json').read_text());s=json.loads((b/'work/se-research/content.json').read_text())
def page(title,sub,rows,src,notes,bottom='“公开”指已核对的材料；“未核实”不表示未开源。完整题名与链接见备注。'):
 return dict(title=title,sub=sub,table=[['论文','数据集 / 案例','公开情况','领域、工业来源与不确定性']]+rows,sources=src,notes=notes,bottom=bottom)
def refs(z):return list(dict.fromkeys(x for r in z for x in r['sources']))
def notes(z):return '\n\n'.join(r['title']+'\n'+r.get('notes','') for r in z)
d=[]
d.append(page('参考论文：系统建模与 CPS 测试','共整理 19 篇：你提供的 2 篇，以及此前调研的 17 篇。只介绍文献与所用材料。',[
['PSUM-SysML v2\n用户提供','7 个模型案例：\n1 个构造案例 + 6 个公开模型；\n提供原始模型和扩展模型。','公开：模型、实现材料\n与约束，GPL-3.0。\n专用工具仍在开发。','领域：系统工程。\n案例性质：模型案例，\n未核实为工业部署。\n关注：不确定来源与影响关系。'],
['UncerTest\n用户提供','GeoSports 运动监测、\n自动化仓库，共 5 个用例；\n仓库设备包含模拟与仿真。','已有论文全文；\n完整工具、工业数据\n开放情况未核实。','领域：运动监测、仓储 CPS。\n工业来源：是，2 个案例。\n关注：不确定环境中的\n未知行为与测试生成。']],p[1]['sources']+['https://github.com/WSE-Lab/PSUM-SysMLv2'],p[1]['notes']+'\n2026-09-10核对WSE-Lab/PSUM-SysMLv2：仓库含case-studies/realization，GPL-3.0，专用ModelCopilot工具仍在开发。', '工业案例、公开模型和仿真环境是不同材料；这里按论文说明分别标注。'))
d.append(page('测试研究：Web 服务与行为模型','这两篇关注不确定参数和测试选择，未直接验证跨组件的传播预测。',[
['HYPpOTesT\niFM 2019','U-Store：6 个服务；\n前端、用户、购物车、商品、\n配送、支付。后两者为模拟组件。','应用源码公开：\nustore-exemplar。\n论文工具链完整开放\n情况未核实。','领域：电商 Web 服务。\n工业来源：研究样例。\n关注：服务失败率、延迟等\n质量参数的不确定性。'],
['Uncertainty-aware\nExploration in MBT\nICST 2021','SafeHome、TAS、电商模型；\n另有 9 个合成系统，\n最多 10,000 条转换。','公开：mbt-module\n代码与模型；\nZenodo 实验结果。','领域：安防、远程服务、电商。\n工业来源：文献模型与合成例。\n关注：未知转换概率，\n通过测试减少参数估计误差。']],s[4]['sources']+s[2]['sources'],notes([s[4],s[2]])))
d.append(page('传播研究：性能与系统可靠性','使用模型或可运行软件，把输入参数的不确定性带入系统级结果。',[
['性能传播 / PCE\nJSS 2018','3 个案例：\n电商分层排队网络模型；\nEmulab 中运行的 JPetStore；\n流处理程序 WordCount。','JPetStore 原项目开源；\n论文完整代码与实验\n数据包未核实。','领域：电商、流处理。\n工业来源：研究基准，\n并非生产系统部署案例。\n关注：参数到性能分布的传播。'],
['FACT\nTACAS 2016','5 类参数化模型：Web、TAS、\n低功耗无线总线、重传协议、\nZeroconf 地址选择协议。','论文给出工具和案例站点；\n当前完整下载可用性、\n代码许可未核实。','领域：Web、远程服务、通信。\n工业来源：模型案例集。\n关注：转换概率的不确定性\n对系统属性置信区间的影响。']],p[2]['sources']+p[4]['sources'],notes([p[2],p[4]])))
d.append(page('传播研究：编程与终端任务','Agent 是被测对象；这里关注历史信息和步骤依赖带来的不确定性。',[
['PropUQ-MAS\n2026.08 预印本','MBPP-Plus：Python 函数题，\n含需求、参考代码、执行测试；\n另用 GSM8K、MedQA。','公开：任务基准、\n论文方法代码。\n论文抽样数未单列。','领域：编程、数学、医学问答。\n工业来源：学术任务集。\n关注：多个 Agent 间\n上游风险的继承。'],
['RUPA\n2026.08 预印本','Terminal-Bench-2：终端环境\n与验收测试；另用 τ²-bench、\nGAIA 工具交互任务。','公开：任务基准、\n论文方法代码。\n有效轨迹数未单列。','领域：终端操作、综合助手。\n工业来源：任务基准。\n关注：推理、工具与反馈\n之间的依赖和风险传播。'],
['Coding\nSelf-Correction\nICLR 2026 Workshop','SWE-Rebench：\n仓库问题、代码与补丁验收；\n本次未核实抽样数量。','公开基准；论文全文\n直连访问受限。\n方法代码未核实。','领域：仓库级代码修复。\n真实仓库任务，非部署案例。\n关注：修复步骤累积风险\n与不确定时的重新尝试。']],refs(v[2:5]),notes(v[2:5])))
d.append(page('传播研究：多步决策与检索问答','三篇复用 OS 或问答任务，关注前序步骤和模块的不确定性。',[
['UProp\n2025.06 预印本','AgentBench-OS 144 题；\nHotpotQA 抽 500 题；\nStrategyQA 抽 200 题。','任务基准公开；\n论文方法代码\n开放情况未核实。','领域：Linux 操作、问答。\n工业来源：学术任务集。\n关注：当前步骤的不确定性\n与从前序步骤继承的部分。'],
['SAUP\nACL 2025','HotpotQA 2,000 题；\nStrategyQA 229 题；\nMMLU 每子任务 10 题。','数据集、正式论文公开；\n论文方法代码\n开放情况未核实。','领域：检索问答。\n工业来源：学术任务集。\n关注：结合步骤情境\n汇总多步不确定性。'],
['Bayesian RAG\n2026.07 预印本','HotpotQA、StrategyQA\n各抽 200 题；\n流程含规划、评估和生成模块。','原始数据集公开；\n论文方法代码、\n抽样清单未核实。','领域：多跳检索问答。\n工业来源：概念验证实验。\n关注：模块信号汇总后的\n不确定性与错误判断。']],refs(v[5:7]),notes(v[5:7])))
d.append(page('相关研究：Agent 的逐步置信度','关注不确定性量化与评估；应用领域不限于软件开发。',[
['Agentic Uncertainty\nQuantification\n2026.01 预印本','ALFWorld 家务模拟；\nWebShop 网页购物；\nDeepResearch Bench\n100 个研究任务。','基准已有公开入口；\n论文方法代码与\n完整执行记录未核实。','领域：家务、购物、研究助手。\n工业来源：基准与模拟环境。\n关注：长任务中的不确定性\n记忆和反思。'],
['Proper Scoring Rules\nfor Agentic UQ\n2026.05 预印本','StrategyQA、HotpotQA；\nτ²-bench 工具交互；\nWebShop 网页购物。','基准已有公开入口；\n论文方法代码与\n完整执行记录未核实。','领域：问答、客服、购物。\n工业来源：学术任务集。\n关注：每一步报告的成功概率\n是否可信，如何给过程评分。']],v[12]['sources'],v[12]['notes']))
d.append(page('相关研究：软件开发中的不确定性','这两篇研究代码修复或协作开发，不能统一归为传播 benchmark。',[
['Agentic Uncertainty\nReveals Agentic\nOverconfidence\n2026.02 预印本','SWE-bench Pro\n随机抽 100 个修复任务；\n记录开始前、过程中和\n完成后的成功概率判断。','使用公开任务基准；\n论文方法代码与\n完整轨迹未核实。','领域：仓库级代码修复。\n真实仓库任务，非部署案例。\n关注：成功概率被高估；\n多 Agent 传播列为未来工作。'],
['UA-ChatDev\n2026.07 预印本','SRDD：1,200 个软件需求，\n5 类应用各 240 条；\n由设计、编码和测试角色协作。','论文可访问；\nSRDD 数据包与\n方法代码未核实。','领域：软件生成。\n工业来源：需求任务集，\n未核实为企业项目数据。\n关注：不确定时触发验证。']],v[13]['sources'],v[13]['notes']))
d.append(page('相关研究：需求不明确与需求建模','这些研究关注信息缺失、指令歧义或尚未确定的功能选择。',[
['ClarifyCodeBench\n2026.07 预印本','419 道编程题，人工删去\n必要信息；配标准追问与回答，\n使用原题隐藏测试。','公开：419 题和代码。\n隐藏测试需从原始\nLiveCodeBench 获取。','领域：编程需求澄清。\n工业来源：编程题改造集。\n关注：需求缺失与歧义，\n不直接测量传播。'],
['UnderSpecBench\n2026.07 预印本','69 类 DevOps 任务，\n每类 32 种指令版本，\n共 2,208 个提示。','论文可访问；\n完整任务包与\n运行代码未核实。','领域：DevOps 操作。\n工业来源：构造的任务族。\n关注：目标和操作范围不清，\n导致猜测或越界执行。'],
['Three-Valued\nUncertainty Scoring\n2026.07 预印本','37 个项目描述，\n覆盖 11 类应用；\n配已有的 OOMRAM 功能模型。','论文可访问；\n完整案例包与\n方法代码未核实。','领域：需求配置与建模。\n工业来源：小规模构造案例。\n关注：有依据、未确定或\n违反结构约束的功能选择。']],refs(v[14:16]),notes(v[14:16])))
assert len(d)==8
(w/'content.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
x=(b/'work/propagation-polished/build.mjs').read_text().replace("W=B+'/work/propagation-polished'","W=B+'/work/literature-inventory'").replace('uncertainty-propagation-polished.pptx','uncertainty-literature-inventory.pptx').replace('[200,230,230,500]','[220,330,260,350]').replace('fontSize:22,color:r===0','fontSize:21,color:r===0')
(w/'build.mjs').write_text(x)
md=['# 不确定性文献与数据集清单','共19篇，按8页PPT组织。公开情况不等于已复现实验。']
for z in d:
 md+=['', '## '+z['title'],z['sub'],'']
 for r in z['table']:md+=[' | '.join(c.replace('\n','；') for c in r)]
 md+=['','来源：']+['- '+u for u in z['sources']]
(b/'outputs/uncertainty-literature-links.md').write_text('\n'.join(md))
