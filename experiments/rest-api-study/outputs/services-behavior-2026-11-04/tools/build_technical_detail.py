"""Publish the observed environment, storage, middleware and interface records offline."""
from collections import defaultdict, Counter
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl
import hashlib
import html
import json

OUT = Path(__file__).resolve().parents[1]
WORK = OUT.parents[1] / 'work/services-behavior-2026-11-04'
DATA = OUT / 'evidence/technical-data'
REPORT = OUT / '2026-11-05-十套系统实测与环境清理报告.html'


def load(path):
    return json.loads((OUT / path).read_text())


def save(name, value):
    (DATA / name).write_text(json.dumps(value, ensure_ascii=False, indent=2))


def esc(value):
    return html.escape(str(value))


def link(path, title):
    assert (OUT / path).is_file(), path
    return f'<a href="{esc(path)}">{esc(title)}</a>'


def table(headers, rows):
    return '<table><thead><tr>' + ''.join('<th>'+esc(x)+'</th>' for x in headers) + '</tr></thead><tbody>' + ''.join('<tr>'+ ''.join('<td>'+x+'</td>' for x in row) + '</tr>' for row in rows) + '</tbody></table>'


def shape(value):
    if isinstance(value, dict):
        return ', '.join(value) or '{}'
    if isinstance(value, list):
        return '数组' + (' ['+shape(value[0])+']' if value and isinstance(value[0], dict) else '')
    return {str:'文本', int:'整数', float:'数值', bool:'布尔值', type(None):'无或未记录'}[type(value)]


def collect_http():
    groups = {}
    def add(system, rel, pointer, event, url):
        target = urlsplit(url)
        key = (system, event['method'], target.netloc, target.path or '/')
        row = groups.setdefault(key, dict(system=system, method=key[1], authority=key[2], path=key[3], observations=[]))
        row['observations'].append(dict(source=rel, pointer=pointer, status=event['status'],
            query_names=sorted({k for k,v in parse_qsl(target.query,keep_blank_values=True)}),
            request_fields=shape(event.get('request')), response_fields=shape(event.get('response'))))
    files = load('evidence/accepted-model-sources.json')['files'] + [
        'evidence/shopping/agent-order-events.json','evidence/petclinic/date-baseline-events.json',
        'evidence/aks-store/ai-wrong-host-events.json','evidence/smartfix/baseline-events.json']
    for rel in files:
        doc = load(rel)
        events = doc['events'] if isinstance(doc,dict) else doc
        system = 'quarkus' if rel.startswith('quarkus/') else Path(rel).parts[1]
        for i,event in enumerate(events):
            if event.get('kind')=='http':
                url = event.get('url') or f"http://127.0.0.1:{event['port']}{event['path']}"
                add(system,rel,('/events/' if isinstance(doc,dict) else '/')+str(i),event,url)
    rel = 'evidence/banking/gateway-no-redirect.json'
    for i,event in enumerate(load(rel)):
        add('banking',rel,'/'+str(i),event|{'method':'POST','request':{},'response':None},'http://127.0.0.1:45600'+event['path'])
    rel = 'quarkus/image-generation-negative.json'
    add('quarkus',rel,'',load(rel)|{'method':'POST'},'http://127.0.0.1:42002/api/fights/narrate/image')
    return list(groups.values())


