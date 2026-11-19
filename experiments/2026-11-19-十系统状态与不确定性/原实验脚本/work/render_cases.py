"""Build standalone Chinese results from verified model inventory and selected live outcomes."""
import html,json,hashlib
from pathlib import Path
from collections import defaultdict
root=Path('outputs/十系统业务流转')
work=Path('work')
model=json.loads((root/'模型与逐条证据.json').read_text())
esc=html.escape
def table(head,rows):
    return '<table><thead><tr>'+''.join('<th>'+esc(v)+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(v))+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
def render_value(value):
    if isinstance(value,str): return {'Submitted':'已提交','AwaitingValidation':'等待库存校验','StockConfirmed':'库存已确认','Paid':'已支付','Shipped':'已发货','Cancelled':'已取消'}.get(value,value)
    fields={'selected_exists':'订单存在','status':'状态','owner_present':'主人存在','owner_pet_count':'名下宠物数','selected_pet_name':'选中宠物名称','selected_pet_present':'选中宠物存在','selected_pet_visit_count':'该宠物编号的就诊数','a_balance':'A 余额','b_balance':'B 余额','album_linked':'已关联相册','asset_status':'图片状态','embedding_persisted':'搜索向量已落库','selected_asset_exists':'图片已保存','trashed':'在回收站','selected_file_status':'索引状态','selected_file_exists':'文件存在','selected_linked':'项目已关联','cart_quantity':'车内数量','completed_orders':'入账订单数','cart_user_id':'购物车返回的用户标识','fight_count':'战斗数','selected_fight_exists':'战斗存在','documents':'文档数','selected_document_exists':'选中文档存在','parse_status':'解析状态','selected_task_status':'生成任务状态','selected_thread_exists':'会话已保存'}
    vals={None:'无',True:'是',False:'否','selected':'当前用户','empty':'空','active':'正常','trashed':'已移入回收站','completed':'已完成','COMPLETED':'已完成','FINISHED':'已完成'}
    return '，'.join(fields[k]+' '+str(vals.get(v,v) if not isinstance(v,int) or isinstance(v,bool) else v) for k,v in value.items())
