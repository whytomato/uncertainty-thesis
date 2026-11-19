11月4日本机快捷入口
在终端执行：
  cd /Users/whytomato/Documents/Codex/2026-10-28/zai
  python3 outputs/weekly-2026-11-03/run_local_test.py travel-fixed
可将 travel-fixed 替换为 travel-baseline、petclinic-fixed、petclinic-baseline、extractor 或 report。
真实服务测试使用已有JAR，不自动编译；本机JDK路径已设置默认值。结束时自动停止所启动的服务。
每次运行生成独立manual目录，终端会显示日志绝对路径；不覆盖冻结evidence。
原版测试OK表示复现/记录过程完成，不表示业务无缺陷。原版与修改版请顺序运行。
加 --check 只检查所需路径和JAR。

本周调研与实测报告（截至 2026-11-03）

入口：report.html。给老师的简短说明：teacher-update.txt。
本周实测包括 Petclinic 和 Travel 的 REST/MCP 服务；Quarkus 补做版本、源码及生成接口检查。中央 Agent 和模型流程本周未重跑。
上周结果未计入本周测试数量。原报告未覆盖、未改写。

目录
- tools/SourceFacts.java：JDK 编译器语法树提取；不调用大模型，不写入人工传播模型。
- tools/run_extraction.py：编译并运行提取器，输出版本、文件哈希与语法事实。
- tools/compare_mappings.py：源码注解与运行时 Actuator handler mappings 对照。
- tests/test_source_facts.py：6 项提取器回归，包括动态路径、重载、注释干扰、语法错误、HTTP契约。
- tests/test_petclinic_week_live.py：4 项真实服务 smoke，分别运行 baseline 和 fixed。
- patches/petclinic-failure-transparency.patch：3 个生产文件、2 个仓库测试文件的最小修改。
- evidence/：本周冻结的HTTP、代理收据、日志、源码、版本、测试结果和阅读笔记。
- manifest-sha256.json：交付文件校验值，不含它自身和ZIP。

准备
在研究根目录解压，使本文件位于 outputs/weekly-2026-11-03/README-复现说明.txt。
需要 Python3、Git、Maven3.9+、JDK21（服务）和JDK25（提取器）。不需要模型、Docker或云凭证。
设置绝对路径：
  export RESEARCH_JAVA_HOME=/path/to/jdk21/Home
  export RESEARCH_JAVA25_HOME=/path/to/jdk25/Home
  export RESEARCH_MAVEN_BIN=/path/to/mvn
  export RESEARCH_MAVEN_CACHE=/path/to/maven-repository
首次构建需要联网。原项目自身要求Java17+；本次服务实际使用JDK21.0.12.1+1。

原版
  python3 outputs/weekly-2026-11-03/prepare_week.py --variant baseline
  WEEK_REPO="$PWD/work/week-2026-11-03/petclinic-baseline" WEEK_RUN=rerun-baseline WEEK_MODE=baseline python3 outputs/weekly-2026-11-03/tests/test_petclinic_week_live.py

修改版
  python3 outputs/weekly-2026-11-03/prepare_week.py --variant fixed
  WEEK_REPO="$PWD/work/week-2026-11-03/petclinic-fixed" WEEK_RUN=rerun-fixed WEEK_MODE=fixed python3 outputs/weekly-2026-11-03/tests/test_petclinic_week_live.py
准备脚本拒绝覆盖未知修改；已有同一补丁可再次构建。两种版本分目录，不回滚原有工作。
本次交付的 smoke 来自 work/week-2026-11-03/petclinic 隔离副本；原版网关jar在修改前另存。

提取与对照
  python3 outputs/weekly-2026-11-03/tests/test_source_facts.py
  python3 outputs/weekly-2026-11-03/tools/run_extraction.py work/week-2026-11-03/petclinic-baseline work/week-2026-11-03/rerun-facts.json
  python3 outputs/weekly-2026-11-03/tools/compare_mappings.py work/week-2026-11-03/rerun-facts.json work/week-2026-11-03/rerun-baseline/runtime-mappings.json work/week-2026-11-03/rerun-comparison.json
本次对照范围是三个已运行模块的注解式服务端接口：14项HTTP方法和路径组合。
函数式前端路由、YAML转发规则、继承与生成接口不包含在这个分母里。
Travel共享HttpExchange接口作为契约保留；Quarkus客户端接口单独标记，不当作服务端入口。
源码扫描范围为 src/main/java，不能因此宣称覆盖生成代码和第三方依赖。

测试性质
原版通过表示已复现：一次外部POST，在首次响应被人为丢弃后，后台保存两条；就诊停机后返回200空列表。
修改版通过表示：同一故障下只保存一条、返回503且明确结果未知；就诊停机返回503，恢复后读回原记录。
这里的响应丢失由本地转发代理主动注入。客户服务、保存操作和数据库均为原项目真实实现。
代理先读到真实201响应，才关闭回传连接；不会伪造后台写入成功。
修改版不是幂等性或exactly-once实现；用户自行重复提交仍可能产生重复数据。
接口检查记录不是业务正确性的替代。上游网关10项测试含Mock和局部集成，另列于报告。

端口与清理
仅监听127.0.0.1：29188 Config、29182 Customers、29183 Visits、29180 Gateway、29181故障代理。
使用SimpleDiscoveryClient静态实例，禁用Eureka；本周不验证注册中心。
占用端口会失败，不杀已有进程。正常结束和测试断言失败都会清理自己启动的服务；只写临时内存数据库。
原版与修改版必须顺序运行。WEEK_RUN选择新名称可保留每次记录；冻结evidence不随复跑改写。

