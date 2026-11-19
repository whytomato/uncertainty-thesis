REST API / AI / 微服务调研与实测报告 · 2026-10-28

阅读：直接打开 restapi-uncertainty-research-2026-10-28.html。正文为单文件，不依赖旧报告分页。
证据包中保留源码引用、原始 HTTP/MCP 记录、进程日志、测试和固定版本。模型权重、JDK、构建缓存不打包。

新目录复现：
把本目录命名为 outputs，放在一个研究根目录下。准备 Python3、git、Maven3.9+、JDK21、JDK25、Ollama。
设置 RESEARCH_JAVA_HOME 为 JDK21 Home；RESEARCH_JAVA25_HOME 为 JDK25 Home。
若 mvn 不在 PATH，设置 RESEARCH_MAVEN_BIN；RESEARCH_MAVEN_CACHE 可指定缓存位置。
从研究根目录执行：
  python3 outputs/prepare_lab.py
脚本拒绝覆盖有修改或版本不符的源码。首次构建需要联网下载依赖。

本次运行环境：
macOS arm64；Temurin 21.0.12.1+1 / 25.0.5+8；Maven3.9.8；Ollama0.32.14。
JDK25 官方下载元数据和校验值见 evidence/jdk25-release.json。
JDK21 官方包：
https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.12.1%2B1/OpenJDK21U-jdk_aarch64_mac_hotspot_21.0.12.1_1.tar.gz
SHA256 3623232f33a9c3baadf304480b2535f9a3cba8a58d42ecbb438ba267315d9998

在单独终端启动模型：
  OLLAMA_HOST=127.0.0.1:11435 OLLAMA_NUM_PARALLEL=1 ollama serve
  OLLAMA_HOST=127.0.0.1:11435 ollama pull qwen3-vl:8b
本次 digest 见 evidence/model.json；模型 tag 不是不可变版本。模型只用于 Petclinic 测试。

从研究根目录顺序执行，避免同端口并发：
  python3 outputs/tests/test_petclinic_live.py
  python3 outputs/tests/test_petclinic_extended_live.py
  python3 outputs/tests/test_petclinic_dates_live.py
  python3 outputs/tests/test_petclinic_versions_live.py
  python3 outputs/tests/test_petclinic_failures_live.py
  python3 outputs/tests/test_travel_live.py
脚本写 work/evidence，并停止自己创建的应用进程。模型由启动者在终端 Ctrl-C 停止。
端口占用会报错，不会清理已有用户服务；仅操作本地独立内存数据库和合成数据。
Petclinic 端口：18888、18761、28080–28084；版本对照 38888、38081；不可达模型测试要求11436空闲。
Travel 端口：38100/38101、38200/38201、38300/38301。
模型输出会变化，单次结果不能保证重复执行均成功；脚本按最终业务状态断言，不以“回答成功”替代验收。

测试性质：
正常流程 smoke 验证写入、读回、取消与恢复。
observed_defect / observed_limitation 是对原版行为的复现断言；通过代表现象得到复现，不表示业务正确。
Travel 测试直接使用标准 MCP 客户端，未运行中央 Agent、AWS Bedrock 或向量记忆。
Quarkus 本轮未运行。精确原因及源码证据见 evidence/quarkus-review.json。
未修改候选上游业务代码，也未产生 PR。

数据与重建：
evidence/ 为本次交付冻结记录；重新运行不会改写该快照。
baseline-*.json 为旧报告继承材料，未把它们改称本次运行结果。
source-index.json 为本次复核的源码文件、提交、行数、哈希和上游链接。
python3 outputs/build_report.py 由冻结记录重建单页报告。
python3 outputs/tests/test_report.py 检查正文导航、证据链接与源码完整性。
