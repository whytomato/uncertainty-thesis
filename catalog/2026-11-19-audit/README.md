# 开题材料第二次核对

2026 年 11 月 19 日以 GitHub 提交 `452ea1f` 为基线，从桌面研究目录、对应的 Codex 工作区、仍保留的实验临时目录和三份 Lima 虚拟磁盘反查。相同内容按 SHA-256 对照；文件名相同、内容不同的历史运行分别保存。下列清单的计数口径不同，同一份证据有时会出现在多个清单里。

| 要找的材料 | 本次补回的内容 | 核对入口 |
| --- | --- | --- |
| 自己改过的仓库 | 补登 7 个桌面副本。44 个上游项目共有 77 个检出，17 个有已跟踪修改。11 份原补丁已逐一验证；SmartFix 测试、Travel 和 Shopping 配置原先已有相同文件，本次补了还原到工作副本所需的目标路径。三个 Gitea 合成仓库可离线克隆。 | [工作副本与还原方法](../../data/repositories/README.md) |
| 开题报告及早期测试 | 旧版 Java、Kotlin 测试与 POM、历史报告构建工具、失败用例和读库记录。旧预归档仓库的 370 个 Git 树条目另有去向。 | [早期 1,506 条记录](early.md) · [预归档 Git 树](../../archive/2026-10-23-preimport/git-tree.json) |
| REST 研究工作目录 | 补回 Petclinic、Travel 手动复跑、服务记录、提取器和报告旧版、测试输入。10 月 28 日工作区及桌面同期目录共比较 8,003 处候选普通文件。按内容去重后，补入 435 项原件、55 项可审阅导出，另有 200 项原件留本地。 | [逐项路径和理由](../../experiments/rest-api-study/recheck-files.json) · [压缩包成员](../../experiments/rest-api-study/package-recheck.json) |
| 11 月中旬行为建模 | Petclinic 三次运行留下的六份 HSQL 事务日志、十系统逐服务日志、早期报告脚本和校样。可用事务日志重建读回表，与 5,749 行历史记录逐字段比对。 | [逐件核对与复验](../../experiments/2026-11-16/本地文件核对/README.md) |
| 数据库与原始输入 | 从旧 PostgreSQL、MongoDB 副本按历史测试对象读回。四份 Gitea 的业务表投影保留了空批次和三次完成后的状态，SmartFix 记录能关联到原输入、文本块和实际向量。 | [早期读回说明](early.md) · [Gitea 与 SmartFix 数据](../../experiments/rest-api-study/work/coverage-2026-11-09/data/) |
| 虚拟机里的实验材料 | 在磁盘上只读遍历三个 rootless Docker 数据卷目录。249 个卷中找回了能够对应实验的原上传、预览图、解析件和 SQLite 业务数据。 | [卷清单](../../experiments/rest-api-study/vm-volumes/inventory.json) · [测试附件](../../experiments/persistent-volumes/test-attachments/README.md) · [SQLite 读回](../../experiments/rest-api-study/vm-sqlite-readback/README.md) |

Immich 的 11 月 17 日红方块案例还从 PG14 卷核对了 11 个资产 ID、5 条相册关联和 11 份可解码的 512 维向量。11 张图片有不同标记、像素相同，这批向量逐字节相同，保存一份向量及每个对象的对应关系。此前的 23 次搜索均有 HTTP 记录；上传完成到向量生成之前，原实验没有发出搜索请求。[卷内业务行与复验方法](../../experiments/2026-11-16/ten-system-behavior/systems/immich/evidence/20261117-184204/offline-db/README.md)

## 留在本机的内容

| 可以在哪里找到 | 为什么保留在本机 |
| --- | --- |
| 各工作副本的 `.git/`、Maven/NuGet/npm 缓存、JDK、编译输出、模型权重 | 上游代码按 URL 和固定提交还原。修改补丁、未跟踪的实验输入以及有验证意义的 Surefire 结果单独归档。 |
| `Documents/Codex/2026-10-28/zai/work/lima/{real-business-lab,services-lab,travel-atlas}/disk` | 三份系统盘含宿主挂载配置、来宾用户、SSH、服务凭据和数据库内部页。卷清单列出每个卷的路径、普通文件数、逻辑字节数，以及对卷内“相对路径 + NUL + 十进制文件大小 + 换行”排序计算的 SHA-256。该摘要描述目录，不校验文件内容。清单覆盖正常文件系统中可见的卷，不含已删除块、容器可写层或历史时点镜像。 |
| 同一工作区的 `work/coverage-2026-11-09/data/`、`work/services-behavior-2026-11-04/`，以及卷内数据库、消息队列和索引 | Gitea 的账户表、签名私钥和 app.ini 留在本机。SmartFix 的第三方整本手册和全文索引留在本机，分块位置、维度、向量和测试数据按来源保存。数据库导出反映留存副本在复核时的状态，历史步骤还要对照当时的事件。 |
| 9 月至 11 月的原始日志、JUnit XML、`native/` 与临时浏览器目录 | 含认证、连接配置、完整主机环境、个人资料或不相关进程的文件按原件、删行副本、业务列导出、仅指纹分别列账。部分测试结束后留下的仓库克隆和源文件可按字节还原。 |
| `Documents/Codex/2026-11-17/zhen-d/work/paper.txt` | OMG PSUM Beta-1 规范全文提取件依其复制条款留在本机；版本、官方入口和指纹见 11 月中旬清单。 |

复核使用已留存的文件、运行记录和隔离的还原副本。各批次的测试状态，包括失败、跳过和未运行项，仍以当时的记录为准。
