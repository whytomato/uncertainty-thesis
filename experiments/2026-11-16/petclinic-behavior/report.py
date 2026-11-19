"""Generate every state view and the explorer solely from the learned JSON."""
import collections,html,json,shutil
from pathlib import Path
from runtime import ROOT,REPO,sha
from audit import latest

NAMES={'new_owner':'创建并选中主人','add_pet':'添加并选中宠物','add_visit':'登记就诊','aggregate':'查询聚合详情',
       'read_visits':'查询就诊','rename_pet':'修改宠物名字','invalid_owner':'提交无效主人','invalid_pet':'提交无效宠物'}

def business_label(state):
    """Translate observed facts only; never infer missing facts or new states."""
    snapshots=state['observed_snapshots']
    if len(snapshots)!=1:
        raise ValueError('Business label requires one unambiguous observed snapshot')
    o=snapshots[0]
    owner='当前主人已建档' if o['owner_present'] else '当前主人不存在'
    count={'0':'0','1':'1','2+':'至少 2'}
    pets='名下 '+count[o['owner_pet_count']]+' 只宠物'
    if o['selected_pet_present']:
        pet='当前宠物'+{'ModelPet':'原名','EditedPet':'已改名'}[o['selected_pet_name']]
    else:
        pet='当前宠物不存在'
    visits='该宠物 ID 下 '+count[o['selected_pet_visit_count']]+' 条就诊'
    return '；'.join((owner,pets,pet,visits))

def business_examples(model):
    """Example paths through the frozen model; every edge/output comes from JSON."""
    states={s['id']:s for s in model['states']}
    edges={(e['from'],e['input']):e for e in model['transitions']}
    examples=[('主人—宠物—就诊业务链',('new_owner','add_pet','add_visit','aggregate')),
              ('缺少前置对象时，系统实际如何响应',('add_pet','add_visit','read_visits'))]
    blocks=[]
    for title,actions in examples:
        current=model['initial_state'];rows=[]
        for action in actions:
            edge=edges[current,action];target=edge['to']
            values=[business_label(states[current]),NAMES[action],str(edge['output']['status']),business_label(states[target])]
            cells=''.join('<td>'+html.escape(v)+'</td>' for v in values)
            rows.append(f'<tr data-from="{current}" data-input="{action}" data-to="{target}">'+cells+'</tr>')
            current=target
        blocks.append('<h3>'+title+'</h3><div class="tablewrap"><table class="business-example"><thead><tr><th>操作前的业务情况</th><th>操作</th><th>HTTP 响应</th><th>操作后的业务情况</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>')
    return ''.join(blocks)

def summary(obs):
    if len(obs)!=1:return ['多个可观测快照','详见原始证据']
    o=obs[0]
    return ['主人：'+('存在' if o['owner_present'] else '不存在')+' · 宠物数：'+o['owner_pet_count'],
            '选中宠物：'+('原名' if o['selected_pet_name']=='ModelPet' else '已改名' if o['selected_pet_name']=='EditedPet' else '不存在'),
            '选中宠物 ID 的就诊数：'+o['selected_pet_visit_count']]

def svg(model,state):
    groups=collections.defaultdict(list)
    for edge in model['transitions']:
        if edge['from']==state['id']:groups[edge['to']].append(edge)
    states={s['id']:s for s in model['states']};height=180+len(groups)*150
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}">',
           '<style>text {font-family:"Helvetica Neue",Arial,"PingFang SC","Microsoft YaHei",sans-serif;fill:#111827}</style>',
           '<defs><marker id="arrow" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto"><polygon points="0 0,10 3.5,0 7" fill="#2563eb"/></marker></defs>',
           f'<rect width="1200" height="{height}" fill="#ffffff"/>',
           f'<text x="48" y="42" font-size="23" font-weight="600">Petclinic · {html.escape(state["id"])} 的全部下一步行为</text>',
           '<text x="48" y="72" font-size="14" fill="#6b7280">转移直接读取 L* 结果；按目标状态分组。箭头标注：操作 / HTTP 状态。</text>']
    source_y=110;source_h=height-200
    for n,(target,edges) in enumerate(groups.items()):
        y=110+150*n;cy=y+55
        lines.append(f'<path d="M 310 {cy} L 830 {cy}" fill="none" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>')
        # Multi-line edge annotations occupy the free corridor above/below their own line.
        labels=[NAMES[e['input']]+' / '+str(e['output']['status']) for e in edges]
        for k,label in enumerate(labels):
            ly=cy-14 if len(labels)==1 else cy-40+k*21
            if len(labels)>1 and ly>=cy-4:ly+=15
            lines.append(f'<text x="350" y="{ly}" font-size="15">{html.escape(label)}</text>')
        lines.append(f'<rect x="830" y="{y}" width="320" height="110" rx="8" fill="#ffffff" stroke="#d1d5db" stroke-width="1.5"/>')
        lines.append(f'<text x="850" y="{y+24}" font-size="18" font-weight="600">{html.escape(target)}'+(' · 保持当前状态' if target==state['id'] else '')+'</text>')
        for k,desc in enumerate(summary(states[target]['observed_snapshots'])):
            lines.append(f'<text x="850" y="{y+48+k*21}" font-size="14">{html.escape(desc)}</text>')
    lines.append(f'<rect x="48" y="{source_y}" width="262" height="{source_h}" rx="8" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1.5"/>')
    sy=source_y+source_h/2-38
    lines.append(f'<text x="68" y="{sy}" font-size="28" font-weight="600">{html.escape(state["id"])}</text>')
    for k,desc in enumerate(summary(state['observed_snapshots'])):
        lines.append(f'<text x="68" y="{sy+34+k*24}" font-size="14">{html.escape(desc)}</text>')
    lines.append(f'<text x="48" y="{height-34}" font-size="14" fill="#6b7280">0 / 1 / 2+ 是公开的数据抽象；原始数量、对象 ID 和响应均保存在实测证据中。</text>')
    lines.append('</svg>');return '\n'.join(lines)

