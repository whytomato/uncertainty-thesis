import hashlib
import json
import pathlib
import shutil
from additional_candidates import SOURCE_SPECS

ROOT = pathlib.Path(__file__).resolve().parents[1]
repos = {r["id"]: r for r in json.loads((ROOT / "outputs/repositories.json").read_text())}
specs = {
    "petclinic": [
        ("README.md", "Starting"),
        ("spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java", "getOwnerDetails"),
        ("spring-petclinic-api-gateway/src/main/resources/application.yml", "Retry"),
        ("spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java", "exchange"),
        ("spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java", "listOwners"),
        ("spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java", "getAllOwners"),
        ("spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java", "resource.exists"),
        ("spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetRequest.java", "record PetRequest"),
        ("spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java", "class VisitResource"),
        ("spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/Visit.java", "@Temporal"),
        ("spring-petclinic-visits-service/src/main/resources/db/hsqldb/schema.sql", "visit_date"),
    ],
    "petclinic-config": [("application.yml", "schema-locations")],
    "aks-store": [
        ("README.md", "Architecture"),
        ("docker-compose.yml", "services"),
        ("src/product-service/src/app.rs", '"/ai/generate/description"'),
        ("src/product-service/src/routes/ai.rs", "async fn proxy_post"),
        ("src/product-service/src/routes/ai.rs", "INTERACTIONS"),
        ("src/product-service/src/routes/products.rs", "pub async fn add_products"),
        ("src/product-service/src/models.rs", "pub struct ProductStore"),
        ("src/ai-service/routers/description_generator.py", "def _handle_local_llm"),
        ("src/ai-service/main.py", "async def get_health"),
    ],
    "travel": [
        ("README.md", "Overview"),
        ("parent/pom.xml", "java.version"),
        ("compose.yaml", "flights-microserivce"),
        ("agent/src/main/java/com/dominikcebula/spring/ai/agent/AgentController.java", '@GetMapping'),
        ("agent/src/main/resources/application.yml", "bedrock"),
        ("flights/flights-mcp-server/src/main/java/com/dominikcebula/spring/ai/flights/tools/BookingsTools.java", "createFlightBooking"),
        ("flights/flights-microservice-api/src/main/java/com/dominikcebula/spring/ai/flights/api/bookings/BookingsApi.java", "@HttpExchange"),
        ("flights/flights-microservice/src/main/java/com/dominikcebula/spring/ai/flights/bookings/BookingsService.java", "BookingStatus.CONFIRMED"),
        ("flights/flights-microservice/src/main/java/com/dominikcebula/spring/ai/flights/bookings/BookingsRepository.java", "ConcurrentHashMap"),
    ],
    "otel": [
        ("README.md", "OpenTelemetry"),
        ("src/agent/src/agents/agents.py", "run_agent"),
        ("src/agent/src/agents/llm.py", "USE_VCR"),
        ("src/shared/tools.py", "async def checkout"),
        ("src/frontend/pages/api/checkout.ts", "PAYMENT_FAILURE_PREFIX"),
        ("src/checkout/main.go", "func (cs *checkout) PlaceOrder"),
        ("compose.yaml", "services:"),
    ],
    "eshop": [
        ("README.md", "eShop"),
        ("global.json", "10.0.302"),
        ("src/eShop.AppHost/AppHost.cs", "useOllama"),
        ("src/WebApp/Components/Chatbot/ChatState.cs", "AIFunctionFactory"),
        ("src/Catalog.API/Services/CatalogAI.cs", "GetEmbeddingAsync"),
        ("src/Catalog.API/Apis/CatalogApi.cs", "MapGet"),
        ("src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs", "confirmedIntegrationEvent"),
        ("src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs", "RemoveStock"),
    ],
}
extra = {
    "petclinic": [
        ("pom.xml", "java.version"),
        ("spring-petclinic-api-gateway/src/main/resources/static/scripts/main.js", "vue"),
        ("spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js", "REQUEST_TIMEOUT_MS"),
        ("spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java", "ofSeconds(10)"),
    ],
    "aks-store": [
        ("src/order-service/package.json", "fastify"),
        ("src/order-service/routes/root.js", "const msg = request.body"),
        ("src/makeline-service/main.go", "var dbReady atomic.Bool"),
        ("src/order-service/plugins/messagequeue.js", "ensureRabbitPublisher"),
        ("src/makeline-service/main.go", "func updateOrder"),
        ("src/makeline-service/consumer.go", "repo.InsertOrders"),
        ("src/makeline-service/orderqueue.go", "rand.Intn"),
        ("src/makeline-service/mongodb.go", "func NewMongoDBOrderRepo("),
        ("src/makeline-service/go.mod", "go "),
        ("src/store-front/vite.config.ts", "res.statusCode = 201"),
        ("src/store-admin/vite.config.ts", "// Complete an order"),
        ("src/store-front/package.json", '"vue"'),
        ("src/store-admin/package.json", '"vue"'),
        ("src/store-admin/src/views/OrderDetailView.vue", "foundOrder.status = 1"),
        ("src/store-admin/src/stores/index.ts", "o.id === order.id"),
        ("src/makeline-service/orders.go", "Pending Status = iota"),
        ("src/product-service/Cargo.toml", "edition"),
    ],
    "travel": [("agent-chat-ui/package.json", '"react"')],
    "otel": [
        ("src/recommendation/build.gradle", "options.release"),
        ("src/fraud-detection/build.gradle.kts", 'kotlin("jvm")'),
        ("src/flagd-ui/mix.exs", "elixir:"),
        ("src/quote/composer.json", '"php"'),
        ("src/cart/src/cart.csproj", "TargetFramework"),
        ("src/payment/package.json", "name"),
        ("src/shipping/Cargo.toml", "edition"),
        ("src/email/Gemfile", "source"),
        ("src/currency/CMakeLists.txt", "project"),
    ],
}
for name, entries in extra.items():
    specs[name].extend(entries)
specs.update(SOURCE_SPECS)
rows = []
for name, entries in specs.items():
    repo = repos[name]
    for path, term in entries:
        source = ROOT / "work/repos" / name / path
        data = source.read_bytes()
        lines = data.decode("utf-8-sig").splitlines()
        line = next(i + 1 for i, s in enumerate(lines) if term in s)
        url = repo["remote"].removesuffix(".git") + f"/blob/{repo['commit']}/{path}#L{line}"
        target = ROOT / "outputs/evidence/sources" / name / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        rows.append({"repo": name, "path": path, "line": line, "term": term,
                     "sha256": hashlib.sha256(data).hexdigest(), "url": url})
for name, repo in repos.items():
    for license_path in repo["license_files"]:
        dest = ROOT / "outputs/evidence/sources" / name / license_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "work/repos" / name / license_path, dest)
(ROOT / "outputs/source-index.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False))
print(f"Saved {len(rows)} source references with fixed commits, line numbers and SHA-256")
