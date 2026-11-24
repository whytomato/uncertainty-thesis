# 从运行记录定位源码和条件分支

2026 年 11 月 25 日。给定一个观测字段和可检索的源码，找出可能发出该输出的语句，提取包住它的条件，再用受控执行区分多解、前置条件和下游读回。[七库 HTML 报告](../../reports/progress/2026-11-25/localization.html) · [逐项结果](results.json) · [通用定位入口](../../src/locate_record_branch.py)

## 直接用自己的记录

下面从整个 eShop 订单领域快照搜索，无需提供类、方法或行号。在仓库根目录执行：

```sh
python -X utf8 src/locate_record_branch.py --source experiments/2026-11-16/eshop-uml-behavior/source --records "experiments/2026-11-19-十系统状态与不确定性/状态与不确定性/证据/eshop-probe.jsonl" --field actual.events --kind event --output locations.json
```

源目录可重复传入。记录可以是 JSONL、JSON 对象或对象数组；字段路径按点分隔。类型为 `event`（领域事件）、`return`（字符串或枚举返回）、`field`（返回对象字段）、`message`（异常原文或有限插值模板）、`status`（显式设置的 HTTP 状态）。输出含观测行号、候选文件、源码行、直接包围的 if 条件、所属分支及源码哈希。给新的记录格式做适配时需要指定可比较的业务输出字段。字段缺失、空值、没有匹配和出现多解均保留。对事件列表检索返回所有元素匹配位置的并集，不重建事件次序。

## 实验怎么数

- eShop 使用 11 月 19 日的全部 1,274 条探针记录，只取 `actual.events`。Onyx 使用同批两组探针，包括一行内分别记录的两次删除结果。其余五库使用 11 月 23 日组件结果中有指定字段的所有行。选择的是 Immich 任务结果、OTel 与 AKS 回复状态、Banking 转账结果、WeKnora 错误文本。字段选择属于实验配置，观测没有携带候选代码地址。
- 一共 1,301 个观测值，按仓库、字段、类型和值合并为 23 组。搜索七个仓库的 **52 份已归档且语言受支持的源码**。选择已做过实验的组件便于核对；Onyx 搜索空间只有一个文件。另设混合源码对照，去掉仓库身份，在整个十月筛选源码、十一月组件集和订单领域快照的并集中重跑全部 23 组。
- Python 用 AST 识别返回和异常，其他三个后缀用分词与配对括号识别有限写法，例如 `AddDomainEvent(new T(...))`、`return JobStatus.X;`、`.status(n)` 和 `.code(n)`。缺少显式 if 的位置可能受早退、异常、循环、switch 或调用方控制。分词器只覆盖部分 C#/JS/TS 写法；不支持的后缀不参与索引，分隔符不匹配或 Python 解析失败单列在 `skipped`。HTTP 状态方法名和插值消息前缀都可能碰巧匹配其他代码。
- 47 组新执行分别是 eShop 25、OTel 6、Immich 5、Onyx 4、Banking 3、AKS 2、WeKnora 2。夹具手工指定原业务入口和受控依赖。定位器只得到实际输出与源码索引；核对阶段才使用执行文件及行号。没有重新部署七套服务。
- 可比较的轨迹按动作分组，只比较实际取真和取假的运行。若同一行的两组输出集合不相交，则保留该条件、两侧运行编号和未归类编号。一条轨迹里条件未执行或真、假都执行过时，该轨迹不为任一侧作证。分支对照只适用于该组输入；单侧出现、两侧结果有重叠的条件仍可能有业务意义。

## 各组件的执行证据

| 组件 | 本轮执行内容 | 核对方式 |
| --- | --- | --- |
| eShop | 从 5 种订单状态各调用 5 个原领域方法，清掉准备阶段事件 | C# 原版和插桩版的前后状态、领域事件、异常相同，记录目标调用中实际判断的条件 |
| Banking | 原转账方法依次收到成功/成功、借方拒绝、贷方拒绝 | 比较两版的 HTTP 请求顺序、载荷、返回或异常，记录借贷两处实际条件 |
| Immich | 编码原方法，分别保持配置、禁用搜索、隐藏资产、切换模型、移除预览 | TypeScript 原版与临时插桩版的任务结果和写入次数一致，判别实际返回行 |
| OTel | 原结账 API 处理成功、不同支付错误、无关异常、不同请求方法 | 两版响应状态和业务错误码一致，逐次记录条件值及返回行 |
| Onyx | 原删除与读回方法，SQLite，分别改变项目和助手引用 | Python 按源码行跟踪，返回带目标字段的响应对象时截断。独立数据库会话读状态，再次查询。另保留未截断轨迹检验时间方向 |
| AKS Store | 真实 JS 路由，队列边界分别接受和拒绝同一笔载荷 | 接受时从回复回调读调用栈，拒绝时核对异常及回复为空 |
| WeKnora | 原 SSE 消费方法读受控字节流，保持答案相同，加入或省去完整结束事件 | 读取真实异常原文和抛错行，对照保留原记录摘要时的空命中 |

## 复算

静态定位器只依赖 Python 标准库。完整实验在 Python 3.11、SQLAlchemy、requests、Node.js 22.20 和 PowerShell 7 下执行；C# 用 PowerShell 的 Add-Type 编译。保留 23 日组件夹具与 25 日订单夹具，临时文件只用于编译、插桩及隔离运行。以下命令在毕设仓库根目录执行：

```sh
python -X utf8 experiments/2026-11-25-record-localization/run.py
python -X utf8 experiments/2026-11-25-record-localization/build_report.py
python -X utf8 -m unittest discover -s tests -v
```

`results.json` 的 `groups` 记录每种输出的计数、最多三条归档见证和全部候选。JSONL 的行号与组件 JSON 的 cases 数组位置均从 1 计数。`sources` 和 `inputs_sha256_lf` 给出版本指纹；`mixed_scope` 保留隐藏仓库身份后的搜索空间和结果。`replays` 的 `corroborated_lines` 表示运行证据支持的候选输出位置，核对方式见上表。`branch_contrasts` 保存另行从条件轨迹提取的双侧见证。`onyx_including_later_readback` 是包含后续查询的时间对照。

据此可以给状态机转移附上代码位置、触发条件和运行见证。当前尚未测量整库召回率、未见仓库上的精度或端到端传播，本轮也没有生成新的 SysML v2 模型。
