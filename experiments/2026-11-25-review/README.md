# 59 组候选复查（2026-11-25）

[看 HTML 报告](../../reports/progress/2026-11-25/review.html) · [逐组输出](review.json) · [冻结的 59 组原预测](../2026-11-23-business-interventions/contrasts.json)

按原文件内每库顺序编号，保留两个前态、各自的原预测和原留出结论。全部比较执行结果后再判定。在 56 份新订单、60 组重新建数的宠物档案和 5 个新文件上执行组件实验，共 121 次目标动作。不同候选可以共享前态；次数不代表 121 种独立业务或用户。

| 系统 | 比较内容 | 结果与边界 |
|---|---|---|
| eShop | 原 Order 构造并加商品 7（三件、单价 13），调用正常生命周期方法准备前态，清除旧事件，执行目标动作并观察新状态、异常、事件类型 | 28/28 两边吻合。原领域源码逐份对照 16 日清单（统一 LF，保留 BOM）。PowerShell 7 / Roslyn 编译；MediatR 仅提供空 INotification 标记接口，未执行消息处理器。 |
| Petclinic | 原 findOwner、processCreationForm、save、getOwnerDetails 和 addVisitsToOwner 在 JDK 17、Reactor、H2 上执行。用原就诊表 DDL，客户表和服务客户端由夹具提供。实际运行 Mono 的空完成与 map/flatMap；断路器在此转交 publisher。每种 2+ 用 4 条；另加无关 pet_id，检查返回档案、名字、就诊数，或新增宠物并重新查询保存结果 | 30/30 两边的业务结果吻合。组件没有 HTTP 状态码。另从 16 日归档的原始 HTTP 交换重新形成两个操作前字段读取和动作响应，核对 query、事件顺序、主人及宠物 ID；60 个条件均找到对应历史响应。返回结构参照原适配器的抽象。 |
| Onyx | 原删除与查询方法在 SQLAlchemy 独立会话上运行。5 种组合包括当前项目关联、当前项目已解绑但另有项目或助手引用、两类引用都为空 | 旧规则有反例。当前项目已解绑且没有其他引用时 GET 已返回 404，数据库行仍处于 DELETING；有其他引用时文件仍可见。后台任务仅登记。 |

旧历史留出记录缺一边的 10 组 eShop 条件在本轮都执行了。Petclinic 后批仍缺两条历史分支；本轮新执行了对应的组件条件，同时从更早的独立一致性批次找到了实际 HTTP 事件。两批记录的用途在每条候选中分列。七库未产生候选，不能推断这些系统没有不确定性。

## 复算

需 Python（SQLAlchemy 和 requests）、PowerShell 7（pwsh）、JDK 17、H2 2.2.224、reactor-core 3.5.0 和 reactive-streams 1.0.4。Java 依赖从用户 Maven 缓存读取。运行脚本时不连接远程数据库或服务。

```sh
python experiments/2026-11-25-review/run.py
python experiments/2026-11-25-review/build_report.py
python -m unittest discover -s tests -v
```

[上次的十库实验](../2026-11-23-business-interventions/README.md) · [本周 HTML](../../reports/progress/2026-11-23/weekly.html)
