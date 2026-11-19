from pathlib import Path
import json,sys,hashlib,collections,subprocess,unicodedata
base=Path.cwd(); archive=base/'outputs/十系统业务流转'; out=base/'outputs/状态与不确定性'; raw=base/'work/deeper'
sys.path.insert(0,str(archive))
from build_report import translations,cases,render_value
from verify_models import verify
M=verify((base/'../../2026-11-16/new-chat/outputs/ten-system-behavior').resolve())
assert M==json.loads((archive/'模型与逐条证据.json').read_text())
old=json.loads((archive/'实验读回与来源.json').read_text())
def reads(p):return [json.loads(l) for l in p.read_text().splitlines()]
def num(x):return str(x)
def short(k,o):
    if k=='petclinic':
        return ('已有主人' if o['owner_present'] else '无主人')+' · '+o['owner_pet_count']+' 宠\n'+({'ModelPet':'原名','EditedPet':'已改名',None:'未选中宠物'}[o['selected_pet_name']])+' · '+o['selected_pet_visit_count']+' 就诊'
    if k=='eshop':return render_value(o)
    if k=='banking':return f"A {o['a_balance']} · B {o['b_balance']}"
    if k=='aks-store':return ('订单状态 '+str(o['status'])) if o['selected_exists'] else '无选中订单'
    if k=='immich':
        if not o['selected_asset_exists']:return '未上传'
        return ('回收站' if o['trashed'] else '已保存')+(' · 已入相册' if o['album_linked'] else ' · 未入相册')+'\n'+('有搜索向量' if o['embedding_persisted'] else '尚未读到向量')
    if k=='onyx':return '无选中文件' if not o['selected_file_exists'] else ('文件 '+{'COMPLETED':'索引完成'}.get(o['selected_file_status'],o['selected_file_status'])+'\n'+('关联本项目' if o['selected_linked'] else '未关联本项目'))
    if k=='otel':return '车内 '+o['cart_quantity']+' 件 · 入账 '+o['completed_orders']+' 单\n'+('返回当前用户' if o['cart_user_id']=='selected' else '返回空用户标识')
    if k=='quarkus':return '战斗 '+o['fight_count']+' 场\n'+('有选中战斗' if o['selected_fight_exists'] else '无选中战斗')
    if k=='wrenai':return ('任务 '+str(o['selected_task_status']) if o['selected_task_status'] else '无选中任务')+(' · 会话已存' if o['selected_thread_exists'] else ' · 无选中会话')
    if k=='weknora':return '文档 '+o['documents']+' 份\n'+(o['parse_status'] if o['selected_document_exists'] else '无选中文档')
    raise ValueError(k)
def q(s):return json.dumps(s,ensure_ascii=False)
def draw(k,mode,nodes,edges):
    dot=['digraph G {','graph [rankdir=LR, bgcolor="white", pad="0.25", nodesep="0.30", ranksep="0.72", outputorder=edgesfirst];',
         'node [shape=box, style="rounded,filled", fillcolor="#eff6f3", color="#548175", fontname="PingFang SC", fontsize=15, margin="0.17,0.10"];',
         'edge [color="#5c7481", fontcolor="#233f4e",fontname="PingFang SC",fontsize=12,arrowsize=0.72];']
    for i,(n,label) in enumerate(nodes.items()):
        width=max(sum(1 if unicodedata.east_asian_width(c) in ('W','F') else .64 for c in line) for line in label.splitlines())
        dot.append(f'{q(n)} [id="n{i}", width="{(width*15+28)/72:.3f}", label={q(label)}];')
    for j,(a,b,label) in enumerate(edges):dot.append(f'{q(a)} -> {q(b)} [id="e{j}", label={q(label)}];')
    dot+=['}']; (out/'图源'/f'{k}-{mode}.dot').write_text('\n'.join(dot))
def action(k,a):
    if a=='upload' and k in ['weknora','immich','onyx']:return {'weknora':'上传并等解析完成','immich':'上传并等向量就绪','onyx':'上传并等索引完成'}[k]
    return translations[a]