cases=[
('immich','Immich','immich-app/immich','上传后按画面内容搜图，再把图片加入相册','智能搜索能否找到刚上传的红色方块图？命中和未命中，分别能走哪条加入相册的路径？','同一用户、同一张图、同一搜索词 red square。暂停实验实例的智能搜索队列，取得上传回执后搜索，再用上传返回的 ID 添加到另一相册作对照。恢复队列并读到搜索向量后，再次搜索并选取目标 ID。','三轮中，队列暂停时均未命中，目标相册没有成员记录，直接用 ID 添加却都成功。恢复队列后三轮都命中，选中的图片都进入目标相册。','影响从搜索结果选择图片这一步。队列暂停是人为控制的条件，无法据此估计用户日常要等多久。实验走真实 API，未操作浏览器。'),
('petclinic','Petclinic','spring-petclinic/spring-petclinic-microservices','创建宠物、登记就诊并查看主人档案','如果宠物没建成，后续登记就诊会被拒绝吗？主人能在档案里看到它吗？','先建主人，再分别提交有效宠物资料或空名称。两组随后都登记一次就诊，并分别读取就诊服务和主人的聚合档案。失败分支使用实验预留的一个不存在的宠物编号。','建宠成功时就诊返回 201，主人档案能看到一次就诊。建宠返回 400 时，对不存在的宠物编号登记就诊仍返回 201，按编号能读回一条，主人档案里却没有这只宠物。','同一就诊写操作在两组都成功；差异出现在随后按主人查档。这个反例保留在状态表中。'),
('eshop','eShop','dotnet/eShop','订单库存校验、支付与发货','同一笔订单进入库存校验后，库存确认和库存拒绝会怎样影响后续支付与发货？','在真实 Order 领域对象上分别调用库存确认和库存拒绝，再按相同顺序调用支付、发货。另核对历史服务链的订单查询与数据库结果。','确认库存后，订单进入已支付，发货成功。库存拒绝后订单取消，再执行支付仍是取消，发货抛出领域异常。历史整链中另有模拟支付失败的订单，最终也被取消。','库存不足与模拟支付失败可通向相同终态，但分歧发生的位置不同。领域实验与服务整链分别取证。'),
('banking','Online Banking','briandenicola/online-banking-demo','两账户转账、回转及余额查询','第一笔转账完成或被拒绝后，B 还有没有钱向 A 转回 25？','两组起始余额都是 A=25、B=0。第一组从 A 向 B 转 25，另一组尝试 A 向自己转 25，接着都由 B 向 A 转 25。','第一组两笔转账均返回 201，第二组自转账和之后的回转均返回 400。两组最后余额同为 A=25、B=0。','第一步是否给 B 入账决定了回转能否成功。只看最终余额会漏掉两条业务路径的差异。'),
('aks-store','AKS Store','Azure-Samples/aks-store-demo','设置订单状态、查看工作列表并标为完成','服务收到常规状态或未定义值 99 后，订单还能不能继续流转？','在不同新订单上分别写入 0、1、99，查询工作列表，再写入完成状态 2。另对不存在的订单发送相同更新。','AKS_RESULT','HTTP 成功不足以确认目标订单存在。限于所测订单、列表和写状态接口。'),
('otel','OTel Astronomy Shop','open-telemetry/opentelemetry-demo','购物车数量如何进入结算账目','当购物车最后有 1、2 或 3 件同种商品时，结算路径和入账数量分别有什么差异？','用三个新用户分别加购 1、2、3 次，再用同一接口结算。按结算返回的订单 ID 回查 PostgreSQL 订单行和明细数量，并重读购物车。','三组各生成一笔已入账订单并清空购物车，明细数量分别是 1、2、3。原模型把 2 和 3 都写成 2+，这一抽象看不出账目差异。','差异传给了订单数据，主流程都能完成。历史上曾观察到错误响应后购物车数量从 2 变 3；本次没有将该旧请求与新订单串联，也没确定旧请求的因果归属。'),
('quarkus','Quarkus Super Heroes','quarkusio/quarkus-super-heroes','英雄与反派对战，结果计入队伍胜场','获胜阵营改变后，下游会换一条业务流程，还是在同一条统计流程更新不同队伍？','对调新创建角色的强弱设置。按战斗 ID 关联接口响应、MongoDB 记录、Kafka 事件，再核对统计服务推送的队伍胜场。','QUARKUS_RESULT','战斗日志的归属与计分可核对。不同强弱设置用于取得两类结果，不能用这四场估计胜率。'),
('onyx','Onyx','onyx-dot-app/onyx','项目文件解除关联与删除','同一文件仍被项目引用和已解除引用时，删除能否真正完成？','上传并确认索引完成。项目仍引用文件时请求删除，再解除项目关联，对同一文件重复删除，核对项目文件列表和数据库行。','第一次删除返回仍有关联，文件行保留。解除关联后再次删除，文件行最终消失。','业务阻断发生在关联检查。解除关联和删除是两个可区分的状态变化，本实验未把删除回执的时间当作后台完成时间。'),
('weknora','WeKnora','Tencent/WeKnora','从知识库找回文档中的随机编号','上一阶段留下了文档，或把它删掉，同一个检索请求还能不能拿到原来的业务事实？','每组创建新的知识库，上传含唯一编号的文件；解析完成后做向量检索，删除文件并确认数据库已不可见，用原检索词再次查询。','两组都在删除前找到了对应编号，删除后同一查询均未找回编号。早期独立实验还记录过解析服务故障及恢复后重新解析，可分别查阅。','证据定位到检索结果。没有把未命中继续推成“模型一定答不出来”。'),
('wrenai','WrenAI','Canner/WrenAI','按已支付订单汇总金额，把 SQL 保存到会话','一条 SQL 能执行但算错业务金额，系统仍允许保存吗？','采用旧实测中实际生成过的 SQL，仅移去筛选已支付订单的 WHERE 子句制作对照。通过同一预览和显式提供 SQL 的保存入口执行，两组都与独立数据库查询核对。','WREN_RESULT','错误 SQL 是实验输入，不计作模型自己生成的错误。这里检验显式提供 SQL 的保存入口，不能外推到所有生成任务入口。')]
translations={'observe':'回读状态','upload':'上传','duplicate_upload':'重复上传','link_album':'加入相册','unlink_album':'移出相册','trash':'移入回收站','restore':'恢复','search':'按内容检索','read_original':'读取原图','new_owner':'创建主人','add_pet':'新增宠物','invalid_pet':'提交无效宠物','invalid_owner':'提交无效主人','add_visit':'登记就诊','rename_pet':'修改宠物名称','read_visits':'读取就诊','aggregate':'读取主人档案','ask_sql':'生成 SQL','execute_sql':'执行 SQL','save_thread':'保存会话','retrieve':'知识检索','ask':'提问','delete_document':'删除文档','delete_file':'删除文件','unlink':'解除项目关联','a_to_b':'A 向 B 转账','b_to_a':'B 向 A 转账','self_transfer':'自转账','read_balances':'读余额','fight':'战斗','narrate':'生成战报','add_one':'加购一件','checkout':'结算','clear_cart':'清空购物车','submit_order':'提交订单','read_order':'查询订单','status_pending':'设为待处理','status_processing':'设为处理中','status_completed':'设为已完成','status_unknown':'写入状态 99','SetAwaitingValidationStatus':'进入库存校验','SetCancelledStatus':'取消','SetCancelledStatusWhenStockIsRejected':'库存拒绝后取消','SetPaidStatus':'登记付款','SetShippedStatus':'发货','SetStockConfirmedStatus':'确认库存','Read':'查询'}
folders={'immich':'immich-live-02','weknora':'weknora-live-01','eshop':'eshop-01','petclinic':'petclinic-01','wrenai':'wrenai-retry','aks-store':'aks-store-retry'}
def readlines(path): return [json.loads(i) for i in path.read_text().splitlines()]
def unique(x):return list(dict.fromkeys(x))
def evidence_for(key,dest):
    results=readlines(dest/'outcomes.jsonl') if (dest/'outcomes.jsonl').exists() else []
    extra={}
    if key=='aks-store':extra['list_outcomes']=readlines(dest/'list-outcomes.jsonl')
    if key=='quarkus':
        events=readlines(dest/'events.jsonl')
        extra['scores']=[{'fight':e['correlated_fight_id'],'event':e['event_id'],'scores':e['response']} for e in events if e['kind']=='websocket_read' and e['url'].endswith('/team')]
        extra['winners']=[{'fight':e['event']['id'],'event':e['event_id'],'team':e['event']['winnerTeam']} for e in events if e['kind']=='message_read']
    if key=='otel':
        events=readlines(dest/'events.jsonl')
        extra['order_items']=[{'event':e['event_id'],'query':e['query'],'quantity':int(e['rows'])} for e in events if 'sum(quantity)' in e.get('query','')]
    if key=='weknora':
        extra['parse_observations']=[]
        for e in readlines(dest/'events.jsonl'):
            resp=e.get('response')
            if isinstance(resp,dict) and isinstance(resp.get('data'),dict) and 'parse_status' in resp['data']:
                v=(resp['data']['id'],resp['data']['parse_status'])
                if v not in [tuple(x[:2]) for x in extra['parse_observations']]:extra['parse_observations'].append([*v,e['event_id']])
    return {'records':results,**extra}
