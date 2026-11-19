# 早期开题材料与实验记录

[逐文件清单](early-files.json)按源文件 SHA-256 对照 9 月 9 日、9 月 16 日、9 月 24 日、10 月 8 日、10 月 20 日和 10 月 23 日的研究工作区，共 1,506 条。每条列出原路径、大小及摘要。same-bytes 指内容在基线提交或本次补充的另一位置可找到，added 指原字节已补入，extracted 指留下有出处的选行、宿主名脱敏件或测试结果，local 给出本地留存的具体原因。

- 10 月 8 日的 9 个回放目录有 Petclinic 的另一版 Java 测试、UncerMaster 的另一版 Kotlin 测试和 3 个历史 POM。各轮 Surefire 用例保留名称、时间、成功、失败与跳过情况。实验借用的 32 个 Kotlin、Proto 与 OTel Python 源文件按提交和 Git blob 核对，见[源码对应表](early-replay-sources.json)。Petclinic 两个展开副本的 200 个上游文件逐一比对相同，Medplum 展开副本的 1,234 个上游文件也相同。Medplum 的运行配置含测试凭据，生成的 SDK bundle 可按原测试入口重建。
- 10 月 20 日工作区保存了筛选报告各修订阶段的脚本、排序、测试和保护文件摘要。部分服务日志的工作副本比交付版多出一轮运行。订单链保留可分享的原日志；含宿主环境的 Java 与 Ollama 服务日志提取请求和异常行，记录源摘要和行号。留在本机的完整日志可按逐文件清单核对。
- 10 月 23 日的建库工具和早期归档自测保存在 archive 目录。9 月增加了文献核读与 PPT 校验结果。版式模板使用占位符，论文文本提取、PPT 页图为已有材料的阅读或渲染副本，留在本机。11 月 10 日文献暂存目录的四个子目录在核对时均为空。
- 11 月 19 日从旧数据库副本读取了两组数据。Medplum 在两个含成功写入的批次等历史响应中共有 4 个合成 FHIR 对象 ID，在 PostgreSQL 物理副本中逐个命中。AKS Store 的两个 MongoDB 副本分别匹配 4 和 2 笔订单，查询仅包含历史测试生成的客户标识。导出的是归档时仍然存在的数据。[Medplum 对象读回](../../experiments/2026-10-08-repository-screening/work/evidence/medplum-database-readback.json) · [AKS 订单读回](../../experiments/2026-10-21-repository-screening/work/evidence/aks-database-readback.json)

三个数据库目录的文件数、大小和整树指纹在清单 local_database_trees 中。复算方式是按相对路径排序，对每个文件依次输入 UTF-8 路径、NUL、内容 SHA-256 的小写十六进制和换行，再对整串求 SHA-256。PG 的角色与内部表、Mongo 的系统数据、Rabbit 的消息元数据及诊断文件留在原机。JDK、npm/Maven/NuGet 缓存、编译产物和展开的上游代码未逐个列入文件清单。
