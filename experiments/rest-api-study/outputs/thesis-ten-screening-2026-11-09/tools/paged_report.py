"""Offline, static report pagination. Evidence files stay untouched and links stay relative."""
from pathlib import Path
from html.parser import HTMLParser
import html,json,re,datetime
from zoneinfo import ZoneInfo

def esc(x):return html.escape(str(x),quote=True)

class Sections(HTMLParser):
 def __init__(self,text):
  super().__init__(convert_charrefs=False);self.text=text;self.offsets=[0];self.depth=0;self.rows=[];self.start=None
  for m in re.finditer('\n',text):self.offsets.append(m.end())
  self.feed(text)
 def absolute_position(self):
  line,col=self.getpos();return self.offsets[line-1]+col
 def handle_starttag(self,tag,attrs):
  if tag=='section':
   if self.depth==0:self.start=self.absolute_position();self.ident=dict(attrs).get('id')
   self.depth+=1
 def handle_endtag(self,tag):
  if tag=='section':
   self.depth-=1
   if self.depth==0:
    raw=self.text[self.start:self.absolute_position()+len('</section>')];heading=re.search(r'<h2[^>]*>(.*?)</h2>',raw,re.S)
    self.rows.append({'id':self.ident,'heading':html.unescape(re.sub('<[^>]+>','',heading[1])) if heading else '', 'html':raw})

CSS='''
:root{--ink:#20334d;--muted:#58677a;--paper:#fff;--ground:#e9eef4;--line:#d1dae5;--accent:#234f80;--note:#fff7e8;--note-line:#af7b30;color-scheme:light}
*{box-sizing:border-box}html{scroll-behavior:auto}body{margin:0;background:var(--ground);color:var(--ink);font:16px/1.8 "PingFang SC","Microsoft YaHei",system-ui,sans-serif}a{color:var(--accent);text-underline-offset:3px;overflow-wrap:anywhere}a:hover{text-decoration-thickness:2px}a:focus-visible,summary:focus-visible{outline:3px solid #9b6726;outline-offset:4px}
.skip{position:absolute;left:16px;top:-100px;z-index:20;background:white;padding:10px}.skip:focus{top:10px}
.layout{max-width:1460px;margin:auto;display:grid;grid-template-columns:230px minmax(0,1fr);gap:28px;padding:28px 28px 50px}.contents{position:sticky;top:24px;align-self:start;max-height:calc(100vh - 48px);overflow:auto;font-size:14px}.contents-title{margin:0 0 12px;font-weight:700;font-size:18px}.contents ol{list-style:none;padding:0;margin:0}.contents li{margin:2px 0}.contents a{display:flex;gap:10px;align-items:baseline;padding:8px 12px;text-decoration:none;border-left:3px solid transparent;color:var(--muted)}.contents a[aria-current=page]{background:#dce6f1;color:var(--ink);border-left-color:var(--accent);font-weight:650}.contents .num{min-width:22px;font-variant-numeric:tabular-nums}.contents .utility{display:block;margin-top:15px;border-top:1px solid var(--line);padding-top:12px}
.sheet{min-width:0;background:var(--paper);padding:34px 46px 26px;box-shadow:0 2px 10px #20334d0a;border:1px solid var(--line)}.folio{display:flex;justify-content:space-between;gap:14px;color:var(--muted);font-size:13px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:26px;font-variant-numeric:tabular-nums}.page-title{font-family:"Songti SC","Noto Serif CJK SC",serif;font-size:32px;line-height:1.4;font-weight:700;margin:0 0 18px}h1{font:700 32px/1.4 "Songti SC","Noto Serif CJK SC",serif;margin:0 0 20px}h2{font-size:24px;line-height:1.5;margin:0 0 16px}h3{font-size:19px;line-height:1.6;margin:30px 0 12px}h4{font-size:16px}p{margin:12px 0;max-width:76ch}li{margin:8px 0;max-width:76ch}section{padding:0 0 28px;margin:0 0 28px;border-bottom:1px solid var(--line)}section:last-child{border-bottom:0;margin-bottom:0}.eyebrow{font-size:13px;color:var(--muted);margin-top:0}.subtitle{font-size:19px;color:var(--muted);margin:-7px 0 20px}.note{background:var(--note);border-left:3px solid var(--note-line);padding:12px 16px}.reading-note{font-size:14px;color:var(--muted)}.guide{margin:22px 0 30px}.guide ol{padding-left:1.5em}.section-links{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px;margin:18px 0 24px;padding:12px 0;border-block:1px solid var(--line)}
.table{overflow-x:auto;margin:16px 0}table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.7}td,th{padding:11px 13px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left;overflow-wrap:anywhere}th{background:#edf2f8;font-weight:650}td{min-width:90px}code{font-size:.9em;overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f5f8;padding:15px;font:12px/1.65 ui-monospace,monospace;max-height:420px;overflow:auto;border:1px solid #e1e7ee}details{border-top:1px solid var(--line);padding:12px 0;margin:8px 0}summary{cursor:pointer;font-weight:600;overflow-wrap:anywhere}details[open]>summary{margin-bottom:16px}.case{margin:8px 0}.archive{background:#f7f9fb;padding:14px 18px}.guide-sources{font-size:13px;color:var(--muted)}iframe{display:block;width:100%;height:520px;border:1px solid var(--line);background:white}
.pager{display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:center;border-top:1px solid var(--line);margin-top:30px;padding-top:22px;font-size:14px}.pager .next{text-align:right}.pager .page-count{color:var(--muted);font-variant-numeric:tabular-nums}.pager .unavailable{color:#7d8998}.page-numbers{display:flex;flex-wrap:wrap;gap:7px;justify-content:center;margin:22px 0 10px}.page-numbers a{padding:4px 10px;border:1px solid var(--line);text-decoration:none;font-size:13px}.page-numbers a[aria-current=page]{background:var(--accent);color:white;border-color:var(--accent)}footer{font-size:12px;color:var(--muted);margin-top:22px}.print-chapter{margin-bottom:50px}.print-chapter+.print-chapter{border-top:3px solid var(--line);padding-top:30px}
@media(max-width:1050px){.layout{gap:18px;padding:18px;grid-template-columns:195px minmax(0,1fr)}.sheet{padding:28px}.contents a{padding:7px 6px}.contents{font-size:13px}}
@media(max-width:760px){.layout{display:block;padding:10px}.contents{position:static;max-height:none;margin:10px 6px 20px}.contents ol{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.contents a{height:100%}.sheet{padding:24px 18px}h1,.page-title{font-size:27px}h2{font-size:23px}.folio{flex-wrap:wrap}.pager{grid-template-columns:1fr 1fr}.pager .page-count{grid-column:1/-1;grid-row:1;text-align:center}.pager .next{grid-column:2}td,th{padding:9px;min-width:105px}iframe{height:420px}}
@media print{@page{size:A4;margin:18mm 15mm}body{background:white;font-size:10.5pt;color:#111}.layout{display:block;padding:0}.contents,.pager,.page-numbers,.skip,.section-links,.screen-only{display:none}.sheet{border:0;box-shadow:none;padding:0}.folio{font-size:9pt}.print-chapter{break-before:page;margin:0;padding:0}.print-chapter:first-child{break-before:auto}.print-chapter+.print-chapter{border:0;padding:0}h1,.page-title{font-size:23pt}h2{font-size:18pt}h3{font-size:13pt;break-after:avoid}table{font-size:9pt}tr{break-inside:avoid}.table{overflow:visible}pre{max-height:none;font-size:8pt}section{break-inside:auto}p,li{orphans:3;widows:3}a{color:#111}iframe{height:95mm}.print-chapter .folio{margin-top:0}}
'''

