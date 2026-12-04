package PetclinicBehavior {
    state def OwnerBehavior {
        entry; then sUnselected;
        state sUnselected;
        state sSelected;
        transition tList first sUnselected accept OwnerList then sUnselected;
        transition tRegister first sUnselected accept OwnerRegister then sSelected;
        transition tSelectExisting first sUnselected accept OwnerSelectExisting then sSelected;
        transition tSwitchOwner first sSelected accept OwnerSwitchOwner then sSelected;
        transition tUpdate first sSelected accept OwnerUpdate then sSelected;
        transition tUpdateMissing first sUnselected accept OwnerUpdateMissing then sUnselected;
    }
    item def OwnerList {
        doc /* GET /owners 读出主人集合，查询不改变当前业务对象。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:76 */
    }
    item def OwnerRegister {
        doc /* POST /owners 校验后生成主人 ID 并持久化。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:59 */
    }
    item def OwnerSelectExisting {
        doc /* GET /owners/{id} 按主人 ID 读取；不存在时 Optional 为空。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:68 */
    }
    item def OwnerSwitchOwner {
        doc /* 用另一主人 ID 打开聚合档案，宠物集合随主人切换。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:55 */
    }
    item def OwnerUpdate {
        doc /* PUT /owners/{id} 将编辑字段保存到现有主人。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:85 */
    }
    item def OwnerUpdateMissing {
        doc /* 缺少目标主人时更新失败，无主人记录被新建。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:86 */
    }
    state def PetBehavior {
        entry; then sNoPet;
        state sNoPet;
        state sRegistered;
        state sSelected;
        transition tReadTypes first sNoPet accept PetReadTypes then sNoPet;
        transition tAddToOwner first sNoPet accept PetAddToOwner then sRegistered;
        transition tMissingOwner first sNoPet accept PetMissingOwner then sNoPet;
        transition tSelectPet first sRegistered accept PetSelectPet then sSelected;
        transition tEditPet first sSelected accept PetEditPet then sSelected;
        transition tReadMissing first sNoPet accept PetReadMissing then sNoPet;
    }
    item def PetReadTypes {
        doc /* GET /petTypes 读取可选宠物类型。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:51 */
    }
    item def PetAddToOwner {
        doc /* POST /owners/{ownerId}/pets 将新宠物挂到既有主人，保存并返回 ID。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:65 */
    }
    item def PetMissingOwner {
        doc /* 创建宠物时查无主人，抛出找不到资源异常。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:61 */
    }
    item def PetSelectPet {
        doc /* GET /owners/任意主人/pets/{petId} 按宠物 ID 读取详情，可重新选中旧宠物。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:90 */
    }
    item def PetEditPet {
        doc /* PUT /owners/任意主人/pets/{petId} 更新名字和出生日期；匹配到类型时更新类型。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:71 */
    }
    item def PetReadMissing {
        doc /* 读取不存在的宠物时返回资源不存在。data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:96 */
    }
    state def VisitBehavior {
        entry; then sNoVisits;
        state sNoVisits;
        state sHasVisits;
        transition tRegisterVisit first sNoVisits accept VisitRegisterVisit then sHasVisits;
        transition tRecordAgain first sHasVisits accept VisitRecordAgain then sHasVisits;
        transition tReadOnePet first sHasVisits accept VisitReadOnePet then sHasVisits;
        transition tReadBatch first sHasVisits accept VisitReadBatch then sHasVisits;
    }
    item def VisitRegisterVisit {
        doc /* POST /owners/任意主人/pets/{petId}/visits 写入路径中的宠物 ID 并保存。data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:62 */
    }
    item def VisitRecordAgain {
        doc /* 同一宠物可追加另一条就诊，各条记录保留自己的 ID。data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:64 */
    }
    item def VisitReadOnePet {
        doc /* GET /owners/任意主人/pets/{petId}/visits 只读回该宠物的就诊集合。data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:69 */
    }
    item def VisitReadBatch {
        doc /* GET /pets/visits 按 petId 列表批量读取，供网关关联。data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:74 */
    }
    state def ProfileBehavior {
        entry; then sRequested;
        state sRequested;
        state sPopulated;
        state sDegraded;
        state sUnavailable;
        transition tJoinVisits first sRequested accept ProfileJoinVisits then sPopulated;
        transition tVisitsUnavailable first sRequested accept ProfileVisitsUnavailable then sDegraded;
        transition tGatewayFallback first sRequested accept ProfileGatewayFallback then sUnavailable;
    }
    item def ProfileJoinVisits {
        doc /* GET /api/gateway/owners/{ownerId} 先取主人，再按逐只宠物 ID 对齐就诊。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:73 */
    }
    item def ProfileVisitsUnavailable {
        doc /* 就诊请求失败时保留主人和宠物，回退为空就诊集合。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:61 */
    }
    item def ProfileGatewayFallback {
        doc /* 网关回退控制器向调用方返回服务不可用。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java:15 */
    }
    state def VetsBehavior {
        entry; then sIdle;
        state sIdle;
        state sListed;
        transition tListVets first sIdle accept VetsListVets then sListed;
    }
    item def VetsListVets {
        doc /* GET /vets 加载兽医及专业信息，用于兽医目录展示。data/repositories/modeled-systems/petclinic/spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:47 */
    }
    state def ChatBehavior {
        entry; then sIdle;
        state sIdle;
        state sAwaitingReply;
        state sAnswered;
        state sUnavailable;
        transition tSubmit first sIdle accept ChatSubmit then sAwaitingReply;
        transition tProviderReply first sAwaitingReply accept ChatProviderReply then sAnswered;
        transition tProviderError first sAwaitingReply accept ChatProviderError then sUnavailable;
    }
    item def ChatSubmit {
        doc /* POST /chatclient 接收问题，通过有会话记忆与工具的客户端请求回答。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:58 */
    }
    item def ChatProviderReply {
        doc /* 返回模型输出文本。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:66 */
    }
    item def ChatProviderError {
        doc /* 提供方调用异常时返回服务暂不可用的文字。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:69 */
    }
    state def ToolsBehavior {
        entry; then sReady;
        state sReady;
        transition tListOwners first sReady accept ToolsListOwners then sReady;
        transition tCreateOwner first sReady accept ToolsCreateOwner then sReady;
        transition tAddPet first sReady accept ToolsAddPet then sReady;
        transition tSearchVets first sReady accept ToolsSearchVets then sReady;
        transition tVetToolFailure first sReady accept ToolsVetToolFailure then sReady;
    }
    item def ToolsListOwners {
        doc /* 列主人工具从客户服务读取现有主人。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:41 */
    }
    item def ToolsCreateOwner {
        doc /* 创建主人工具委托客户服务，结果带新对象信息。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:50 */
    }
    item def ToolsAddPet {
        doc /* 添加宠物工具把主人 ID 一并传给客户服务。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:71 */
    }
    item def ToolsSearchVets {
        doc /* 向量检索兽医；无筛选与有条件查询采用不同的返回上限。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:66 */
    }
    item def ToolsVetToolFailure {
        doc /* 兽医工具捕获声明的异常时返回空列表。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:60 */
    }
    state def VetIndexBehavior {
        entry; then sEmpty;
        state sEmpty;
        state sReady;
        transition tLoadSnapshot first sEmpty accept VetIndexLoadSnapshot then sReady;
        transition tBuildIndex first sEmpty accept VetIndexBuildIndex then sReady;
    }
    item def VetIndexLoadSnapshot {
        doc /* 启动时存在预嵌入资源则加载现有兽医向量库。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:58 */
    }
    item def VetIndexBuildIndex {
        doc /* 缺少预嵌入资源时从兽医服务读取数据，生成文档并加入向量库。data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:80 */
    }
    state def NavigationBehavior {
        entry; then sHome;
        state sHome;
        state sOwnerList;
        state sOwnerProfile;
        state sOwnerSaved;
        state sPetSaved;
        state sVisitsPage;
        state sVetDirectory;
        state sChatView;
        transition tOpenOwners first sHome accept NavigationOpenOwners then sOwnerList;
        transition tOpenProfile first sOwnerList accept NavigationOpenProfile then sOwnerProfile;
        transition tOwnerForm first sOwnerProfile accept NavigationOwnerForm then sOwnerSaved;
        transition tPetForm first sOwnerProfile accept NavigationPetForm then sPetSaved;
        transition tVisitForm first sOwnerProfile accept NavigationVisitForm then sVisitsPage;
        transition tOpenDirectory first sHome accept NavigationOpenDirectory then sVetDirectory;
        transition tOpenChat first sHome accept NavigationOpenChat then sChatView;
        transition tHomePage first sHome accept NavigationHomePage then sHome;
    }
    item def NavigationOpenOwners {
        doc /* 主人列表从客户服务读入，再按页面查询词筛选。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:14 */
    }
    item def NavigationOpenProfile {
        doc /* 按路由中的主人 ID 加载聚合档案。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:13 */
    }
    item def NavigationOwnerForm {
        doc /* 新建与编辑表单分别走 POST 与 PUT，成功后再导航。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:46 */
    }
    item def NavigationPetForm {
        doc /* 同一表单按宠物 ID 选择创建或编辑，并预读类型。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:58 */
    }
    item def NavigationVisitForm {
        doc /* 为当前宠物加载历史并提交新就诊。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:36 */
    }
    item def NavigationOpenDirectory {
        doc /* 兽医列表读取服务结果。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js:10 */
    }
    item def NavigationOpenChat {
        doc /* 从页面向聊天端点发送用户输入。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:47 */
    }
    item def NavigationHomePage {
        doc /* 欢迎页与重定向入口，业务导航从首页开始。data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:16 */
    }
    action def RegisterAndRevisit {
        first start;
        then action stepOwnerRegister { doc /* OwnerBehavior::tRegister; data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:59 */ }
        then action stepPetAddToOwner { doc /* PetBehavior::tAddToOwner; data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:65 */ }
        then action stepVisitRegisterVisit { doc /* VisitBehavior::tRegisterVisit; data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:62 */ }
        then action stepOwnerSwitchOwner { doc /* OwnerBehavior::tSwitchOwner; data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:55 */ }
        then action stepProfileJoinVisits { doc /* ProfileBehavior::tJoinVisits; data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:73 */ }
        then done;
    }
    action def ReadWhenVisitsUnavailable {
        first start;
        then action stepOwnerSelectExisting { doc /* OwnerBehavior::tSelectExisting; data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:68 */ }
        then action stepProfileVisitsUnavailable { doc /* ProfileBehavior::tVisitsUnavailable; data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:61 */ }
        then done;
    }
    action def ChatToolWriteAndRead {
        first start;
        then action stepChatSubmit { doc /* ChatBehavior::tSubmit; data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:58 */ }
        then action stepToolsAddPet { doc /* ToolsBehavior::tAddPet; data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:71 */ }
        then action stepChatProviderReply { doc /* ChatBehavior::tProviderReply; data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:66 */ }
        then action stepOwnerSelectExisting { doc /* OwnerBehavior::tSelectExisting; data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:68 */ }
        then done;
    }
}
