"""Add readable model-to-interface/state/test correspondence to the delivered report."""
from collections import Counter
from pathlib import Path
import hashlib
import html
import json
from urllib.parse import urlsplit

OUT=Path(__file__).resolve().parents[1]
REPORT=OUT/'2026-11-05-十套系统实测与环境清理报告.html'
DATA=OUT/'evidence/model-correspondence'


def esc(value):
    return html.escape(str(value))


def load(name):
    return json.loads((DATA/name).read_text())


def link(path,label):
    assert (OUT/path).is_file(),path
    return '<a href="'+esc(path)+'">'+esc(label)+'</a>'


def table(headers,rows):
    return '<table><tr>'+''.join('<th>'+esc(x)+'</th>' for x in headers)+'</tr>'+''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows)+'</table>'


def state_text(states,limit=24):
    if not states:
        return '<small>此记录没有提取到状态字段，完整内容见原始证据。</small>'
    result=[]
    for entry in states[:limit]:
        value=json.dumps(entry['value'],ensure_ascii=False)
        result.append('<code>'+esc(entry['path'])+'</code> = '+esc(value[:260])+('…' if len(value)>260 else ''))
    if len(states)>limit:
        result.append('<small>另有 '+str(len(states)-limit)+' 个字段，保存在对应 JSON 中。</small>')
    return '<br>'.join(result)


def label(case):
    mappings=[
        ('visit_date_','就诊日期跨时区往返'),
        ('petclinic_browser','网关创建就诊及聚合回读'),
        ('travel_cars','租车创建、修改、取消'),
        ('travel_hotels','酒店创建、修改、取消'),
        ('travel_flights','航班创建、修改、取消'),
        ('travel_central','中央 Agent 航班预订'),
        ('shopping_rest','订单创建与取消'),
        ('shopping_agent_catalog','Agent 商品目录查询'),
        ('shopping_agent_order','Agent 下单与独立订单查询'),
        ('smartfix_real_manual','真实文档嵌入和检索'),
        ('smartfix_real_models','维护编排与工单回读'),
        ('smartfix_missing_diagnostic','诊断模型缺失失败'),
        ('smartfix_missing_safety','安全模型缺失失败'),
        ('smartfix_provider','生成长度截断特征'),
        ('aks_original_frontend','网页代理下单与队列入库'),
        ('aks_order_state_','订单状态更新'),
        ('aks_original_ai','原 AI 文案生成'),
        ('banking_transfer','跨账户转账和余额查询'),
        ('banking_reject','自转账拒绝'),
        ('banking_risk_missing_provider_baseline','原版无模型返回零风险'),
        ('banking_risk_missing_provider_fixed','修复后无模型显式失败'),
        ('eshop_identity','原身份登录和 gRPC 购物车'),
        ('eshop_order','订单状态推进与 SQL 回读'),
        ('eshop_original_mobile','移动端网关商品读回'),
        ('boutique_cart','Redis 购物车读回'),
        ('boutique_checkout','结账及购物车清空'),
        ('otel_cart','Valkey 购物车写入'),
        ('otel_checkout','结账及购物车清空'),
        ('otel_order_trace','旧批次追踪关联记录'),
        ('otel_strict','按同一 trace 核对服务'),
        ('heroes-crud','Hero 增删改查'),
        ('villains-crud','Villain 增删改查'),
        ('business_smoke','对战、数据库、Avro 与统计'),
    ]
    return next((title for prefix,title in mappings if case.startswith(prefix)),case)


