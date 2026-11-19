Travel 中央 Agent 复现说明

固定基线：cd0e920d9cf7e842bf54cde6d8ed30bdc14fb3b8。
真实链路：中央 Agent → 模型选择 MCP 工具 → 原始 REST → 原始业务仓库。
记忆使用 MongoDB Atlas Local 的 mongod/mongot、真实 embedding 和向量索引；没有用普通 MongoDB 冒充 Atlas Search。

一、准备
1. 按 README-复现说明.txt 运行 prepare_lab.py，构建六个业务/MCP 服务。
2. 设置 RESEARCH_JAVA25_HOME、RESEARCH_MAVEN_BIN、RESEARCH_MAVEN_CACHE。
3. python3 outputs/prepare_travel_agent.py
   应用随包补丁后构建中央 Agent。补丁包含可选本地模型 profile 和记忆提示词修复。
   脚本拒绝不同基线及不能安全应用的补丁，不会重置已有修改。
4. python3 -m venv work/runtime/research-venv
   work/runtime/research-venv/bin/pip install pymongo==4.19.0

二、真实模型
在单独终端启动：
  OLLAMA_HOST=127.0.0.1:11435 OLLAMA_NUM_PARALLEL=1 ollama serve
在另一终端下载：
  OLLAMA_HOST=127.0.0.1:11435 ollama pull qwen3-vl:8b-instruct
  OLLAMA_HOST=127.0.0.1:11435 ollama pull nomic-embed-text
Travel 使用 instruct 版本；前半轮 Petclinic 和 Quarkus 使用 qwen3-vl:8b，不能混写成同一模型运行。
本机 qwen3-vl:8b 实测即使 think=false 仍返回 thinking，曾导致后置记忆抽取超时；最终没有保留无效开关代码。

三、Atlas Local
本次使用独立 Lima VM：work/lima/travel-atlas；不挂载主机目录，不切换全局 Docker context。
可按官方安装文档把 Lima 放入 work/runtime/lima，再运行其 Docker 模板：
  LIMA_HOME="$PWD/work/lima" work/runtime/lima/bin/limactl start --name=travel-atlas --cpus=3 --memory=4 --disk=20 --mount-none template:docker
  python3 outputs/start_travel_atlas.py
若 limactl 在其他位置，设置 RESEARCH_LIMACTL；VM 名可用 RESEARCH_LIMA_VM 覆盖。
脚本只管理带本任务标签的 research-travel-atlas，使用 127.0.0.1:37017。
本次固定镜像及 VM 的版本和哈希见 evidence/travel-agent-continuation/。
官方文档：https://lima-vm.io/docs/installation/
Atlas 文档：https://www.mongodb.com/docs/search/self-managed/current/installation/quick-start/

四、执行与判断
  work/runtime/research-venv/bin/python -m unittest discover -s outputs/tests -p test_travel_agent_live.py -v
四个测试分别检查：自然语言预订/取消并从 REST 读回；重启中央 Agent 后历史仍在；真实向量检索结果进入实际模型提示词；模型工具及 embedding 请求凭据。
测试在 38100/38101、38200/38201、38300/38301、38500、11437 启动自有进程；端口占用直接报错。
模型代理仅转发和记录，不修改请求内容或替换回答。
每轮使用新 conversationId，合成姓名和预订信息。若只复核记忆修复，可指定已有记录的 RESEARCH_CONVERSATION_ID，再运行 test_03_vector_memory_reaches_model。
业务仓库是原始内存实现，重启业务服务会丢失预订；Atlas 历史不会随之清空，两者不能互相代替。

五、停止
测试自动停止自己启动的 Java/代理进程。
  python3 outputs/start_travel_atlas.py --stop
  LIMA_HOME="$PWD/work/lima" work/runtime/lima/bin/limactl stop travel-atlas
Ollama 由启动者 Ctrl-C 结束。保留下载和容器数据供复核，不删除用户已有模型或容器。

运行记录写入 work/evidence；outputs/evidence 是交付时冻结的证据，不会被测试改写。
成功只说明本次本地模型与配置下通过了这些断言；AWS Bedrock、网页聊天和统计性质量评估不在本次验收内。
