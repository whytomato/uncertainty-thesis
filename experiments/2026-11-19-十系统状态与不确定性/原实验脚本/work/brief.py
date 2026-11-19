from pathlib import Path
from html.parser import HTMLParser
from html import escape
import render_cases as full

class Overview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active=False
        self.done=False
        self.rows=[]
        self.cells=[]
        self.buf=None
    def handle_starttag(self,tag,attrs):
        if tag=='table' and not self.done:self.active=True
        if not self.active:return
        if tag=='tr':self.cells=[]
        if tag=='td':self.buf=''
    def handle_data(self,data):
        if self.buf is not None:self.buf+=data
    def handle_endtag(self,tag):
        if not self.active:return
        if tag=='td':
            self.cells.append(self.buf)
            self.buf=None
        if tag=='tr' and self.cells:self.rows.append(self.cells)
        if tag=='table':
            self.active=False
            self.done=True
def make():
    data=Overview();data.feed((full.root/'报告.html').read_text())
    by_name={r[0]:r[2] for r in data.rows}
    assert len(by_name)==10
    css="""<meta charset=utf-8><title>十套系统的业务流转对照实验</title><style>@page{size:A4;margin:15mm 17mm}*{box-sizing:border-box}body{margin:0;font:11.2pt/1.65 'PingFang SC',sans-serif;color:#20333b}section+section{break-before:page}.bar{font-size:9pt;letter-spacing:1px;color:#445e64;display:flex;justify-content:space-between;border-bottom:2px solid #29706a;padding-bottom:6px}h1{font-size:23pt;margin:16px 0 10px}h2{font-size:17pt;margin:16px 0 12px}h3{font-size:13pt;margin:12px 0 3px}p{margin:4px 0 8px}small{font-size:9pt;color:#425c62}table{border-collapse:collapse;width:100%;font-size:10.5pt;margin:7px 0 14px}th,td{text-align:left;padding:7px;border-bottom:1px solid #bdcfcf;vertical-align:top}th{background:#eaf1f0}.case{break-inside:avoid}strong{color:#154e4e}</style>"""
    def top(n):return '<section><div class=bar><span>软件系统行为与不确定性研究 · 实验简报</span><span>2026.11.19　'+str(n)+' / 3</span></div>'
    p1=top(1)+'''<h1>十套系统的业务流转对照实验</h1><p>前一步有不同结果，下一步还能不能做？即使走到同一个终点，留下的数据会不会不同？本次在十套系统中各选一条业务做对照，记录操作结果，再从后续接口、事件或数据库核对影响。</p>
<h2>Immich：搜不到刚上传的图片，还能加入相册吗？</h2><small>仓库　immich-app/immich · 业务　按画面内容搜图并整理相册</small>
<p>每轮用一个新用户上传红色方块图，记录上传接口返回的图片 ID。客户端已经知道图片保存成功，但还不知道用 <b>red square</b> 搜索时能否找到它。实验在专用实例上暂停、恢复智能搜索队列，分别检查搜索入口与直接使用图片 ID 的入口。</p>'''+full.table(['条件与入口','用户接下来的操作','相册成员读回'],[
        ('搜索向量尚未生成，按内容搜图','三轮均未命中，无目标可选','三轮均未加入目标相册'),
        ('同一阶段，使用上传返回的 ID','直接把同一张图加入另一个相册','三轮均确认加入'),
        ('队列恢复，读到向量后再次搜索','三轮均命中，从结果中选取目标 ID','三轮均确认加入目标相册')])+'''<p><strong>影响出现在选图这一步。</strong>用户从搜索入口走不下去时，图片本身已经具备加入相册的条件。实验没有计量自然负载下的延迟，也没有估算未命中的发生概率。</p>
<h2>状态清单怎样读</h2><p>原十套冻结模型共有 78 个状态节点、305 条转移。本轮逐条重放学习与验证见证，再按已记录的业务字段归并展示，共 54 种字段组合。比如 Immich 的 11 个节点对应 5 种字段组合。上传成功但向量尚未生成的观测出现在上传操作内部，不能从旧模型的节点数里直接读出。</p><p>网页版附每个系统的状态清单、全部已知转移和本次读回结果。未观测的操作组合仍然留空。</p></section>'''
    groups=[(2,'后续操作还能不能完成？',['petclinic','eshop','banking','onyx','aks-store']),(3,'结果怎样传到检索、统计和账目？',['weknora','quarkus','otel','wrenai'])]
    for page,title,keys in groups:
        p1+=top(page)+'<h2>'+title+'</h2>'
        for key in keys:
            _,name,repo,biz,question,how,result,limits=next(c for c in full.cases if c[0]==key)
            p1+=f'<div class=case><h3>{name} · {biz}</h3><small>{repo}</small><p>{escape(question)} {escape(by_name[name])}</p></div>'
        if page==3:p1+='<h3>哪些结论可以写进模型</h3><p>Immich 的搜索结果影响后续选图，Quarkus 的胜负影响统计对象，OTel 的购物车数量影响订单明细。三者影响的位置不同。库存拒绝后的取消、自转账被拒后的余额等有明确业务条件；要把它们作为不确定性研究对象，还应指明观察者何时缺少哪条判断依据。</p><small>eShop 本轮重跑原领域方法，服务整链结果来自既有记录。WrenAI 错误 SQL 为实验对照输入，启动时使用已归档的官方文档索引。三套系统的首次测试中断及修正见网页版末尾。</small>'
        p1+='</section>'
    Path('work/brief.html').write_text(css+p1)
if __name__=='__main__':make()