def main():
    rows=load('behavior-evidence-map.json')['models']
    repos=load('repository-scale.json')['repositories']
    valid=[r for r in rows if 'model' in r]
    rejected=[r for r in rows if 'rejected' in r]
    names={r['id']:r['name'] for r in json.loads((OUT/'scope-and-progress.json').read_text())['systems']}
    counts=Counter(r['system'] for r in valid)
    h=['<section id="behavior-correspondence"><h2>behavior 模型对应的接口、状态与测试</h2>',
       '<p>39 个已生成模型逐个列在下面。每个步骤保留原 HTTP 方法、路径、返回码和记录位置，随后列出关联到的数据库、消息或协议读回。关联规则使用同一场景记录区间，或订单号、账户 UUID 等完全一致的标识。区间外同标识记录只用于追溯同一实体，不能单独证明该请求造成了变化。</p>',
       '<p>其中 '+str(sum(r.get('database_evidence_count',0)>0 for r in valid))+' 个模型可关联独立数据库或停机文件读回。其余模型主要是内存业务、只读查询、模型调用或失败样本。多数场景缺少成对的数据库前态与后态查询，下面明确列出已观察到的值和证据缺口。</p>',
       '<p>SysML 文件仍表达实际 HTTP 顺序。数据库与消息证据作为对应关系附在报告里，未推断服务内部事务、未执行分支或概率。新建的映射通过原文件 SHA256 和 JSON Pointer 核验。'+link('evidence/model-correspondence/behavior-evidence-map.json','完整对应数据')+' · '+link('tests/test_behavior_correspondence.py','离线证据校验用例')+'</p>',
       '<nav>'+ ' · '.join('<a href="#models-'+key+'">'+esc(name)+' ('+str(counts[key])+')</a>' for key,name in names.items())+' · <a href="#repository-scale">仓库规模和接口统计</a></nav>']
    for system,name in names.items():
        h.append('<h3 id="models-'+system+'">'+esc(name)+'</h3>')
        for n,row in enumerate([r for r in valid if r['system']==system],1):
            h.append('<details class="behavior-card"><summary>'+esc(label(row['case']))+' — '+str(len(row['steps']))+' 个 HTTP 步骤，'+str(row['database_evidence_count'])+' 条数据库关联记录</summary><p><code>'+esc(row['case'])+'</code></p>')
            h.append('<p>'+esc(row['database_before_state'])+'</p>')
            for warning in row['warnings']:
                h.append('<p class="evidence-warning">'+esc(warning)+'</p>')
            steps=[]
            for step in row['steps']:
                target=urlsplit(step['endpoint'])
                endpoint=step['method']+' '+target.path
                if step['query_names']:
                    endpoint+=' ? '+', '.join(step['query_names'])
                steps.append([esc(step['id'])+'<br><code>'+esc(endpoint)+'</code><br><small>'+esc(target.netloc)+'</small>',
                    state_text(step['request_states']),state_text(step['response_states']),
                    str(step['status'])+'<br>'+link(step['source'],step['pointer'])])
            h.append(table(['顺序 / 实际接口','请求中记录的状态值','响应中观察到的状态值','状态码 / 证据位置'],steps))
            if row['support']:
                support=[]
                for item in row['support']:
                    bind='场景区间内' if item['linkage']=='recorded_scenario_interval' else '同标识关联'
                    support.append([esc(item['kind'])+'<br><small>'+esc(item.get('position','停机文件'))+' · '+bind+'</small>',
                        state_text(item['states']),esc(', '.join(item['shared_identifiers']) or '记录的场景区间 / 显式三字段核对'),
                        link(item['source'],item['pointer'])])
                h.append('<h4>数据库、中间件和协议读回</h4>'+table(['证据类型 / 相对位置','实际读到的值','关联标识','原文件位置'],support))
            else:
                h.append('<p>这段场景没有独立数据库或中间件读回，不能从 HTTP 成功码推导持久化成功。</p>')
            h.append('<h4>测试文件与断言</h4>')
            for test in row['tests']:
                lines='<br>'.join('<code>L'+str(a['line'])+' '+esc(a['text'])+'</code>' for a in test['assertions'])
                h.append('<p>'+link(test['file'],test['file'])+'</p><details><summary>查看现有测试中的断言</summary>'+lines+'<p><small>当前测试文件 SHA256 '+test['sha256']+'。这是本轮文件核对值，未据此推断历史执行时的文件哈希。</small></p></details>')
            h.append('<p>'+link(row['model'],'SysML v2 模型')+' · '+link(row['model_json'],'逐步骤证据映射')+' · '+link(row['source'],'完整原始记录')+'</p>')
            h.append('<details><summary>直接查看生成的 SysML 行为</summary><pre>'+esc((OUT/row['model']).read_text())+'</pre></details></details>')
    h.append('<h3>两段拒绝生成的旧场景</h3>'+table(['场景','拒绝原因','原始记录'],[[esc(r['case']),esc(r['rejected']),link(r['source'],r['source'])] for r in rejected]))
    h+=['<h2 id="repository-scale">接口数和代码量到底有多少</h2>',
        '<p>前文 103 是已观察到的具体“方法＋地址＋路径”组合，混合了不同订单 ID、业务接口、登录和探针。按数字 ID、UUID 等进行词法合并后为 '+str(sum(r['observed_lexical_id_groups'] for r in repos))+' 组，这一合并仍不能代替框架实际注册的路由总数。当前测到的场景范围较窄，不能写成全接口覆盖率。</p>',
        '<p>代码量重新从十个 Git 工作树的跟踪文件计算。以下为非空物理行，包含注释；测试、工具脚本、样式、自动生成文件和明显的第三方样式分别计数。Vue、Razor 等组件整体计入非测试源码。各文件行数、分类与 SHA256 可复核。</p>']
    data=[]
    for r in repos:
        c=r['source_nonblank']
        data.append([esc(names[r['system']]),f"{c.get('non_test_source',0):,}",f"{c.get('test',0):,}",
            f"{c.get('tools',0):,}",f"{c.get('styles',0):,}",
            str(r['observed_concrete_combinations'])+' / '+str(r['observed_lexical_id_groups']),
            str(r['declaration_candidate_lines']),str(len(r['openapi_contract_operations'])),str(len(r['grpc_contract_methods']))])
    h.append(table(['系统','非测试源码行','测试源码行','工具行','样式行','实测具体路径 / ID合并组','HTTP声明候选行','OpenAPI操作条目','去重gRPC方法'],data))
    h+=['<p>HTTP 声明候选按源码行扫描，可能含客户端接口、重复声明，也会漏掉动态注册或本工具尚不支持的写法。OpenAPI 操作条目按仓库内合约文件计数，可能跨文件重复或与运行版本有差异；gRPC 依据 package/service/method 去重。三列分别保留，不能相加为系统总接口数。</p>',
        '<p>Shopping 与 Travel 的实现确实较小，适合追踪 Agent、MCP、REST 和内存订单的对应关系。Banking、eShop 和 Astronomy Shop 的代码、状态存储和跨服务依赖更丰富，适合后续异常与一致性实验。Quarkus 中约八万行 PatternFly / Font Awesome 样式已从业务源码列剔除。扩大论文实测范围应优先补充有状态的业务路径、失败恢复和数据库前后快照，代码行数本身不能证明研究充分。</p>',
        '<p>本轮没有扩大 live 接口覆盖。三条 SmartFix 历史负例已补入重放脚本，但环境处于停机状态，新增脚本尚未执行。本轮完成的是逐模型证据核验和仓库静态计量。OTel 的镜像 revision 与本地源码基线不同，静态规模不能用作该运行镜像的精确接口覆盖分母。</p>',
        '<p>'+link('evidence/model-correspondence/repository-scale.json','每个源码文件和声明候选的完整清单')+' · '+link('tools/audit_repository_scale.py','统计规则源码')+'</p>']
    for r in repos:
        h.append('<details><summary>'+esc(names[r['system']])+' 的源码接口候选与合约</summary><p>基线 '+esc(r['baseline'])+'，扫描 '+str(r['tracked_files'])+' 个跟踪文件。当前工作树中的变更计入统计。</p>')
        declarations=[[esc(v['file'])+' L'+str(v['line']),esc(v['role']),'<code>'+esc(v['text'])+'</code>'] for v in r['declarations']]
        h.append(table(['文件位置','候选角色','声明原文'],declarations))
        contracts=[[esc(v['file']),esc(v['method']+' '+v['path'])] for v in r['openapi_contract_operations']]
        if contracts:
            h.append(table(['OpenAPI 文件','操作'],contracts))
        if r['grpc_contract_methods']:
            h.append(table(['gRPC 方法','原始 proto'],[[esc(v['method']),'<br>'.join(map(esc,v['files']))] for v in r['grpc_contract_methods']]))
        h.append('</details>')
    h.append('</section>')
    page=REPORT.read_text()
    start='<!--behavior-correspondence:start-->';end='<!--behavior-correspondence:end-->'
    if start in page:
        a,rest=page.split(start,1);_,b=rest.split(end,1);page=a+b
    marker='<!--technical-data:start-->'
    assert marker in page
    page=page.replace(marker,start+''.join(h)+end+marker,1)
    css='pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}summary{font-weight:600}.behavior-card{border:1px solid #cbd5d5;padding:14px;margin:14px 0}.behavior-card table{font-size:13px}.evidence-warning{padding:10px;border-left:3px solid #b96a30;background:#fff4e8}h4{margin-bottom:8px}'
    if '.behavior-card{' not in page:
        page=page.replace('</style>',css+'</style>')
    REPORT.write_text(page)
    print('Report embeds',len(valid),'models;',len(rejected),'rejections;',len(repos),'repository audits')


if __name__=='__main__':
    main()