def render_guide(sid,g,h,table,link):
 out=['<div class="guide" data-guide="'+esc(sid)+'"><p class="subtitle">'+esc(g['subtitle'])+'</p>', '<nav class="section-links" aria-label="本页内容">'+''.join('<a href="#'+esc(sid+'-'+anchor)+'">'+label+'</a>' for anchor,label in [('purpose','业务用途'),('implementation','实现方式'),('tested','实测结论'),('behavior','行为模型')])+'</nav>', '<h3 id="'+esc(sid+'-purpose')+'">这个仓库做什么</h3>']
 out.extend('<p>'+esc(t)+'</p>' for t in g['purpose'])
 out.append('<h3 id="'+esc(sid+'-implementation')+'">业务怎样完成</h3><ol>'+''.join('<li>'+esc(t)+'</li>' for t in g['steps'])+'</ol>')
 out.append(table(['组件','负责的工作','状态与依赖'],[[esc(v) for v in row] for row in g['components']]))
 out.append('<h3 id="'+esc(sid+'-tested')+'">本轮测到了哪里</h3><p>'+esc(g['tested'])+'</p><h3>用于论文实验的理由</h3><p>'+esc(g['research'])+'</p>')
 out.append('<details class="guide-sources"><summary>介绍依据：固定源码与原始说明</summary><p>实现方式来自以下本地固定版本。实际通过项见本页测试记录；这段职责说明不增加 behavior 模型中的执行分支。</p><ul>'+''.join('<li>'+link(x['local_path'],x['file'])+'</li>' for x in g['source_evidence'])+'</ul></details></div>')
 return ''.join(out)

