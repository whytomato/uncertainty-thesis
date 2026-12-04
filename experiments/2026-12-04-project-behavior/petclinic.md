# Petclinic 项目行为模型

下表按业务对象分组。每行记录一个操作在给定前态下产生的后态或可观察结果。相同状态名的自环允许读回或重复操作；名称只在所在分组内有效。源码链接定位到固定版本。各分组通过主人 ID、宠物 ID、商品 ID 或订单 ID 对接。

[SysML v2 文件](petclinic.sysml) · [实测记录与范围](README.md)

## Owner

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Unselected | List | Unselected | GET /owners 读出主人集合，查询不改变当前业务对象。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java#L76) |
| Unselected | Register | Selected | POST /owners 校验后生成主人 ID 并持久化。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java#L59) |
| Unselected | SelectExisting | Selected | GET /owners/{id} 按主人 ID 读取；不存在时 Optional 为空。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java#L68) |
| Selected | SwitchOwner | Selected | 用另一主人 ID 打开聚合档案，宠物集合随主人切换。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java#L55) |
| Selected | Update | Selected | PUT /owners/{id} 将编辑字段保存到现有主人。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java#L85) |
| Unselected | UpdateMissing | Unselected | 缺少目标主人时更新失败，无主人记录被新建。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java#L86) |

## Pet

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| NoPet | ReadTypes | NoPet | GET /petTypes 读取可选宠物类型。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java#L51) |
| NoPet | AddToOwner | Registered | POST /owners/{ownerId}/pets 将新宠物挂到既有主人，保存并返回 ID。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java#L65) |
| NoPet | MissingOwner | NoPet | 创建宠物时查无主人，抛出找不到资源异常。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java#L61) |
| Registered | SelectPet | Selected | GET /owners/*/pets/{petId} 按宠物 ID 读取详情，可重新选中旧宠物。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java#L90) |
| Selected | EditPet | Selected | PUT /owners/*/pets/{petId} 更新名字和出生日期；匹配到类型时更新类型。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java#L71) |
| NoPet | ReadMissing | NoPet | 读取不存在的宠物时返回资源不存在。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java#L96) |

## Visit

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| NoVisits | RegisterVisit | HasVisits | POST /owners/*/pets/{petId}/visits 写入路径中的宠物 ID 并保存。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java#L62) |
| HasVisits | RecordAgain | HasVisits | 同一宠物可追加另一条就诊，各条记录保留自己的 ID。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java#L64) |
| HasVisits | ReadOnePet | HasVisits | GET /owners/*/pets/{petId}/visits 只读回该宠物的就诊集合。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java#L69) |
| HasVisits | ReadBatch | HasVisits | GET /pets/visits 按 petId 列表批量读取，供网关关联。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java#L74) |

## Profile

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Requested | JoinVisits | Populated | GET /api/gateway/owners/{ownerId} 先取主人，再按逐只宠物 ID 对齐就诊。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java#L73) |
| Requested | VisitsUnavailable | Degraded | 就诊请求失败时保留主人和宠物，回退为空就诊集合。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java#L61) |
| Requested | GatewayFallback | Unavailable | 网关回退控制器向调用方返回服务不可用。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java#L15) |

## Vets

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Idle | ListVets | Listed | GET /vets 加载兽医及专业信息，用于兽医目录展示。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java#L47) |

## Chat

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Idle | Submit | AwaitingReply | POST /chatclient 接收问题，通过有会话记忆与工具的客户端请求回答。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java#L58) |
| AwaitingReply | ProviderReply | Answered | 返回模型输出文本。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java#L66) |
| AwaitingReply | ProviderError | Unavailable | 提供方调用异常时返回服务暂不可用的文字。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java#L69) |

## Tools

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Ready | ListOwners | Ready | 列主人工具从客户服务读取现有主人。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java#L41) |
| Ready | CreateOwner | Ready | 创建主人工具委托客户服务，结果带新对象信息。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java#L50) |
| Ready | AddPet | Ready | 添加宠物工具把主人 ID 一并传给客户服务。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java#L71) |
| Ready | SearchVets | Ready | 向量检索兽医；无筛选与有条件查询采用不同的返回上限。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java#L66) |
| Ready | VetToolFailure | Ready | 兽医工具捕获声明的异常时返回空列表。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java#L60) |

## VetIndex

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Empty | LoadSnapshot | Ready | 启动时存在预嵌入资源则加载现有兽医向量库。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java#L58) |
| Empty | BuildIndex | Ready | 缺少预嵌入资源时从兽医服务读取数据，生成文档并加入向量库。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java#L80) |

## Navigation

| 前态 | 操作 | 后态 | 行为与来源 |
| --- | --- | --- | --- |
| Home | OpenOwners | OwnerList | 主人列表从客户服务读入，再按页面查询词筛选。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js#L14) |
| OwnerList | OpenProfile | OwnerProfile | 按路由中的主人 ID 加载聚合档案。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js#L13) |
| OwnerProfile | OwnerForm | OwnerSaved | 新建与编辑表单分别走 POST 与 PUT，成功后再导航。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js#L46) |
| OwnerProfile | PetForm | PetSaved | 同一表单按宠物 ID 选择创建或编辑，并预读类型。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js#L58) |
| OwnerProfile | VisitForm | VisitsPage | 为当前宠物加载历史并提交新就诊。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js#L36) |
| Home | OpenDirectory | VetDirectory | 兽医列表读取服务结果。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js#L10) |
| Home | OpenChat | ChatView | 从页面向聊天端点发送用户输入。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js#L47) |
| Home | HomePage | Home | 欢迎页与重定向入口，业务导航从首页开始。[源码](https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/data/repositories/modeled-systems/petclinic/spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js#L16) |
