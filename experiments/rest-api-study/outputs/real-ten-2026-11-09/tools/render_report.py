from pathlib import Path
import json,html,ast,subprocess
from urllib.parse import urlsplit
O=Path(__file__).resolve().parents[1]
def read(n):return json.loads((O/n).read_text())
scale=read('evidence/repository-scale.json')['systems'];accepted=read('evidence/accepted-model-sources.json');models=read('evidence/model-correspondence.json');http=read('evidence/http-interface-observations.json');static=read('evidence/interface-source-inventory.json');findings=read('evidence/findings.json');clean=read('evidence/final-cleanup.json');env=read('evidence/environment.json')
H=lambda x:html.escape(str(x))
def pre(x):return '<pre>'+H(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False,indent=2))+'</pre>'
def link(p,t):return '<a href="'+H(p)+'">'+H(t)+'</a>'
def details(t,s):return '<details><summary>'+H(t)+'</summary>'+s+'</details>'
def table(head,rows):return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+H(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
N={'gitea':'Gitea','vikunja':'Vikunja','memos':'Memos','linkding':'Linkding','miniflux':'Miniflux','kanboard':'Kanboard','freshrss':'FreshRSS','navidrome':'Navidrome','mealie':'Mealie','paperless':'Paperless-ngx'}
summary={
'gitea':('Git 仓库、议题、评论、标签、关闭计数；真实 Git HTTP 克隆','SQLite WAL + 原生 Git + 本地文件；不依赖外部消息系统','真实写锁失败无部分写入，解除锁后重试一条；重启回读与 Git 提交哈希相同','PR、CI、包管理、多节点和外部数据库未测'),
'vikunja':('项目、任务、标签关联、评论、完成任务','SQLite + 原版 Go 服务；文件保存在专用持久卷','写锁请求失败，5 张业务表保持；恢复后仅新增一条任务，完成状态跨重启保留','团队权限、提醒邮件、外部数据库未测'),
'memos':('空间及成员、笔记、评论关系、归档与级联删除','SQLite WAL + 原版 Go/gRPC-Gateway HTTP 服务','写锁失败保持原状态，解除后成功；归档跨重启保留，删除父笔记同步删除评论关系','附件、多租户权限矩阵、外部存储未测；未知枚举问题单列'),
'linkding':('抓取真实 HTML 标题描述、书签、标签关联、已读、归档、删除','SQLite + Django；专用 HTTP 页面输入源','锁期间修改失败且三张表不变；恢复与重启保留状态，删除书签清理关联','归档标记不等于 Internet Archive 页面快照；自动标签 AI 未测'),
'miniflux':('订阅分类、RSS 拉取、文章、已读与收藏','PostgreSQL 18 + Go 服务；真实 HTTP RSS 输入源','输入源断开增加抓取错误计数，恢复归零且不重复；停库 401，恢复后原凭据写入成功','外部集成、邮箱和多用户权限未测'),
'kanboard':('项目及默认列、任务、子任务、评论、关闭任务','SQLite WAL + PHP；JSON-RPC 业务接口','无效任务以 HTTP 200/result=false 拒绝；写锁失败不变、恢复成功、重启保留','插件、Webhook、邮件与权限矩阵未测'),
'freshrss':('RSS 订阅、抓取文章、分类、已读和收藏','按用户持久 SQLite + PHP；Google Reader 兼容接口','锁失败 HTTP 200/numResults=0/error；解除后新增一次，重启保留两条测试订阅','保留初装自带订阅；外部站点兼容、多人权限和扩展未测'),
'navidrome':('真实 WAV 扫描入库、播放列表和曲目关联、收藏、下载哈希','SQLite WAL + 原版扫描/媒体服务；持久音乐与数据卷','Subsonic 业务失败字段独立核验；写锁无部分列表，解除后创建一次，重启保留','仅原文件下载；音频硬件播放、转码、外部元数据服务未测'),
'mealie':('食谱、晚餐计划、购物清单、条目数量与勾选','SQLite + 原版 FastAPI 服务及 Web 界面','非法日期 422 无写入；锁失败无部分食谱，恢复新增一次，重启回读食谱与勾选状态','云 AI、外部食谱解析、邮件和 OIDC 未测'),
'paperless':('PDF 上传、异步解析、标签、往来单位、重复文档拒绝（显式开启原版去重选项）','PostgreSQL 18 + Valkey 9 + 原版 Celery worker/解析器','实际停止队列与数据库，验证失败、恢复与最终文档状态；异步任务必须结束才验收','使用含文本 PDF；扫描图像 OCR 准确率、Office 转换、邮箱、云 AI 未测')}
body='<header><div class="eyebrow">REST 接口与状态恢复研究 · 2026 年 11 月 9 日</div><h1>十套真实业务系统<br>代码筛选、依赖实测与行为证据报告</h1><p>老师您好，本轮按“排除 demo 和框架”的要求重新筛选了十套独立业务产品，先检查源码规模与业务实体，再逐套运行原版服务。每套都验证了数据库前后状态、失败后的恢复和重启保留；测试结束后关闭运行环境，保留源码、测试和证据。</p><p class="note">这里的“通过”限定为报告列出的实测场景。十套均为可独立部署的业务产品，多数采用单体架构；它们可以用于接口与数据库状态恢复实验，不能据此称为十套微服务系统或十套 AI Agent 系统。</p></header>'
body+='<nav>'+''.join(link('#'+r['system'],N[r['system']]) for r in scale)+link('#models','逐模型证据')+link('#findings','问题与处理')+link('#cleanup','清理与复现')+'</nav><main>'
body+='<section><h2>筛选结果与计数口径</h2><p>原十套示例系统的资料继续作为探索性记录保存，本轮正式样本替换为下表产品。选型依据是独立产品定位、可部署服务、多个关联业务实体、持久化数据与可执行的业务闭环。代码量用于判断实验规模，不设一个任意行数门槛，也不把代码较多当作业务验收通过。</p>'
rows=[]
for r in scale:
 s=r['system'];a=next(x for x in accepted if x['system']==s);inv=next(x for x in static if x['system']==s);obs=[x for x in http if x['system']==s]
 rows.append([link('#'+s,N[s]),H(r['release']),f"{r['counts']['non_test_source']:,}",f"{r['counts'].get('test',0):,}",H(r['business_entities']),str(len(a['result']['cases'])),str(len({(x['method'],x['path']) for x in obs})),str(inv['unique_contract_method_paths']) if inv['contract_entries'] else '未提取到完整契约'])
body+=table(['产品','固定版本','非测试源码非空行','测试非空行','业务实体（源码）','通过场景','实测方法/具体路径','源码契约去重项'],rows)
body+='<p>计数基于 git 跟踪文件，统计含注释的非空物理行，不是逻辑 SLOC。测试、工具、样式、模板、协议、第三方库、生成物和翻译资源分列。最初检查后进一步识别了 Vikunja 的 Scalar 分发文件、Memos 生成的 TypeScript、Kanboard 与 FreshRSS 的翻译等内容，因此最终统计比初次粗计更低。首次运行前的 source_gate 和初始统计仍保留，没有将修订后的数字冒充历史原值。</p><p>Miniflux 与 FreshRSS 同属 RSS 阅读，但数据库和协议不同，适合比较同类业务在 PostgreSQL/SQLite、REST/Google Reader 兼容接口下的故障表现。Linkding 代码量最小，但有真实元数据抓取、书签与标签关联、归档与删除路径，可作为较小规模对照组。</p>'
body+=details('逐文件计数、固定提交及完整接口声明清单',link('evidence/repository-scale.json','源码分类与逐文件 SHA-256')+' · '+link('evidence/repository-scale-initial.json','初始统计')+' · '+link('evidence/interface-source-inventory.json','接口声明和契约清单'))+'</section>'
body+='<section><h2>实际环境与实验方式</h2>'+link('evidence/image-source-identity.json','镜像与源码身份对应')+table(['项目','本次数据'],[[H('宿主机'),H(env['host'])],[H('隔离运行环境'),H(env['vm'])],[H('Docker'),H(env['docker'])]])+'<p>Linux 业务服务使用官方 ARM64 镜像，运行时记录不可变 image ID 与镜像摘要；Gitea 使用本机原版二进制。Vikunja、FreshRSS、Navidrome、Mealie、Paperless 的 OCI revision 与固定源码提交一致；其余四个容器镜像没有该标签，只能以官方版本标签和镜像摘要关联，未宣称完成可复现构建验证。所有业务数据写入独立合成数据目录或命名卷。每次先检查上一套已停止，再运行下一套。数据库锁由另一个真实 SQLite 连接持有；PostgreSQL 与 Valkey 故障通过停止相应容器注入。没有以固定响应、假向量、默认成功填补依赖。</p><p>RSS、HTML、音频和 PDF 是明确声明的测试输入，处理它们的是原版服务。数据库快照来自独立 SQL 查询，除写锁事务外不直接改业务表。SQLite 观察器使用 mode=ro，挂载目录可写仅用于 WAL 共享内存元数据。SQLite 驱动的产品内嵌版本没有全部单独采集，不以观察器版本代替产品驱动版本。</p></section>'
complexity={x['system']:x for x in read('evidence/code-complexity.json')}
queries={}
for r in scale:
 s=r['system'];a=next(x for x in accepted if x['system']==s);ev=read(a['source']);inv=next(x for x in static if x['system']==s);obs=[x for x in http if x['system']==s];d=summary[s]
 code=ast.parse((O/a['test']).read_text());q=next((ast.literal_eval(n.value) for n in ast.walk(code) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='queries' for t in n.targets)),{})
 queries[s]=q
 sourceurl='https://github.com/'+r['repo']+'/tree/'+r['commit']
 body+=f'<section id="{s}"><h2>{N[s]} · {H(r["domain"])}</h2><p>{H(d[0])}。{H(d[2])}。</p><p><b>依赖：</b>{H(d[1])}。<b>范围：</b>{H(d[3])}。</p>'
 body+='<p>'+link(sourceurl,'官方固定源码')+' · '+link(r['release_url'],'官方版本发布')+' · '+link(a['test'],'实际执行测试')+' · '+link(a['source'],'本轮原始事件')+'<br>本地源码：'+H(r['source_path'])+'<br>固定提交：'+H(r['commit'])+'</p>'
 images=[{k:x.get(k) for k in ['reference','id','repo_digests','architecture']} for x in ev if x['kind']=='image'];containers=[x for x in ev if x['kind']=='container_started'];setup=[x for x in ev if x['kind']=='setup']
 body+=details('代码目录与语言细分',pre(complexity[s]))
 body+=details('具体镜像、端口、环境参数、持久卷与清理记录',pre({'images':images,'containers':containers,'native_setup':setup,'cleanup':a['cleanup']}))
 snaps=[x for x in ev if x['kind']=='state_snapshot'];initial=snaps[0]['value'];final=snaps[-1]['value']
 body+=table(['数据库表/查询结果','初始行数','最终行数','回读字段'],[[H(k),str(len(initial.get(k,[]))),str(len(v)),H(', '.join(v[0].keys()) if v else '本轮最终为空；完整 SQL 见下')] for k,v in final.items()])
 body+=details('独立数据库 SQL 与完整首尾快照',pre({'queries':q,'initial':initial,'final':final}))
 unique={}
 for x in obs:
  key=(x['method'],x['path'],x['operation']);unique.setdefault(key,[]).append(x)
 body+=table(['协议','实际方法与路径 / RPC 方法','实际状态','执行次数','耗时范围（秒）'],[[H(xs[0]['protocol']),H(k[0]+' '+k[1]+((' → '+k[2]) if k[2]!=k[1] else '')),H(', '.join(map(str,sorted({x['status'] for x in xs})))),str(len(xs)),f"{min(x['seconds'] for x in xs):.3f}–{max(x['seconds'] for x in xs):.3f}"] for k,xs in unique.items()])
 body+=f'<p>源码声明候选 {len(inv["declaration_candidates"])} 行；去重源码契约方法/路径 {inv["unique_contract_method_paths"]} 项；Proto RPC 候选 {len(inv["proto_rpc_candidates"])} 项。三者口径不同，不能相加。没有完整契约时不推算覆盖率；实际请求次数也不是不同接口数量。耗时包含故障注入时等待，仅用于复核本次调用，不作容量或性能基准。</p>'
 if a['non_http_checks']:body+=details('真实非 HTTP 检查',pre(a['non_http_checks']))
 body+='</section>'
