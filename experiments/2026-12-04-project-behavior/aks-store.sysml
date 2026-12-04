package AksStoreBehavior {
    state def CatalogBehavior {
        entry; then sAbsent;
        state sAbsent;
        state sPresent;
        transition tCreate first sAbsent accept CatalogCreate then sPresent;
        transition tInvalidCreate first sAbsent accept CatalogInvalidCreate then sAbsent;
        transition tList first sPresent accept CatalogList then sPresent;
        transition tRead first sPresent accept CatalogRead then sPresent;
        transition tMissingRead first sAbsent accept CatalogMissingRead then sAbsent;
        transition tEdit first sPresent accept CatalogEdit then sPresent;
        transition tDelete first sPresent accept CatalogDelete then sAbsent;
        transition tMissingUpdateDelete first sAbsent accept CatalogMissingUpdateDelete then sAbsent;
        transition tBatchImport first sAbsent accept CatalogBatchImport then sPresent;
        transition tImportPartial first sPresent accept CatalogImportPartial then sPresent;
        transition tCreateZeroPrice first sAbsent accept CatalogCreateZeroPrice then sPresent;
    }
    item def CatalogCreate {
        doc /* POST / 校验商品，分配递增 ID 并放入内存集合。data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:100 */
    }
    item def CatalogInvalidCreate {
        doc /* 名字或图片为空、价格小于零等校验失败时拒绝插入。data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:97 */
    }
    item def CatalogList {
        doc /* GET / 列出内存中的全部商品。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs:29 */
    }
    item def CatalogRead {
        doc /* GET /{product_id} 按 ID 返回业务对象。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs:18 */
    }
    item def CatalogMissingRead {
        doc /* 目标 ID 不存在，读操作返回 404。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs:7 */
    }
    item def CatalogEdit {
        doc /* PUT / 校验字段后替换对应 ID 的商品。data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:111 */
    }
    item def CatalogDelete {
        doc /* DELETE /{product_id} 删除匹配项；再次读回应找不到该 ID。data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:121 */
    }
    item def CatalogMissingUpdateDelete {
        doc /* 更新或删除不存在的 ID 返回找不到商品。data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:93 */
    }
    item def CatalogBatchImport {
        doc /* POST /import 逐个插入；首个无效项会中止，先前成功项已写入。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs:67 */
    }
    item def CatalogImportPartial {
        doc /* 前一项已成功而后一项无效时，保留已插入项并返回错误。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/products.rs:68 */
    }
    item def CatalogCreateZeroPrice {
        doc /* 直接提交给商品接口时价格零通过校验，负值才被拒绝。data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:47 */
    }
    state def CartBehavior {
        entry; then sEmpty;
        state sEmpty;
        state sFilled;
        state sSubmitted;
        transition tAddItem first sEmpty accept CartAddItem then sFilled;
        transition tRepeatItem first sFilled accept CartRepeatItem then sFilled;
        transition tRemoveOneOfMany first sFilled accept CartRemoveOneOfMany then sFilled;
        transition tReload first sFilled accept CartReload then sFilled;
        transition tCheckout first sFilled accept CartCheckout then sSubmitted;
        transition tAccepted first sSubmitted accept CartAccepted then sEmpty;
        transition tRejected first sSubmitted accept CartRejected then sFilled;
        transition tRemoveLast first sFilled accept CartRemoveLast then sEmpty;
    }
    item def CartAddItem {
        doc /* 客户端首次添加商品后，记录商品对象与数量。data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts:26 */
    }
    item def CartRepeatItem {
        doc /* 同一 ID 的商品再次加入，数量累加；总价按价格乘数量汇总。data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts:24 */
    }
    item def CartRemoveOneOfMany {
        doc /* 删除选中项目，仍有其他商品时重新计算总额和件数。data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts:31 */
    }
    item def CartReload {
        doc /* 持久化购物车并在页面重新加载时从本地存储恢复。data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts:15 */
    }
    item def CartCheckout {
        doc /* 将商品 ID、数量、单价与生成的顾客号提交给订单入口。data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue:127 */
    }
    item def CartAccepted {
        doc /* 收到成功 HTTP 响应后清空购物车。data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue:136 */
    }
    item def CartRejected {
        doc /* 请求失败或非成功响应时保留购物车供后续操作。data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue:135 */
    }
    item def CartRemoveLast {
        doc /* 删除唯一选中项目后，购物车件数和总价均归零。data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts:31 */
    }
    state def OrderBehavior {
        entry; then sDraft;
        state sDraft;
        state sQueued;
        state sPending;
        state sStored;
        state sAwaitingRetry;
        state sUpdated;
        transition tPublish first sDraft accept OrderPublish then sQueued;
        transition tConsume first sQueued accept OrderConsume then sPending;
        transition tPersistThenAck first sPending accept OrderPersistThenAck then sStored;
        transition tWriteFailed first sPending accept OrderWriteFailed then sAwaitingRetry;
        transition tFetchPending first sStored accept OrderFetchPending then sStored;
        transition tReadById first sStored accept OrderReadById then sStored;
        transition tUpdateStatus first sStored accept OrderUpdateStatus then sUpdated;
        transition tReadBack first sUpdated accept OrderReadBack then sUpdated;
        transition tRedeliver first sAwaitingRetry accept OrderRedeliver then sPending;
    }
    item def OrderPublish {
        doc /* POST / 将订单编码送入消息发布器，成功返回 201。data/repositories/modeled-systems/aks-store/src/order-service/routes/root.js:6 */
    }
    item def OrderConsume {
        doc /* 消息解码后分配订单号，状态设置为 Pending。data/repositories/modeled-systems/aks-store/src/makeline-service/orderqueue.go:23 */
    }
    item def OrderPersistThenAck {
        doc /* 先落数据库再确认消息；接收失败或持久化失败另行处理。data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go:102 */
    }
    item def OrderWriteFailed {
        doc /* 数据库写入失败时 AMQP 释放消息；Service Bus 留待锁过期后重投。data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go:192 */
    }
    item def OrderFetchPending {
        doc /* GET /order/fetch 查询待处理订单，数据库过滤 status=Pending。data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:174 */
    }
    item def OrderReadById {
        doc /* GET /order/:id 校验并规范化十进制 ID，再查询单笔订单。data/repositories/modeled-systems/aks-store/src/makeline-service/main.go:135 */
    }
    item def OrderUpdateStatus {
        doc /* PUT /order 用订单号更新状态；Mongo 实现只修改 status 字段。data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:251 */
    }
    item def OrderReadBack {
        doc /* 重新按 ID 读取，可与待处理队列成员资格独立比较。data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:205 */
    }
    item def OrderRedeliver {
        doc /* 再次收到消息时重新解码并尝试写库。data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go:92 */
    }
    state def AdminBehavior {
        entry; then sList;
        state sPending;
        state sLocalProcessing;
        state sList;
        state sErrorNotice;
        transition tClickComplete first sPending accept AdminClickComplete then sLocalProcessing;
        transition tUpdateOK first sLocalProcessing accept AdminUpdateOK then sList;
        transition tUpdateFailed first sLocalProcessing accept AdminUpdateFailed then sErrorNotice;
        transition tLoadPending first sList accept AdminLoadPending then sPending;
        transition tOpenOrder first sList accept AdminOpenOrder then sPending;
    }
    item def AdminClickComplete {
        doc /* 管理端先将本地状态设为 1，再提交 PUT。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue:99 */
    }
    item def AdminUpdateOK {
        doc /* 成功时调用本地移除方法并导航回列表。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue:109 */
    }
    item def AdminUpdateFailed {
        doc /* 更新失败时显示错误，点击前已更改的本地状态需要与数据库分别观察。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue:113 */
    }
    item def AdminLoadPending {
        doc /* 管理端启动时加载待处理订单及商品列表。data/repositories/modeled-systems/aks-store/src/store-admin/src/App.vue:31 */
    }
    item def AdminOpenOrder {
        doc /* 管理端打开单据，按路由 ID 匹配当前订单；无订单时显示加载状态。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue:76 */
    }
    state def AdminProductBehavior {
        entry; then sHome;
        state sEditing;
        state sSubmitted;
        state sList;
        state sDetail;
        state sHome;
        transition tSave first sEditing accept AdminProductSave then sSubmitted;
        transition tGenerateDescription first sEditing accept AdminProductGenerateDescription then sEditing;
        transition tGenerateImage first sEditing accept AdminProductGenerateImage then sEditing;
        transition tOpenProduct first sList accept AdminProductOpenProduct then sDetail;
        transition tEdit first sDetail accept AdminProductEdit then sEditing;
        transition tAdd first sList accept AdminProductAdd then sEditing;
        transition tListProducts first sHome accept AdminProductListProducts then sList;
        transition tSaveOK first sSubmitted accept AdminProductSaveOK then sDetail;
        transition tSaveError first sSubmitted accept AdminProductSaveError then sEditing;
        transition tRejectZeroInForm first sEditing accept AdminProductRejectZeroInForm then sEditing;
    }
    item def AdminProductSave {
        doc /* 管理端表单按新建或编辑提交商品，收到响应后处理页面状态。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:372 */
    }
    item def AdminProductGenerateDescription {
        doc /* 请求生成文案，将成功文本或失败提示显示在编辑页。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:224 */
    }
    item def AdminProductGenerateImage {
        doc /* 请求商品图片并处理超时、失败和能力不可用。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:300 */
    }
    item def AdminProductOpenProduct {
        doc /* 从管理目录进入商品详情。data/repositories/modeled-systems/aks-store/src/store-admin/src/router/index.ts:15 */
    }
    item def AdminProductEdit {
        doc /* 从详情进入编辑页面。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductDetailView.vue:3 */
    }
    item def AdminProductAdd {
        doc /* 创建商品入口复用管理表单。data/repositories/modeled-systems/aks-store/src/store-admin/src/router/index.ts:17 */
    }
    item def AdminProductListProducts {
        doc /* 管理端商品目录显示商品并允许进入详情。data/repositories/modeled-systems/aks-store/src/store-admin/src/router/index.ts:14 */
    }
    item def AdminProductSaveOK {
        doc /* 读取返回的商品 ID，更新本地商品集合并导航到该商品详情。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:406 */
    }
    item def AdminProductSaveError {
        doc /* 失败时停留在表单，提示保存商品出错。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:410 */
    }
    item def AdminProductRejectZeroInForm {
        doc /* 管理页面价格小于等于零时显示校验提示，不发出保存请求。data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:213 */
    }
    state def AssistantBehavior {
        entry; then sIdle;
        state sIdle;
        state sReady;
        state sTextOrError;
        state sImageOrError;
        state sReplyOrError;
        state sDatasetReady;
        transition tDiscoverCapabilities first sIdle accept AssistantDiscoverCapabilities then sReady;
        transition tDescribe first sReady accept AssistantDescribe then sTextOrError;
        transition tImage first sReady accept AssistantImage then sImageOrError;
        transition tProxy first sReady accept AssistantProxy then sReplyOrError;
        transition tDataset first sReady accept AssistantDataset then sDatasetReady;
    }
    item def AssistantDiscoverCapabilities {
        doc /* 健康响应含可用能力；图片能力取决于端点和部署名配置。data/repositories/modeled-systems/aks-store/src/ai-service/main.py:38 */
    }
    item def AssistantDescribe {
        doc /* 生成文案使用配置的本地或托管提供方，将回复或错误返回调用方。data/repositories/modeled-systems/aks-store/src/ai-service/routers/description_generator.py:154 */
    }
    item def AssistantImage {
        doc /* 图片成功时返回结果；提供方拒绝请求与其他异常分别处理。data/repositories/modeled-systems/aks-store/src/ai-service/routers/image_generator.py:107 */
    }
    item def AssistantProxy {
        doc /* 商品服务代理生成请求，限制载荷并传回上游状态和正文。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/ai.rs:44 */
    }
    item def AssistantDataset {
        doc /* GET /ai/tuning/dataset 用商品字段生成微调问答数据。data/repositories/modeled-systems/aks-store/src/product-service/src/routes/ai.rs:192 */
    }
    state def SimulationBehavior {
        entry; then sIdle;
        state sIdle;
        state sSubmitted;
        state sProcessed;
        transition tVirtualCustomer first sIdle accept SimulationVirtualCustomer then sSubmitted;
        transition tVirtualWorker first sIdle accept SimulationVirtualWorker then sProcessed;
    }
    item def SimulationVirtualCustomer {
        doc /* 模拟顾客按周期向订单服务发起下单。data/repositories/modeled-systems/aks-store/src/virtual-customer/src/main.rs:77 */
    }
    item def SimulationVirtualWorker {
        doc /* 模拟员工读取待处理列表并逐单发送 Processing 状态更新。data/repositories/modeled-systems/aks-store/src/virtual-worker/src/main.rs:135 */
    }
    state def StorefrontBehavior {
        entry; then sHome;
        state sBrowsing;
        state sDetail;
        state sCartView;
        state sHome;
        transition tChooseProduct first sBrowsing accept StorefrontChooseProduct then sDetail;
        transition tOpenCart first sDetail accept StorefrontOpenCart then sCartView;
        transition tBrowse first sHome accept StorefrontBrowse then sBrowsing;
    }
    item def StorefrontChooseProduct {
        doc /* 从商品列表进入产品详情，查看单品并可加入购物车。data/repositories/modeled-systems/aks-store/src/store-front/src/router/index.ts:10 */
    }
    item def StorefrontOpenCart {
        doc /* 按 /cart 路由进入购物车视图。data/repositories/modeled-systems/aks-store/src/store-front/src/router/index.ts:11 */
    }
    item def StorefrontBrowse {
        doc /* 顾客首页展示商品列表，供选择商品。data/repositories/modeled-systems/aks-store/src/store-front/src/router/index.ts:9 */
    }
    action def CatalogToProcessedOrder {
        first start;
        then action stepAdminProductSave { doc /* AdminProductBehavior::tSave; data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:372 */ }
        then action stepCatalogCreate { doc /* CatalogBehavior::tCreate; data/repositories/modeled-systems/aks-store/src/product-service/src/models.rs:100 */ }
        then action stepAdminProductSaveOK { doc /* AdminProductBehavior::tSaveOK; data/repositories/modeled-systems/aks-store/src/store-admin/src/views/ProductFormView.vue:406 */ }
        then action stepCartAddItem { doc /* CartBehavior::tAddItem; data/repositories/modeled-systems/aks-store/src/store-front/src/stores/index.ts:26 */ }
        then action stepCartCheckout { doc /* CartBehavior::tCheckout; data/repositories/modeled-systems/aks-store/src/store-front/src/views/ShoppingCartView.vue:127 */ }
        then action stepOrderPublish { doc /* OrderBehavior::tPublish; data/repositories/modeled-systems/aks-store/src/order-service/routes/root.js:6 */ }
        then action stepOrderConsume { doc /* OrderBehavior::tConsume; data/repositories/modeled-systems/aks-store/src/makeline-service/orderqueue.go:23 */ }
        then action stepOrderPersistThenAck { doc /* OrderBehavior::tPersistThenAck; data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go:102 */ }
        then action stepAdminClickComplete { doc /* AdminBehavior::tClickComplete; data/repositories/modeled-systems/aks-store/src/store-admin/src/views/OrderDetailView.vue:99 */ }
        then action stepOrderUpdateStatus { doc /* OrderBehavior::tUpdateStatus; data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:251 */ }
        then action stepOrderReadBack { doc /* OrderBehavior::tReadBack; data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:205 */ }
        then done;
    }
    action def VirtualOrder {
        first start;
        then action stepSimulationVirtualCustomer { doc /* SimulationBehavior::tVirtualCustomer; data/repositories/modeled-systems/aks-store/src/virtual-customer/src/main.rs:77 */ }
        then action stepOrderPublish { doc /* OrderBehavior::tPublish; data/repositories/modeled-systems/aks-store/src/order-service/routes/root.js:6 */ }
        then action stepOrderConsume { doc /* OrderBehavior::tConsume; data/repositories/modeled-systems/aks-store/src/makeline-service/orderqueue.go:23 */ }
        then action stepOrderPersistThenAck { doc /* OrderBehavior::tPersistThenAck; data/repositories/modeled-systems/aks-store/src/makeline-service/consumer.go:102 */ }
        then action stepOrderFetchPending { doc /* OrderBehavior::tFetchPending; data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:174 */ }
        then action stepSimulationVirtualWorker { doc /* SimulationBehavior::tVirtualWorker; data/repositories/modeled-systems/aks-store/src/virtual-worker/src/main.rs:135 */ }
        then action stepOrderUpdateStatus { doc /* OrderBehavior::tUpdateStatus; data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:251 */ }
        then action stepOrderReadBack { doc /* OrderBehavior::tReadBack; data/repositories/modeled-systems/aks-store/src/makeline-service/mongodb.go:205 */ }
        then done;
    }
}