def flow_rows(k,e):
    rounds=e['records']
    if k=='immich':
        return [(i+1,'队列暂停：搜索目标图','命中' if r['early'] else '未命中','目标相册成员 '+('有' if r['early_state']['album_linked'] else '无')) for i,r in enumerate(rounds)]+[(i+1,'仍暂停：按上传 ID 直接添加','独立对照相册','成员 '+('有' if r['direct_member'] else '无')) for i,r in enumerate(rounds)]+[(i+1,'恢复并观察到向量：重新搜索','命中' if r['late'] else '未命中','目标相册成员 '+('有' if r['after']['album_linked'] else '无')) for i,r in enumerate(rounds)]
    if k=='quarkus':
        scores={p['fight']:p['scores'] for p in e['scores']}
        return [(n+1,'战斗结束',{'heroes':'英雄胜','villains':'反派胜'}[r['team']],f"英雄 {scores[r['fight']]['heroWins']} 胜，反派 {scores[r['fight']]['villainWins']} 胜") for n,r in enumerate(e['winners'])]
    if k=='weknora':
        return [(i+1,stage,'用同一业务问题检索','找回编号' if r[field] else '未找回编号') for i,r in enumerate(rounds) for stage,field in [('解析完成','before'),('删除文档后','after')]]
    if k=='wrenai':
        return [(i+1,'保留筛选' if i==0 else '移除筛选','预览金额 '+r['total']+'；核对金额 '+r['truth'],'会话已保存' if r['persisted'] else '未核实保存') for i,r in enumerate(rounds)]
    if k=='aks-store':
        out=[(i+1,'设置状态 '+str(r['status']),'工作列表返回 null' if r['listed'] is None else ('工作列表有该订单' if r['listed'] else '列表中没有该订单'),'再写完成后为 '+str(r['final']['observed']['status'])) for i,r in enumerate(e['list_outcomes'])]
    else:out=[]
    for i,r in enumerate(rounds):
        for a,step in zip(r['actions'],r['outputs'],strict=True):
            value=step.get('observed',step.get('status'))
            if k=='eshop':
                result='抛出 '+step['exception'] if step['exception'] else '完成'
            else:
                result=str(step.get('http_status',step.get('status','已执行')))
            out.append((i+1+int(k=='aks-store')*len(e.get('list_outcomes',[])),translations[a],result,render_value(value)))
    return out

