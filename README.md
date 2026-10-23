# 不确定性研究资料库

保存开题与选题记录、论文原文、文献调研、代码仓库筛选报告和汇报材料。整理日期：2026-10-23；私有仓库，归属 `whytomato`。

## 阅读入口

1. [选题记录](proposal/选题记录.md)：对照 Agent 信息不确定性传播与自动生成不确定性模型两条思路。
2. [开题相关调研](proposal/sysmlv2-uncertainty-proposal-review-2026-10.html)：背景、相关工作、研究缺口和验证方案。
3. [代码仓库筛选报告](reports/repository-screening/2026-10-21/restapi-uncertainty-research.html)：完整保留 16 页正文，含 10 个候选仓库分析。
4. [论文索引](papers/README.md)：7 篇本地论文全文，按建模与测试分类。
5. [完整目录](catalog/文件目录.md)：全部 63 份文档及版本状态。

## 分类

| 目录 | 内容 |
| --- | --- |
| [proposal/](proposal/) | 3 份开题报告、1 份选题 PPT，以及新增选题记录 |
| [papers/](papers/) | 7 篇论文 PDF 与题名、作者、页数索引 |
| [reports/literature/](reports/literature/) | 6 份文献、传播方法与基准调研笔记 |
| [reports/repository-screening/2026-10-21/](reports/repository-screening/2026-10-21/) | 较新的 16 页选库报告 |
| [presentations/](presentations/) | 桌面论文目录选存的 3 份汇报 PPT，不据此宣称最终版 |
| [archive/](archive/) | 较早的 2 页选库报告和 25 份其他 PPT 版本 |
| [catalog/](catalog/) | 文件目录、来源与哈希清单、归档说明 |

## 阅读 HTML

GitHub 文件页面显示 HTML 源码。下载或克隆仓库后，在根目录运行：

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

打开 <http://127.0.0.1:8000/reports/repository-screening/2026-10-21/restapi-uncertainty-research.html>。报告附页与仓库内论文可以直接跳转。

**运行日志、源码快照、实验原始结果、脚本和原报告 ZIP 未上传。** 报告中相应链接标为“本地证据”，指向[留存范围说明](catalog/local-evidence.html)。原有公开源码链接继续保留。正文未重写，这些导航调整记录在 [manifest.json](catalog/manifest.json) 中。

## 后续维护

- 原 PDF、PPT 和文献笔记按字节原样保存；HTML 仅在必要时调整附件导航并加归档说明。源文件没有移动或修改。
- 旧稿与不同选题方向分别保留。文件名含 final 或修改时间较新，不代表正式定稿。目录日期也不直接代表发表日期。
- 新资料补充分类、来源、版本状态与 SHA-256；维护约定写在 [AGENTS.md](AGENTS.md)，不依赖当前聊天记忆。
- 论文、引用内容及第三方材料保留原权利归属；不统一授予开源许可。仅有链接的文献没有被标为已下载全文。
- 本次验证针对归档完整性与可读性，不是论文实验复现或原业务系统验收。

```sh
python3 -m unittest discover -s tests -v
```

检查范围包括文件校验、原桌面材料覆盖、HTML 与新增目录链接、PPTX 完整性和常见密钥模式。
