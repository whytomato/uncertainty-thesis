# 归档行为学习诊断（附加实验）

2026-11-16 用户明确纠正：当前目标是系统行为建模，暂不研究不确定性。此目录的 OTel 故障窗口及 Petclinic 单操作样例，只是学习算法与证据保真诊断，不是系统行为模型的交付，也不能替代正常业务的多操作模型。

当前主线应覆盖业务操作、业务对象及关系、前后状态、可执行顺序、重复操作和正常业务拒绝条件。从真实执行记录生成模型，再用独立操作序列检验合并后的状态。暂不要求 SysML v2，不预设成功/失败/恢复状态，不将未知观测当作业务状态，不以接口目录、单次调用链或故障现象替代系统行为模型。

## 已执行的附加实验

- 冻结 11 份真实历史事件文件；manifest.json 记录来源、SHA256、可取得的运行结论。没有新启动业务服务。
- 投影出 7 个 OTel cart 故障窗口及 4 个 Petclinic owner 创建窗口。Petclinic 的 4 个窗口来自 2 次运行，不能当作 4 次独立运行。
- build.py 自动生成 I/O 前缀树：OTel 48 状态/47 边，Petclinic 16 状态/15 边。状态表示观测历史，输出保留回读；不是推断出的内部状态。只合并完全相同的抽象 I/O 前缀。
- learn.py 实跑 AALpy 2.0.0 run_k_tails，k=1、2，input_completeness=None。OTel 分别 3/5 状态，Petclinic 分别 2/4 状态。四个模型都能重放训练记录，也都接受归档未观测路径。新增路径是待验证假设，不能仅因未见过就判错。
- 未运行独立系统级一致性测试、12 轮 pilot 或 B1/B2/B3 比较。没有概率估计，也没有获得完整系统行为模型。

## 文件与复现

- fixtures/：不可修改的原始事件副本。
- manifest.json：证据来源及哈希。
- model.json：证据窗口、前缀树、实际时间和证据指针。
- learned-candidates.json：算法模型和最短未观测路径示例。
- tests/：真实归档回归及实际学习器回归。测试中的人为证据破坏属于回归测试，不是服务实测。
- test-results.txt：执行结果。

在本目录运行（依赖装入独立环境）：

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python learn.py
.venv/bin/python -m unittest discover -s tests -v
```

学习器警告模型输入不完备是保留未观测输入的结果；不能为了消除警告调用自动自环或 sink 补全。Onfsm.step 的随机选边不是实测概率，本实验不使用它估计概率。

## 已发现的边界

OTel 三个窗口在报错后约 10.75/11.29/11.09 秒读到数量 3；一个窗口到约 92.76 秒仍读到 2；一个在约 8.16 秒读到 2 后结束；另两个包含第二次 add，不能视为未再次写入的迟到结果。时间与环境未完全一致，因此输出分支不证明本质随机。

输入保留请求参数，仅把本轮目标标识替换为占位符。时间保留在每条边的证据中，但不参与前缀合并，因此模型是时间抽象后的模型。Petclinic 部分环境信息缺失，不能把初次请求输出不同直接解释为相同完整条件下非确定性。

旧 trace_to_behavior.py 按 verified/pass 边界输出 HTTP 片段，末尾未完成的片段不会形成旧模型；它也不学习状态等价关系。这是旧模型偏向可验收调用轨迹的结构原因。历史文件未删除或改写。本目录的回归禁止验收标签成为模型特征。

核对原始 result.json 后，旧 61 份模型中 58 份来自通过运行、3 份来自失败运行；旧审计侧表未标记的 7 份均来自通过的 Immich 运行。因此“只收成功运行”不成立。

本研究工作区没有 Git 根仓库或当前 PR；不能编造相对 main 的 PR 变更结论。

参考：
- https://github.com/DES-Lab/AALpy/wiki/Generalized-State%E2%80%90Merging-Framework
- https://github.com/DES-Lab/AALpy/wiki/SUL-Interface%2C-or-How-to-Learn-Your-Systems
