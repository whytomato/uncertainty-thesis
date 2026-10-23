# 不确定性文献与数据集清单
共19篇，按8页PPT组织。公开情况不等于已复现实验。

## 参考论文：系统建模与 CPS 测试
共整理 19 篇：你提供的 2 篇，以及此前调研的 17 篇。只介绍文献与所用材料。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
PSUM-SysML v2；用户提供 | 7 个模型案例：；1 个构造案例 + 6 个公开模型；；提供原始模型和扩展模型。 | 公开：模型、实现材料；与约束，GPL-3.0。；专用工具仍在开发。 | 领域：系统工程。；案例性质：模型案例，；未核实为工业部署。；关注：不确定来源与影响关系。
UncerTest；用户提供 | GeoSports 运动监测、；自动化仓库，共 5 个用例；；仓库设备包含模拟与仿真。 | 已有论文全文；；完整工具、工业数据；开放情况未核实。 | 领域：运动监测、仓储 CPS。；工业来源：是，2 个案例。；关注：不确定环境中的；未知行为与测试生成。

来源：
- /Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf
- /Users/whytomato/Desktop/论文/uncertest_jss_full.pdf
- https://cs.unibg.it/gargantini/research/papers/ifm2019.pdf
- https://github.com/SELab-unimi/ustore-exemplar
- https://cs.unibg.it/gargantini/research/papers/ICST_2021_uncert.pdf
- https://github.com/SELab-unimi/mbt-module
- https://doi.org/10.5281/zenodo.4095279
- https://github.com/WSE-Lab/PSUM-SysMLv2

## 测试研究：Web 服务与行为模型
这两篇关注不确定参数和测试选择，未直接验证跨组件的传播预测。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
HYPpOTesT；iFM 2019 | U-Store：6 个服务；；前端、用户、购物车、商品、；配送、支付。后两者为模拟组件。 | 应用源码公开：；ustore-exemplar。；论文工具链完整开放；情况未核实。 | 领域：电商 Web 服务。；工业来源：研究样例。；关注：服务失败率、延迟等；质量参数的不确定性。
Uncertainty-aware；Exploration in MBT；ICST 2021 | SafeHome、TAS、电商模型；；另有 9 个合成系统，；最多 10,000 条转换。 | 公开：mbt-module；代码与模型；；Zenodo 实验结果。 | 领域：安防、远程服务、电商。；工业来源：文献模型与合成例。；关注：未知转换概率，；通过测试减少参数估计误差。

来源：
- https://cs.unibg.it/gargantini/research/papers/ifm2019.pdf
- https://github.com/SELab-unimi/ustore-exemplar
- https://cs.unibg.it/gargantini/research/papers/ICST_2021_uncert.pdf
- https://github.com/SELab-unimi/mbt-module
- https://doi.org/10.5281/zenodo.4095279

## 传播研究：性能与系统可靠性
使用模型或可运行软件，把输入参数的不确定性带入系统级结果。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
性能传播 / PCE；JSS 2018 | 3 个案例：；电商分层排队网络模型；；Emulab 中运行的 JPetStore；；流处理程序 WordCount。 | JPetStore 原项目开源；；论文完整代码与实验；数据包未核实。 | 领域：电商、流处理。；工业来源：研究基准，；并非生产系统部署案例。；关注：参数到性能分布的传播。
FACT；TACAS 2016 | 5 类参数化模型：Web、TAS、；低功耗无线总线、重传协议、；Zeroconf 地址选择协议。 | 论文给出工具和案例站点；；当前完整下载可用性、；代码许可未核实。 | 领域：Web、远程服务、通信。；工业来源：模型案例集。；关注：转换概率的不确定性；对系统属性置信区间的影响。

来源：
- https://pooyanjamshidi.github.io/resources/papers/uncertainty-propagation.pdf
- https://arxiv.org/abs/1801.04644
- https://eprints.whiterose.ac.uk/109290/1/tacas2016_camera_ready.pdf
- https://eprints.whiterose.ac.uk/id/eprint/109290/

## 传播研究：编程与终端任务
Agent 是被测对象；这里关注历史信息和步骤依赖带来的不确定性。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
PropUQ-MAS；2026.08 预印本 | MBPP-Plus：Python 函数题，；含需求、参考代码、执行测试；；另用 GSM8K、MedQA。 | 公开：任务基准、；论文方法代码。；论文抽样数未单列。 | 领域：编程、数学、医学问答。；工业来源：学术任务集。；关注：多个 Agent 间；上游风险的继承。
RUPA；2026.08 预印本 | Terminal-Bench-2：终端环境；与验收测试；另用 τ²-bench、；GAIA 工具交互任务。 | 公开：任务基准、；论文方法代码。；有效轨迹数未单列。 | 领域：终端操作、综合助手。；工业来源：任务基准。；关注：推理、工具与反馈；之间的依赖和风险传播。
Coding；Self-Correction；ICLR 2026 Workshop | SWE-Rebench：；仓库问题、代码与补丁验收；；本次未核实抽样数量。 | 公开基准；论文全文；直连访问受限。；方法代码未核实。 | 领域：仓库级代码修复。；真实仓库任务，非部署案例。；关注：修复步骤累积风险；与不确定时的重新尝试。