def write_pages(O,blocks,selected):
 text=''.join(blocks);sections=Sections(text).rows;byid={s['id']:s for s in sections if s['id']};bytitle={s['heading']:s for s in sections}
 header=re.search(r'<header>.*?</header>',text,re.S)[0]
 intro=header+''.join(bytitle[t]['html'] for t in ['本轮完成情况','选择依据','原十套中移出的四套'])
 stats=''.join(bytitle[t]['html'] for t in ['固定源码统计','本轮取得的运行契约'])
 pages=[{'file':'report.html','title':'报告概览与样本取舍','short':'概览与取舍','body':intro,'system':None},{'file':'report-statistics.html','title':'代码、接口与运行契约统计','short':'规模与接口统计','body':stats,'system':None}]
 for s in selected:pages.append({'file':'report-'+s['system']+'.html','title':s['name'],'short':{'quarkus':'Quarkus Super Heroes','banking':'Online Banking','otel':'Astronomy Shop','aks-store':'AKS Store','wrenai':'WrenAI'}.get(s['system'],s['name']),'body':byid[s['system']]['html'],'system':s['system']})
 overview=json.loads((O/'evidence/final-overview.json').read_text())
 findings='<section><h2>实际问题与证据边界</h2><ol>'+''.join('<li>'+esc(x)+'</li>' for x in overview['findings'])+'</ol><p>缺陷是否修复、哪次重测通过，以各系统页面的具体记录为准。源码分析、执行失败和正常通过分别保留。</p></section>'
 findings+=''.join(s['html'] for s in sections if s['heading'] in ['尚未完成的验收','本轮定位的运行阻碍：数据库迁移与时钟回拨'])
 pages += [{'file':'report-findings.html','title':'实际问题与未验收部分','short':'问题与未验收部分','body':findings,'system':None},{'file':'report-reproduce.html','title':'环境清理、证据与复现','short':'清理与复现','body':bytitle['环境与复现']['html'],'system':None}]
 total=len(pages);stamp=datetime.datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M CST')
 assets=O/'assets';assets.mkdir(exist_ok=True);(assets/'report.css').write_text(CSS)
 def shell(body,title,nav,folio,pager='',numbers=''):
  return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'｜微服务与 AI 行为实测报告</title><link rel="stylesheet" href="assets/report.css"></head><body><a class="skip" href="#main">跳到正文</a><div class="layout">'+nav+'<main id="main" class="sheet">'+folio+body+pager+numbers+'<footer>实测截至 2026-11-09。排版更新：'+stamp+'。结论仅适用于记录中的版本和场景。</footer></main></div></body></html>'
 manifest=[]
 for i,p in enumerate(pages):
  body=p['body']
  if p['system']:body=body.replace('<h2>','<h1 class="page-title">',1).replace('</h2>','</h1>',1)
  elif i:body='<h1 class="page-title">'+esc(p['title'])+'</h1>'+body
  for s in selected:body=body.replace('href="#'+s['system']+'"','href="report-'+s['system']+'.html"')
  nav='<nav class="contents" aria-label="报告目录"><p class="contents-title">报告目录</p><ol>'+''.join('<li><a href="'+q['file']+'"'+(' aria-current="page"' if n==i else '')+'><span class="num">'+str(n+1)+'</span><span>'+esc(q['short'])+'</span></a></li>' for n,q in enumerate(pages))+'</ol><a class="utility" href="report-print.html">连续阅读 / 打印版</a></nav>'
  folio='<div class="folio"><span>微服务与 AI 行为实测</span><span>第 '+str(i+1)+' / '+str(total)+' 页</span></div>'
  pager='<nav class="pager" aria-label="翻页">'+('<a rel="prev" href="'+pages[i-1]['file']+'">上一页：'+esc(pages[i-1]['short'])+'</a>' if i else '<span class="unavailable">已到首页</span>')+'<span class="page-count">'+str(i+1)+' / '+str(total)+'</span>'+('<a class="next" rel="next" href="'+pages[i+1]['file']+'">下一页：'+esc(pages[i+1]['short'])+'</a>' if i+1<total else '<a class="next" href="report.html">返回首页</a>')+'</nav>'
  numbers='<nav class="page-numbers" aria-label="按页码跳转">'+''.join('<a href="'+q['file']+'" aria-label="第 '+str(n+1)+' 页：'+esc(q['short'])+'"'+(' aria-current="page"' if n==i else '')+'>'+str(n+1)+'</a>' for n,q in enumerate(pages))+'</nav>'
  (O/p['file']).write_text(shell(body,p['title'],nav,folio,pager,numbers))
  manifest.append({k:p[k] for k in ['file','title','system']}|{'number':i+1,'previous':pages[i-1]['file'] if i else None,'next':pages[i+1]['file'] if i+1<total else None})
 continuous=''.join('<article class="print-chapter"><div class="folio"><span>'+esc(p['short'])+'</span><span>章节 '+str(i+1)+' / '+str(total)+'</span></div>'+p['body']+'</article>' for i,p in enumerate(pages))
 (O/'report-print.html').write_text(shell(continuous,'连续阅读与打印','<nav class="contents screen-only" aria-label="阅读方式"><p class="contents-title">连续阅读版</p><p>浏览器内可全文查找。打印时按章节分页，长表格会继续排到下一张纸。</p><a href="report.html">返回分页报告</a></nav>',''))
 (O/'evidence/report-pages.json').write_text(json.dumps({'page_count':total,'pages':manifest,'continuous':'report-print.html','pagination':'separate offline HTML documents; no JavaScript or network required','layout_update':stamp},ensure_ascii=False,indent=2))
 return total
