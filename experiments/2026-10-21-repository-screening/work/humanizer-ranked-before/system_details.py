"""Human-reviewed service inventory for the pinned research repositories."""
SYSTEMS = {
    "petclinic": {
        "summary": "以 Java 和 Spring 实现的诊所系统。主人、就诊、兽医和 AI 分属独立服务，Gateway 提供 Vue 页面并转发 REST 请求。",
        "services": [
            ("浏览器界面", "JavaScript / Vue", "主人、宠物、就诊、兽医和聊天页面；静态资源随 Gateway 发布", "spring-petclinic-api-gateway/src/main/resources/static/scripts"),
            ("API Gateway", "Java / Spring Cloud Gateway", "REST 路由、主人详情聚合、熔断与重试；不设业务数据库", "spring-petclinic-api-gateway"),
            ("Customers", "Java / Spring Boot + JPA", "主人与宠物 REST；本次使用独立 HSQLDB", "spring-petclinic-customers-service"),
            ("Visits", "Java / Spring Boot + JPA", "就诊 REST；本次使用独立 HSQLDB", "spring-petclinic-visits-service"),
            ("Vets", "Java / Spring Boot + JPA", "兽医与专长 REST；本次使用独立 HSQLDB", "spring-petclinic-vets-service"),
            ("GenAI", "Java / Spring AI", "聊天、四个工具、SimpleVectorStore 兽医检索；通过 HTTP 调用业务服务", "spring-petclinic-genai-service"),
            ("Config、Discovery、Admin（3 个进程）", "Java / Spring Cloud、Eureka、Boot Admin", "配置分发、服务发现和管理；Admin 未纳入本次运行", "pom.xml"),
        ],
        "flows": [
            ("主人详情", "Vue → Gateway → Customers + Visits", "HTTP / REST", "网关合并主人、宠物和就诊记录；Visits 调用失败会被转为空列表。"),
            ("AI 新增主人", "Vue → Gateway → GenAI → LLM → GenAI 工具 → Customers", "REST + OpenAI 兼容 HTTP", "模型生成工具参数，由 Customers 写入数据库；写入结果可通过业务接口查询。"),
            ("兽医查询", "GenAI → SimpleVectorStore / Vets", "进程内向量检索 + REST", "预生成向量与 embedding 模型有关；本次未测试这部分。"),
            ("服务寻址", "Gateway、GenAI、业务服务 ↔ Eureka；服务 ← Config", "HTTP 配置和服务发现", "Eureka 提供服务发现，Config 分发配置。配置仓库也固定了提交版本。"),
        ],
        "storage": "各业务服务有自己的数据模型，默认使用嵌入式 HSQLDB，也支持 MySQL。本次只切换了聊天模型，未验证预生成向量与本地 embedding 是否兼容。",
        "versions": "源码目标为 Java 17，使用 Spring Boot 4.0.1、Spring Cloud 2025.1.0；实际测试运行于 JDK 21。",
    },
    "aks-store": {
        "summary": "商品服务调用 AI 生成描述，订单通过队列送给处理服务并写入数据库。各服务使用不同语言，可分别部署。",
        "services": [
            ("store-front", "TypeScript / Vue 3 + Vite", "商店、购物车和下单；开发模式由 Vite 中间件代理 REST", "src/store-front"),
            ("store-admin", "TypeScript / Vue 3 + Vite", "商品管理、AI 描述生成、查看和完成订单", "src/store-admin"),
            ("product-service", "Rust / Actix Web", "商品 REST、AI HTTP 代理；商品保存在进程内 RwLock", "src/product-service"),
            ("ai-service", "Python / FastAPI", "描述和图片生成；描述支持本地 OpenAI 兼容模型", "src/ai-service"),
            ("order-service", "JavaScript / Node.js + Fastify", "接受订单 HTTP 请求，发布 AMQP 消息", "src/order-service"),
            ("makeline-service", "Go / Gin", "消费订单、存库、查询及更新状态", "src/makeline-service"),
            ("virtual-customer、virtual-worker", "Rust", "自动下单和处理订单的负载程序；不属于必需业务服务", "src/virtual-customer"),
            ("RabbitMQ、DocumentDB", "外部基础设施", "消息队列与 MongoDB API 数据库；本次使用原生 MongoDB", "docker-compose.yml"),
        ],
        "flows": [
            ("生成并保存商品", "Admin → Product → AI → LLM；Admin → Product", "HTTP / REST", "生成接口返回文字，客户端再提交商品保存请求。"),
            ("下单入库", "Store → Order → RabbitMQ → Makeline → 数据库", "REST → AMQP 1.0 → MongoDB API", "HTTP 接收、消息确认、数据库持久化是不同阶段。"),
            ("完成订单", "Admin → Makeline → 数据库", "HTTP / REST", "目标是将 Pending / Processing 更新为 Complete。是否更新成功，以后续查询为准。"),
        ],
        "storage": "商品保存在内存中，重启后丢失；订单支持 MongoDB API 或 Cosmos DB SQL。Compose 使用 DocumentDB，本次测试使用原生 MongoDB，DocumentDB 和 Azure 部署尚未验证。",
        "versions": "商品使用 Rust edition 2024；订单依赖 Fastify 5；前端 Vue 3、TypeScript 5；订单处理模块声明 Go 1.26。具体安装版本以锁文件和运行记录为准。",
    },
    "travel": {
        "summary": "一个中央 Agent 连接租车、航班、酒店三个 MCP Server，再由它们调用各自的业务 REST 服务。由这个 Agent 统一决定调用哪些工具。",
        "services": [
            ("agent-chat-ui", "TypeScript / React", "聊天页面，通过 HTTP 访问 Agent", "agent-chat-ui"),
            ("agent", "Java / Spring Boot + Spring AI", "模型推理、MCP 工具选择、短期和长期记忆", "agent"),
            ("cars-mcp-server、cars-microservice", "Java / Spring", "两个独立进程：租车工具适配与租车 REST", "cars"),
            ("flights-mcp-server、flights-microservice", "Java / Spring", "两个独立进程：航班工具适配与航班 REST", "flights"),
            ("hotels-mcp-server、hotels-microservice", "Java / Spring", "两个独立进程：酒店工具适配与酒店 REST", "hotels"),
            ("MongoDB、Bedrock", "外部数据库与模型服务", "Agent 记忆和向量检索、Claude 推理与 Cohere embedding", "compose.yaml"),
        ],
        "flows": [
            ("预订", "React → Agent → Bedrock → Agent → MCP Server → 业务服务", "HTTP → MCP Streamable HTTP → REST", "模型提出工具调用，MCP 适配器执行 REST；预订状态保存在业务服务内存。"),
            ("三条业务支路", "cars / flights / hotels MCP → 对应 microservice", "各自独立 REST", "业务端口 8010 / 8020 / 8030；MCP 端口 8011 / 8021 / 8031。"),
            ("记忆", "Agent ↔ MongoDB；Agent → embedding 模型", "数据库访问 + 模型 API", "业务预订保存在内存中；MongoDB 保存 Agent 记忆。"),
        ],
        "storage": "业务服务用 ConcurrentHashMap 保存预订，重启后丢失；Agent 的短期和长期记忆存于 MongoDB。CONFIRMED 是示例状态，不涉及实际出票、支付或第三方确认。",
        "versions": "parent/pom.xml：Java 25、Spring Boot 3.5.12、Spring AI 1.1.4；前端 React 19。尚未实际部署。",
    },
    "otel": {
        "summary": "多语言购物演示系统，前端提供 HTTP API，内部业务主要走 gRPC，另有 Kafka 事件、购物 Agent 和观测组件，适合跨协议实验。",
        "services": [
            ("frontend", "TypeScript / Next.js", "购物界面及 HTTP API，向后端发起 gRPC 调用", "src/frontend"),
            ("checkout、product-catalog", "Go", "结算编排、商品目录（两个服务）", "src/checkout"),
            ("cart、accounting", "C# / .NET", "购物车与会计处理（两个服务）；购物车使用 Valkey", "src/cart"),
            ("ad、recommendation", "Java", "广告与推荐（两个服务）；recommendation 使用 Java", "src/recommendation"),
            ("payment", "JavaScript / Node.js", "演示支付处理", "src/payment"),
            ("shipping", "Rust", "配送与运费计算调用", "src/shipping"),
            ("currency", "C++", "汇率换算", "src/currency"),
            ("email", "Ruby", "订单邮件示例", "src/email"),
            ("quote", "PHP", "运费报价", "src/quote"),
            ("fraud-detection", "Kotlin", "欺诈检测事件消费者", "src/fraud-detection"),
            ("agent、mcp", "Python", "购物 Agent、工具和 MCP 接入；模型回放可开关", "src/agent"),
            ("flagd-ui", "Elixir / Phoenix", "故障开关界面", "src/flagd-ui"),
            ("消息、数据库与观测组件", "外部基础设施", "Kafka、PostgreSQL、Valkey、Collector、Jaeger、Prometheus、Grafana 等", "compose.yaml"),
        ],
        "flows": [
            ("Agent 下单", "Agent → shared checkout 工具 → Frontend /api/checkout → Checkout", "工具 HTTP → REST → gRPC", "测试真实模型前需关闭默认 VCR；本轮尚未部署。"),
            ("结算", "Checkout → Cart / Product Catalog / Currency → Payment → Shipping / Email", "主要为 gRPC", "支付先于配送；任一步报错都需核对先前步骤是否已经发生。"),
            ("异步与追踪", "业务服务 → Kafka 消费者；各服务 → Collector → 观测后端", "事件消息 + OTLP", "事件走消息通道，追踪数据走 OTLP。Trace 记录调用过程，最终业务状态还需查询确认。"),
        ],
        "storage": "购物车使用 Valkey，其他服务按需使用数据库和 Kafka；观测数据单独存储。各服务的数据能保留多久、何时清空，仍需逐一核查。",
        "versions": "各服务的运行时版本见构建文件。固定提交中的 recommendation 使用 Java 21、Spring Boot 4.1.1，与旧文档中的 Python 实现不同。",
    },
    "eshop": {
        "summary": "以 C# 实现的电商参考系统。商品和订单提供 HTTP API，购物车使用 gRPC，库存与付款通过事件衔接；Aspire AppHost 启动服务并配置依赖。",
        "services": [
            ("WebApp", "C# / Razor / Blazor", "商店页面与可选购物助手，服务端调用商品和购物车", "src/WebApp"),
            ("Catalog.API", "C# / ASP.NET Core", "商品 REST、AI 搜索和 embedding；PostgreSQL / pgvector", "src/Catalog.API"),
            ("Basket.API", "C# / ASP.NET Core gRPC", "购物车读写；Redis", "src/Basket.API"),
            ("Ordering.API", "C# / ASP.NET Core", "订单 REST、订单状态与事件；PostgreSQL", "src/Ordering.API"),
            ("Identity.API、Webhooks.API", "C# / ASP.NET Core", "身份与 webhook（两个服务）；各自 PostgreSQL 数据", "src/Identity.API"),
            ("OrderProcessor、PaymentProcessor", "C# / .NET Worker", "后台订单与演示付款处理（两个进程）", "src/OrderProcessor"),
            ("AppHost、移动 BFF", "C# / Aspire + YARP", "启动服务、配置依赖和移动端反向代理", "src/eShop.AppHost"),
            ("RabbitMQ、Redis、PostgreSQL", "外部基础设施", "事件总线、购物车与业务持久化", "src/eShop.AppHost/AppHost.cs"),
        ],
        "flows": [
            ("AI 加购物车", "WebApp ChatState → LLM → SearchCatalog / AddToCart → Catalog / Basket", "模型 API + HTTP / gRPC", "聊天工具支持商品检索和加购物车，不包含结账付款。"),
            ("订单与库存", "Ordering → RabbitMQ → Catalog → RabbitMQ → Ordering", "订单 REST + 异步集成事件", "库存校验、订单状态更新和付款后扣减分别发生在不同阶段。"),
            ("部署", "Aspire AppHost → 服务、数据库、Redis、RabbitMQ、可选模型", "启动配置与依赖注入", "AI 默认关闭；Ollama 开关在代码中，尚未实际配置运行。"),
        ],
        "storage": "PostgreSQL 保存业务数据，pgvector 支持商品向量检索，Redis 保存购物车，RabbitMQ 传递事件。库存读取和后续扣减异步进行。",
        "versions": "global.json 固定 .NET SDK 10.0.302。主要服务与 AppHost 均为 C#；网页还有 Razor、CSS 和少量 JavaScript。尚未实际部署。",
    },
}

from additional_candidates import NEW_SYSTEMS
SYSTEMS.update(NEW_SYSTEMS)
