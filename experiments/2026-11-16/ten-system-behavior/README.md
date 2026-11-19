# 十系统复杂业务行为建模

打开 `report.html` 查看总表，再进入各系统的状态机、活动图、序列图。完成状态按公开业务范围验收，不表示十个产品的所有功能都已经恢复成模型。逐项结果、原始来源与哈希在 `inventory.json`；设计错误和纠正依据见 `AUDIT.md`。

## 交付规则

- 人定义并公开操作输入、对象选择范围、计数抽象和异步等待边界；AALpy 算法产生状态/转移。没有手工状态表、补边、自环补全或默认成功。
- Petclinic、eShop、Banking、AKS 使用主动 L*；其余成本较高的链采用 Moore RPNI，不补全缺失输入。Moore 状态包含上次输出，与内部业务实体枚举不是一回事。
- 读取补长只计一致性验证，不计新业务。主动学习四系统的逐条投影审计见 `evidence/business-novelty.json`，总表同时列全部验证与真正新业务子集；两者覆盖率分开报告。
- 每次学习结束保存模型 SHA-256，再生成未参与学习的业务序列。RPNI 验证去掉 observe 后也必须是新的业务动作顺序。失败测试保留；若用于下一版学习，新一版必须另取新测试。
- 活动视图从学习转移按操作分组；序列视图只画实际记录与可关联的消息。它们不声称恢复了未观测的内部控制流或因果关系。
- 对象 ID、原始响应、数据库回读、异步任务轮询、失败尝试与清理记录全部保留。eShop 领域过程与完整服务链各自报告；真实支付不在范围内。

## 目录

`systems/<name>/` 保存运行入口、tests、三视图与范围说明。`LATEST` 指向接受的本次实测目录；不要把时间最新但失败的目录当作成功证据。Petclinic 和 eShop 领域模型复用相邻既有交付目录。`tools/passive.py`、`tools/isolated.py`、`tools/uml.py` 分别负责学习验证、独立环境生命周期、图件生成。

模型、SQL/HTTP 证据和图源可独立审阅；运行入口依赖已保留的原仓库/二进制与本机实验环境。绝对路径公开写在代码和清单中，不能把这个交付误称为无需依赖的通用部署包。

## 本机复现

使用工作区 `work/venv/bin/python`。主要版本：aalpy 2.0.0、docker 7.2.0、requests 2.34.2、pymongo 4.20.0；Quarkus 另用 kafka-python、fastavro、websocket-client，WrenAI 用 PyYAML。绘图使用固定 PlantUML 1.2025.4、Java 25 和 Smetana；浏览器检查用 Playwright 与本机 Chrome。

仅启动对应的专用 Lima VM，按系统串行运行。AKS、Banking、OTel、eShop 使用 services-lab；WeKnora、Onyx、WrenAI、Immich 使用 real-business-lab；Quarkus 使用 travel-atlas。每次使用新网络、新数据库卷和独立端口，历史库不复用。完成或失败均清理本次容器/进程并检查端口，新数据卷保留。

AI 服务使用本次 `tools/ai_runtime/provider_gateway.py`，凭据只通过隐藏终端输入并驻留内存；`transport_bridge.py` 仅做 HTTP 分块兼容。嵌入使用本地原 Ollama 模型，不生成替代向量。密钥不放进命令行、文件或报告。新会话重跑需要重新启动已配置认证的服务；“自动化”不等于长期保存密钥。

本机 AI 依赖的具体启动命令（各占一个终端，服务只绑定本次端口）：

```sh
work/venv/bin/python outputs/ten-system-behavior/tools/ai_runtime/provider_gateway.py
work/venv/bin/python outputs/ten-system-behavior/tools/ai_runtime/transport_bridge.py
OLLAMA_HOST=127.0.0.1:47191 OLLAMA_MODELS="$PWD/work/ollama-models" OLLAMA_KEEP_ALIVE=1m /opt/homebrew/bin/ollama serve
```

