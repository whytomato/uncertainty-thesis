from pathlib import Path

root = Path(__file__).resolve().parents[1]
p = root / 'work/build_report.py'
s = p.read_text()
replacements = {
    'Astronomy Shop 新增 5 个工具 HTTP 用例，累计 65 个上游测试及 30 个现状刻画 smoke': 'Astronomy Shop 新增 5 个工具 HTTP 用例及 4 个框架用例，累计 65 个上游测试及 34 个现状刻画 smoke',
    '<a href="#otel-tool-boundary">HTTP 边界实测</a>': '<a href="#otel-tool-boundary">HTTP 边界实测</a><a href="#otel-framework">框架状态实测</a>',
    '本轮未执行框架封装、MCP 传输或模型推理。': '这 5 个用例只验证 HTTP 工具；后续 4 个框架用例见下一节。未执行模型推理。',
    '下一步应核对工具返回文本经过框架后的结构化状态。': '工具返回文本经过框架后的结构化状态已补充验证，见下一节。',
    'Astronomy Shop 的 HTTP 工具边界已有 5 个差分实测，能保留失败文本；框架及模型行为未验证。': 'Astronomy Shop 已完成 5 个 HTTP 工具和 4 个框架差分实测：失败文本保留，工具状态仍为成功；模型行为未验证。',
    '<tr><td>Astronomy Shop payment smoke</td>': '<tr><td>Astronomy Shop 框架 smoke</td><td>4 / 4 通过</td><td>原 MCP 注册代码＋Streamable HTTP；LangChain tool 包装；合成后端，无完整 Agent 或模型</td></tr><tr><td>Astronomy Shop payment smoke</td>',
    '下一步检查框架如何表达错误字符串。': '另有 4 个框架用例确认失败文本可与成功工具状态并存；模型行为尚未验证。',
}
for old,new in replacements.items():
    assert old in s, old
    s=s.replace(old,new)

section='''<section id="otel-framework"><h2>Astronomy Shop：失败文本与工具状态分属不同语义</h2>
<p>新增 4 个 smoke 使用上游 MCP 锁文件的精确依赖子集：FastMCP 3.4.7、MCP SDK 1.30.0、LangChain 1.4.3、langchain-core 1.6.6。原始 MCP 注册文件与共享工具逐字节校验后复制到隔离目录，实际通过本地 Streamable HTTP 调用；日志记录协商协议版本为 2025-11-25。LangChain 执行与原 Agent 相同的 <code>tool(original_checkout)</code> 包装操作，但未启动完整 Agent 循环。</p>
<div class="table"><table><tr><th>合成后端／参数</th><th>LangChain 观察</th><th>MCP 观察</th><th>解释</th></tr>
<tr><td>checkout HTTP 500</td><td>status=success，文本包含 HTTP 500 与响应正文</td><td>isError=false，文本保留失败</td><td>原工具捕获异常并正常返回字符串，包装器没有收到异常信号</td></tr>
<tr><td>后端记录接受后断连</td><td>status=success，文本说明断连</td><td>isError=false，文本说明断连</td><td>远端完成状态仍未知；成功元数据不能证明业务完成</td></tr>
<tr><td>checkout HTTP 200，订单 JSON</td><td>status=success，保留订单内容</td><td>isError=false，并有订单 structuredContent</td><td>成功返回对照</td></tr>
<tr><td>缺少必填 checkout_person</td><td>抛出 ValidationError</td><td>isError=true</td><td>没有访问后端；框架并非无法报告错误</td></tr></table></div>
<p>这里的 success 表示工具调用正常返回，不能解释成订单完成。<a href="https://reference.langchain.com/python/langchain-core/messages/tool/ToolMessage">LangChain ToolMessage 官方参考</a>将 status 定义为工具调用状态；<a href="https://modelcontextprotocol.io/specification/2025-11-25/server/tools">MCP 2025-11-25 工具规范</a>区分协议错误与工具结果中的 isError。实验定位到原工具将异常转换为普通返回值的边界，尚不能认定框架缺陷或模型误判。</p>
<p>这为论文增加了一个可核验的提取要求：必须标明证据来自 HTTP 状态、工具文本、框架元数据还是业务持久化状态。同一次观察中，文本与元数据可能表达不同层次的事实。断连用例中的两次合成接受分别来自 LangChain 和 MCP 的独立调用，不是工具自动重试，也不是重复支付证据。</p>
<p>入口 <code>tests/otel_framework_smoke.py</code>；原始记录 <code>work/evidence/otel-framework-results.json</code>、测试日志与依赖清单均收入证据包。没有调用真实模型、支付或订单服务。</p></section>
'''
marker='<section id="healthcare-propagation">'
assert marker in s
s=s.replace(marker,section+marker)
marker='上游代码未修改。Medplum npm lock'
addition='''10. Astronomy Shop 框架边界：
   work/runtime/otel-tools-env/bin/python -m pip install --require-hashes -r tests/otel-framework-requirements.txt
   work/runtime/otel-tools-env/bin/python tests/otel_framework_smoke.py
   4 个用例：500、接受后断连、正常订单、缺少必填参数。
   执行原 MCP 注册代码与 Streamable HTTP；LangChain 仅执行 tool 包装，不含完整 Agent 循环。
   精确版本及 SHA256 取自原 MCP 锁文件，实际环境另见 otel-framework-environment.txt。
   后端仍为合成 HTTP 服务；不把工具 status=success／isError=false 当成订单成功。
'''
assert marker in s
s=s.replace(marker,addition+marker)
p.write_text(s)

p=root/'AGENTS.md'
s=p.read_text().replace('未执行 LangChain／MCP 传输／模型。下一步核对错误字符串在框架中的状态，勿扩大当前证据边界。','另有 4 个框架用例，入口 `tests/otel_framework_smoke.py`，依赖 `tests/otel-framework-requirements.txt`。原 MCP 注册代码经真实 Streamable HTTP，LangChain 使用原 Agent 相同的 tool 包装。500／断连文本保留，但 status=success、isError=false；缺参对照确认为错误。未执行完整 Agent 循环或模型，工具状态不是业务成功。后续优先核查真实 FHIR 服务器边界。')
p.write_text(s)