def build():
    intro="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>十套系统中，前一步的结果怎样影响后续业务</title><style>
    *{box-sizing:border-box}body{font:16px/1.72 system-ui,sans-serif;color:#20333b;max-width:940px;margin:auto;padding:32px 28px 80px}h1{font-size:clamp(25px,4vw,39px);line-height:1.28}h2{font-size:26px;margin:0}h3{font-size:17px;margin:15px 0 4px}section{padding:29px 0;border-top:2px solid #adc7c5;scroll-margin:12px}p{margin:.55em 0}a,summary{color:#145d63}table{border-collapse:collapse;width:100%;font-size:14px;margin:10px 0 18px}td,th{text-align:left;padding:7px 9px;border-bottom:1px solid #d5e2e1;vertical-align:top;overflow-wrap:anywhere}th{background:#eef4f3}details{margin:9px 0}summary{cursor:pointer}small{color:#506567}pre{font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f7f6;padding:10px}nav{display:flex;gap:8px 18px;flex-wrap:wrap;margin:22px 0} .scroll{overflow-x:auto} @media print{body{max-width:none;padding:0}section{break-before:page}details,nav{display:none}}</style><h1>十套系统中，前一步的结果怎样影响后续业务</h1><p>2026年11月19日 · 选定业务范围内的对照实验</p>
    <p>同一句“上传成功”，在 Immich 里足以让客户端拿到图片编号，却不足以让用户在搜索结果里选中它。本次针对十套系统各选一条业务，比较前一步的不同结果，继续执行后续操作，再读回业务数据。</p>
    <p>状态清单来自原来学到的 78 个节点和 305 条转移。每条转移均重新核对了一条学习记录和一条验证记录的输入、输出和起点。按各自模型实际记录的业务字段分组，共有 54 种不同的字段组合（各系统分别计数）。搜索向量生成、文件解析等操作内部的中间观测另列，未手工补入冻结模型。</p>"""
    sections=[]; rows=[]; evs={}
    prior=json.loads((root/'历史对照索引.json').read_text())
    for key,name,repo,biz,question,how,result,limits in cases:
        dest=(work/folders.get(key,key+'-live-batch')).resolve()
        evidence=evidence_for(key,dest)
        cleanup=json.loads((dest/'cleanup.json').read_text())
        if cleanup.get('errors') or cleanup.get('running_owned_containers') or cleanup.get('listening_ports_after_cleanup') or any(not p['closed'] for p in cleanup.get('ports',[])):raise ValueError(dest)
        files={f.name:{'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in dest.iterdir() if f.suffix in ['.jsonl','.json'] and f.name in ['queries.jsonl','events.jsonl','http.jsonl','raw.jsonl','list-outcomes.jsonl','outcomes.jsonl','cleanup.json','doc-source.json']}
        evs[key]={'source_files':files,**evidence}
        if result=='WREN_RESULT':
            result='两次预览均能执行，保留筛选条件时金额为 '+evidence['records'][0]['total']+'，移去筛选时变为 '+evidence['records'][1]['total']+'。两条 SQL 都写入了会话回复表。'
        if result=='QUARKUS_RESULT':
            teams=[e['team'] for e in evidence['winners']]
            last=evidence['scores'][-1]['scores']
            result=f"原实测22场均为英雄胜。本次四场产生两类结果。统计服务最终读到英雄 {last['heroWins']} 胜、反派 {last['villainWins']} 胜。各场都经 Kafka 送到同一统计服务，胜场加在实际获胜一方。"
        if result=='AKS_RESULT':
            items=evidence['list_outcomes']
            result='工作列表中，'+ '，'.join('状态 '+str(i['status'])+(' 接口返回 null' if i['listed'] is None else (' 返回了该订单' if i['listed'] else ' 返回的列表没有该订单')) for i in items)+'。三组之后均能写成 2。对不存在的订单写状态也返回 200，但未读到订单。'
        m=model[key];group=defaultdict(list)
        for s in m['states']:group[json.dumps(s['observation'],sort_keys=True)].append(s['id'])
        rows.append((name,biz,result))
        refs=[]
        for e in m['edges']:
            witness=e['witnesses']['validation']
            refs.append((e['from'],translations[e['input']],e['to'],str(witness['line'])+' / '+str(witness['step_index']+1)))
        indices=table(['业务字段的观测值','模型节点'],[(render_value(json.loads(v)),'、'.join(g)) for v,g in group.items()])
        evidence_text=json.dumps(evidence,indent=2,ensure_ascii=False)
        flow=table(['组 / 场','条件或操作','即时结果','后续结果或读回状态'],flow_rows(key,evidence))
        section=f'<section id="{key}"><h2>{name}</h2><a href="https://github.com/{repo}">{repo}</a><h3>{esc(biz)}</h3><p>{esc(question)}</p><p>{esc(how)}</p><p><strong>{esc(result)}</strong></p><p>{esc(limits)}</p><p><small>11 月 9 日的另一组实测 · {esc(prior[key]['statement'])}</small></p><details><summary>本次实测的业务路径</summary>{flow}</details><details><summary>冻结模型 · {len(m["states"])} 个节点，{len(group)} 种业务字段组合</summary>{indices}</details><details><summary>{len(refs)} 条转移及验证记录位置</summary>'+table(['起点','操作','终点','验证文件行 / 行内第几步'],refs)+'</details><details><summary>本次实验的操作与读回结果</summary><pre>'+esc(evidence_text)+'</pre></details></section>'
        sections.append(section)
    nav='<nav>'+''.join(f'<a href="#{r[0]}">{r[1]}</a>' for r in cases)+'</nav>'
    conclusion='<h3>这些差异与不确定性有什么关系</h3><p>需要先指定谁在判断、他当时看到什么。Immich 的客户端拿到上传回执时还不知道搜索能否命中。WrenAI 的用户只看到 SQL 执行成功，也无法据此断定金额正确。反过来，已经读到双方余额或明确的库存拒绝后，Banking 和 eShop 的后续分支在本实验条件下都有明确的业务规则。这些分支能验证影响如何传下去，仅凭两个分支本身还不能判定系统具有随机性。</p><p>对照使用了不同类型的条件，包括人为暂停队列、改变实验输入、返回不同业务结果。它们可用于确定影响范围，不能据此计算这些情况在实际使用中的发生概率。状态清单仅覆盖本报告列出的输入、对象和观测字段。</p>'
    (root/'实验读回与来源.json').write_text(json.dumps(evs,indent=2,ensure_ascii=False))
    (root/'报告.html').write_text(intro+nav+table(['系统','实际业务','后续影响'],rows)+conclusion+''.join(sections)+'<section><h2>复测记录</h2><p>Immich 首轮用相册详情的 assets 字段核查成员，这个返回体没有该字段。改为按相册 ID 和图片 ID 回读数据库后，用三个新用户重跑。AKS 的列表接口在部分状态返回 HTTP 200 和 JSON null，首轮按数组读取导致测试中断；复测保留了 null 与实际列表的区别。WrenAI 首次启动因下载官方文档索引时 TLS 连接中断而失败。复测使用此前归档且已核对 SHA-256 的同份官方索引，SQL 预览、保存和数据库回读使用原服务。</p></section></html>')
if __name__=='__main__':build()
