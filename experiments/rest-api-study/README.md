# REST 接口与微服务实测

| 批次 | 阅读入口 |
| --- | --- |
| 10 月 28 日 | [Petclinic、Quarkus 与 Travel 的源码及运行对照](outputs/restapi-uncertainty-research-2026-10-28.html) |
| 11 月 3 日 | [原版与修改版对照](outputs/weekly-2026-11-03/report.html)，含源码提取器、修订补丁和测试 |
| 11 月 4 至 5 日 | [十套系统的业务流程与模型](outputs/services-behavior-2026-11-04/report.html) |
| 11 月 9 日 | [数据库与失败恢复](outputs/coverage-2026-11-09/report.html)、[真实业务测试](outputs/real-ten-2026-11-09/report.html)和[研究样本复核](outputs/thesis-ten-screening-2026-11-09/report.html) |

`outputs/` 沿用研究工作区的目录结构。桌面演示版里有差异的脚本与报告单列在 `desktop-revisions/`。11 月 9 日桌面备份以“更新前”标记保留相对最终版有差异的文件。两版的 HTML 依赖同批的公开资源，重建历史目录时要结合该版文件清单。初次整理时单列了部分运行日志、宿主记录和上游接口文件。11 月 19 日逐件复核后，可从清单的 recheck_file 找到新补入的原件或审阅副本。[首次排除清单及补入去向](local-evidence-index.json)

原有报告和运行手册记录当时使用的绝对路径。复现实验需要按各批次说明准备工作目录和依赖，其中包括 JDK、容器与模型。归档版十系统复核测试从当前检出读取历史图表引用的 133 份来源记录；原运行清单中的文件摘要对应当时版本。

复核覆盖 `Documents/Codex/2026-10-28/zai/{work,outputs}`、桌面研究工作目录及同批报告备份。对 8,003 处候选普通文件计算 SHA-256，其中 6,258 处在上次提交中有相同字节。余下 1,745 处按内容合为 690 项。逐项记录来源路径、原始哈希、归档路径或留在本机的原因。各工作副本、构建依赖与虚拟磁盘另行盘点。[逐件结果](recheck-files.json) · [六份压缩包的成员核对](package-recheck.json) · [虚拟磁盘卷目录](vm-volumes/inventory.json)
