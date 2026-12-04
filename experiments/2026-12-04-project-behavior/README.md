# 项目级行为模型实验 · 2026-12-04

[阅读两项目报告与业务流程图](../../reports/behavior-modeling/project-coverage.md)。本批为新执行。人工从固定源码梳理业务状态和条件，再用原版服务、浏览器与独立读回检验。11 月十系统模型和验证集保留原件。新模型的 91 条转移不能与此前学习算法生成的边数合并统计。

| 可复核的实验 | 观测与适用范围 |
| --- | --- |
| [Petclinic 网关请求](petclinic-http.json) · [脚本](petclinic_http.py) | 四个独立 Java 进程通过 HTTP 协作，使用原测试配置初始化内存数据库。两位主人、三只宠物、跨对象重选、更新、批量就诊、无效对象、服务停止和回退。静态服务发现替代注册中心。 |
| [Petclinic 浏览器](clinic-browser.json) · [业务操作](browser.cjs) | 无头 Edge 打开原网关提供的 Vue 页面。浏览器提交主人、宠物、就诊表单，最后独立查询聚合档案，还打开兽医、聊天和未注册页面。 |
| [Petclinic 聊天与工具](petclinic-ai.json) · [脚本](clinic_chat.py) | 本机提供方返回固定的工具请求、嵌入向量和最终消息。Spring AI 调用四个原工具，实际写入主人和宠物。另外验证提供方拒绝后返回不可用文字。 |
| [商城购物车组件](cart.spec.ts) | Vue、Pinia 和上游页面在 jsdom 中运行。两个商品、同商品累计、持久化重载、删除、结算拒绝以及成功清空。组件实验的结算响应由夹具给定。 |
| [商城浏览器](aks-browser.json) · [启动与边界](browser_run.py) | 原版 Vue 生产构建在真实浏览器运行。测试适配器按业务路径把浏览器请求转发到真实商品、下单和订单服务。商品后端只在临时副本中把监听地址改为环回；未检验生产 Nginx 配置。 |
| [商品批量导入用例](project_catalog.rs) | 调用真实 Actix HTTP 服务，导入“一条合法、一条空名”；响应 400，第一条仍可查。微调数据含新增商品，删除后目录与初值相同。 |
| [商城 AI](aks-ai.json) · [协议夹具](ai_contracts.py) | 原 FastAPI/SDK 发出文案、图片请求并处理正常回复和拒绝；另核对输入验证、能力开关。图片为固定的测试负载。 |
| [订单消费](aks-orders.json) · [脚本](aks_orders.py) | 隔离的 RabbitMQ、DocumentDB 及由固定源码构建的 Node/Go 进程。暂停与恢复消费者；核查两笔订单、单笔状态变更、另一单不变和无效 ID。更新成功的 HTTP 状态现场为 200。 |
| [写入失败后的重投](aks-retry.json) · [脚本](queue_retry.py) | 先停当前实验数据库，观察消费者释放消息，再恢复数据库并按合成顾客读回。涉及破坏性故障注入，只在独立实验项目运行。 |
| [虚拟角色](aks-actors.json) · [脚本](virtual_actors.py) | 从固定源码编译两个可执行文件。模拟顾客首次提交后停止，模拟员工使用单轮模式，独立按订单 ID 检查状态从 0 到 1。 |

## 生成与检查

在毕设仓库根目录运行。Python 3.11 以上版本可重新解析源码入口、生成模型和读回冻结结果。

```sh
python -X utf8 experiments/2026-12-04-project-behavior/build_models.py
python -X utf8 experiments/2026-12-04-project-behavior/coverage.py
python -X utf8 -m unittest discover -s tests -p test_project_behavior.py -v
```

[Petclinic](petclinic.md) 与 [AKS Store](aks-store.md) 的每条转移都指向上游文件和行号。入口对照表把代码注册的 HTTP 方法与路径、前端页面路由、聊天工具和后台角色与模型关联。解析覆盖本批实际使用的 Spring 注解、FastAPI/Fastify/Gin/Actix 注册和 Vue Router 声明，不分析框架自动生成的端点。项目之外的供应商接口以输入输出边界表示。

