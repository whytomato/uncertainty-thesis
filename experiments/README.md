# 实验与测试

| 阶段 | 内容与入口 |
| --- | --- |
| 9 月建模示例 | [SysML 订单动作](2026-09-16-sysml-order/README.md)及[合成传感器校准](2026-09-24-sysml-calibration/README.md)。校准样例可按五条读数复算。 |
| 10 月选库 | [10 月 8 日](2026-10-08-repository-screening/outputs/restapi-uncertainty-research.html)和[10 月 21 日](2026-10-21-repository-screening/outputs/restapi-uncertainty-research.html)的候选项目、筛选依据、测试及资料。 |
| 10 月 28 日至 11 月 9 日 | [REST 与微服务研究](rest-api-study/README.md)收录源码对应关系、原版与修改版测试、数据库回读、失败恢复、SysML 模型和十系统复核。 |
| 11 月 10 日至 16 日 | [行为模型方法审计](2026-11-10-行为模型方法审计与最小实验/实验方案.html)、[迟到写入证据](2026-11-12-迟到写入不确定性建模示例/说明.txt)、[OTel 加购](2026-11-16-OTel加购行为模型样例/说明.html)及[回放与基线对照](2026-11-16-不确定性闭环回放与基线对照/说明与验证边界.txt)。 |
| 11 月中旬业务建模 | [十系统、Petclinic、eShop 与早期行为试验](2026-11-16/归档说明.md)包括执行脚本、观察记录、模型和验证结果。 |
| 11 月 19 日业务对照与补测 | [十系统状态与不确定性](2026-11-19-十系统状态与不确定性/README.md)，含两轮实验、状态图、证据摘录和离线核验。 |
| 11 月 23 日 Immich 搜图与相册 | [证据与模型](2026-11-23-immich-search/README.md)，含历史记录离线重放、模型生成和待执行的前后读回探针。 |

从仓库根目录运行 `python3 -m unittest discover -s tests -v` 可离线检查资料并回放部分证据。单项实验的 README、RUNBOOK 和 tests 记录当次运行环境。完整服务测试需要另行准备对应的上游源码、容器或模型。[样本仓库版本](../data/repositories/README.md)
