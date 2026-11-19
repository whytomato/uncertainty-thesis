Quarkus 实测复现（2026-10-28）

范围：固定 SHA 0d5a6a32dbfc387f52be407a8f5a515881c9cf00。
只测原 rest-narration / rest-fights；不把 WireMock、禁用模型、固定 fallback 当作真实模型成功。

1. 设置 RESEARCH_JAVA25_HOME、RESEARCH_MAVEN_BIN、RESEARCH_MAVEN_CACHE。
   python3 outputs/prepare_quarkus_lab.py
   Narration 跑原 tests 和打包IT；Fight 先构建，不把 -DskipTests 说成通过。
   仓库 AGENTS.md 原要求 Dev MCP；本会话用户明确要求解决工具缺失后继续实跑，采用现有 Maven 直接执行。

2. 启动真实本地 Ollama（127.0.0.1:11435），准备 qwen3-vl:8b。
   可用 QUARKUS_MODEL_BASE_URL / QUARKUS_MODEL_NAME 显式改本地模型配置。
   python3 outputs/tests/test_quarkus_live.py
   包括两次真实模型请求、真实模型连接失败、禁用模型、已知错误胜负降级断言。
   expectedFailure 只适用于已知语义断言；启动与HTTP准备失败仍作为ERROR。

3. 在本任务隔离 Lima Docker VM travel-atlas 中预拉取并启动原基础服务。
   python3 outputs/start_quarkus_infra.py --pull
   python3 outputs/start_quarkus_infra.py
   使用 Mongo 38417、Kafka 39092、Apicurio 38486，全部只暴露到本机。
   镜像 digest 固定在 outputs/quarkus-container-images.json，脚本据此运行。
   若与 Travel 共用 Ollama，模型调用串行执行，避免排队污染超时结论。
   当前 Ubuntu 7.0.0-38 实际基于7.0.14，但 mongo:8 触发 SERVER-136848 启动保护误判。
   脚本因此用官方 Atlas Local 8.0.14 镜像中的真实 mongod 单独运行（不启动Search、不接Travel数据库）。
   这是本机研究复现选择，不是生产版本推荐。

4. 在隔离 Python 环境安装 kafka-python==3.0.12 fastavro==1.13.1。
   python outputs/tests/test_quarkus_fight_live.py FightChainLiveTests
   实际链：POST /api/fights -> Mongo持久化 -> Kafka消息及Apicurio schema -> POST /api/fights/narrate -> 原Narration -> 本地模型。
   原始应用就是两次REST调用，由测试客户端衔接；没有新增路由或替代业务实现。
   Java 服务运行在38482/38487，测试结束停止自己的进程。
   QUARKUS_FIGHT_DATA_ONLY=1 只跑数据和事件，结果明确不算模型成功。
   默认保留 Fight 原始30秒超时；本机已实测触发4次请求并返回错误固定旁白，smoke正确报FAIL。
   成功配置复测命令：
   QUARKUS_FIGHT_NARRATION_TIMEOUT_SECONDS=180 python outputs/tests/test_quarkus_fight_live.py FightChainLiveTests
   仅调整原方法部署超时，不改业务代码。
   真实失败和成功应分别保存日志，避免把第二次结果覆盖为默认配置已通过。

   基础设施启动后可补跑原始 Fight 单元/应用测试：
   python3 outputs/prepare_quarkus_lab.py --fight-tests
   使用独立 fights_upstream_tests 数据库和38483端口，固定测试JVM为en_US。原断言硬编码英文，中文locale会有2项文本差异失败。
   原测试103项，英文locale下0失败、3项上游跳过；WireMock/内存事件不能替代上述真实链。

5. 验证关闭原框架fallback后暴露真实错误（不调用模型）：
   python outputs/tests/test_quarkus_fight_live.py FightFailureTransparencyTests
   测试只对下列两个方法设置 fallback.enabled=false：
   Narration: quarkus.fault-tolerance."io.quarkus.sample.superheroes.narration.service.NarrationService$$QuarkusImpl/narrate".fallback.enabled=false
   Fight: quarkus.fault-tolerance."io.quarkus.sample.superheroes.fight.service.FightService/narrateFight".fallback.enabled=false
   保持enable-integration=true，以真实关闭端口作为provider地址；检查直接接口和Fight接口均返回5xx而不是编造胜利。
   两个真实接口均实测返回500。仅关闭外层不够，内层仍会吞掉provider错误。
   注意：Narration接口名配置实测无效，需上面的LangChain4j生成实现类名；升级框架后应复核。
   在shell中传递上述含$$的参数必须用单引号整体包裹，测试脚本通过参数数组传递，不经shell展开。
   此处不新增手写故事或替代路由。

6. 完成后：python3 outputs/start_quarkus_infra.py --stop
   只移除带本任务标签的3个容器及网络，不操作其他容器或共享Ollama。

全部原始响应、进程命令、上游测试日志保存在 work/evidence/quarkus-continuation/。
模型文本“含双方名字、不是固定fallback”只算传输检查；胜负表达、段数、语义质量单独依据原始响应判断。