(O/'evidence/database-queries.json').write_text(json.dumps(queries,ensure_ascii=False,indent=2))
body+='<section id="findings"><h2>发现的问题及处理依据</h2>'
for f in findings:
 body+='<article><h3>'+H(N[f['system']]+'：'+f['title'])+'</h3><p>'+H(f['type'])+'。'+H(f['observed'])+'</p>'
 if f.get('cause'):body+='<p>定位依据：'+H(f['cause'])+'</p>'
 body+='<p>处理：'+H(f['decision'])+'</p>'
 if f.get('evidence'):body+='<p>'+link(f['evidence']['source'],'原始失败记录')+'，JSON Pointer '+H(f['evidence']['pointer'])+'</p>'
 body+='</article>'
body+='<p>Kanboard、FreshRSS、Navidrome 均存在 HTTP 200 包含业务失败的正常协议用法，测试分别检查 result、numResults/error 和 subsonic-response.status。恢复后只新增一次是本次“失败后重试”轨迹的观察，不能推广为任意重复请求均幂等。</p>'+details('全部执行尝试，含失败与清理',pre(read('evidence/run-attempts.json')))+'</section>'
body+=f'<section id="models"><h2>{len(models)} 个观测 behavior 模型与逐项证据</h2><p>模型由真实 HTTP 起止时间、请求与响应自动生成，并通过 SysML 解析校验。以下每个模型都绑定执行时测试 SHA、事件 SHA、JSON Pointer 和独立数据库状态。模型仅表达观测到的外部串行动作，不推断内部事务、概率、未走过的分支。认证场景没有数据库业务断言时会明确说明；Git 克隆作为非 HTTP 检查另列。</p>'
titles=read('tools/case_titles.json')
for num,m in enumerate(models,1):
 ev=read(m['source']);inner='<p>场景 ID：'+H(m['case'])+'</p>'+table(['动作','真实接口','HTTP 状态','原始 Pointer'],[[H(x['id']),H(x['method']+' '+x['endpoint']),str(x['status']),H(x['evidence_pointer'])] for x in m['steps']])
 if m['states']:
  inner+=table(['读取时点','各表行数','证据位置'],[[H(x['snapshot']['label']),H('；'.join(k+'='+str(len(v)) for k,v in x['snapshot']['value'].items())),H(x['pointer'])] for x in m['states']])
  inner+=details('完整数据库前后字段与关联主键', ''.join('<h4>'+H(x['snapshot']['label'])+'</h4>'+pre(x['snapshot']['value']) for x in m['states']))
 else:inner+='<p class="note">此场景不含数据库状态断言；按事实栏标注认证、文件哈希或接口层验收范围。</p>'
 inner+=details('数据库、队列任务及故障注入旁证',pre(m['side_evidence']))
 inner+=details('实际请求、响应、耗时与断言事实',pre({'facts':m['facts'],'requests':[ev[int(x['evidence_pointer'][1:])] for x in m['steps']]}))
 inner+=details('已校验的 SysML behavior 模型',pre((O/m['sysml']).read_text()))
 inner+='<p class="provenance">'+link(m['source'],'事件证据')+' · '+link(m['test'],'测试')+' · '+link(m['model'],'模型 JSON')+' · '+link(m['sysml'],'SysML')+'<br>证据 SHA-256 '+H(m['evidence_sha256'])+'<br>执行时测试 SHA-256 '+H(m['test_sha256_at_run'])+'；断言 Pointer '+H(m['verification_pointer'])+'</p>'
 body+=details(f'{num:02d} · {N[m["system"]]} · {titles.get(m["case"],m["case"])}',inner)
