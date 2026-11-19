from pathlib import Path
from html import escape
import json
from makegraphs import out,raw,cases,action
from content import notes,papers,guards
M=json.loads((out/'状态与边.json').read_text())
local=json.loads((raw/'local-graphs.json').read_text())
case={v[0]:v for v in cases}
order=['immich','onyx','quarkus','weknora','wrenai','otel','aks-store','petclinic','eshop','banking']
perm='https://github.com/quarkusio/quarkus-super-heroes/blob/0d5a6a32dbfc387f52be407a8f5a515881c9cf00/rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java#L309-L347'
def graph(k,mode):
    return '<svg'+(out/'图源'/f'{k}-{mode}.svg').read_text().split('<svg',1)[1]
def link(url,caption):return f'<a href="{escape(url)}">{escape(caption)}</a>'
data={}
for k in order:
 m=M[k];
 for e in m['knownEdges']:
  for w in e['witnesses'].values():w['source']='/'.join(w['source'].split('/')[-2:])
 a={e['input']:action(k,e['input']) for e in m['knownEdges']}
 data[k]=dict(name=case[k][1],repo=case[k][2],notes=notes[k],guard=guards[k],old=k in ['eshop','banking','petclinic'],short=m['short'],states=m['knownStates'],edges=m['knownEdges'],actions=a,testEdges=m['probeEdges'],nodes=m['nodes'],probe=graph(k,'probe'),full=graph(k,'full'),local=local[k],extra=('<small>已核对运行包字节码。'+link(perm,'判定胜方的实现，第 309 至 347 行')+'</small>') if k=='quarkus' else '')
literature=''.join('<li>'+escape(reason)+' '+link(url,title)+'</li>' for title,url,reason in papers)
atlas=(raw/'atlas-template.html').read_text().replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).replace('@@PAPERS@@',literature)
(out/'十套系统状态图谱.html').write_text(atlas)
pages=[]
def p(s):return '<p>'+s+'</p>'
def fig(k,cap):
 return '<figure>'+graph(k,'probe')+'<figcaption>'+cap+'</figcaption></figure>'
def opening(i,t,kicker):
 return f'<section><div class="top">软件行为与不确定性　 /　十系统实测<span>2026.11.19　 ·　 {i} / 4</span></div><div class="rubric">{kicker}</div><h1>{t}</h1>'
