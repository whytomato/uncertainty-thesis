from pathlib import Path
p=Path('outputs/collect_sources.py')
s=p.read_text().replace('("src/order-service/package.json", "fastify"),','("src/order-service/package.json", "fastify"),\n        ("src/order-service/routes/root.js", "const msg = request.body"),\n        ("src/makeline-service/main.go", "var dbReady atomic.Bool"),')
p.write_text(s)
p=Path('outputs/build_report.py'); s=p.read_text()
s=s.replace('后三者中的电商项目与 AKS 有业务重叠，不能按三个独立领域统计。','AKS、Astronomy Shop 和 eShop 都是电商，不能按三个独立业务领域统计。')
a=s.index('        cards = "".join('); b=s.index('        intro = ',a);s=s[:a]+s[b:]
s=s.replace('<h3>Petclinic：6 项测试通过</h3>','<h3>10 月 20 日 · Petclinic：6 项测试通过</h3>')
s=s.replace('<h3>AKS：8 项后端测试通过</h3>','<h3>10 月 20 日 · AKS：8 项后端测试通过</h3>')
s=s.replace('<p class="lead">15 项业务测试中，14 项通过，1 项失败：AKS 管理页面显示订单已完成，数据库却仍记录为处理中。通过项中有些测试专门用于复现错误，不代表系统行为正确。报告分页与链接检查另有 1 项，通过。</p>', '<p class="lead">10 月 20 日的 15 项业务测试为 14 项通过、1 项失败。本轮继续增加数据库、队列和重试实验，结果见下表。通过项包含对错误行为的复现，不能当作系统正确率。</p>')
marker='<h3>10 月 20 日 · Petclinic：6 项测试通过</h3>'
new='''<h3>10 月 21 日 · 故障与恢复实验</h3>
<div class="table"><table><thead><tr><th>场景</th><th>实际结果</th><th>判断</th></tr></thead><tbody>
<tr><td>AKS 数据库停机、恢复</td><td>停掉 MongoDB 后，Makeline /health 仍为 200，查询订单却返回 500；期间接受的订单 80857 在数据库重启后入库。</td><td>故障现象及恢复断言通过；健康检查未反映数据库故障。</td></tr>
<tr><td>AKS 错误格式订单</td><td>items 传入字符串，订单接口返回 201；Go 消费者随后记录 cannot unmarshal string 并拒绝消息。</td><td>问题复现通过；HTTP 接受不能说明订单可处理。</td></tr>
<tr><td>AKS 队列重启</td><td>停掉消费者，确认队列有 1 条待处理消息；正常停止、重启 RabbitMQ，再启动消费者，订单 52015 入库。</td><td>恢复断言通过；只验证正常重启，未测试进程崩溃或磁盘故障。</td></tr>
</tbody></table></div>
<p>这三项使用实际数据库和消息队列，没有新增 AI 推理覆盖。<a href="evidence/aks-recovery-test.log">3 项测试日志</a> · <a href="evidence/aks-recovery-results.json">完整请求与状态</a> · <a href="evidence/aks-recovery-makeline.log">消费者日志</a>。</p>
<p>Petclinic 首轮两项未通过：网关 503 后观察 180 秒仍未查到新增主人，因前置断言失败，第二次请求没有发出；随后停止、重启 Customers，网关未在 90 秒内恢复。GenAI 日志在首次请求约 263 秒后才出现工具调用，晚于第一项的观察窗口，并与第二项故障注入重叠。因此，这轮不能用来判断是否重复写入，也不能据此断定服务无法恢复。<a href="evidence/petclinic-retry-first-attempt/petclinic-retry-test.log">失败日志</a> · <a href="evidence/petclinic-retry-first-attempt/petclinic-retry-results.json">请求与进程时序</a> · <a href="evidence/petclinic-retry-first-attempt/genai.log">模型工具调用记录</a>。</p>
<!-- PETCLINIC_FOLLOWUP -->
'''
s=s.replace(marker,new+marker)
s=s.replace('rows = "".join(f\'<article class="flow"><h3>{name}：{symptom}</h3><p class="meta">{level}</p><p>{cause}</p><p>{fix}</p><p>{src}</p></article>\'\n               for name, level, symptom, cause, fix, src in findings)', '''titles = ["网关超时后仍写入", "完成状态与数据库不符", "代理把 400 改为 200", "就诊日期偏移", "下游故障变成空列表", "导入失败后部分写入", "模板数据与健康检查", "聊天错误与预生成向量", "服务名拼写与示例确认", "模型回放与错误转换", "库存校验遗漏"]
findings.extend([
    ("AKS Store", "10 月 21 日实测", "MongoDB 停机时，健康接口返回 200，订单查询返回 500。",
     "dbReady 在数据库初始化成功后设为 true，后续健康检查只读该变量，没有再次检查数据库。",
     "进程存活与数据库就绪分别报告；就绪检查应反映当前连接状态。数据库恢复后，本次积压订单能够入库。",
     link("aks-store", "src/makeline-service/main.go", "初始化与健康检查", "var dbReady atomic.Bool")),
    ("AKS Store", "10 月 21 日实测", "格式错误的订单先得到 201，随后被消费者拒绝。",
     "订单路由直接序列化请求体并发布，未校验 items 结构；错误到 Go 消费者反序列化时才被发现。",
     "在入口校验订单结构；异步接收与处理结果分别查询。现有 201 只能证明该请求已被接口接受。",
     link("aks-store", "src/order-service/routes/root.js", "订单入口") + " · " + link("aks-store", "consumer.go", "消费者处理")),
])
titles.extend(["健康检查未反映数据库故障", "无效订单先被接受后被拒绝"])
rows = "".join(f'<article class="flow"><h3>{name}：{title}</h3><p class="meta">{level}</p><p>{symptom}</p><p>{cause}</p><p>{fix}</p><p>{src}</p></article>'
               for title, (name, level, symptom, cause, fix, src) in zip(titles, findings, strict=True))''')
s=s.replace('<a href="tests/test_aks_live.py">AKS 商品 smoke</a>', '<a href="tests/test_aks_recovery_live.py">数据库与队列故障测试</a> · <a href="tests/test_petclinic_retry_live.py">恢复与重试测试</a> · <a href="tests/test_aks_live.py">AKS 商品 smoke</a>')
s=s.replace('test="后端已走通 AI 商品到订单完成及持久化；浏览器下单成功，但点击完成后页面与数据库状态不一致，验收失败。"','test="后端已走通 AI 商品到订单完成及持久化，并验证数据库和队列恢复。浏览器完成订单时，页面与数据库状态不一致，验收失败。"')
p.write_text(s)
