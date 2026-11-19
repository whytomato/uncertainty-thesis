# 订单投递—处理状态—入库：可观察业务行为模型

范围：提交经 RabbitMQ 进入 DocumentDB，再读取/设置状态 0、1、2、99；当前选中订单。

提交宏操作等待一条关联的新订单真实落库；保留 640 条 RabbitMQ 跟踪记录。状态 99 被原系统接受，未替它补校验。

当前结果：学习状态 5，转移 30；验证输入序列 50，验证步数 340，覆盖 30 条已知转移。 去掉读取后仍为新业务组合的有 20 条，覆盖 28/30 条转移；其他序列仅计一致性验证。 完成状态以总 inventory.json 为准。

## 怎么读三张图

先看状态机中的实际业务字段，再看箭头操作和活动图的输出分支，最后用序列图追到具体 HTTP、数据库回读或有 ID 关联的消息。L* 节点表示可区分的输入输出行为；Moore RPNI 节点还包含上次输出，因此节点不是原系统内部枚举状态，也不是为凑流程手工起的状态名。读取可能改变 Moore 的输出节点而不修改业务实体。

活动图由学习转移分组生成，表示操作在已观测状态下的结果，不能冒充源码内部控制流重建。序列图展示实际验证过程；没有 parentSpanId、事件 UUID 或对象 ID 依据的内部交互不画。缺少边意味着未知，不意味着允许、禁止或默认成功。

整体业务活动见 workflow/viewer.html；它由完整冻结模型作只读投影和行为等价化简后生成，包含所有派生业务分支与循环。workflow/activity.uml 保存 UML 源模型。单次操作图是展开细节。流程缺口、不确定性关联与后续任务见总报告本系统页，不能将转移全覆盖解释为所有路径都验证过。

## 证据与复现

接受的证据目录：/Users/whytomato/Documents/Codex/2026-11-16/new-chat/outputs/ten-system-behavior/systems/aks-store/evidence/20261117-172037

当前模型与原始记录保留在 LATEST 所指目录（Petclinic/eShop 领域证据另在原输出目录）。queries.jsonl 保存动作、输出和对象标识；events.jsonl/http.jsonl 保存原始观察。结果文件给出冻结哈希、验证计划和覆盖。失败目录不删除，cleanup.json 记录关闭结果，数据库卷保留。

本次系统入口是 run.py（eShop 为 live.py；Petclinic 复用 ../../../petclinic-behavior 下既有入口）。共享工具在 ../../tools。请先按总 README 启动指定专用 VM；模型认证通过内存中转，不能把密钥写进脚本或文档。运行器只创建本次网络/新数据库。

默认 smoke：在总输出目录运行 `python -m unittest discover -s tests -v`；服务实测入口亦固化到各系统 tests/test_live_smoke.py，必须显式设置 RUN_LIVE_SMOKE=1。实际图形检查为 tests/check_diagrams.py。
