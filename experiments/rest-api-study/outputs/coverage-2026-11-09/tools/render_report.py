"""Standalone readable report. Each behavior is paired with actual state evidence."""
from support import *
import html, datetime, collections
from urllib.parse import urlsplit
H=lambda x:html.escape(str(x))
def link(path,text=None):return f'<a href="{H(path)}">{H(text or path)}</a>'
def pre(value):return '<pre>'+H(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2))+'</pre>'
def table(headers,rows):return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+H(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def details(title,body):return '<details><summary>'+H(title)+'</summary>'+body+'</details>'
def section(id,title,body):return f'<section id="{id}"><h2>{H(title)}</h2>{body}</section>'
accepted=json.loads((OUT/'evidence/accepted-model-sources.json').read_text());models=json.loads((OUT/'evidence/model-correspondence.json').read_text());scale=json.loads((OUT/'evidence/repository-scale.json').read_text());env=json.loads((OUT/'evidence/environment.json').read_text());clean=json.loads((OUT/'evidence/final-cleanup.json').read_text());attempts=json.loads((OUT/'evidence/run-attempts.json').read_text())
runs={r['system']:r for r in accepted};events={k:json.loads((OUT/v['source']).read_text()) for k,v in runs.items()}
allhttp=[(k,r) for k,rs in events.items() for r in rs if r['kind']=='http']
observed=collections.defaultdict(list)
for k,r in allhttp:observed[(k,r['method'],urlsplit(r['url']).path)].append(r)
titles={
'missing_diagnostic_model':'诊断模型缺失：明确返回 503','missing_safety_model':'安全模型缺失：明确返回 503','safety_model_restored':'恢复原安全模型后重新评估','provider_truncation':'原始 250 token 请求确实被截断','unsupported_upload_no_state_change':'不支持的上传格式：数据库不变','embedding_outage_retains_error_record':'嵌入服务停机：保留错误文档','embedding_restored_new_document':'恢复后重试：新增文档和真实向量','rag_restart_persists_and_retrieves':'RAG 重启：状态保留且能检索到原文档',
'create_repository':'创建真实 Git 仓库','duplicate_repository_no_change':'重复仓库名：拒绝且数据库不变','create_issue':'创建 issue 并核对仓库计数','create_comment':'创建评论并核对 issue 计数','associate_issue_label':'创建标签并保存关联','invalid_issue_no_change':'空标题：拒绝且数据库不变','unauthorized_issue_no_change':'未认证写入：拒绝且数据库不变','database_lock_failure_no_partial_write':'数据库写锁：失败后六张表不变','database_lock_recovery':'释放写锁后重试：只新增一条 issue','close_issue_updates_related_counts':'关闭 issue：关联计数同时更新','restart_persists_issue_comment_label':'Gitea 重启：issue、评论和标签仍可读回'}
body='<header><p class="eyebrow">REST 接口与行为观测 · 2026 年 11 月 9 日</p><h1>数据库状态、失败恢复与样本筛选补测报告</h1><p>老师您好，本轮先补完 SmartFix 留下的三条失败用例，再补数据库回读和故障恢复。考虑到实验对象不能是 demo 或框架，我重新核对了原十套项目的定位，并增加 Gitea 这一真实产品候选进行实测。两套服务按顺序运行，证据保存后已关闭。</p></header>'
body+='<nav>'+''.join(f'<a href="#{i}">{t}</a>' for i,t in [('results','结果'),('selection','样本与代码量'),('environment','环境与数据库'),('api','接口'),('findings','问题与修复'),('models','逐模型对应'),('cleanup','清理与复现')])+'</nav>'
body+=section('results','本轮实际完成了什么',f'''<div class="metrics"><div><b>19</b>HTTP 场景通过</div><div><b>2</b>非 HTTP 业务／存储检查通过</div><div><b>19</b>真实观测模型校验通过</div><div><b>{len(clean['ports_listening'])}</b>研究端口无监听</div></div>
<p>SmartFix 完成 8 个 HTTP 场景及 1 个真实 Chroma 回归；Gitea 完成 11 个 HTTP 场景及 1 个 Git HTTP 克隆回读。另有 1 条停机状态工具回归。这些数字按场景去重，重复执行不累计；共记录 {len(allhttp)} 次业务／模型 HTTP 调用、{len(observed)} 个具体 method + path 组合。健康检查、Swagger 下载和 Git 底层 HTTP 不混入这组接口数。</p>
<p class="note">本轮没有重新验收原十套的全部功能。原十套仍作为探索性资料保留；按最新“不要 demo、不要框架”的要求，它们不能直接算作十套合格正式样本。Gitea 目前只是一个通过部分业务验收的产品候选，十套正式产品清单尚未完成。</p>
<p>选中的完整执行：{link(runs['smartfix']['source'],'SmartFix 原始记录')}；{link(runs['gitea']['source'],'Gitea 原始记录')}。此前启动器、SQL 查询的失败尝试以及重复成功执行都保留在 {link('evidence/run-attempts.json','执行清单')}，未混入本轮通过数。Banking Foundry 与 Quarkus 图片提供方仍未补齐，本轮没有用替身代替。</p>''')
rows=[]
for s in scale['systems']:
 c=s['counts'];sn=s['readme_evidence'];quote=next((x for x in sn if 'self-hosted' in x['text']),sn[0] if sn else {'line':0,'text':'需结合源码说明'})
 rows.append([H(s['system']),f"{c.get('non_test_source',0):,}",f"{c.get('test',0):,}",f"{c.get('view_template',0):,}",H('候选：单体 Git 产品' if s['system']=='gitea' else '保留探索记录；不计正式产品样本'),H('README:'+str(quote['line'])+' '+quote['text'][:200])])
body+=section('selection','样本身份与代码规模重新核对',table(['项目','非测试源码','测试代码','视图模板（另列）','本轮决定','本地固定源码依据'],rows)+'''<p>行数为 git 跟踪文件的非空物理行，包含注释；按明确的文件扩展名识别，不是可执行逻辑行数。测试、视图模板、样式、工具、生成物和依赖分别归类。未跟踪的构建产物、下载二进制和本轮测试脚本不会充作项目源码。逐文件路径、分类、SHA-256、提交与工作区修改状态均保存在统计文件中。</p>
<p>Gitea 的 284,643 行非测试源码之外，另有 27,370 行视图模板、11,860 行样式、520 行工具代码和 30,397 行 Swagger 契约模板。其固定源码契约与实际部署导出的契约均为 467 个 HTTP operation。本轮只测仓库和 issue 子集，467 不能当成已执行接口数，也不能与 19 个场景相加。</p>
<p>筛选顺序是：先核实它是不是可独立运行的产品服务，再看持久化业务是否适合状态与恢复实验，最后用代码量判断复杂度和可研究范围。源码多不能把 demo 变成产品。Gitea 的仓库、issue、评论、标签和持久化数据适合 REST 状态实验；它是单体产品，本轮不支持跨服务消息一致性或 AI 不确定性方面的结论。原项目继续保留在报告中，不将选型变化冒充已经完成十套替换。</p>'''+link('evidence/repository-scale.json','完整代码规模与源码定位清单')+' · '+link('tools/measure_sources.py','计数脚本')+'<p>Gitea 的产品定位和原生部署方式可核对 <a href="https://github.com/go-gitea/gitea/tree/v1.25.5">固定版本源码</a>与<a href="https://docs.gitea.com/installation/install-from-binary/">官方二进制安装说明</a>。它有演示站点不代表仓库本身只是演示项目；判断依据是产品功能与发行方式，不能只搜索 demo 关键词。</p>')
gsetup=events['gitea'][0];ssetup=events['smartfix'][0]
body+=section('environment','实际环境、数据库与中间件',table(['对象','本轮实际配置与证据'],[
['主机',H(env['os'])+'；'+H(env['architecture'])],
['SmartFix 服务','FastAPI '+H(env['smartfix_packages']['fastapi'])+'；Uvicorn '+H(env['smartfix_packages']['uvicorn'])+'；Python '+H(env['smartfix_python'])+'。只启动 LLM 45707、安全 45703、RAG 45701，均绑定 127.0.0.1。'],
['SmartFix 模型依赖','真实 Ollama 11435；诊断 qwen2.5-coder:1.5b、安全 llama-guard3:1b、嵌入 nomic-embed-text。维度 768。CLI 版本见环境 JSON，服务端版本未在运行时单独采集，不能由 CLI 推断。'],
['SmartFix 数据库','SQLite documents / chunks；Chroma '+H(env['smartfix_packages']['chromadb'])+' 持久化集合 smartfix_chunks。起始新库 0 文档、0 分块、0 向量；故障后 1 条 error 文档、0 分块、0 向量；恢复后 2 文档（error、processed 各 1）、1 分块、1 向量。旧数据库未改动。'],
['SmartFix 数据路径',H(ssetup['data'])],
['Gitea 发行物',H(gsetup['version'])+'；官方压缩包 SHA-256 校验通过。固定源码提交 '+H(gsetup['source_commit'])+'。二进制来自官方发行而非本地编译，未做构建可复现性证明。'],
['Gitea 数据库','SQLite 文件 '+H(gsetup['database'])+'；journal_mode=wal；服务配置 SQLITE_TIMEOUT=500 ms。独立 Python 回读连接 SQLite '+H(gsetup['sqlite_version'])+'，此版本号不是服务内嵌 SQLite 的独立版本测量。'],
['Gitea 回读表','repository、issue、comment、label、issue_label、issue_index。最终 1 个仓库、2 个 issue，其中 1 个关闭；业务评论 1 条、标签 1 个、标签关联 1 条、max_index=2。comment 还有标签／关闭等系统事件，不把表总行数写成用户评论数。'],
['Gitea 中间件与文件','Git 原生仓库、SQLite、本地文件；内置队列／缓存／会话。未部署 Redis、Kafka 或外部数据库，因此本轮不声称验证这些依赖。Git HTTP 克隆的 HEAD 与服务端裸仓库 HEAD 相同。'],
['隔离与清理','每次执行使用新合成数据目录；两套服务顺序启动，未启动 VM。数据库、Git 仓库、模型权重和源文件保留，服务进程已关闭。']])+details('完整环境与二进制校验',pre(env)+pre(json.loads((OUT/'evidence/gitea-binary.json').read_text()))))
rows=[]
for (system,method,path),rs in sorted(observed.items()):rows.append([H(system),H(method),'<code>'+H(path)+'</code>',str(len(rs)),H(', '.join(map(str,sorted(set(r['status'] for r in rs))))),H(', '.join(str(round(r['seconds'],3)) for r in rs))])
body+=section('api','实际访问的接口及返回结果',table(['系统','方法','具体路径','调用次数','实际状态码','逐次耗时／秒'],rows)+'<p>这里是本轮实际访问路径，数字 ID 尚未归并成路由模板。Gitea 的 467 条契约操作另见 '+link(str(Path(runs['gitea']['source']).parent/'swagger.json'),'实机导出的 Swagger')+'；这组数据只说明契约规模，不证明所有操作均可执行。</p>')
body+=section('findings','发现的问题、修复与仍需注意的边界',table(['发现','根因和处理','实测结论'],[
['SmartFix 可能自动删除向量集合','_open_collection 在维度不符时 delete_collection 后重建；现改为抛错保留数据，仅集合不存在时创建。补丁在交付 patches/。','用同一真实持久化库将配置从 768 改为 3，进程报错；独立回读确认原文档、分块和向量均不变。未用假向量替代真实嵌入。'],
['SmartFix 上传重试不幂等','故障记录保存为 error。恢复后重新 POST 使用新 document ID，旧错误记录仍在。','恢复后真实状态是 2 文档、1 分块、1 向量。没有擅自删旧记录，也没有将此行为包装成原记录恢复。'],
['SmartFix 安全模型负例前置条件变化','当前原安全模型已安装；显式配置一个不存在的模型注入故障，随后恢复原模型。','故障请求返回 503；恢复原模型后返回 200。这次是同一业务请求的新故障配置，不能描述为原默认模型仍然缺失。'],
['原始截断仍可重现','重放保留的 250 token 请求，直接核对 Ollama done_reason=length。','这是“成功识别截断”的负例通过，HTTP 200 不表示模型答复完整。'],
['Gitea SQLite 写锁与恢复','真实外部连接 BEGIN IMMEDIATE 持锁，待服务响应后释放。对六张表分别做前后回读。','失败返回 500；六张表及编号 max_index 不变；释放后一次重试只新增 1 个 issue。只证明本次失败／重试序列，不证明一般幂等性或所有内部事务原子性。'],
['停机状态采集器崩溃','Aspire 离线时 CLI 可返回非 JSON 文本；旧脚本直接解析。现显式写 available=false，并标记历史资源不是当前状态。','停机下真实调用 lab.py status 已通过工具回归；未将离线状态当成业务通过。'],
['测试启动器与 SQL 查询的初次错误','TIME_WAIT 曾被误判为监听占用；issue 标题实际存储列为 name。分别改为与服务相同的 socket 复用检查、按真实 schema 查询 name AS title。','失败尝试已留档。修正后完整重跑，后来又把编号分配表纳入回读；报告只选最后完整执行。']])+'''<p>本次源码修改限于 SmartFix 的数据保留修复，以及状态采集／测试工具；Gitea 产品源码没有修改。SmartFix 并没有因为修复一处问题就成为正式产品样本。其课程性质及其他规则判断仍须按原样说明。没有全仓库宣称“所有兜底已清除”。</p>''')
body+='<section id="models"><h2>逐模型：接口、状态变化与执行证据</h2><p>下面直接展示每个模型的接口序列和关联状态。模型只来自本次记录，未补画未发生的分支、概率或事务边界。状态是独立读取的实际值；“无状态快照”表示该场景只检查 provider／接口结果，不能算数据库验收。相邻失败与恢复模型可按记录时间关联，但不是对服务器内部控制流的推断。</p>'
for n,m in enumerate(models,1):
 source_events=events[m['system']]
 body+=f'<article id="model-{n}"><h3>{n:02d} · {H(m["system"])} · {H(titles[m["case"]])}</h3>'
 body+=table(['动作','实际接口','状态','原始 JSON Pointer'],[[H(s['id']),H(s['method']+' '+s['endpoint']),H(s['status']),H(s['evidence_pointer'])] for s in m['steps']])
 if m['states']:
  state_rows=[]
  for state in m['states']:
   v=state['snapshot']['value']
   if 'sqlite_documents' in v:
    descr='文档 '+str(len(v['sqlite_documents']))+'；分块 '+str(len(v['sqlite_chunks']))+'；Chroma 向量 '+str(v['chroma']['count'])+'；状态 '+', '.join(x['id']+': '+x['status'] for x in v['sqlite_documents'])
   else:
    descr='；'.join(k+'='+str(len(val)) for k,val in v.items())+'；issue 状态 '+json.dumps([(x['id'],x['is_closed'],x['num_comments']) for x in v['issue']])+'；序号 '+json.dumps(v['issue_index'])
   state_rows.append([H(state['snapshot']['label']),H(descr),H(state['pointer'])])
  body+=table(['数据库读取时点','实际值摘要','原始 JSON Pointer'],state_rows)
  body+=details('展开完整数据库前后记录（含主键、关联及具体字段）', ''.join('<h4>'+H(s['snapshot']['label'])+'</h4>'+pre(s['snapshot']['value']) for s in m['states']))
 else:body+='<p class="note">本场景无数据库状态断言；验收限于真实 provider 返回、明确错误码或截断标记。</p>'
 requestdetails=''
 for step in m['steps']:
  r=source_events[int(step['evidence_pointer'].strip('/'))]
  requestdetails+='<h4>'+H(step['method']+' '+urlsplit(step['endpoint']).path)+'</h4>'+pre({'request':r['request'],'response':r['response'],'seconds':r['seconds']})
 body+=details('展开真实请求与响应',requestdetails)
 body+=details('展开已校验的 SysML behavior 模型',pre((OUT/m['sysml']).read_text()))
 body+='<p class="provenance">'+link(m['source'],'原始事件')+' · '+link(m['model'],'模型 JSON')+' · '+link(m['sysml'],'SysML')+' · '+link(m['test'],'执行测试')+'<br>断言位置 '+H(m['verification_pointer'])+'；证据 SHA-256 '+H(m['evidence_sha256'])+'；执行时测试 SHA-256 '+H(m['test_sha256_at_run'])+'</p></article>'
body+='</section>'
nonhttp=''
for run in accepted:
 for row in run['non_http_checks']:nonhttp+='<h3>'+H(run['system']+' / '+row['observation']['case'])+'</h3>'+pre(row['observation'])+'<p>'+link(run['source'],'原始记录')+'，Pointer '+H(row['pointer'])+'。非 HTTP 检查单独保留，未伪造接口动作。</p>'
body+=section('additional','两个非 HTTP 检查',nonhttp)
body+=section('cleanup','清理、复现和交付边界','<p>已停止本轮 Gitea、SmartFix 与 Ollama 进程。'+str(len(clean['ports_listening']))+' 个登记研究端口无监听，两台研究 VM 为 Stopped，专用进程登记为空；清理没有删除源码、合成数据库、向量库或 Git 仓库。停机是交付状态，不代表本次业务测试失败。</p>'+details('清理原始结果',pre(clean))+'<p>按 '+link('RUNBOOK.txt','复现说明')+' 在工作区逐条执行；用例已保存到 tests/，不依赖本次会话记忆。桌面是报告和证据副本，运行使用工作区中的仓库与依赖。'+link('evidence/model-correspondence.json','逐模型机器可读映射')+'、'+link('evidence/accepted-model-sources.json','模型输入及执行哈希')+'、'+link('scope-and-progress.json','范围和未完成事项')+' 均随报告交付。</p><p>本轮验证范围是本机、合成数据、选定业务。原十套项目的其余功能没有重新执行；Banking 云端 Agent、Quarkus 图片生成没有新增通过证据。Gitea 的 PR、CI、包管理、外部数据库及多节点部署未覆盖。后续正式选型需要继续补齐非 demo 产品，不能用这份报告声称十套均已符合要求。</p>')
css='''*{box-sizing:border-box}body{margin:0;background:#f4f3ef;color:#172b36;font:16px/1.75 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}header,main,nav{max-width:1200px;margin:auto}header{padding:54px 34px 26px}.eyebrow{font-size:13px;letter-spacing:2px;color:#557477}h1{font-size:36px;line-height:1.35;margin:12px 0 22px}nav{display:flex;flex-wrap:wrap;gap:18px;padding:12px 34px;background:#e8eeea}main{padding:20px 34px 60px}section{margin:34px 0}h2{font-size:26px;border-top:2px solid #294e52;padding-top:22px}h3{font-size:20px}p{max-width:1100px}a{color:#136d76;text-underline-offset:3px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;background:#fff;font-size:14px;line-height:1.6}th,td{text-align:left;vertical-align:top;border-bottom:1px solid #dbe2df;padding:12px;overflow-wrap:anywhere}th{background:#e6eeeb;white-space:nowrap}pre{font:12px/1.6 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f4f2;padding:15px;border-radius:4px}code{font-size:12px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.metrics div{background:#e1ebe5;padding:18px}.metrics b{display:block;font-size:34px;color:#20575a}.note{padding:14px 18px;background:#f2e8d7;border-left:3px solid #a78550}article{margin:26px 0;background:#fff;border:1px solid #d5ded9;padding:22px}details{margin:12px 0}summary{cursor:pointer;color:#225e65;padding:10px 0}.provenance{font-size:12px;overflow-wrap:anywhere;color:#5d7077}@media(max-width:750px){header,main{padding:22px 16px}h1{font-size:28px}.metrics{grid-template-columns:1fr 1fr}article{padding:12px}}@media print{nav{display:none}body{background:white}article,table{break-inside:avoid}.metrics b{font-size:26px}h1{font-size:27px}}'''
(OUT/'report.html').write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>数据库状态、失败恢复与样本筛选补测报告 · 2026-11-09</title><style>'+css+'</style></head><body>'+body.replace('</nav>','</nav><main>',1)+'</main></body></html>')
print('wrote report',len(models),'models',len(allhttp),'HTTP calls',len(observed),'method/path combinations')
