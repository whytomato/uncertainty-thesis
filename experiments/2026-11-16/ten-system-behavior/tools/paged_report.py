"""Build independent Chinese reading pages from evidence and maintained prose."""
import html,json,re,hashlib,os
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def esc(s):return html.escape(str(s))
def para(s):return '<p>'+esc(s)+'</p>'
def sections(items):return ''.join('<section><h2>'+esc(title)+'</h2>'+para(text)+'</section>' for title,text in items)
def research_sections(plan):
 body='<div class="note">'+para(plan['status'])+'</div><nav class="research-contents" aria-label="本章目录"><ol>'
 body+=''.join('<li>'+link('#'+s['id'],s['title'])+'</li>' for s in plan['sections'])+'</ol></nav>'
 for s in plan['sections']:
  body+='<section id="'+esc(s['id'])+'"><h2>'+esc(s['title'])+'</h2>'+''.join(map(para,s['paragraphs']))
  if 'table' in s:
   table=s['table'];body+='<div class="table"><table><thead><tr>'+''.join('<th scope="col">'+esc(c)+'</th>' for c in table['headers'])+'</tr></thead><tbody>'
   for row in table['rows']:body+='<tr>'+''.join('<td>'+esc(c)+'</td>' for c in row)+'</tr>'
   body+='</tbody></table></div>'
  if s.get('sources'):body+='<p class="source-links">依据与延伸阅读：'+' · '.join(link(x['url'],x['label']) for x in s['sources'])+'</p>'
  body+='</section>'
 return body
def link(path,label,**attrs):return '<a href="'+esc(path)+'"'+''.join(' '+k+'="'+esc(v)+'"' for k,v in attrs.items())+'>'+esc(label)+'</a>'
def counts(systems):
 prior=sum(s['current_validation']['validation_sequences'] for s in systems);steps=sum(s['current_validation']['validation_steps'] for s in systems)
 extra=sum(s.get('supplemental_conformance',{}).get('sequences',0) for s in systems);extra_steps=sum(s.get('supplemental_conformance',{}).get('steps',0) for s in systems)
 novel=sum(s['business_novel_validation']['business_novel_sequences'] if 'business_novel_validation' in s else s['current_validation']['validation_sequences'] for s in systems)
 return {'prior_sequences':prior,'prior_steps':steps,'supplemental_sequences':extra,'supplemental_steps':extra_steps,'total_sequences':prior+extra,'total_steps':steps+extra_steps,'business_novel_sequences':novel,'states':sum(s['current_validation']['states'] for s in systems),'transitions':sum(s['current_validation']['transitions'] for s in systems),'covered_transitions':sum(s['verified_coverage'] for s in systems)}
def rooted(body,prefix):
 def replace(m):
  url=m.group(2)
  return m.group(1)+'="'+(url if re.match(r'^(?:https?:|data:|#)',url) else prefix+url)+'"'
 return re.sub(r'(href|src)="([^"]+)"',replace,body)
def figure(path,title,opened=False):
 return '<details class="figure"'+(' open' if opened else '')+'><summary>'+esc(title)+'</summary>'+link(path,'单独打开大图')+'<div class="diagram"><img loading="eager" src="'+path+'" alt="'+esc(title)+'"></div></details>'
def reading_print_body(body):
 # Keep the explanatory report and whole activity, rather than expanding every
 # raw-data and per-operation appendix into the reader's printout.
 class ReadingOnly(HTMLParser):
  def __init__(self):super().__init__(convert_charrefs=False);self.output=[];self.skipped=0
  def handle_starttag(self,tag,attrs):
   classes=set(dict(attrs).get('class','').split())
   if self.skipped:
    if tag=='details':self.skipped+=1
   elif tag=='details' and classes&{'evidence','supporting-models','activity-catalog'}:self.skipped=1
   else:self.output.append(self.get_starttag_text())
  def handle_endtag(self,tag):
   if self.skipped:
    if tag=='details':self.skipped-=1
   else:self.output.append('</'+tag+'>')
  def handle_data(self,data):
   if not self.skipped:self.output.append(data)
  def handle_entityref(self,name):
   if not self.skipped:self.output.append('&'+name+';')
  def handle_charref(self,name):
   if not self.skipped:self.output.append('&#'+name+';')
 reader=ReadingOnly();reader.feed(body)
 if reader.skipped:raise ValueError('Unclosed technical appendix')
 return ''.join(reader.output)