# Each row describes the recorded service and names the evidence that supports its interpretation.
notes = {
'petclinic': ('HSQLDB 2.7.3。文件库 VISITS 列为 ID、PET_ID、VISIT_DATE、DESCRIPTION。停机文件有 7 行，末行 id=7、pet_id=14、visit_date=2027-01-01。Customers 与 Vets 使用内存库。','网关 41080 通过 HTTP 聚合 Customers 与 Visits。新 Visits 端口 41093，47983 仅为双时区测试的临时端口。该路径采用静态服务发现。',['evidence/technical-data/offline-readback.json','evidence/petclinic/gateway-fixed-events.json']),
'travel': ('MongoDB Atlas Local 8.0.14，37017。research_browser_demo 中 ai_chat_memory 保存会话，ai_vector_store 的 vector_index 状态 READY。embedding 为 768 维，距离 cosine。三类订单存进程内存，独立航班服务读到 AA100 的预订号 32C15CCE。','中央 Agent 41500；Cars REST/MCP 为 41200/41201，Hotels 为 41300/41301，Flights 为 41400/41401。Ollama 11435。订单通过领域 REST 复查，未采集逐帧 MCP 报文。',['evidence/agent-memory-indexes.json','evidence/travel/agent-events.json']),
'quarkus': ('PostgreSQL 两库 heroes_database.hero、villains_database.villain 分别回读 id=701、2201。MariaDB 的 locations_database.locations 回读 id=28。Mongo 的 fights_fullstack_20261104.Fights 读到 _id=6aeaf67cfa02f449047ce4ff。','Kafka topic=fights，实读该对战的 Avro 消息 offset=0、Apicurio content_id=1。gRPC GetAllLocations 返回 31 个地点；Stats 的 /stats/team WebSocket 返回 heroWins=0、villainWins=1、numberOfFights=1。',['quarkus/business-results.json','quarkus/test_business.py']),
'banking': ('Cosmos vNext 本地模拟器使用 BankingDemo 库。12 个容器的实际分区键见下表。Accounts 回读余额 975 和 125，Transfers 的 bc95079c-5836-4c8d-8fdc-6852be2bca71 状态 Completed。','Redis 7-alpine 的 banking-events 流读到 TransferInitiated，amount=25.0。事件可用两个账户 ID 和金额关联，事件体没有 transferId。Cosmos 45690（TLS），Redis 45650。',['evidence/banking/events.json','evidence/technical-data/cosmos-partitions.json']),
'shopping': ('Atlas 的 research_shopping_20261104 库有 READY 的 768 维 cosine 向量索引。商品和订单用进程内存。商品 1 的 SKU=WGM-RGB-001、单价 59.99；REST 数量 2 的订单总额 119.98，取消后读回 CANCELLED。','商品 REST/MCP 45420/45421，订单 REST/MCP 45430/45431，Agent 45500。明确商品参数时订单号 bf25a685-5aeb-455b-a83a-a38848316e79；自然语言请求遇到 Ollama JSON 解析错误，HTTP 500。',['evidence/shopping/events.json','evidence/shopping/agent-order-explicit-events.json','evidence/shopping/agent-order-events.json','evidence/agent-memory-indexes.json']),
'smartfix': ('knowledge-base.db 的 documents 表有 1 行，原文抽取长度 72026；chunks 表有 160 行。另一个 Chroma 文件中 smartfix_chunks 集合维度 768，embeddings 表有 160 行。接口检索返回 3 块。工单 TKT-1002 保存在内存。','编排器 45700；RAG、设备、安全、历史、备件、工单、LLM 顺序占用 45701–45707。嵌入模型 nomic-embed-text，安全模型 llama-guard3:1b，诊断模型 qwen2.5-coder:1.5b。',['evidence/technical-data/offline-readback.json','evidence/smartfix/rag-events.json','evidence/smartfix/orchestration-complete-events.json']),
'eshop': ('PostgreSQL + pgvector，业务库包括 catalogdb、identitydb、orderingdb、webhooksdb。在 ordering.orders 查到 Id=3、BuyerId=1、OrderStatus=Paid。AppHost 重启前后 Id=1、2、3 均为 Paid。','Redis 8.6 的购物车通过 BasketApi.Basket 的 UpdateBasket/GetBasket 验证，写入商品 99 × 2，结账后为空。RabbitMQ 4.3 承载订单事件；观测到 Submitted → AwaitingValidation → StockConfirmed → Paid，未采获逐条 Rabbit 投递回执。',['evidence/eshop/events.json','evidence/eshop/apphost-restart-orders.json','evidence/eshop/resources-current.json']),
'boutique': ('Redis 用会话 ID 作哈希键，字段 data。商品 OLJCESPC7Z × 2 时 HGET 读到含该商品的 protobuf；结账后原始输出十六进制为 0a，页面也显示空车。确认页订单号 b35f4255-d832-11f1-abf6-32932b73e22d。','v0.10.7 业务服务间使用 gRPC，HTTP 前台为 45100。原项目没有独立订单数据库，测试支付与邮件模拟的边界见原始记录。',['evidence/boutique/events.json']),
'aks-store': ('DocumentDB pg17-0.112.0，45300。orderdb.orders 文档 orderid=69918，product=1、quantity=2、price=9.99。三次独立数据库回读的 status 依次为 0、1、2。','RabbitMQ 4.3.2，订单服务和 MakeLine 的部署配置均指向 orders 队列。前端提交→后台入库链路通过，未记录该订单的 broker delivery tag。另一次浏览器下单 80407 在后台显示 Pending。',['evidence/aks-store/events.json','evidence/aks-store/browser-order.json','evidence/technical-data/deployment-fields.json']),
'otel': ('PostgreSQL 18.6 的 accounting."order" 与 accounting.orderitem 用 order_id 连接；订单 72dcb6af-d83c-11f1-a86f-f2a4dd313850 含商品 0PUK6V6EV0 × 2。Valkey 9.1.2 的哈希字段 cart 存 protobuf。','Kafka 读到 orders:0:3，即 topic orders、分区 0、当时的末端偏移 3；记录不足以给这笔订单指定 offset=3。Jaeger v2.21.0 按订单关联到一条含 11 个服务的追踪 80bcb817081d72c75b27ab1f0520a637。',['evidence/otel/events.json','evidence/otel/trace-readback-events.json','tests/test_otel_live.py'])}