def make(k):
    m=M[k]; rows=reads(raw/k/'probe.jsonl'); edges=[]; nodes={}; witnesses={}
    def link(a,b,label,ref):
        nodes[a]=a;nodes[b]=b
        key=(a,b,label)
        if key not in witnesses:edges.append(key);witnesses[key]=[]
        witnesses[key].append(ref)
    if k in ['petclinic','eshop','banking']:
        # Each path starts from the actual reset of the earlier two controlled runs.
        for i,r in enumerate(old[k]['records']):
            src=short(k,m['states'][0]['observation'])
            for j,(a,x) in enumerate(zip(r['actions'],r['outputs'],strict=True)):
                b=short(k,x.get('observed',x.get('status')))
                label=action(k,a)
                if k!='eshop':label+=' / '+str(x.get('http_status',x.get('status')))
                elif x['exception']:label+=' / 异常'
                link(src,b,label,f'上轮 records[{i}].outputs[{j}]');src=b
    for i,r in enumerate(rows,1):
        ref=f'本轮 probe.jsonl:{i}'
        if k=='quarkus':
            win='英雄' if r['team']=='heroes' else '反派'
            link('固定双方与地点\n相同战斗请求',win+'获胜','发起战斗',ref)
            link(win+'获胜',win+'胜场 +1','核对同一战斗事件及胜场',ref)
        elif k=='immich':
            a='上传已返回' if r['attempt']==0 else '上次搜索未命中'
            b='命中目标' if r['hit'] else '上次搜索未命中'
            link(a,b,'按内容搜索',ref)
            link(b,'已加入相册' if r['album'] else '目标相册尚无此图','选取命中项后回读' if r['hit'] else '未选择，回读相册',ref)
        elif k=='weknora':
            a='检索前\n'+r['before']
            b=('命中编号' if r['hit'] else '未命中编号')+'\n回读 '+r['after']
            link(a,b,'同一文档的向量检索',ref)
        elif k=='wrenai':
            stage={'original':'原始 3 行','extra-paid':'增加一笔已付','extra-cancelled':'再增一笔已取消'}[r['stage']]
            link(stage,('对得上' if r['match'] else '对不上')+'\n查询 '+r['value']+' / 基准 '+r['oracle'],'按已付条件' if r['query']=='generated' else '固定两条记录 ID',ref)
        elif k=='onyx':
            self_obs=short(k,r['before'])
            link(self_obs,'仍有引用\n文件保留' if r['blocked']['has_associations'] else '未报告引用','另一项目仍关联时删除',ref)
            link(self_obs,'文件已消失' if not r['deleted']['observed']['selected_file_exists'] else '文件仍存在','另一项目解除后删除',ref)
        elif k=='aks-store':
            a='目标订单状态 '+{'status_processing':'1','status_unknown':'99','status_completed':'2'}[r['status']]
            for f,op in [('alone','单独查询待处理列表'),('together','新建另一张待处理单后查询')]:
                resp=r[f]
                b='接口返回 null' if resp is None else ('目标在列表中' if any(x['orderId']==r['target'] for x in resp) else '有列表，未列出目标')
                link(a,b,op,ref)
        elif k=='otel':
            items=reads(raw/k/'events.jsonl'); hits=[x for x in items if r['order'] in x.get('query','') and 'sum(quantity)' in x['query']]
            assert len(hits)==1
            quantity=int(hits[0]['rows']);a=f"购物车实有 {r['n']} 件\n模型读作 {r['before']['cart_quantity']}"
            b=f'订单明细 {quantity} 件\n购物车清空'
            link(a,b,'清空、加 1 件、结算' if r['clear_and_add'] else '直接结算',ref+f" / events.jsonl 事件 {hits[0]['event_id']}")
    if k=='onyx':
        for i,r in enumerate(reads(raw/'onyx-first'/'probe.jsonl'),1):
            result=r['result']
            assert r['predict_exists']==r['other_lists_file']==result['observed']['selected_file_exists']==result['has_associations']
            link(short(k,r['before']), '仍有引用\n文件保留' if result['observed']['selected_file_exists'] else '文件已消失',
                 '另一项目仍关联时删除' if r['other_lists_file'] else '另一项目解除后删除',f'追加独立文件 onyx-first-probe.jsonl:{i}')
    draw(k,'probe',nodes,edges)
    fullnodes={s['id']:s['id']+'　'+short(k,s['observation']) for s in m['states']}
    fulledges=[(e['from'],e['to'],action(k,e['input'])) for e in m['edges']]
    draw(k,'full',fullnodes,fulledges)
    return {'knownStates':m['states'],'knownEdges':m['edges'],'sha256':m['sha256'],'nodes':list(nodes),'probeEdges':[dict(start=a,end=b,action=t,records=witnesses[a,b,t]) for a,b,t in edges],'short':fullnodes}
def main():
    all_graphs={k:make(k) for k in M}
    (out/'状态与边.json').write_text(json.dumps(all_graphs,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
