# 从调用前可见的信息生成 PSUM 标注

给定动作、一个布尔结果和调用前能读取的字段，程序按可见字段分组。只有同组同时有真、假两条实际见证，且补读指定范围内的字段能在本批数据里区分两边，才生成认知性、部分可消解的发生不确定性标注。程序枚举额外字段的包含极小组合。没有补读依据时保留相冲突的见证，不给来源定性。仅见一种输出只描述本批记录；未覆盖的前态返回空集，单列为未见。

动作、命题和可读字段由实验指定。Onyx 的额外字段取自此前从删除函数提取的条件；eShop 的命题是这次调用是否产生发货事件。生成器只对历史记录分组，再用另一批执行及新文件核对输出。结果标签只在归纳、事后核对时使用；预测入口只接收动作前字段。字段在样本上能区分结果，本身不足以证明因果关系。

| 观察者已知的信息 | 建模记录 | 另外一批组件输入的核对 |
| --- | --- | --- |
| Onyx 当前项目的文件状态和关联 | 16 个已从当前项目解绑的文件。同一前态两种输出都有见证。仅补查项目或助手任一项仍有歧义，两项合查后本批可区分 | 5 个文件中 3 个保留两种可能，2 个尚与当前项目关联，训练未覆盖 |
| Onyx 再读全部项目及助手是否有引用 | 分成 4 种引用组合，每组只观察到一种响应 | 同一批的 3 个给出单一结果且吻合，2 个仍属未见 |
| eShop 已知订单状态 | 在 5 种订单状态下各执行一次发货，同一状态均未取得相反见证 | 10 次目标调用中 9 次给出单一结果且吻合，1 次前态未见 |
| eShop 人为遮住订单状态 | 同一动作可产生发货事件或抛出异常，补读订单状态后在样本内可区分 | 10 次均保留两种可能，此项仅用作信息遮挡对照 |

另在 SQLite 新建 6 个文件，先在独立数据库会话中预测，再调用原 Onyx 删除和查询函数。4 个已解绑文件只看当前项目都留有两种可能，补查两类引用后 4 次均与实际删除响应吻合。另 2 个尚未从当前项目解绑，模型保留未见。后台清理任务只登记。样本包含一个无引用对照，以及项目或助手引用数超出原 0 至 3 范围的条件。布尔化后的条件可以与原样本相同。

[生成模型](decisions.sysml) · [各组见证与核对结果](decisions.json) · [6 次新执行](fresh-onyx.json) · [上游检查结果](validation.json)

## 上游工具检查

固定 [WSE-ModelCopilot 的 psum-extension 提交](https://github.com/WSE-Lab/WSE-ModelCopilot/tree/b320beaea63a8b9ad9833e71b2c3ae602663152f)。用 JDK 17、Maven 3.9.9 从源码构建 text2model-parser。模型采用该分支的扩展语法。检查入口先用上游 ANTLR 语法读取完整文件，再调用 `ModelCodeParser.resolveSingleFile` 做引用解析、派生和语义约束检查，读取模型对象上的标注。这个不依赖标准库类型的模型在单文件模式下运行。记录的 JAR 哈希对应本机构建，重新打包的字节可能不同。

| 检查输入 | 实测结果 |
| --- | --- |
| 生成的模型 | 解析出 2 个 Epistemic、PartiallyReducible 标注，分别对应 Onyx 当前项目视角和 eShop 遮住状态的视角；回查 13 处原始记录引用均相符 |
| 去掉文件末尾的右花括号 | 上游语法检查报错 |
| 把第一处认知不确定性改成不可消解 | 上游解析入口抛出 PSUMException，指出该标注的可消解性冲突 |
| 将一条“无引用”的见证编号改成“有引用”的记录 | 上游模型仍通过，项目的证据检查读回原始输入和输出后拒绝 |

也实跑了 [Immich 原始动作流程](../2026-11-23-immich-search/search.sysml)。无库模式无法解析隐含的 start 和 done；加载分支自带的 76 个库文件后，同一原文件输出 `RESOLVED`、`VALID 0`。这里 0 表示该旧模型含零处 PSUM 不确定性标注；两条带事件引用的动作流程已可由此版本工具加载。真实页面的搜索可见时刻仍需服务实验。

证据指针使用数组下标，从 0 开始。`guard-probe.json` 来自 [Onyx 引用实验](../2026-11-23-business-interventions/guard-probe.json)，`results.json` 来自[七库组件执行](../2026-11-25-record-localization/results.json)，`review.json` 来自[另一批组件复查](../2026-11-25-review/review.json)。训练及复查都使用了已研究过的系统。这里检验了限定输入下的生成效果，跨仓库迁移和从工程资料自动选择命题仍待研究。

## 复现

在上游指定提交的 `modelcopilot-backend` 目录构建，只需要 metamodel 和 parser 两个模块。

```sh
mvn -pl text2model-parser -am package -Dmaven.test.skip=true
```

在毕设仓库根目录运行下列命令。生成和离线证据检查使用 Python 标准库；新建文件执行需要 SQLAlchemy 和 requests。外部验证需要 JDK 17，并把最后一个参数换成上一步构建的 JAR 路径。运行会重新写入本实验目录内同名结果。

```sh
python -X utf8 experiments/2026-11-25-psum-decisions/run.py
python -X utf8 experiments/2026-11-25-psum-decisions/fresh_onyx.py
python -X utf8 experiments/2026-11-25-psum-decisions/validate.py /path/to/text2model-parser/target/modelcopilot-text2modelparser.jar
java -Dfile.encoding=UTF-8 -cp /path/to/text2model-parser/target/modelcopilot-text2modelparser.jar experiments/2026-11-25-psum-decisions/CheckModel.java experiments/2026-11-23-immich-search/search.sysml --library
python -X utf8 -m unittest discover -s tests -v
```