SysML v2 校验使用 JDK 17、WSE ModelCopilot 的标准 SysML v2 解析器及其内置标准库。本机 JAR 的指纹和测试用例摘要见[运行摘要](validation.json)。两份模型可分别传给检查程序。

```sh
java -Dfile.encoding=UTF-8 -cp <modelcopilot-text2modelparser.jar> experiments/2026-12-04-project-behavior/CheckBehavior.java experiments/2026-12-04-project-behavior/petclinic.sysml --library
java -Dfile.encoding=UTF-8 -cp <modelcopilot-text2modelparser.jar> experiments/2026-12-04-project-behavior/CheckBehavior.java experiments/2026-12-04-project-behavior/aks-store.sysml --library
```

## 重跑服务与浏览器

在独立临时目录 `WORK` 构建，保留仓库中的上游源码。以下示例中的 `WORK`、`RUN`、浏览器和二进制路径换成本机对应值；`RUN` 是本实验目录。准备程序需要 PyYAML，离线生成和检查使用 Python 标准库。

1. 运行 `python RUN/prepare.py WORK`。该程序复制服务源码和额外测试，生成独立 Compose 文件，移除上游固定容器名和固定主机端口。DocumentDB 使用实际数据库 ping 做健康检查；原版 openssl 探针等待 CONNECTED，该镜像实际输出 CONNECTION ESTABLISHED。
2. 在 `WORK/petclinic` 以 Maven 3.9.9 执行 `mvn -pl spring-petclinic-customers-service,spring-petclinic-vets-service,spring-petclinic-visits-service,spring-petclinic-api-gateway -am test`，再执行 `mvn -pl spring-petclinic-genai-service compile`。对上述五个子模块执行 `mvn dependency:build-classpath -Dmdep.outputFile=target/business-classpath.txt`。在仓库根目录运行 `python -X utf8 RUN/petclinic_http.py WORK/petclinic --out WORK/clinic.json` 和 `python -X utf8 RUN/clinic_chat.py WORK/petclinic WORK/chat.json`。五个服务使用环回随机端口，进程退出后内存数据释放。
3. 在 `WORK/product-service` 用支持 Rust 2024 的工具链执行 `cargo test --locked`；在 `WORK/virtual-worker`、`WORK/virtual-customer` 分别 `cargo build --locked`。本轮 Windows 使用 Rust 1.99 GNU 与 MinGW，工具链和目标目录要放在 GNU 链接器可正确处理的英文路径中。浏览器用的商品可执行文件在临时副本将 `src/config.rs` 的 `0.0.0.0:{}` 改为 `127.0.0.1:{}` 后 `cargo build --locked`。
4. 在 `WORK/store-front` 和 `WORK/store-admin` 分别 `npm ci`、`npm run build-only`。购物车组件用例在前者运行 `npx vitest run --config vitest.model.ts src/components/__tests__/model-cart.spec.ts`。在独立 Python 环境安装上游 `aks-store/src/ai-service/requirements.txt` 所列运行依赖，再用该环境运行 `python RUN/ai_contracts.py WORK/ai.json`。
5. 在没有同名项目的 Docker 环境执行 `docker compose -p thesis-20261204-model -f WORK/compose.json up -d --build --wait`，运行 `python RUN/aks_orders.py WORK/compose.json --out WORK/orders.json`。将两个虚拟角色二进制文件放在同一目录，运行 `python RUN/virtual_actors.py WORK/compose.json BIN_DIR WORK/actors.json`。
6. 两个浏览器实验均使用 `python RUN/browser_run.py MODE --work WORK --browser EDGE_PATH --out RESULT.json`，MODE 分别为 `clinic` 和 `aks`。商城另传 `--product PRODUCT_EXE --ai-python AI_PYTHON`，本机端口 3002 需要空闲。商城浏览器、组件和 AI 实验依据不同，结果各自保存。
7. 最后用 `python RUN/queue_retry.py WORK/compose.json WORK/retry.json` 在该独立项目注入数据库停机。该镜像在重启后可能因示例数据重复而退出；本批后续浏览器复跑使用了同配置的新项目 `thesis-20261204-browser` 和 `--project thesis-20261204-browser`。仅对自己创建的实验项目执行 `docker compose -p PROJECT -f WORK/compose.json down -v` 清理。