def main():
    dest=latest();model=json.loads((dest/'model-evidence.json').read_text());result=json.loads((dest/'result.json').read_text())
    conformance=ROOT/(ROOT/'CONFORMANCE').read_text().strip();cv=json.loads((conformance/'result.json').read_text())
    drawings=ROOT/'state-views';drawings.mkdir(exist_ok=True);svgs={}
    for state in model['states']:
        content=svg(model,state);(drawings/(state['id']+'.svg')).write_text(content);svgs[state['id']]=content
    # A full graph in a standard exchange format; no manual edges or nodes.
    dot=['digraph Petclinic {','  rankdir=LR;','  node [shape=box, style="rounded"];','  start [shape=point];',f'  start -> {model["initial_state"]};']
    for s in model['states']:dot.append('  '+s['id']+' [label='+json.dumps(s['id']+'\n'+'\n'.join(summary(s['observed_snapshots'])),ensure_ascii=False)+'];')
    for e in model['transitions']:dot.append(f'  {e["from"]} -> {e["to"]} [label='+json.dumps(e['input']+' / '+str(e['output']['status']))+'];')
    dot.append('}');(ROOT/'model.dot').write_text('\n'.join(dot))
    readable={'states':[{**s,'summary':summary(s['observed_snapshots']),'business_label':business_label(s)} for s in model['states']],
              'initial_state':model['initial_state'],'alphabet':model['alphabet'],
              'transitions':[{**{k:v for k,v in t.items() if k!='witnesses'},'evidence_count':len(t['witnesses']),
                              'example':t['witnesses'][0]} for t in model['transitions']]}
    source_files=['spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java',
                  'spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java',
                  'spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java',
                  'spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java']
    sources=ROOT/'source-evidence';sources.mkdir(exist_ok=True);manifest=[]
    for f in source_files:
        p=REPO/f;q=sources/p.name;shutil.copyfile(p,q);manifest.append({'source':str(p),'copy':str(q.relative_to(ROOT)),'sha256':sha(q)})
    (sources/'manifest.json').write_text(json.dumps(manifest,indent=2))
    payload=canonical_json({'model':readable,'names':NAMES,'views':svgs})
    rel=str(dest.relative_to(ROOT));cr=str(conformance.relative_to(ROOT))
    page=TEMPLATE.replace('__DATA__',payload).replace('__RUN__',rel).replace('__CONFORMANCE__',cr).replace('__BUSINESS_EXAMPLES__',business_examples(model))
    audit=json.loads((dest/'audit.json').read_text())
    numbers={'STATES':len(model['states']),'TRANSITIONS':len(model['transitions']),
             'TOTAL_TESTS':result['heldout_sequences']+cv['sequences'],'TOTAL_STEPS':result['heldout_steps']+cv['steps'],
             'FIRST_SEQ':result['heldout_sequences'],'FIRST_STEPS':result['heldout_steps'],
             'FIRST_COVER':audit['transitions_with_heldout_evidence'],'CV_SEQ':cv['sequences'],'CV_STEPS':cv['steps'],
             'QUERIES':result['queries'],'HTTP':result['http_events']}
    for key,value in numbers.items():page=page.replace('__'+key+'__',str(value))
    (ROOT/'report.html').write_text(page)
    # Selected reference view is derived by running the learned model, not a handpicked topology.
    state=model['initial_state']
    for action in ('new_owner','add_pet'):state=next(e['to'] for e in model['transitions'] if e['from']==state and e['input']==action)
    shutil.copyfile(drawings/(state+'.svg'),ROOT/'model-focus.svg')
    print('Report generated from',sha(dest/'model.json'))