第一条通过隐藏输入读取提供方凭据，只驻留该进程内存。第三条使用本次已有模型副本；原模型缓存未改。新启动 Ollama 时记录其真实 PID 到 `evidence/embedding-process.json`，随后 `tools/ai_runtime/cleanup.py` 会核对 PID、命令和端口归属后停止本次三个支持进程。运行各系统前须确认指定端口没有旧监听者。AI 服务结束后关闭，重新运行必须重新配置认证，交付不保存凭据。

从工作区根目录运行：

```sh
work/venv/bin/python -m unittest discover -s outputs/ten-system-behavior/tests -v
work/venv/bin/python -m unittest discover -s outputs/petclinic-behavior/tests -p 'test_*.py' -v
work/venv/bin/python -m unittest discover -s outputs/eshop-uml-behavior/tests -p 'test_*.py' -v
work/venv/bin/python -m unittest discover -s outputs/ten-system-behavior/systems/eshop/tests -p 'test_*.py' -v
```

新服务 smoke 固化在每个系统的 `tests/test_live_smoke.py`，例如在服务依赖可用时：

```sh
RUN_LIVE_SMOKE=1 work/venv/bin/python -m unittest discover -s outputs/ten-system-behavior/systems/weknora/tests -v
```

全部图件与总表重建（只读冻结实测，不启动业务服务）：

```sh
work/venv/bin/python outputs/ten-system-behavior/tools/build_reports.py
work/venv/bin/python outputs/ten-system-behavior/tools/check_all.py
work/venv/bin/python outputs/ten-system-behavior/tools/evidence_manifest.py
```

该入口生成十系统 UML、真实关联消息视图，固定 PlantUML 渲染，并执行两个真实 Chromium 图件检查，再发布验收总表。缺少证据、图源或验证字段直接失败。`check_all.py` 保存 smoke 日志与结果；完整文件摘要最后由 `evidence_manifest.py` 生成。不要用图件重建替代新的服务实测。

## 方法来源