报告重建
  python3 outputs/weekly-2026-11-03/build_report.py
  python3 outputs/weekly-2026-11-03/tests/test_week_report.py
测试检查已冻结证据、报告链接和哈希；更改交付文件后应重建manifest和ZIP。

11月3日追加：Travel 与 Quarkus 生成接口
------------------------------------
冻结结果：evidence/extension/summary.json。原版/修改版各3项真实进程测试、各160次并发请求；修改版另有118项现有Maven业务测试。
首次原版测试脚本对MCP顶层error的形状判断错误、首次修改版2项失败，均单独保存，未当作通过。
3项smoke覆盖：实际接口清单；同库存并发创建、读回、取消；真实MCP调用及下游停止重启。
不调用LLM，不启动中央Agent、Atlas、Kafka。Quarkus只扩展源码输入，本周未重新运行完整链路。

本机复跑（从工作区根目录；先确保6个端口空闲）
  export RESEARCH_JAVA25_HOME="$PWD/work/runtime/jdk-25.0.5+8/Contents/Home"
  TRAVEL_MODE=baseline TRAVEL_RUN=rerun-travel-baseline TRAVEL_REPO="$PWD/work/repos/travel" python3 outputs/weekly-2026-11-03/tests/test_travel_extension_live.py
  TRAVEL_MODE=fixed TRAVEL_RUN=rerun-travel-fixed TRAVEL_REPO="$PWD/work/week-2026-11-03/travel-fixed" python3 outputs/weekly-2026-11-03/tests/test_travel_extension_live.py
REST端口39200、39300、39400；MCP端口分别加1。脚本拒绝占用已有监听端口，只停止自己的子进程。
RESEARCH_JAVA25_HOME可指向另一台机器的JDK25；测试使用2027年合成日期，时间改变后需相应更新。

从源码准备新副本
Travel基线：https://github.com/dominikcebula/spring-ai-travel-agent，提交cd0e920d9cf7e842bf54cde6d8ed30bdc14fb3b8。
用独立原版checkout执行 Maven -pl cars/cars-microservice,cars/cars-mcp-server,hotels/hotels-microservice,hotels/hotels-mcp-server,flights/flights-microservice,flights/flights-mcp-server -am package。
这是构建所需范围；本次扩展沿用前次已构建的原版JAR，输入哈希见artifact-provenance.json，不声称本次重新完整构建原版。
再创建独立Travel副本，使用 git apply <交付目录>/patches/travel-concurrency.patch。
mcp-annotations基线：https://github.com/spring-ai-community/mcp-annotations，v0.8.0，提交41b34830f7f27199b9767f39f66c605f8d922db3。
新副本应用 patches/mcp-error-message.patch。本次未把修改安装到全局Maven仓库。
  python3 outputs/weekly-2026-11-03/tools/build_travel_experiment.py <原版Travel> <修改版Travel> <修改版mcp-annotations> "$RESEARCH_JAVA25_HOME" <独立构建输出目录>
此脚本用真实原版boot JAR的类和依赖编译修改的源文件，输出6个独立可执行JAR，并记录SHA-256。
这是源码类替换实验，不是完整Maven发布。不会改原版JAR和全局依赖缓存。输出目录须为本次实验专用目录。
依赖修复检查：
  "$RESEARCH_JAVA25_HOME/bin/javac" -cp '<构建输出目录>/test-libs/*' -d <构建输出目录>/test-classes outputs/weekly-2026-11-03/tests/McpErrorRegression.java
  "$RESEARCH_JAVA25_HOME/bin/java" -cp '<构建输出目录>/test-classes:<构建输出目录>/test-libs/*' McpErrorRegression
118项业务回归：在修改版Travel目录用JDK25运行 Maven -pl cars/cars-microservice,hotels/hotels-microservice,flights/flights-microservice -am test。
本机实际运行使用Maven3.9.8和已有依赖缓存的离线模式。日志包含完整reactor结果；没有把smoke当作全套依赖库测试。

契约绑定
  python3 outputs/weekly-2026-11-03/tools/run_extraction.py <Travel源码目录> <facts.json>
  python3 outputs/weekly-2026-11-03/tools/bind_contracts.py <facts.json> <bindings.json>
  python3 outputs/weekly-2026-11-03/tools/compare_travel_bindings.py <bindings.json> <新运行目录>/runtime-mappings.json <comparison.json>
  python3 outputs/weekly-2026-11-03/tests/test_contract_bindings.py
Quarkus提取可显式加入以下两项，不会默认扫描所有target目录：
  --extra-source rest-fights/target/generated-sources/quarkus-openapi-generator-server
  --extra-source rest-narration/target/generated-sources/quarkus-openapi-generator-server
本次使用已有生成文件，原生成提交和选定输入哈希见quarkus-generated-provenance.json。没有声称当前版本重新生成成功。
生成文件及手写源码均已冻结于evidence/extension/sources，候选JSON保留两端源码位置和哈希。
绑定器不处理多层继承、泛型替换、编译器语义解析；无法确定时保留unresolved。

重新打包并检查全部文件
  python3 outputs/weekly-2026-11-03/tools/package_report.py
运行后生成manifest及同名ZIP，保留初始阶段与追加阶段的证据边界。