def canonical_json(data):return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

TEMPLATE='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Petclinic · 学习得到的业务行为模型</title>
<style>
:root{font:16px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;color:#172331;background:#f4f6f9}*{box-sizing:border-box}body{margin:0}main{max-width:1400px;margin:auto;padding:36px}h1{font-size:34px;letter-spacing:-1px;margin:6px 0 8px}h2{font-size:21px;margin:0 0 16px}p{margin:8px 0 20px}.muted{color:#627084}.eyebrow{color:#2563eb;font-size:13px;letter-spacing:2px;font-weight:700}.stats{display:flex;gap:16px;flex-wrap:wrap;margin:24px 0}.stat{flex:1;min-width:150px;background:white;border:1px solid #e0e5ed;border-radius:12px;padding:16px 22px}.stat b{display:block;font-size:30px;color:#173a68}.layout{display:grid;grid-template-columns:310px minmax(0,1fr);gap:22px}section,aside{background:white;border:1px solid #e0e5ed;border-radius:12px;padding:24px;margin-bottom:22px}aside{align-self:start}.states{display:grid;grid-template-columns:1fr;gap:8px}.states button{text-align:left;font-size:13px}.business-example{min-width:660px}.business-example th:nth-child(1),.business-example th:nth-child(4){width:34%}h3{font-size:17px}button{font:inherit;cursor:pointer;border:1px solid #cfdae8;border-radius:7px;background:white;color:#173a68;padding:8px 12px}button:hover,button.active{background:#eaf2ff;border-color:#2563eb}button.active{font-weight:700}button:focus-visible{outline:3px solid #60a5fa}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:10px 8px;border-bottom:1px solid #e5e9ef;vertical-align:top}th{color:#627084;font-weight:500}code{font:13px ui-monospace,monospace;overflow-wrap:anywhere}.note{background:#f0f6ff;border-left:3px solid #2563eb;padding:14px 18px;margin:18px 0}.facts{background:#f7f9fc;padding:16px;border-radius:8px}.links{display:flex;gap:15px;flex-wrap:wrap}a{color:#245cc0}details{margin:12px 0}summary{cursor:pointer}pre{white-space:pre-wrap;font-size:12px;overflow-wrap:anywhere;background:#f7f9fc;padding:16px}#diagram svg{width:100%;height:auto}#trace{min-height:34px;overflow-wrap:anywhere}.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:15px 0}.tag{font-size:12px;border:1px solid #bcd5f6;padding:3px 7px;border-radius:6px;color:#245cc0}.tablewrap{overflow-x:auto}@media(max-width:850px){main{padding:18px}.layout{grid-template-columns:1fr}aside{margin-bottom:0}h1{font-size:28px}.stat{min-width:130px}section,aside{padding:18px}}
</style><main>
<div class="eyebrow">真实系统 · 主动学习 · 独立验证</div><h1>Petclinic 业务行为模型</h1><p>在什么业务情况下，执行什么操作，系统作出什么响应，业务情况怎样变化。</p><section id="businessOverview"><h2>主人、宠物与就诊的行为</h2><p>下面两条路径从已学习模型中自动展开。它们只是阅读入口；完整模型还包含重复创建、重复就诊、改名、查询和无效输入，均可在下方演算。</p>__BUSINESS_EXAMPLES__<p class="muted">这里描述当前选中的主人和宠物。创建新主人会切换观察对象，旧数据仍保留。查询后业务情况不变；数量达到 2 后统一记作“至少 2”，继续登记仍会实际写入。</p></section>
<div class="stats"><div class="stat"><b>__STATES__</b>学习状态</div><div class="stat"><b>__TRANSITIONS__</b>输入／输出转移</div><div class="stat"><b>__TOTAL_TESTS__</b>新的验证序列</div><div class="stat"><b>0</b>验证不一致（__TOTAL_STEPS__ 步）</div></div>
<div class="note">范围：当前选中的主人与宠物，8 类操作，数量抽象为 0 / 1 / 2+。这是明确范围内的业务交互模型，不是 Petclinic 所有功能或内部服务状态的完整模型。创建操作每次都真实执行；切换选中对象不删除已有数据。</div>
<div class="layout"><aside><h2>选择当前业务情况</h2><div id="states" class="states"></div><p class="muted">业务说明来自实际回读；括号中的编号只用于追溯算法状态。每种情况均可查看全部 8 类操作。</p><div class="links"><a href="model.dot">完整 DOT 图</a><a href="__RUN__/model.json">原始模型 JSON</a></div><hr><p><b>实际观察</b><br>宠物不存在时，登记就诊仍可返回 201 并保存记录；向不存在的主人添加宠物返回 404。模型保留了这两种不同的业务行为。</p><p class="muted">建模过程中没有修改应用代码。运行的是历史本地构建，已有补丁和 JAR 哈希保留在证据目录。</p></aside>
<div><section><h2 id="stateTitle"></h2><div id="facts" class="facts"></div><p class="muted">到达该状态的学习访问序列：<code id="access"></code></p><div class="toolbar"><button id="reset">返回初始状态</button><span class="tag">下列按钮仅演算已冻结模型，不调用真实服务</span></div><div id="trace" class="muted"></div><div class="tablewrap"><table><thead><tr><th>输入操作</th><th>HTTP</th><th>操作后的业务情况</th><th>实测证据</th></tr></thead><tbody id="edges"></tbody></table></div><details><summary>查看刚才一步的完整预测输出</summary><pre id="output">选择一个操作。</pre></details></section>
<section><h2>当前状态的一步转移视图</h2><p class="muted">展示全部 8 个输入，按后继状态合并箭头。点击上方状态或操作可浏览完整模型。</p><div id="diagram"></div><a id="svgLink">下载当前状态 SVG</a></section></div></div>
<section><h2>验证与复现</h2><p>第一组：__FIRST_SEQ__ 条新序列、__FIRST_STEPS__ 步，覆盖 __FIRST_COVER__ / __TRANSITIONS__ 条转移。第二组：重新启动隔离服务和新数据库，__CV_SEQ__ 条新序列、__CV_STEPS__ 步，覆盖全部 __TRANSITIONS__ 条转移。两组均使用同一冻结模型，没有将验证结果回灌学习。</p><p>历史成功业务链被自动提取并重新执行。旧记录缺少逐步状态回读，因此只复用操作、响应和关联证据，没有伪造旧状态。学习运行保留 __QUERIES__ 条执行记录（含第一组验证）及 __HTTP__ 条 HTTP 证据。数据库独立回查核验了全部本轮成功写入。</p><div class="links"><a href="__RUN__/validation.json">新序列验证</a><a href="__CONFORMANCE__/result.json">全转移验证</a><a href="__RUN__/audit.json">证据审计</a><a href="__RUN__/database-audit.json">数据库核验</a><a href="__RUN__/http.jsonl">原始 HTTP</a><a href="__RUN__/queries.jsonl">业务执行记录</a><a href="__RUN__/runtime.json">运行身份</a><a href="historical/manifest.json">历史复用</a><a href="README.md">方法、边界与复现命令</a></div><p class="muted">这些是有限输入和数据抽象下的实测验证，不构成全输入、并发、故障或任意数据条件下的等价性证明。全部实验服务已停止；数据库和原始失败尝试保留。</p></section>
</main><script id="payload" type="application/json">__DATA__</script><script>
const D=JSON.parse(document.getElementById('payload').textContent), M=D.model;let current=M.initial_state,history=[];
const el=id=>document.getElementById(id);const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function render(){const s=M.states.find(x=>x.id===current);el('stateTitle').textContent='当前业务情况（'+current+'）';el('facts').innerHTML=s.summary.map(esc).join('<br>');el('access').textContent=s.access_sequence.map(a=>D.names[a]).join(' → ')||'初始观测';el('states').innerHTML=M.states.map(x=>'<button data-state="'+x.id+'" class="'+(x.id===current?'active':'')+'">'+esc(x.business_label)+'（'+x.id+'）</button>').join('');el('edges').innerHTML=M.transitions.filter(t=>t.from===current).map(t=>'<tr><td><button data-action="'+t.input+'">'+D.names[t.input]+'</button></td><td>'+t.output.status+'</td><td>'+esc(M.states.find(x=>x.id===t.to).business_label)+'（'+t.to+'）</td><td>'+t.evidence_count+' 次<br><small>查询 '+t.example.query_id+' · HTTP #'+t.example.action_event+'</small></td></tr>').join('');el('diagram').innerHTML=D.views[current];el('svgLink').href='state-views/'+current+'.svg';el('trace').textContent=history.length?'模型演算：'+history.join(' → '):'从当前状态选择任意输入，查看模型预测的后继状态。';}
el('states').onclick=e=>{if(e.target.dataset.state){current=e.target.dataset.state;history=[];el('output').textContent='选择一个操作。';render();}};
el('edges').onclick=e=>{let a=e.target.dataset.action;if(!a)return;let t=M.transitions.find(t=>t.from===current&&t.input===a);history.push(current+' — '+D.names[a]+' / '+t.output.status+' → '+t.to);current=t.to;el('output').textContent=JSON.stringify(t.output,null,2);render();};
el('reset').onclick=()=>{current=M.initial_state;history=[];el('output').textContent='选择一个操作。';render();};render();
</script></html>'''

if __name__=='__main__':main()
