Quarkus Super Heroes 完整业务栈（2026-11-04，运行中）

源码固定在 work/repos/heroes，SHA 0d5a6a32dbfc387f52be407a8f5a515881c9cf00。
原仓库七个AGENTS内容相同；要求Dev MCP和委派测试。本任务由主agent委派测试，工具清单无quarkus_*；延续用户已授权的Maven降级流程。不新增业务路由或替代服务。

启动顺序：
1. python3 outputs/services-behavior-2026-11-04/quarkus/build.py
   使用JDK25/Maven3.9.8/已有缓存。缺失模块构建，-DskipTests不是测试通过。
   本机间歇DNS失败，maven-settings.xml使用官方repo1.maven.org。
   maven-hosts是2026-11-04通过VM实际DNS查询+HTTPS验证的临时结果，只传给本次构建JVM，不修改系统DNS或TLS。
   以后复现需重新解析验证这些官方域名IP，不应把临时IP当永久地址。
2. python3 outputs/services-behavior-2026-11-04/quarkus/infra.py
   使用任务travel-atlas Lima VM，保留原Atlas容器；Mongo/Kafka/Registry复用前次镜像digest。
   独立PostgreSQL18的heroes_database/villains_database，MariaDB11.5 locations_database。
   原仓库deploy/db-init SQL仅在表不存在时导入；运行服务用validate/no-file避免重启清空记录。
   SQL与Mongo均命名卷，Kafka/Registry沿用原容器内存/文件状态，不承诺重建容器后的统计可恢复。
3. python3 outputs/services-behavior-2026-11-04/quarkus/run_stack.py
   七个原始JVM进程保留运行，PID和完整参数见processes.json。
   HTTP仅本机127.0.0.1，42000 UI；42002 Fights；42003 Heroes；42004 Villains；42005 Stats；42007 Narration；42009 Locations(gRPC共端口)。
4. work/runtime/quarkus-smoke-venv/bin/python outputs/services-behavior-2026-11-04/quarkus/tests/test_business_live.py
   真实API创建/更新/删除测试角色后清理；真正随机取种子角色和地点；SQL核对；创建战斗；Mongo与Kafka/Avro/schema读回；WebSocket统计更新；真实Ollama旁白。
   --no-model明确只验证数据与统计，不算模型成功。

模型：本机Ollama11435 qwen3-vl:8b-instruct。旁白开真实integration，关闭两层原框架fallback，避免HTTP200编造英雄胜利。Fight方法超时180s、HTTP读取240s。
其他随机角色fallback也用原框架配置关闭；null返回后的源码内联固定角色逻辑仍存在，测试必须用真实库逐条读回排除它。
图片生成原功能需要独立image-generation API；本地Qwen文本/视觉输入模型不提供该API。不得把固定fallback图算成功。需实际负例记录后说明边界。

网络安装记录：ui-super-heroes-build-npm-timeout.log为原npm install网络超时。随后使用原Quinoa下载的Node24.14.0/npm11.9.0执行npm ci --prefer-offline --no-audit --fetch-timeout=600000 --maxsockets=4成功安装原锁文件1398个包，日志ui-npm-retry.log。后续build.py固定上述下载参数，禁用安装时附加的在线audit不代表完成安全审计。
负例：tests/test_downstream_unavailable_live.py需在Hero/Villain/Locations尚未启动时执行，本次真实结果均500；启动后不应运行此负例。

当前实测结果：
- 七个原服务健康200，Hero/Villain各100条原种子，Locations31条；独立数据库中原3条Fight种子加本次真实对战共4条。
- Hero/Villain真实POST→GET→PUT→PATCH→DELETE→404全部通过，测试角色已清理。
- 对战6aeaf67cfa02f449047ce4ff：Galactus (World Butcher)击败Stupendous Man，地点K'un-Zi。原SQL角色/地点回查、Mongo记录、Kafka fights offset0的Avro事件、Stats反派1胜均一致。
- 实际Ollama响应31.262s，HTTP200，未使用固定fallback。但原要求最多4段，真实输出5段；tests/test_narration_contract_readback.py当前应失败，原文未截断/合并。
- 图片生成原API实际provider404、Fight500。该本地模型不提供图片生成能力，不能声称该功能跑通。
- 原Stats页面已在Chrome渲染并建立WebSocket；完整UI点击未验收，因为随后macOS锁屏阻止CUA操作。服务保持可访问。

状态/重启（从工作区根目录执行）：
python3 outputs/services-behavior-2026-11-04/quarkus/lifecycle.py status
python3 outputs/services-behavior-2026-11-04/quarkus/lifecycle.py start all
python3 outputs/services-behavior-2026-11-04/quarkus/lifecycle.py restart rest-heroes
只有明确模块名或all才允许restart；脚本核对PID对应原JAR与本任务端口，发送SIGTERM、等待退出后用固化参数启动，不强杀、不操作VM/数据库/Ollama。
已实际运行tests/test_restart_hero_live.py：创建自己的Hero→只重启Hero JVM→读回完全一致记录→删除自己的fixture→404。七服务状态最终均正常。其他模块重启未逐个实测。
注意：Stats聚合在内存，消费组已有commit，重启后未证明会恢复旧聚合；不要把进程重启等同于业务状态恢复。Kafka/Registry没有额外持久卷，不承诺容器重建后恢复。SQL/Mongo用了命名卷；此次仅实测Hero JVM重启保留记录，未做VM断电/卷灾备测试。

主要依赖：
- JDK25.0.5+8，Maven3.9.8，Quarkus3.40.1；UI原配置Node24.14.0/npm11.9.0。
- 本任务Lima travel-atlas VM、rootless Docker29.9.2，既有共享Atlas不能停；单独Quarkus Mongo8.0.14、Kafka、Apicurio以及Postgres18/Maria11.5全部真实运行。
- Postgres/Maria已固定本次实际拉取digest于infra.py/database-image-pins.json；其余固定镜像见container-images.json及原outputs/start_quarkus_infra.py。
- Python真实smoke依赖在work/runtime/quarkus-smoke-venv；包含kafka-python、fastavro、websocket-client、grpcio、protobuf。生成的gRPC客户端来自原locationservice-v1.proto，不是模拟服务。
- 本地Ollama11435，qwen3-vl:8b-instruct。模型清单digest见model-inventory.json。共享单并发模型，复现时不要与其他模型测试同时请求。

证据索引：summary.json是结果摘要；events.json包含35项实际步骤、原请求/响应、verified_facts及重启事件，适合生成observed behavior；business-results.json保留原始正例；runtime-snapshot.json含库/卷/容器状态；service-status.json为最后七服务状态。environment-failures.json记录环境及本次脚本问题，未归咎上游。原业务源码无修改，无commit/push。
