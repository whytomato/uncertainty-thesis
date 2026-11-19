# 不确定性研究资料库

归档开题与选题记录、论文原文、文献调研、代码仓库筛选报告和汇报材料。归档日期：2026-10-23。仓库由 `whytomato` 持有，以私有仓库保存。

## 从这里开始

1. [选题记录](proposal/选题记录.md)：对照 Agent 信息传播与自动生成不确定性模型两条思路。
2. [开题相关调研](proposal/sysmlv2-uncertainty-proposal-review-2026-10.html)：背景、相关工作、研究缺口和验证方案。
3. [代码仓库筛选报告](reports/repository-screening/2026-10-21/restapi-uncertainty-research.html)：16 页报告、10 个候选仓库、源码快照和已有运行证据。
4. [论文索引](papers/README.md)：7 篇可读取的论文全文。
5. [完整文件目录](catalog/文件目录.md)：每个归档文件的分类、状态与来源索引。

## 分类

| 目录 | 内容 |
| --- | --- |
| [proposal/](proposal/) | 开题报告、选题 PPT、选题记录 |
| [papers/](papers/) | 按建模、测试分类的论文 PDF |
| [reports/literature/](reports/literature/) | 文献、传播方法和基准调研笔记 |
| [reports/repository-screening/2026-10-21/](reports/repository-screening/2026-10-21/) | 完整选库报告及原有脚本、测试和证据 |
| [presentations/](presentations/) | 桌面“论文”文件夹中选存的 3 份汇报 PPT；不据此宣称最终版 |
| [archive/](archive/) | 较早选库报告与其他 PPT 版本，保留历史差异 |
| [catalog/manifest.json](catalog/manifest.json) | 文件来源、字节数、SHA-256 与状态 |

## 阅读 HTML 报告

GitHub 文件页面显示 HTML 源码。克隆仓库后，在仓库根目录运行：

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

然后打开 <http://127.0.0.1:8000/reports/repository-screening/2026-10-21/restapi-uncertainty-research.html>。也可以下载仓库后直接用浏览器打开 HTML。报告附页、源码快照和证据文件保持原有相对路径。

## 归档规则

- 原论文、PPT、HTML 和已有研究笔记按字节原样保存；重复来源记录在清单中。为保持报告包独立可读，包内引用的论文副本及原始 ZIP 仍保留。
- 目录中的日期遵从原报告标记；历史 PPT 文件夹的日期仅表示来源任务目录日期，不代表发表或定稿日期。
- 不完整的 `re2012.pdf` 未纳入，采用已验证可读取的 `re2012-complete.pdf`；缓存、临时渲染、外部项目完整克隆和无关资料未纳入。详见[归档说明](catalog/归档说明.md)。
- 旧报告里的绝对路径与运行脚本作为历史记录保留。阅读可离线完成；重跑业务实验仍需部署原环境，不保证在新机器直接运行。
- 新材料按内容分类并补充来源、版本说明和校验值；不能把计划、模拟数据或历史测试结果改称新完成的研究结果。
- 论文及源码快照保留各自权利归属。仓库未为第三方资料统一授予许可证。

## 验证归档

```sh
python3 -m unittest discover -s tests -v
```

检查文件清单及哈希、归档覆盖、HTML 与新增导航文档的本地链接和锚点、PPTX/ZIP 完整性、论文基本格式和常见密钥模式。后续归档沿用同一条命令检查。本次归档检查不代替原研究的业务验收或论文复现实验。