def main():
    DATA.mkdir(exist_ok=True)
    provision = WORK/'logs/banking-cosmos-provision-ca-env.log'
    partitions = [json.loads(line) for line in provision.read_text().splitlines() if line.startswith('{"container":')]
    expected = load('evidence/banking/cosmos-schema-source.json')['containers']
    assert {p['container']:p['partition'] for p in partitions if p['created_or_read']} == {p['name']:[p['partition']] for p in expected}
    save('cosmos-partitions.json',partitions)
    config = WORK/'config/aks.compose.json'
    queue_env = {k:[x for x in v.get('environment',[]) if x.startswith('ORDER_QUEUE_NAME=')] for k,v in json.loads(config.read_text())['services'].items()}
    save('deployment-fields.json',{'file':str(config),'sha256':hashlib.sha256(config.read_bytes()).hexdigest(),'matching_services':{k:v for k,v in queue_env.items() if v}})
    api = collect_http()
    save('http-observations.json',api)
    scope = load('scope-and-progress.json')['systems']
    assert {r['system'] for r in api} == set(notes) == {r['id'] for r in scope}
    snap = load('evidence/runtime-snapshot.json')
    cfg = load('evidence/technical-data/host-config.json')
    guest = load('evidence/current-availability-2026-11-05.json')['guest_liveness']
    state = Counter(c['state']['Status'] for c in snap['containers'])
    count = sum(len(x['observations']) for x in api)
    h = ['<section id="technical-data"><h2>环境、数据库、中间件和接口原始数据</h2>',
         f'<p>11 月 4 日 19:17（上海时间）的容器快照有 {len(snap["containers"])} 个容器，其中 {state["running"]} 个运行、{state["exited"]} 个退出。业务库和消息记录取自各场景的执行时间。次日 11:05 记录虚拟机压力，11:11 确认关机。停机后只读检查了留存的 SQLite、Chroma 和 HSQLDB 文件。</p>',
         '<p>宿主为 '+esc(cfg['model'])+f'，{cfg["cpu"]} 核、{cfg["ram_bytes"]//2**30} GiB 物理内存，macOS '+esc(cfg['os'])+'（'+esc(cfg['build'])+'，'+cfg['arch']+'）。'+esc(cfg['workspace_lima'])+'。'+link('evidence/technical-data/host-config.json','本机实读取值')+'</p>']
    vmrows=[]
    for row in guest:
        n=row['vm'];v=cfg['vm_configuration'][n];s=row['guest'].splitlines()
        disk=next(x for x in s if x.startswith('/dev/')).split()
        mem=next(x for x in s if x.startswith('Mem:')).split()
        swap=next(x for x in s if x.startswith('Swap:')).split()
        vmrows.append([esc(n),esc(f'{v["cpus"]} vCPU / {v["memory"]} / {v["disk"]}'),esc(f'{mem[2]} / {mem[1]}'),esc(f'{swap[2]} / {swap[1]}'),esc(f'{disk[2]} / {disk[1]}'),esc(s[0].split('load average:')[-1])])
    h.append(table(['虚拟机','配置 CPU / RAM / 磁盘','内存 used / total','交换 used / total','根盘 used / size','1 / 5 / 15 分钟负载'],vmrows))
    h.append('<p>各系统的 HTTP 表合计 '+str(len(api))+' 个“方法＋主机端口＋具体路径”组合，来自 '+str(count)+' 条请求记录。不同订单 ID 分开计，重复轮询合并展示。表中列出记录里的请求顶层字段、查询参数名及状态码；返回结构以证据中保存的内容为准，部分身份请求已脱敏。展开记录可定位到具体文件和 JSON Pointer。未采集全量路由、数据库总容量、队列积压时间序列或吞吐分位数。</p>')
    h.append('<h3>三笔请求的输入与结果</h3>'+table(['实测接口','实际输入（节选）','响应或独立回读'],[
        ['POST :41080/api/visit/owners/11/pets/14/visits','date=2027-01-01','201，id=7，petId=14；停机文件同一行的日期也是 2027-01-01。'],
        ['POST :45600/api/transfers','已登录，跨账户 amount=25','201，Completed；同一账户转给自己为 400；另一次未登录 POST 为 401。'],
        ['POST :45701/rag/retrieve','query=washing machine cleaning the drain pump filter，top_k=3','200，使用 nomic-embed-text 生成 768 维查询向量，返回 3 个文档块。']]))
    h.append('<p>AKS 历史记录存在一处采集错误：测试复用了订单字典，末次写盘时两次 PUT 的请求体都变成 status=2。数据库独立回读保留了 0、1、2 三次值，首次 PUT 的原始请求值无法从该请求体还原。本报告保留原文件；采集器已改为在请求完成时复制数据。</p>')
    h.append('<nav>'+ ' · '.join('<a href="#tech-'+r['id']+'">'+esc(r['name'])+'</a>' for r in scope)+' · <a href="#tech-infra">容器与挂载</a></nav>')
    for r in scope:
        key=r['id'];db,mw,refs=notes[key]
        h+=['<h3 id="tech-'+key+'">'+esc(r['name'])+'</h3><p><b>数据库与读回</b>　'+esc(db)+'</p><p><b>中间件与协议</b>　'+esc(mw)+'</p><p>'+ ' · '.join(link(p,Path(p).name) for p in refs)+'</p>']
        if key=='banking':h.append('<details><summary>12 个 Cosmos 容器与分区键</summary>'+table(['容器','分区键'],[[esc(p['container']),esc(', '.join(p['partition']))] for p in partitions])+'</details>')
        h.append('<details open><summary>实测 HTTP 接口</summary>')
        rows=[]
        for x in [z for z in api if z['system']==key]:
            obs=x['observations'];queries=sorted({p for i in obs for p in i['query_names']})
            req=' / '.join(dict.fromkeys(i['request_fields'] for i in obs))
            resp=' / '.join(dict.fromkeys(i['response_fields'] for i in obs))
            statuses=Counter(i['status'] for i in obs)
            first_per_status={i['status']:i for i in reversed(obs)}
            details=' '.join(link(i['source'],str(status)+' '+(i['pointer'] or '根对象')) for status,i in sorted(first_per_status.items()))
            rows.append(['<code>'+esc(x['method']+' '+x['path'])+'</code><br><small>'+esc(x['authority'])+'</small>',esc(('查询 '+', '.join(queries)+'；' if queries else '')+req),esc(', '.join(f'{k} × {v}' for k,v in sorted(statuses.items())))+'<br><small>'+esc(resp)+'</small>',details])
        h.append(table(['方法 / 实际路径','已记录请求字段','HTTP 状态 × 次数 / 返回结构','样本文件及位置'],rows)+'</details>')
    h.append('<p>源码对照示例：Shopping 的 OrdersApi 还声明 PUT /api/v1/orders/{orderId}，入参为 UpdateOrderRequest。在本次整理的 HTTP 样本中未见该调用。协议调用另见 Quarkus 的 gRPC / WebSocket、eShop 的 Basket gRPC 和两个 Agent 的 MCP 记录。</p>')
    h.append('<h3 id="tech-infra">75 个容器的镜像、映射端口与数据挂载</h3><p>逐行显示 11 月 4 日容器快照。没有宿主映射的端口仅在容器网络中使用。镜像标签按当时的实际记录展示；latest 标签对应的不可变摘要在镜像清单中。</p>')
    rows=[]
    for c in snap['containers']:
        ports=[]
        for inner,published in c['ports'].items():
            ports.extend([b['HostIp']+':'+b['HostPort']+' → '+inner for b in published] if published else [inner+'（未映射）'])
        mounts=[(m.get('Name') or m['Source'])+' → '+m['Destination']+(' (rw)' if m['RW'] else ' (ro)') for m in c['mounts']]
        rows.append([esc(c['name'].lstrip('/'))+'<br><small>'+esc(c['vm'])+'</small>',esc(c['image']),esc(c['state']['Status']),'<br>'.join(map(esc,ports)) or '无记录','<br>'.join(map(esc,mounts)) or '无挂载'])
    h.append('<details><summary>展开所有容器</summary>'+table(['容器 / VM','镜像引用','当时状态','宿主 → 容器端口','卷或宿主路径 → 容器路径'],rows)+'</details>')
    h.append('<p>'+ ' · '.join(link(p,t) for p,t in [('evidence/technical-data/http-observations.json','逐请求数据 JSON'),('evidence/technical-data/offline-readback.json','停机文件实读与哈希'),('evidence/runtime-snapshot.json','容器及端口原始数据'),('evidence/image-provenance.json','镜像版本与摘要')])+'</p></section>')
    content=REPORT.read_text()
    start='<!--technical-data:start-->';end='<!--technical-data:end-->'
    if start in content:
        a,rest=content.split(start,1);_,b=rest.split(end,1);content=a+b
    marker='<h2>哪些业务已经跑通</h2>'
    assert content.count(marker)==1
    content=content.replace(marker,start+'\n'+''.join(h)+end+marker)
    content=content.replace('</style>', ' td{overflow-wrap:anywhere}h3{margin-top:2em}details{margin:1em 0}summary{cursor:pointer}nav{padding:1em 0}code{font-size:.92em}</style>') if 'td{overflow-wrap:anywhere}' not in content else content
    REPORT.write_text(content)
    print(len(api),'concrete HTTP method/address/path combinations;',count,'calls;',len(snap['containers']),'containers')

if __name__=='__main__':main()