def main():
 from publish import NAMES,SCOPES
 systems=json.loads((ROOT/'inventory.json').read_text())['systems'];guide=json.loads((ROOT/'content/guide.json').read_text());sg=json.loads((ROOT/'content/system-guides.json').read_text());wg=json.loads((ROOT/'content/workflow-guides.json').read_text());wa={s['system']:s for s in json.loads((ROOT/'evidence/workflow-audit.json').read_text())['systems']};c=counts(systems);pages=[]
 def add(slug,title,body,system=None):pages.append({'slug':slug,'title':title,'body':body,'system':system})
 intro=''.join(map(para,guide['intro']))
 intro+='<div class="facts"><div><b>10</b><span>选取的业务系统</span></div><div><b>'+str(c['total_sequences'])+'</b><span>已执行并核对结果的操作序列</span></div><div><b>3</b><span>整体活动图、状态机与序列图</span></div></div>'
 intro+='<section id="contents"><h2>目录</h2>{{CONTENTS}}</section>'
 add('overview','十个系统的业务行为建模',intro)
 add('method','模型是怎样得到的',sections(guide['method'])+para('操作和数据范围由实验设计确定。在这个范围内，脚本自动执行操作、采集结果、学习模型并检查预测是否一致。一次操作将前置状态与执行后的结果联系起来，这种关系称为状态转移。'))
 add('reading','用 Immich 读懂三种图',sections(guide['reading'])+figure('systems/immich/diagrams/state-machine.svg','Immich：照片状态与操作关系',True)+para('图中的返回箭头表示操作后可以回到原来的模型状态。完整转移表还列出了查询等不改变业务数据的操作。')+link('systems/immich/report.html','查看完整转移表与三类图'))
 table='<div class="table"><table><thead><tr><th>系统</th><th>主要验证</th><th>新操作组合</th><th>额外查询检查</th><th>已验证转移</th></tr></thead><tbody>'
 for s in systems:
  key=s['system'];r=s['current_validation'];n=s['business_novel_validation']['business_novel_sequences'] if 'business_novel_validation' in s else r['validation_sequences'];extra=s.get('supplemental_conformance')
  table+='<tr><td>'+NAMES[key]+'</td><td>'+str(r['validation_sequences'])+' 条 / '+str(r['validation_steps'])+' 步</td><td>'+str(n)+' 条</td><td>'+((str(extra['sequences'])+' 条 / '+str(extra['steps'])+' 步') if extra else '无')+'</td><td>'+str(s['verified_coverage'])+' / '+str(r['transitions'])+'</td></tr>'
 table+='</tbody></table></div>'
 result=para(f"十个系统共执行 {c['total_sequences']} 组操作序列、{c['total_steps']:,} 步，并逐步核对模型预测与真实结果。一组序列包含按顺序执行的多个操作，例如上传照片、加入相册、移入回收站、查询状态。")
 result+=para(f"其中 {c['business_novel_sequences']} 组在去掉查询操作后，操作顺序仍不同于训练数据和此前测试。其余测试用于检查已有操作及其结果能否重复得到。两类测试共同覆盖模型中的 {c['covered_transitions']}/{c['transitions']} 条已知转移。")+table
 result+=para('这些结果只适用于模型已表示的操作和数据范围。更多对象、不同数据、并发请求或其他运行环境仍可能产生不同结果。eShop 的四条服务链另有验证记录，没有计入订单领域模型的序列数量。')
 result+='<h2>复杂流程还缺哪些证据</h2>'+para('已有实验能支持各系统选定业务的操作与结果关系。下一步主要补两类证据：业务操作之间尚未验证的组合，以及被“等待完成”省略的后台处理过程。每个系统的具体缺口见下表。')
 result+='<div class="table"><table><tr><th>系统</th><th>主要流程缺口</th></tr>'
 for s in systems:result+='<tr><td>'+esc(NAMES[s['system']])+'</td><td>'+esc(wg[s['system']]['missing'][0])+'</td></tr>'
 result+='</table></div><details class="evidence"><summary>展开两步业务组合的覆盖统计</summary>'+para('转移覆盖只能说明单条关系测过，不能说明所有流程组合都测过。这里继续检查连续两个业务操作：去掉查询步骤，保留两次操作前的模型状态。分母是已有模型允许的组合，分子是在冻结后验证记录中实际出现过的组合。它不增加新业务序列数量，也不证明更长路径全部正确。')
 result+='<div class="table"><table><tr><th>系统</th><th>两步业务组合验证</th><th>模型未定义的状态／操作组合</th><th>尚缺的流程证据</th></tr>'
 for s in systems:
  key=s['system'];audit=wa[key];pair=audit['business_pair_coverage']
  result+='<tr><td>'+esc(NAMES[key])+'</td><td>'+str(pair['validation'])+' / '+str(pair['possible_in_model'])+'</td><td>'+str(len(audit['undefined_state_input_pairs']))+'</td><td>'+esc(wg[key]['missing'][0])+'</td></tr>'
 result+='</table></div>'+para('未定义组合表示证据不足，不能推断服务允许或禁止该操作。没有空白组合也不等于系统完整：对象、金额、权限和后台阶段仍可能不在输入范围内。当前采用已有实测，未为这版报告重新启动服务。')+link('evidence/workflow-audit.json','查看逐系统缺口、未覆盖组合和证据摘要')+'</details>'
 result+='<details class="evidence"><summary>计数规则与查询检查记录</summary>'+para(f"主要验证包含 {c['prior_sequences']} 条输入序列、{c['prior_steps']:,} 步。Immich 另外执行 {c['supplemental_sequences']} 组、{c['supplemental_steps']} 步查询检查：照片加入相册后查询一次，移入回收站后再查询一次。它们按已有模型核对结果，没有用于重新学习。")
 result+=para('仅在旧操作序列中增加查询，不算新的业务操作组合。新组合的判定会去掉读取操作，再与训练数据和先前测试比较；具体记录保留文件名和行号。')+link('evidence/business-novelty.json','查看逐条计数依据')+' · '+link('inventory.json','查看各系统验证记录')+'</details>'
 add('results','测试范围与验证结果',result)
 for s in systems:
  key=s['system'];g=sg[key];r=s['current_validation'];scope=SCOPES[key];w=wg[key];audit=wa[key];pair=audit['business_pair_coverage'];wf='systems/'+key+'/workflow/'
  body='<h2>系统功能与业务起点</h2>'+para(w['functions'])+para(w['precondition'])+'<h2>这条业务怎样运行</h2>'+para(w['walkthrough'])
  body+='<section class="whole-workflow"><h2>业务整体活动图</h2>'+para('图中的选择由业务请求和当前状态共同决定。完成操作后，后继状态决定下一步有哪些已验证关系。回路表示可以继续处理业务，不规定测试中出现过的重复次数。')
  body+=figure(wf+('activity-expanded.svg' if audit['business_view_transitions']<=12 else 'activity-overview.svg'),'整体活动图：分支、循环与操作连接',True)
  body+='<p>'+link(wf+'viewer.html','放大查看完整业务图')+' · '+link(wf+'activity.uml','下载 UML 源模型')+'</p>'+para('图从已有模型自动生成。只用于核对状态的查询已从业务图中省略，原始记录仍保留。分支和回路表示可继续执行的业务关系，不是规定某次测试的操作顺序。')+'</section>'
  body+='<h2>实测发现与证据范围</h2>'+para(g['meaning'])+para(w['reused'])
  body+=''.join(para(x) for x in w['missing'])+'<p>'+link(wf+'audit.json','逐条核查流程证据与未验证组合')+'</p>'
  body+='<h2>与不确定性的关系</h2>'+para(w['uncertainty'])+'<h2>后续任务与验收</h2>'+para(w['plan'])
  body+='<p>'+link('pages/15-next.html#research-cases','查看十个系统的研究分工与后续验收安排')+'</p>'
  body+='<details class="supporting-models"><summary>查看状态机、操作细节和实际交互</summary>'
  body+='<h2>业务状态机</h2>'+para('状态框描述操作前后的业务情况，箭头标明执行的操作。模型只包含已经学习并验证的关系。')
  folder='../eshop-uml-behavior/diagrams/' if key=='eshop' else 'systems/'+key+'/diagrams/'
  body+=figure(folder+('order-state-machine' if key=='eshop' else 'state-machine')+'.svg','状态机：状态与操作关系',True)
  proof=json.loads((ROOT/'systems'/key/'activity-evidence.json').read_text())
  body+='<details class="activity-catalog"><summary>展开各操作的条件与结果</summary><h2>单次业务操作的活动图</h2>'+para('这些分图用于解释总图中的操作框，列出前置状态、实际结果和后继状态。它们是整体活动图的细节，不能单独代表复杂业务流程。')
  body+=para(f"模型包含 {len({e['input'] for e in proof['transitions']})} 项操作（含查询）、{proof['transition_count']} 条状态转移。每条转移均有训练时和模型冻结后验证时的实际执行记录。")+link('systems/'+key+'/activity-evidence.json','查看操作、结果与原始记录的逐条对应关系')
  activities=[a for a in proof['activities'] if a['action']!='observe']
  for i,a in enumerate(activities):body+=figure(os.path.relpath(a['svg'],ROOT),'活动图：'+a['label'],i==0)
  body+='</details><h2>实际交互</h2>'
  seq='systems/eshop/diagrams/live-sequence.svg' if key=='eshop' else folder+('message-sequence.svg' if key=='quarkus' else 'trace-sequence.svg' if key=='otel' else 'sequence.svg')
  body+=figure(seq,'序列图：请求、消息与结果')+link(s['artifact'],'查看详细模型、图源和完整转移表')
  body+='</details>'
  body+='<details class="evidence"><summary>实验设置、统计口径与原始证据</summary>'+para(scope[1])+para(scope[2])
  body+=para(g['how'])+para(g['limits'])+para(f"原模型的 {audit['transitions']} 条转移经过只读查询投影与行为等价化简，形成 {audit['business_view_states']} 个业务上下文、{audit['business_view_transitions']} 条业务转移。b 开头的编号属于派生视图，不是人工命名的内部状态。")+para(f"连续两步业务组合的独立验证覆盖为 {pair['validation']}/{pair['possible_in_model']}。原模型还有 {len(audit['undefined_state_input_pairs'])} 个未定义的状态／操作组合；未定义不表示服务一定拒绝。")
  body+=para(f"模型含 {r['states']} 个状态、{r['transitions']} 条转移。主要验证执行 {r['validation_sequences']} 条输入序列、{r['validation_steps']:,} 步；包含额外查询检查的验证记录覆盖 {s['verified_coverage']}/{r['transitions']} 条转移。")
  if 'business_novel_validation' in s:
   n=s['business_novel_validation'];body+=para(f"新操作组合为 {n['business_novel_sequences']} 条，单独覆盖 {n['business_novel_covered_transitions']}/{n['all_model_transitions']} 条转移。其他输入保留为一致性检查，未计入新组合数量。")
  if 'supplemental_conformance' in s:
   sup=s['supplemental_conformance'];body+=para(f"Immich 的额外查询检查为 {sup['sequences']} 组、{sup['steps']} 步。照片位于相册中和照片已进入回收站时，查询结果均与原模型一致；模型编号分别为 s4 和 s9。新操作组合增加 0，原 8 条、115 步记录保持原样。")+link(str(Path(sup['evidence']).relative_to(ROOT))+'/result.json','查看查询检查结果')
  body+='<p>'+link('systems/'+key+'/activity-evidence.json','查看每个活动分支对应的实测记录')+'</p>'+para('模型文件摘要（SHA-256）：')+'<code>'+r['model_sha256']+'</code>'+para('原始记录目录：')+'<code>'+esc(s['accepted_evidence'])+'</code><p>'+link('systems/'+key+'/README.md','运行与复现说明')+'</p></details>'
  body+='<details class="evidence"><summary>附录：一次测试的执行记录</summary>'+para('下图按顺序列出一组测试中的动作。重复动作来自测试输入，不表示业务必须依次执行这些步骤。')+'<div class="diagram"><img src="'+folder+'activity-business-trace.svg" alt="测试执行记录，非业务流程图"></div></details>'
  add(key,NAMES[key]+'：'+scope[0].replace('—',' → '),body,key)
 plan=json.loads((ROOT/'content/research-plan.json').read_text())
 nextbody=research_sections(plan)
 nextbody+='<details class="evidence"><summary>现有模型的补测安排与讨论来源</summary>'+''.join(map(para,guide['meaning']))+sections(guide['next'])
 nextbody+=para('研究安排参考了“梳理毕业论文研究点”“梳理开题行为建模后的步骤”“讲解 PSUM-SysMLv2 不确定性建模”和“下载并讲解相关论文”四个会话。采用其中的研究问题和证据边界；旧讨论对早期观察前缀树的局限，不用于否定本报告后来已完成的状态学习。')+link('evidence/research-discussion-sources.json','查看讨论来源与采用范围')+'</details>'
 add('next','研究用途与后续工作',nextbody)
 evidence=sections([
 ('需要保留的判断边界','状态和转移由算法生成，操作范围、数据分类和检查规则由实验设计确定。图能追到证据，不意味着自动恢复了完整内部实现。未知边保持未知，HTTP 成功不能替代业务对象、消息或持久化结果。'),
 ('实验条件与已发现的问题','查询操作与新业务组合分别计数。服务启动完成的条件、统计接口订阅方式及业务字段的含义均需要核对实际运行结果。原系统出现的异常行为保留在模型或日志中，失败尝试和兼容修复见审计记录。'),
 ('怎样复现','系统实测入口保存在各系统目录；Immich 读取补测入口为 systems/immich/conformance.py，它读取已有冻结模型，不调用学习流程。图件和分页内容由 tools/build_reports.py 重建，默认回归由 tools/check_all.py 执行。'),
 ('怎样核查旧证据未变','content/editorial-baseline.json 保存本次修改前接受的原始记录和模型摘要。默认测试会重新计算这些文件的哈希。Immich 的 CONFORMANCE 指向新补测目录，LATEST 仍指向原学习运行。')])
 evidence+=para('运行入口、实验规则和报告文字均保存在交付目录中。重新运行外部模型服务时需要配置认证，凭据不保存在交付文件里。')
 evidence+='<pre>work/venv/bin/python outputs/ten-system-behavior/tools/build_reports.py\nwork/venv/bin/python outputs/ten-system-behavior/tools/check_all.py\nwork/venv/bin/python outputs/ten-system-behavior/tools/summarize_delivery.py\nwork/venv/bin/python outputs/ten-system-behavior/tools/evidence_manifest.py</pre>'
 evidence+='<p>'+link('AUDIT.md','问题与修正的详细审计')+' · '+link('README.md','环境与运行说明')+' · '+link('evidence/smoke-results.json','默认回归检查结果')+' · '+link('integrity-manifest.json','交付文件摘要')+'</p>'
 evidence+='<p>图形语法参考：'+link('https://www.omg.org/spec/UML/2.5.1','OMG UML 2.5.1')+' · '+link('https://plantuml.com/en/activity-diagram-beta','PlantUML 活动图语法')+'</p>'
 evidence+=para('原行为模型继续使用 AALpy 的 L* 或 Moore RPNI。整体活动视图的派生采用只读 epsilon 闭包、子集构造和 Mealy 分区细化；实现位于 tools/business_projection.py。默认测试遍历原模型与派生模型的可达状态对，核对所有已定义业务输入和输出，再重放实际记录。此检查验证图的转换没有改变模型含义，不证明原模型等价于系统全部行为。')
 evidence+='<p>相关工具与算法资料：'+link('https://viz-js.com/api/','Graphviz WebAssembly 渲染接口')+' · '+link('https://caleb531.github.io/automata/api/fa/class-nfa/#automata.fa.nfa.NFA.eliminate_lambda','自动机的空转移消除')+'</p>'
 add('evidence','实验方法与证据核查',evidence)
 for i,p in enumerate(pages):p['index']=i+1;p['path']='report.html' if i==0 else 'pages/'+str(i+1).zfill(2)+'-'+p['slug']+'.html'
 toc='<ol class="toc">'+''.join('<li>'+link(p['path'],p['title'])+'</li>' for p in pages)+'</ol>';pages[0]['body']=pages[0]['body'].replace('{{CONTENTS}}',toc)
 def nav(i):
  previous=link(pages[i-1]['path'],'上一页',rel='prev') if i else '<span>已是第一页</span>'
  following=link(pages[i+1]['path'],'下一页',rel='next') if i+1<len(pages) else '<span>已是最后一页</span>'
  return '<nav class="pagination" aria-label="分页导航">'+previous+'<span>'+str(i+1)+' / '+str(len(pages))+'</span>'+following+'</nav>'
 def doc(title,body,prefix=''):
  return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'｜十系统行为建模</title><link rel="stylesheet" href="'+prefix+'report.css"></head><body>'+body+'</body></html>'
 (ROOT/'pages').mkdir(exist_ok=True)
 for i,p in enumerate(pages):
  prefix='' if i==0 else '../';header='<header><span>十系统行为建模</span><div>'+link('report.html#contents','总览与目录')+' · '+link('report-print.html','连续打印版')+' · '+link('pages/04-results.html','验证结果')+'</div></header>'
  body=header+nav(i)+'<main data-page="'+str(i+1)+'"><p class="eyebrow">第 '+str(i+1)+' 页 / 共 '+str(len(pages))+' 页</p><h1>'+esc(p['title'])+'</h1>'+p['body']+'</main>'+nav(i)
  (ROOT/p['path']).write_text(doc(p['title'],rooted(body,prefix),prefix))
 printable='<header>'+link('report.html','返回分页阅读与技术附件')+'<span>正文连续阅读 / 按章分页打印</span></header>'+''.join('<article class="print-chapter" data-page="'+str(p['index'])+'"><p class="eyebrow">第 '+str(p['index'])+' 章</p><h1>'+esc(p['title'])+'</h1>'+reading_print_body(p['body'])+'</article>' for p in pages)
 printable=re.sub(r'<details(?![^>]*\bopen\b)([^>]*)>',r'<details\1 open>',printable)
 (ROOT/'report-print.html').write_text(doc('连续打印版',printable))
 manifest={'page_count':len(pages),'pages':[{k:v for k,v in p.items() if k!='body'} for p in pages],'counts':c,'print_path':'report-print.html','content_sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'content/guide.json',ROOT/'content/system-guides.json',ROOT/'content/workflow-guides.json',ROOT/'content/research-plan.json']},'model_hashes':{s['system']:s['current_validation']['model_sha256'] for s in systems}}
 (ROOT/'evidence/report-pages.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));print('Published',len(pages),'independent reading pages and continuous print edition')
if __name__=='__main__':main()