def box(s):return '<aside>'+s+'</aside>'
def sub(t,s):return '<h3>'+t+'</h3>'+p(s)
def finish(s):pages.append(s+'</section>')
s=opening(1,'照片已经保存，为什么还搜不到？','从 Immich 的真实业务开始')
s+=p('在开源相册 '+link('https://github.com/immich-app/immich','immich-app/immich')+' 中，用户上传一张红色方块图，然后搜 red square，想把搜到的那张图放进相册。上传接口已经给了图片编号。用户此时最想知道的是，打开智能搜索，结果里有没有这张图。')
s+=sub('让后台照常处理，改变首次搜索的时刻','用 12 个新用户各上传一张图。每 3 张为一组，打乱立即搜索、等 0.25 秒、等 2 秒三种条件的顺序。逐次核对搜索返回的图片编号，尝试从命中结果选图，再按相册编号和图片编号查成员记录。')
s+='<table><tr><th>从上传回执到首查</th><th>首查命中</th><th>目标相册怎样得到这张图</th></tr><tr><td>立即发起</td><td>0 / 4</td><td>首查后均未添加。4 张重搜命中后均已添加。</td></tr><tr><td>等待 0.25 秒</td><td>4 / 4</td><td>均从首次搜索结果选中并加入。</td></tr><tr><td>等待 2 秒</td><td>4 / 4</td><td>均从首次搜索结果选中并加入。</td></tr></table>'
s+=fig('immich','每条边都对应实际请求或读回。“未选择”是实验客户端在搜索未命中时采取的操作。')
s+=sub('影响的是“从搜索结果里选图”这一步','上轮暂停后台队列时，即使搜索没找到图片，直接拿上传返回的编号添加也成功了 3 次。本轮队列正常运行，4 次搜索落空后再去查数据库，向量已经存在。事后读到的向量无法还原搜索执行那一瞬间的状态。')
s+=box('这里可以提出一个时序问题：对于刚收到上传回执的客户端，这张图何时能通过智能搜索找到？当前记录给出了两种实际结果及后续影响，仍缺少查询与索引在同一时刻的可见性证据。')
finish(s)
s=opening(2,'同样出现分叉，两套系统给出了不同解释','Onyx 的文件引用　 /　Quarkus 的战斗计分')
s+=sub('Onyx　当前项目看到的字段不够',link('https://github.com/onyx-dot-app/onyx','onyx-dot-app/onyx')+' 的文件可以关联多个项目。两个文件分别在两个项目中建立引用，先解除当前项目的关联。此时记录的三个字段都相同：文件存在、索引已完成、未关联当前项目。')
s+=fig('onyx','同一个删除接口。图中边上的条件来自另一项目的真实引用；终点已按文件 ID 回查数据库。')
s+=p('另一项目仍引用时，删除响应返回项目名，文件仍在；移除这条引用再删，文件才消失。为排除“第二次请求总会成功”的解释，另取 4 个新文件，各自只删一次，按“无、有、有、无”的顺序设置另一项目的引用。每次在删除前先读取另一项目的文件列表并写下预测。两次预测保留、两次预测消失，均与实际一致。')
s+=sub('Quarkus　参数固定仍有两种胜方',link('https://github.com/quarkusio/quarkus-super-heroes','quarkusio/quarkus-super-heroes')+' 的客户端连续发了 32 个内容相同的战斗请求。实际请求里的英雄和反派等级分别为 25 和 13，地点相同。英雄胜 30 场，反派胜 2 场。每场均按战斗编号核对了接口响应、MongoDB 和 Kafka，再核对两队的计分变化。')
s+=fig('quarkus','两类结果经过相同的事件和计分服务，变化传到获胜阵营的计数。')
s+=p('判定代码为双方抽取随机偏移，在部分条件下又随机选胜方。运行包字节码中也查到了对应调用。就这条业务而言，可以定位随机来源；每场实际抽到的数值未记录，32 场不足以估计其他参战条件下的胜率。 '+link(perm,'判定胜方的源码')+'。')
finish(s)
s=opening(3,'其余七套系统，各自多测了什么','项目、业务与后续读回')
rows=[
('weknora','检索文档中的唯一编号','3 份新文档，12 次检索。3 次首查都未命中，后续 9 次都命中。其中 2 次在检索前后均为处理中，7 次均为收尾中。等解析完成才测试，会漏掉更早已可检索的阶段。'),
('wrenai','按已支付订单汇总','原始数据上，正确 SQL 和固定取两条 ID 的对照都算出 200.75。加一笔已付 7.00，只有正确 SQL 变为 207.75。再加已取消订单，总额保持。错误 SQL 为实验输入。'),
('otel','购物车结算入账','6 个用户分别从 2、3、5 件开始。直接结算，订单行分别为 2、3、5 件。先清空再加 1 件，三单均为 1 件。原模型记录的 2+ 会遮掉直接结算后的件数差异。'),
('aks-store','查询待处理订单','将目标状态分别设为 1、99、2，单独查均返回 null。加入另一张待处理单后，三次都只返回新单。只查目标订单无法解释整个列表；目标是否入选始终一致。'),
('petclinic','登记就诊与读取主人档案','对不存在的宠物编号登记就诊也返回 201，按该编号可读回，主人档案却看不到。补测 144 条序列、1,032 步，冻结模型逐步预测全部吻合。'),
('eshop','库存确认、支付和发货','在真实 Order 领域对象上穷举三步输入并延长至支付发货。385 条序列、1,274 步符合预测。已确认库存的订单可付款发货，库存拒绝后的取消订单无法发货。'),
('banking','两账户转账和回转','A 向 B 转入 25 后，B 可转回；A 先自转被拒，B 便没有钱转回。最终余额相同。补测 8 条序列、36 步，逐步比较状态码、转账结果和余额，均符合预测。')]
s+='<table class="systems"><tr><th>仓库与业务</th><th>从服务、领域对象或数据库读到了什么</th></tr>'+''.join('<tr><td><b>'+label+'</b><small>'+link('https://github.com/'+case[k][2],case[k][2])+'</small></td><td>'+result+'</td></tr>' for k,label,result in rows)+'</table>'
s+=box('后三套合计 537 条序列、2,342 步。逐条比对原学习与验证文件，431 个完整输入串此前未出现。这里按整串去重，覆盖范围只包括指定业务和输入；一次发货或转账被拒，本身不足以说明存在随机性。')
finish(s)
s=opening(4,'状态图支持哪些判断？','从实验回到研究问题')
s+=p('十套系统共画出 78 个原模型节点和 305 条已取证转移。按每套系统记录的业务字段去重，共 54 种取值组合。两个节点字段相同，也可能来自不同操作历史。逐边有记录，仍不能推出任意拼接的长路径都能在真实系统里重现。图谱保留了每条边的学习与验证见证。')
s+=sub('怎样判断一条分叉值不值得作为不确定性研究','先把问题写成一句能检验的话。例如，“一个只看当前项目的调用方，能否在删除前知道文件将被保留？”固定观察者可见的信息和下一操作，去找能推翻预测的例子。再加入可疑的遗漏字段或改变一个条件，拿新的对象验证。最后继续走业务，看差异落在可执行的下一步、账目数值、统计归属，还是被后续操作消除了。')
s+=p('按这个标准，Onyx 提供了能通过补读字段缩小的信息缺口；Immich 和 WeKnora 提供了时序证据，但具体可见时刻仍待解释。Quarkus 有运行代码支持的伪随机来源。WrenAI 暴露的是评估者依据单一数据集判断 SQL 正误的局限。其余业务可用来检验方法会不会把普通分支也报成不确定性。')
s+='<h3>这些论文分别回答了什么</h3><div class="refs">'
for index in [0,1,2,3,4]:
 title,url,reason=papers[index];s+=p(link(url,title)+'<br>'+reason)