[OMG UML 2.5.1](https://www.omg.org/spec/UML/2.5.1)、[AALpy](https://github.com/DES-Lab/AALpy)、[PlantUML](https://plantuml.com/)、[Jaeger Query API](https://www.jaegertracing.io/docs/2.23/architecture/apis/)。版本和调用接口以本次实际安装代码、原镜像及保存的执行证据为准。

## 分页阅读与 Immich 读取补测

`report.html` 是 16 页报告的入口。目录、上一页和下一页链接指向独立 HTML 文件；`report-print.html` 是连续阅读和打印版。先看工作概览、方法和读图示例，再查看各系统页面。文字保存在 `content/guide.json` 与 `content/system-guides.json`，重建时不会依赖会话记忆。

Immich 原模型与 LATEST 保持不变。CONFORMANCE 指向本次新增的 2 条、9 步读取一致性补测；两条已有读取自环均通过，合并覆盖为 23/23。原独立验证仍为 8 条、115 步，新增业务序列为 0。十系统总计 654 条验证输入、8,232 步，真正的新业务组合仍为 427 条。

读取补测入口：`systems/immich/conformance.py`。对应真实服务测试为 `systems/immich/tests/test_conformance_live.py`，显式设置 `RUN_IMMICH_READ_CONFORMANCE=1` 才会启动新运行。它只用冻结模型预测和核对，不调用学习算法；前提是本机 Immich 专用 VM、镜像和真实 ML 缓存可用。完成或失败均清理本次容器并保留新数据库与原始记录。

更新报告后依次运行 `tools/build_reports.py`、`tools/check_all.py`、`tools/summarize_delivery.py`、`tools/evidence_manifest.py`。默认测试用 `content/editorial-baseline.json` 核对原接受证据未变，浏览器检查会实际逐页点击并展开图件。

## 活动图与实测依据

正文中的活动图表示一次操作的前置观测、动作和结果。多次操作之间的关系由冻结状态机表达；一次测试中重复调用某个操作，不表示业务规定必须重复执行。旧的长链图保留在执行记录附录，不能作为完整业务活动流程的证据。

`tools/activity_views.py` 对十个模型逐条核对实际记录，为每条转移保存训练和独立验证的文件、行号与步骤索引。汇总见 `evidence/behavior-semantic-audit.json`，逐条依据见 `systems/<name>/activity-evidence.json`。缺失证据、输出不符、未知记录阶段和冲突状态观测均失败；活动图不使用默认 else 接收未测状态。

这些检查支持公开业务范围和输入输出抽象内的正确性，不证明全部产品功能或内部控制流已经恢复。后续扩大范围时，应先补充真实观测，再学习新版本，并另取验证序列；不得向冻结模型手工补边。

## 业务整体活动图与流程缺口

每个系统的 `workflow/` 保存整体活动图、可缩放查看器、UML 2 XMI 源模型（`activity.uml`）和机器可重放的控制图（`activity.json`）。派生的业务视图先对不改变业务观测的只读转移作 epsilon 闭包和子集构造，再按 Mealy 行为等价关系细化分区。这样可以省略采样查询，但不手工指定业务步骤。出现观测变化或输出歧义就失败。原始完整控制图在 `activity-observed.json`，冻结模型不变。

`tools/workflow.py` 从整个模型生成分支和循环，并逐条重放所有旧记录；`tools/business_projection.py` 实现只读投影。它们不把某条验证序列展开成业务流程，不从测试结束位置添加终态，也不从缺失请求推断默认成功。图中业务操作仍采用原输入抽象，因此尚不能表示等待操作内部未采集的阶段。UML 文件做了节点、连接和引用一致性检查，尚未宣称通过任意第三方建模软件的导入兼容性认证。

`evidence/workflow-audit.json` 区分原模型转移覆盖、连续两步业务组合覆盖、未定义输入组合和内部流程缺口。每个系统的功能、起点、业务讲解、可复用证据、不确定性关联和后续验收写在 `content/workflow-guides.json`。当前用户选择先复用证据、完善报告；本轮没有重新启动业务服务。

Graphviz 使用固定版本的 `@viz-js/viz`，依赖文件位于工作区 `work/uml-workflow-tools/package.json` 和 `package-lock.json`。缺依赖时从工作区执行 `npm ci --prefix work/uml-workflow-tools`，然后执行原 `tools/build_reports.py`；入口已包含整体活动图重建与真实浏览器缩放检查。默认测试另外核对 UML 节点与控制流、全部旧序列重放、只读投影歧义失败和证据哈希。

报告正文优先讲业务和实测发现。状态机、操作分图及详细统计收在可展开的附件中；连续打印版保留正文和主要业务图，按章节分页，不自动展开全部技术附件。16 个独立阅读页面仍通过目录、上一页和下一页连接。

## 不确定性研究计划与文字更新

第 15 页的扩展内容保存在 `content/research-plan.json`，包括识别、条件影响、主动补证三个候选问题，人工标注与自动化的分工，十系统用途、对照方法和分阶段验收。`evidence/research-discussion-sources.json` 记录四个相关会话的采用范围；`evidence/research-prior-replay.json` 保存历史 36 次对 36 次读取结果的摘要、原始路径与已核对哈希。该回放不计入十系统业务验证，本计划也不表示方法已经实现。

只修改正文时，从工作区根目录依次执行下列命令即可；无需重跑业务或重新学习模型：

```sh
work/venv/bin/python outputs/ten-system-behavior/tools/publish.py
work/venv/bin/python outputs/ten-system-behavior/tools/check_all.py
work/venv/bin/python outputs/ten-system-behavior/tests/check_index.py
work/venv/bin/python outputs/ten-system-behavior/tools/summarize_delivery.py
work/venv/bin/python outputs/ten-system-behavior/tools/evidence_manifest.py
```

浏览器检查覆盖 16 页导航、研究章内跳转、移动端表格和打印章节。这里的 16 页指独立阅读页面；打印版按章换页，一章可能占多张纸。
