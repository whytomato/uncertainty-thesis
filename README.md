# 毕业设计：不确定性模型自动生成

本仓库管理整个毕设过程：开题与文献、方法实现、样本数据、实验评估、论文写作、阶段汇报和答辩。私有仓库：`whytomato/uncertainty-thesis`。

当前工作主线来自较新的开题报告和选库记录：从代码、需求文档与相关工程资料中识别不确定性来源、受影响元素和传播关系，保留证据，以 SysML v2 表达模型。正式题名尚未在现有材料中确认；早期 Agent 信息传播选题保留在[选题记录](proposal/选题记录.md)中。

**目前已归档研究资料，整理了项目结构；尚未在本仓库实现自动提取、模型生成或新的实验流程。** 原报告中的历史测试不算本轮实现验收。进度、决策和下一步见[项目进展](docs/项目进展.md)。

## 项目结构

| 目录 | 用途 | 当前情况 |
| --- | --- | --- |
| [proposal/](proposal/) | 开题、研究范围、选题与方向调整 | 已有报告和选题记录 |
| [papers/](papers/README.md) | 参考论文原文与索引 | 已导入 7 篇全文 |
| [reports/](reports/) | 文献调研、选库分析、阶段研究报告 | 已导入文献笔记与选库报告 |
| [docs/](docs/项目进展.md) | 项目进展、方案与关键决策 | 已记录当前状态和后续顺序 |
| [src/](src/README.md) | 方法实现与可运行入口 | 尚无算法实现 |
| [data/](data/README.md) | 样本、来源、标注与参考模型 | 尚未建立数据集 |
| [experiments/](experiments/README.md) | 实验配置、执行入口、结果与分析 | 尚未开展本项目的新实验 |
| [tests/](tests/) | smoke、单元与集成测试 | 目前仅资料完整性和项目维护测试 |
| [thesis/](thesis/README.md) | 毕业论文正文、图表、参考文献与提交稿 | 尚未编写论文正文 |
| [presentations/](presentations/README.md) | 开题、中期、进度汇报与答辩 | 已有 3 份汇报 PPT，尚无正式答辩稿 |
| [archive/](archive/) | 被替代的历史材料 | 保留早期报告和 PPT 版本 |
| [catalog/](catalog/文件目录.md) | 初始导入资料的来源与校验清单 | 覆盖原有 63 份文档，不限制整个项目的文件类型 |

## 研究材料入口

- [开题相关调研](proposal/sysmlv2-uncertainty-proposal-review-2026-10.html)：背景、相关工作、研究问题与验证思路。
- [较新的选库报告](reports/repository-screening/2026-10-21/restapi-uncertainty-research.html)：16 页正文，覆盖 10 个候选仓库。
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
