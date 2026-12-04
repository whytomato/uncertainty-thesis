# 十个系统的业务行为建模

[两个典型项目的项目级行为模型、业务覆盖与本轮浏览器验证](project-coverage.md)

[完整正文（连续阅读版）](report-print.html) · [分页阅读](report.html) · [十份源码及实验补丁](../../data/repositories/modeled-systems/README.md)

在 GitHub 上点击下表的源码目录可直接浏览代码。克隆仓库后，用浏览器打开 HTML 即可阅读正文和图件。

| 系统 | 建模报告 | 对应源码 |
| --- | --- | --- |
| petclinic | [Petclinic：主人 → 宠物 → 就诊](pages/05-petclinic.html) | [源码目录](../../data/repositories/modeled-systems/petclinic/) · [OwnerResource.java](../../data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java) |
| quarkus | [Quarkus Super Heroes：角色 → 场景 → 战斗 → 统计 → 叙述](pages/06-quarkus.html) | [源码目录](../../data/repositories/modeled-systems/quarkus/) · [FightService.java](../../data/repositories/modeled-systems/quarkus/rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java) |
| banking | [Online Banking：开户 → 转账 → 余额 → 事件](pages/07-banking.html) | [源码目录](../../data/repositories/modeled-systems/banking/) · [TransfersController.cs](../../data/repositories/modeled-systems/banking/src/transfer-service/Controllers/TransfersController.cs) |
| eshop | [eShop：下单 → 库存 → 支付 → 取消/发货](pages/08-eshop.html) | [源码目录](../../data/repositories/modeled-systems/eshop/) · [CatalogContextSeed.cs](../../data/repositories/modeled-systems/eshop/src/Catalog.API/Infrastructure/CatalogContextSeed.cs) |
| otel | [OpenTelemetry Demo：加购 → 清空 → 结算 → 异步入账](pages/09-otel.html) | [源码目录](../../data/repositories/modeled-systems/otel/) · [Cart.gateway.ts](../../data/repositories/modeled-systems/otel/src/frontend/gateways/rpc/Cart.gateway.ts) |
| aks-store | [AKS Store：订单投递 → 处理状态 → 入库](pages/10-aks-store.html) | [源码目录](../../data/repositories/modeled-systems/aks-store/) · [root.js](../../data/repositories/modeled-systems/aks-store/src/order-service/routes/root.js) |
| onyx | [Onyx：项目文件 → 索引 → 问答 → 关联 → 删除](pages/11-onyx.html) | [源码目录](../../data/repositories/modeled-systems/onyx/) · [chat_backend.py](../../data/repositories/modeled-systems/onyx/backend/onyx/server/query_and_chat/chat_backend.py) |
| weknora | [WeKnora：知识库 → 解析 → 检索 → 问答 → 删除](pages/12-weknora.html) | [源码目录](../../data/repositories/modeled-systems/weknora/) · [routes_knowledge.go](../../data/repositories/modeled-systems/weknora/internal/router/routes_knowledge.go) |
| wrenai | [WrenAI：数据源 → 语义模型 → SQL → 执行 → 线程](pages/13-wrenai.html) | [源码目录](../../data/repositories/modeled-systems/wrenai/) · [ask.py](../../data/repositories/modeled-systems/wrenai/wren-ai-service/src/web/v1/services/ask.py) |
| immich | [Immich：上传去重 → 向量 → 相册 → 回收站 → 恢复](pages/14-immich.html) | [源码目录](../../data/repositories/modeled-systems/immich/) · [search.service.ts](../../data/repositories/modeled-systems/immich/server/src/services/search.service.ts) |

本版为 2026 年 12 月 4 日的源码导航版。11 月的正文、图件和实验结论沿用原报告，新增了与实验版本对应的源码目录和补丁链接。[历史报告](../../experiments/2026-11-16/ten-system-behavior/report.html) · [原 HTML 的 SHA-256](original-sha256.json)