body+='</section><section id="cleanup"><h2>清理、复现与交付范围</h2><p>本轮启动的业务容器、辅助容器和网络已清理，专用 VM 已停止；原有研究 VM 保持停机。命名数据卷、源码和镜像缓存保留，未清空数据库。报告静态文件可直接打开，业务服务处于预期的停机交付状态。</p>'+details('清理原始记录',pre(clean))+'<p>复现入口：'+link('RUNBOOK.txt','顺序运行说明')+'；机器可读范围：'+link('scope-and-progress.json','验收边界')+'；逐模型映射：'+link('evidence/model-correspondence.json','模型—接口—数据库—测试映射')+'。测试与启动逻辑均保存到工作区，不依赖当前聊天内容。桌面文件夹是交付副本，运行命令指向工作区中的源码和依赖。</p><p>若论文要求专门研究分布式事务或云端 AI 调用，应从这些已验证产品中另选适合的系统和链路。当前证据支持的是十套产品的所列业务与状态恢复场景，没有证明全部接口、全部依赖选项或生产容量。</p><p>交付已通过六项离线完整性检查。内置浏览器安全策略禁止本地 file: 页面，本次未执行页面截图检查；没有绕过该策略。检查记录保存在 evidence/delivery-validation.txt 和 evidence/report-preview-status.json。</p></section></main>'
css='''*{box-sizing:border-box}body{margin:0;background:#f5f4ef;color:#20353d;font:16px/1.75 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}header,main,nav{max-width:1280px;margin:auto}header{padding:48px 32px 24px}main{padding:10px 32px 70px}.eyebrow{font-size:13px;letter-spacing:2px;color:#57746d}h1{font-size:38px;line-height:1.35}h2{font-size:27px;border-top:2px solid #306258;padding-top:22px}h3{font-size:20px}section{margin:36px 0}nav{padding:16px 32px;display:flex;flex-wrap:wrap;gap:10px 20px;background:#e4ece7}a{color:#176c64;text-underline-offset:3px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px;background:white}td,th{padding:11px;border-bottom:1px solid #d8e2db;vertical-align:top;text-align:left;overflow-wrap:anywhere}th{background:#e6eee8}pre{font:12px/1.6 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;padding:16px;background:#eef2ee}details{background:white;margin:12px 0;padding:10px 16px;border:1px solid #d8e1dc}summary{cursor:pointer;color:#245f53;font-weight:600}article{padding:12px 22px;background:#fff;margin:18px 0}.note{padding:14px 18px;background:#f1e8d4;border-left:3px solid #9b7f46}.provenance{font-size:12px;overflow-wrap:anywhere}p{overflow-wrap:anywhere}@media(max-width:750px){header,main{padding:22px 16px}h1{font-size:29px}nav{padding:12px 16px}details{padding:10px}}@media print{nav{display:none}body{background:white}h1{font-size:28px}}'''
(O/'report.html').write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>十套真实业务系统实测报告 · 2026-11-09</title><style>'+css+'</style></head><body>'+body+'</body></html>')
print('report',len(models),'models',len(http),'HTTP observations')
