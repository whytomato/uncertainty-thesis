# AKS Store 项目行为模型

下表按业务对象分组。每行记录一个操作在给定前态下产生的后态或可观察结果。相同状态名的自环允许读回或重复操作；名称只在所在分组内有效。源码链接定位到固定版本。各分组通过主人 ID、宠物 ID、商品 ID 或订单 ID 对接。

[SysML v2 文件](aks-store.sysml) · [实测记录与范围](README.md)

## Catalog

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Absent | Create | Present | POST / 校验商品，分配递增 ID 并放入内存集合。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs#L100) |
| Absent | InvalidCreate | Absent | 名字或图片为空、价格小于零等校验失败时拒绝插入。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs#L97) |
| Present | List | Present | GET / 列出内存中的全部商品。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs#L29) |
| Present | Read | Present | GET /{product_id} 按 ID 返回业务对象。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs#L18) |
| Absent | MissingRead | Absent | 目标 ID 不存在，读操作返回 404。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs#L7) |
| Present | Edit | Present | PUT / 校验字段后替换对应 ID 的商品。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs#L111) |
| Present | Delete | Absent | DELETE /{product_id} 删除匹配项；再次读回应找不到该 ID。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs#L121) |
| Absent | MissingUpdateDelete | Absent | 更新或删除不存在的 ID 返回找不到商品。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs#L93) |
| Absent | BatchImport | Present | POST /import 逐个插入；首个无效项会中止，先前成功项已写入。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs#L67) |
| Present | ImportPartial | Present | 前一项已成功而后一项无效时，保留已插入项并返回错误。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs#L68) |
| Absent | CreateZeroPrice | Present | 直接提交给商品接口时价格零通过校验，负值才被拒绝。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs#L47) |

## Cart

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Empty | AddItem | Filled | 客户端首次添加商品后，记录商品对象与数量。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts#L26) |
| Filled | RepeatItem | Filled | 同一 ID 的商品再次加入，数量累加；总价按价格乘数量汇总。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts#L24) |
| Filled | RemoveOneOfMany | Filled | 删除选中项目，仍有其他商品时重新计算总额和件数。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts#L31) |
| Filled | Reload | Filled | 持久化购物车并在页面重新加载时从本地存储恢复。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts#L15) |
| Filled | Checkout | Submitted | 将商品 ID、数量、单价与生成的顾客号提交给订单入口。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue#L127) |
| Submitted | Accepted | Empty | 收到成功 HTTP 响应后清空购物车。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue#L136) |
| Submitted | Rejected | Filled | 请求失败或非成功响应时保留购物车供后续操作。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue#L135) |
| Filled | RemoveLast | Empty | 删除唯一选中项目后，购物车件数和总价均归零。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts#L31) |

## Order

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Draft | Publish | Queued | POST / 将订单编码送入消息发布器，成功返回 201。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/order-service/routes/root.js#L6) |
| Queued | Consume | Pending | 消息解码后分配订单号，状态设置为 Pending。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/orderqueue.go#L23) |
| Pending | PersistThenAck | Stored | 先落数据库再确认消息；接收失败或持久化失败另行处理。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go#L102) |
| Pending | WriteFailed | AwaitingRetry | 数据库写入失败时 AMQP 释放消息；Service Bus 留待锁过期后重投。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go#L192) |
| Stored | FetchPending | Stored | GET /order/fetch 查询待处理订单，数据库过滤 status=Pending。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go#L174) |
| Stored | ReadById | Stored | GET /order/:id 校验并规范化十进制 ID，再查询单笔订单。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/main.go#L135) |
| Stored | UpdateStatus | Updated | PUT /order 用订单号更新状态；Mongo 实现只修改 status 字段。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go#L251) |
| Updated | ReadBack | Updated | 重新按 ID 读取，可与待处理队列成员资格独立比较。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go#L205) |
| AwaitingRetry | Redeliver | Pending | 再次收到消息时重新解码并尝试写库。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go#L92) |

## Admin

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Pending | ClickComplete | LocalProcessing | 管理端先将本地状态设为 1，再提交 PUT。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue#L99) |
| LocalProcessing | UpdateOK | List | 成功时调用本地移除方法并导航回列表。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue#L109) |
| LocalProcessing | UpdateFailed | ErrorNotice | 更新失败时显示错误，点击前已更改的本地状态需要与数据库分别观察。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue#L113) |
| List | LoadPending | Pending | 管理端启动时加载待处理订单及商品列表。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/App.vue#L31) |
| List | OpenOrder | Pending | 管理端打开单据，按路由 ID 匹配当前订单；无订单时显示加载状态。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue#L76) |

## AdminProduct

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Editing | Save | Submitted | 管理端表单按新建或编辑提交商品，收到响应后处理页面状态。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue#L372) |
| Editing | GenerateDescription | Editing | 请求生成文案，将成功文本或失败提示显示在编辑页。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue#L224) |
| Editing | GenerateImage | Editing | 请求商品图片并处理超时、失败和能力不可用。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue#L300) |
| List | OpenProduct | Detail | 从管理目录进入商品详情。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/router/index.ts#L15) |
| Detail | Edit | Editing | 从详情进入编辑页面。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductDetailView.vue#L3) |
| List | Add | Editing | 创建商品入口复用管理表单。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/router/index.ts#L17) |
| Home | ListProducts | List | 管理端商品目录显示商品并允许进入详情。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/router/index.ts#L14) |
| Submitted | SaveOK | Detail | 读取返回的商品 ID，更新本地商品集合并导航到该商品详情。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue#L406) |
| Submitted | SaveError | Editing | 失败时停留在表单，提示保存商品出错。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue#L410) |
| Editing | RejectZeroInForm | Editing | 管理页面价格小于等于零时显示校验提示，不发出保存请求。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue#L213) |

## Assistant

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Idle | DiscoverCapabilities | Ready | 健康响应含可用能力；图片能力取决于端点和部署名配置。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/ai-service/main.py#L38) |
| Ready | Describe | TextOrError | 生成文案使用配置的本地或托管提供方，将回复或错误返回调用方。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/ai-service/routers/description_generator.py#L154) |
| Ready | Image | ImageOrError | 图片成功时返回结果；提供方拒绝请求与其他异常分别处理。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/ai-service/routers/image_generator.py#L107) |
| Ready | Proxy | ReplyOrError | 商品服务代理生成请求，限制载荷并传回上游状态和正文。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/ai.rs#L44) |
| Ready | Dataset | DatasetReady | GET /ai/tuning/dataset 用商品字段生成微调问答数据。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/product-service/src/routes/ai.rs#L192) |

## Simulation

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Idle | VirtualCustomer | Submitted | 模拟顾客按周期向订单服务发起下单。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/virtual-customer/src/main.rs#L77) |
| Idle | VirtualWorker | Processed | 模拟员工读取待处理列表并逐单发送 Processing 状态更新。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/virtual-worker/src/main.rs#L135) |

## Storefront

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Browsing | ChooseProduct | Detail | 从商品列表进入产品详情，查看单品并可加入购物车。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/router/index.ts#L10) |
| Detail | OpenCart | CartView | 按 /cart 路由进入购物车视图。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/router/index.ts#L11) |
| Home | Browse | Browsing | 顾客首页展示商品列表，供选择商品。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/aks-store/src/store-front/src/router/index.ts#L9) |