s+='</div>'
s+=box('最适合继续追的是 Immich 的首次可检索时刻。上轮有暂停队列和直接用 ID 的对照，本轮有正常运行记录。下一次应把同一图片的查询执行、索引提交和读快照对齐，再用新图片验证解释。')
finish(s)
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:16px/1.58 "PingFang SC",system-ui,sans-serif;color:#20353b}section{width:210mm;height:297mm;padding:14mm 17mm 12mm;page-break-after:always}section:last-child{page-break-after:auto}.top{color:#526761;font-size:11px;border-bottom:1px solid #93aca4;padding-bottom:7px}.top span{float:right}.rubric{margin-top:16px;font-size:12px;color:#406b5a;letter-spacing:.09em}h1{font-size:32px;line-height:1.32;letter-spacing:-.025em;margin:6px 0 12px}h3{font-size:18px;line-height:1.4;margin:14px 0 4px}p{margin:5px 0 9px}a{color:#195d58;text-decoration:underline;text-underline-offset:2px}table{border-collapse:collapse;width:100%;margin:10px 0;font-size:15px;line-height:1.6}td,th{padding:7px 8px;border-bottom:1px solid #d1ded7;vertical-align:top;text-align:left}th{background:#eaf1eb;color:#33584a}.systems td{padding:10px 8px}.systems td:first-child{width:29%}.systems small{display:block;font-size:12px;line-height:1.45;overflow-wrap:anywhere}.systems b{display:block;font-size:15px}.refs p{margin:6px 0;font-size:14.3px;line-height:1.55}.refs a{font-weight:650}aside{background:#edf4ee;border-left:3px solid #578274;margin:14px 0 0;padding:9px 12px;font-size:15px;line-height:1.6}figure{margin:10px 0;background:white;border:1px solid #d1dcd5;padding:6px 9px}figure svg{display:block;width:100%;height:auto;max-height:151px}figcaption{border-top:1px solid #ebede9;padding-top:5px;font-size:12.2px;color:#526763}"""
(raw/'print.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>状态转移怎样影响后续业务 · 十套系统实测</title><style>'+css+'</style>'+''.join(pages)+'</html>')
