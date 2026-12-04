# 两个典型项目的行为建模

Petclinic 的模型回答“切换主人或宠物后，读到的是谁的就诊记录”；AKS Store 的模型回答“顾客看到提交成功后，订单何时入库，管理员改变的是哪一单”。两份模型把页面、服务、后台动作和关键失败结果联系起来。源码取自毕设仓库中固定的上游提交。

| 项目 | 业务范围 | 项目入口核查 | 模型与证据 |
| --- | --- | --- | --- |
| Petclinic · `e8b747ab5227` | 主人、宠物、就诊、聚合档案、兽医目录、聊天工具与兽医索引 | 16 个 HTTP 方法与路径、11 项页面路由、4 个聊天工具，31 项均对应模型动作 | [38 条状态转移与源码位置](../../experiments/2026-12-04-project-behavior/petclinic.md) · [SysML v2](../../experiments/2026-12-04-project-behavior/petclinic.sysml) · [项目源码](../../data/repositories/modeled-systems/petclinic/) |
| AKS Store · `3c3ba3bd999d` | 商品与批量导入、购物车、订单发布与消费、管理端、生成助手、两个模拟角色 | 26 个 HTTP 方法与路径、10 项页面路由、2 个后台角色。30 项业务入口对应模型动作，另 8 项为探针、指标或示例端点 | [53 条状态转移与源码位置](../../experiments/2026-12-04-project-behavior/aks-store.md) · [SysML v2](../../experiments/2026-12-04-project-behavior/aks-store.sysml) · [项目源码](../../data/repositories/modeled-systems/aks-store/) |

入口数按固定版本的源码注册项计算。映射包括成功、拒绝、降级和重试；状态转移数是模型中的声明数。每种入口、模型事件和源码行可在[逐项覆盖清单](../../experiments/2026-12-04-project-behavior/entry-coverage.json)中复核。

## Petclinic：同一份档案可以有两种“没有就诊记录”

浏览器中新建主人、修改城市、添加宠物、改名并登记一次就诊后，网关读回了同一主人名下的 `RenamedPet` 和 `Browser check`。另一次实验通过网关操作两位主人和三只宠物，先打开第二位主人，再切回第一位。第一位主人的两只宠物分别有两条和零条就诊，第二位主人的宠物只有自己的那条。[浏览器记录](../../experiments/2026-12-04-project-behavior/clinic-browser.json) · [25 次网关请求及归属读回](../../experiments/2026-12-04-project-behavior/petclinic-http.json)

```mermaid
flowchart LR
    A[选择主人 ID] --> B[客户服务读出主人及宠物]
    B --> C{就诊服务可用}
    C -->|可用| D[按宠物 ID 关联就诊记录]
    C -->|请求失败| E[返回主人和宠物 / 就诊列表为空]
```

停掉就诊服务后，同一主人的档案仍返回 HTTP 200，先前有两条就诊的宠物也变成了空列表。让模型保留“就诊服务不可用”这个分支，才能区分真正的空记录和降级响应。聊天工具另用真实客户服务验证了列主人、新建主人、给同一主人添加宠物，以及检索兽医；外部模型选择哪个工具由本机夹具指定。[工具调用与独立读回](../../experiments/2026-12-04-project-behavior/petclinic-ai.json)

## AKS Store：订单被接受、被保存和被处理是三个可分别观察的状态

在管理端新建商品并把单价改为 4.50，顾客端将两件加入购物车并结算。管理员处理该订单后，后端按订单 ID 读回数量 2、单价 4.50、状态 1。另一次双订单对照只更新一笔，待处理列表里仍有另一笔，数据库中的两个状态分别为 1 和 0。[浏览器及订单读回](../../experiments/2026-12-04-project-behavior/aks-browser.json) · [双订单数据库对照](../../experiments/2026-12-04-project-behavior/aks-orders.json)

```mermaid
flowchart LR
    A[顾客提交] --> B[订单服务发布到 RabbitMQ]
    B --> C[返回 201 / 页面清空购物车]
    B --> D[后台消费]
    D -->|写入成功| E[DocumentDB 中状态为 0]
    D -->|写入失败| F[释放消息 / 等待重投]
    F --> D
    E --> G[管理员或模拟员工提交更新]
    G --> H[按订单 ID 读回新状态]
```

暂停消费者时，两次提交都返回 201，数据库中这两笔订单均为零条。恢复消费者后，两笔都可读。另一次停库实验中，消费者记录了写入失败和释放消息；数据库重启后的读回窗口中，同一合成顾客有一条待处理订单。之后上游镜像在重复导入示例数据时退出，因此这次证据只支持那次读回，不支持长期可用或恰好一次投递。[故障与恢复见证](../../experiments/2026-12-04-project-behavior/aks-retry.json) · [模拟顾客与模拟员工](../../experiments/2026-12-04-project-behavior/aks-actors.json)

管理端对价格 0 显示校验提示，发出的保存请求数为 0；同一商品直接提交给商品服务，HTTP 200 且可读回价格 0。另一项对照在浏览器向管理端返回一次受控 503，页面已经显示 Completed，而真实订单仍为 0。重新读入并成功处理后，后端状态才变成 1。[页面与接口对照](../../experiments/2026-12-04-project-behavior/aks-browser.json)

## 覆盖边界

上述覆盖以**固定提交中、面向业务的入口和操作**为单位。两个项目都完成了项目级建模，并有跨页面、服务和数据读回的见证。Petclinic 使用独立内存数据库和静态服务发现；AKS 使用本地 RabbitMQ 与 DocumentDB。未部署云端 Service Bus、Cosmos DB 或托管身份，未检验商用模型的自主工具选择、回答质量或绘图质量。Petclinic 缺少预嵌入资源时的完整重建和兽医工具的 JSON 异常分支保留为源码依据。部署工具、第三方组件内部状态和所有输入组合不在业务入口的计数内。[实验设置、用例及复算](../../experiments/2026-12-04-project-behavior/README.md)
