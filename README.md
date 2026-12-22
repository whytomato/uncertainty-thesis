# 毕业设计：不确定性模型自动生成

[十个系统的完整行为建模报告](reports/behavior-modeling/README.md) · [十个项目的源码与实验补丁](data/repositories/modeled-systems/README.md)

[截至 11 月 25 日的书面周报](reports/progress/2026-11-25/本周研究进展.html)汇总了 Immich 入册路径、PSUM 模型实验，以及从实际调用中筛选动作依赖的结果。[动作依赖和 54 次新执行](experiments/2026-11-25-action-effects/README.md) · [候选命题的反例与复算](experiments/2026-11-25-predicate-transfer/README.md)

[从运行记录定位源码分支 · 七库实测](reports/progress/2026-11-25/localization.html)记录 23 种归档输出的定位结果，以及 47 组受控执行中出现的歧义、前置判断和失败例子。

本仓库管理整个毕设过程：开题与文献、方法实现、样本数据、实验评估、论文写作、阶段汇报和答辩。项目仓库：`whytomato/uncertainty-thesis`。

当前工作主线来自较新的开题报告和选库记录：从代码、需求文档与相关工程资料中识别不确定性来源、受影响元素和传播关系，保留证据，以 SysML v2 表达模型。正式题名尚未在现有材料中确认；早期 Agent 信息传播选题保留在[选题记录](proposal/选题记录.md)中。

11 月 23 日在十个仓库的原业务函数或归档 SQL 上执行新输入，定位到索引写入、文件可见性、库存扣减和结账响应等分歧。新增轨迹原型提出 59 组候选，并用新文件条件找到了 Onyx 旧判断的反例。[本周 HTML 报告](reports/progress/2026-11-23/weekly.html) · [组件实验和复算](experiments/2026-11-23-business-interventions/README.md) · [11 月 19 日报告与图谱](reports/progress/2026-11-19/README.md)

11 月 25 日用新输入逐条复查 59 组候选。eShop 和 Petclinic 的 58 组在组件条件下两边吻合，Onyx 找到反例。报告逐项列出原预测、实测和 HTTP 证据的来源。[59 组逐条复查报告](reports/progress/2026-11-25/review.html)

11 月 19 日补充核对的材料可按原工作区查找，含修改过的仓库、测试脚本、数据库业务行和保留在本地的原件说明。[开题材料核对清单](catalog/2026-11-19-audit/README.md)

## 项目结构

| 目录 | 用途 | 当前情况 |
| --- | --- | --- |
| [proposal/](proposal/) | 开题、研究范围、选题与方向调整 | 已有报告和选题记录 |
| [papers/](papers/README.md) | 参考论文原文与索引 | 初始 7 篇全文及 11 月专题的 12 条文献 |
| [reports/](reports/) | 文献调研、选库分析、阶段研究报告 | 已导入文献笔记与选库报告 |
| [docs/](docs/项目进展.md) | 项目进展、方案与关键决策 | 已记录当前状态和后续顺序 |
| [src/](src/README.md) | 方法实现与可运行入口 | 已能从 Immich 搜索记录与事件摘录生成带证据引用的动作流程 |
| [data/](data/README.md) | 样本、来源、标注与参考模型 | 上游仓库与提交、研究样本和来源 |
| [experiments/](experiments/README.md) | 实验配置、执行入口、结果与分析 | 选库实测、行为学习、迟到写入与回放对照 |
| [tests/](tests/) | smoke、单元与集成测试 | 维护测试、离线证据回放；各实验另附测试 |
| [thesis/](thesis/README.md) | 毕业论文正文、图表、参考文献与提交稿 | 尚未编写论文正文 |
| [presentations/](presentations/README.md) | 开题、中期、进度汇报与答辩 | 已有 3 份汇报 PPT，尚无正式答辩稿 |
| [archive/](archive/) | 被替代的历史材料 | 保留早期报告和 PPT 版本 |
| [catalog/](catalog/文件目录.md) | 初始导入资料的来源与校验清单 | 覆盖原有 63 份文档，不限制整个项目的文件类型 |

## 研究材料入口

- [开题相关调研](proposal/sysmlv2-uncertainty-proposal-review-2026-10.html)：背景、相关工作、研究问题与验证思路。
- [10 月选库报告](reports/repository-screening/2026-10-21/restapi-uncertainty-research.html)：16 页正文，覆盖 10 个候选仓库。
- [仓库与源码版本](data/repositories/README.md)记录各工作副本、提交和本地补丁。
- [11 月专题文献](papers/2026-11-10-modeling-testing/阅读讲解.html)与[历次阶段报告](reports/progress/README.md)。
- [文献与报告目录](catalog/文件目录.md)：初始导入资料及版本状态。

下载或克隆后，在根目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，然后打开 <http://127.0.0.1:8000/reports/repository-screening/2026-10-21/restapi-uncertainty-research.html> 阅读 HTML。GitHub 文件页显示的是 HTML 源码。

初始导入没有上传历史运行日志、源码快照和实验附件，相关链接明确标为[本地证据](catalog/local-evidence.html)。这是初始导入的范围说明，不是对后续实现和实验文件的限制。开展实验时，应把可提交的配置、执行方法、必要输入和结果一同保存；较大或受限数据记录获取方式与校验值。

## 开发与验证

当前维护测试只依赖 Python 标准库：

```sh
python3 -m unittest discover -s tests -v
```

后续新增代码时补充对应行为测试，并在实现与实验目录说明运行命令和依赖。不要把目录说明或测试占位文件算作已实现功能。

项目约定见 [AGENTS.md](AGENTS.md)。新会话从本页和项目进展继续，不依赖前一次聊天的记忆。原始论文、PPT 与历史研究资料保留来源及版本；新的项目代码、数据和实验产物使用 Git 维护，不必逐个加入初始文献哈希清单。