来源：
- https://arxiv.org/html/2608.22130v1
- https://github.com/yaokunliu/PropUQ-MAS
- https://huggingface.co/datasets/evalplus/mbppplus
- https://arxiv.org/html/2608.16002v1
- https://github.com/icip-cas/RUPA
- https://arxiv.org/abs/2601.11868
- https://openreview.net/attachment?id=KgQphSXJj4&name=pdf

## 传播研究：多步决策与检索问答
三篇复用 OS 或问答任务，关注前序步骤和模块的不确定性。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
UProp；2025.06 预印本 | AgentBench-OS 144 题；；HotpotQA 抽 500 题；；StrategyQA 抽 200 题。 | 任务基准公开；；论文方法代码；开放情况未核实。 | 领域：Linux 操作、问答。；工业来源：学术任务集。；关注：当前步骤的不确定性；与从前序步骤继承的部分。
SAUP；ACL 2025 | HotpotQA 2,000 题；；StrategyQA 229 题；；MMLU 每子任务 10 题。 | 数据集、正式论文公开；；论文方法代码；开放情况未核实。 | 领域：检索问答。；工业来源：学术任务集。；关注：结合步骤情境；汇总多步不确定性。
Bayesian RAG；2026.07 预印本 | HotpotQA、StrategyQA；各抽 200 题；；流程含规划、评估和生成模块。 | 原始数据集公开；；论文方法代码、；抽样清单未核实。 | 领域：多跳检索问答。；工业来源：概念验证实验。；关注：模块信号汇总后的；不确定性与错误判断。

来源：
- https://arxiv.org/html/2506.17419
- https://aclanthology.org/2025.acl-long.302/
- https://arxiv.org/html/2412.01033
- https://arxiv.org/html/2607.00972

## 相关研究：Agent 的逐步置信度
关注不确定性量化与评估；应用领域不限于软件开发。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
Agentic Uncertainty；Quantification；2026.01 预印本 | ALFWorld 家务模拟；；WebShop 网页购物；；DeepResearch Bench；100 个研究任务。 | 基准已有公开入口；；论文方法代码与；完整执行记录未核实。 | 领域：家务、购物、研究助手。；工业来源：基准与模拟环境。；关注：长任务中的不确定性；记忆和反思。
Proper Scoring Rules；for Agentic UQ；2026.05 预印本 | StrategyQA、HotpotQA；；τ²-bench 工具交互；；WebShop 网页购物。 | 基准已有公开入口；；论文方法代码与；完整执行记录未核实。 | 领域：问答、客服、购物。；工业来源：学术任务集。；关注：每一步报告的成功概率；是否可信，如何给过程评分。

来源：
- https://arxiv.org/html/2601.15703
- https://arxiv.org/html/2605.24756

## 相关研究：软件开发中的不确定性
这两篇研究代码修复或协作开发，不能统一归为传播 benchmark。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
Agentic Uncertainty；Reveals Agentic；Overconfidence；2026.02 预印本 | SWE-bench Pro；随机抽 100 个修复任务；；记录开始前、过程中和；完成后的成功概率判断。 | 使用公开任务基准；；论文方法代码与；完整轨迹未核实。 | 领域：仓库级代码修复。；真实仓库任务，非部署案例。；关注：成功概率被高估；；多 Agent 传播列为未来工作。
UA-ChatDev；2026.07 预印本 | SRDD：1,200 个软件需求，；5 类应用各 240 条；；由设计、编码和测试角色协作。 | 论文可访问；；SRDD 数据包与；方法代码未核实。 | 领域：软件生成。；工业来源：需求任务集，；未核实为企业项目数据。；关注：不确定时触发验证。

来源：
- https://arxiv.org/html/2602.06948
- https://arxiv.org/html/2607.02186v1

## 相关研究：需求不明确与需求建模
这些研究关注信息缺失、指令歧义或尚未确定的功能选择。

论文 | 数据集 / 案例 | 公开情况 | 领域、工业来源与不确定性
ClarifyCodeBench；2026.07 预印本 | 419 道编程题，人工删去；必要信息；配标准追问与回答，；使用原题隐藏测试。 | 公开：419 题和代码。；隐藏测试需从原始；LiveCodeBench 获取。 | 领域：编程需求澄清。；工业来源：编程题改造集。；关注：需求缺失与歧义，；不直接测量传播。
UnderSpecBench；2026.07 预印本 | 69 类 DevOps 任务，；每类 32 种指令版本，；共 2,208 个提示。 | 论文可访问；；完整任务包与；运行代码未核实。 | 领域：DevOps 操作。；工业来源：构造的任务族。；关注：目标和操作范围不清，；导致猜测或越界执行。
Three-Valued；Uncertainty Scoring；2026.07 预印本 | 37 个项目描述，；覆盖 11 类应用；；配已有的 OOMRAM 功能模型。 | 论文可访问；；完整案例包与；方法代码未核实。 | 领域：需求配置与建模。；工业来源：小规模构造案例。；关注：有依据、未确定或；违反结构约束的功能选择。

来源：
- https://github.com/fangz-cs/ClarifyCodeBench
- https://arxiv.org/html/2607.02294v1
- https://arxiv.org/abs/2607.00711
- https://arxiv.org/html/2607.26220v1