"""Associate observed behavior with evidence using recorded scopes and exact identifiers."""
from pathlib import Path
import hashlib
import json
import re
from urllib.parse import urlsplit, parse_qsl

OUT = Path(__file__).resolve().parents[1]
DEST = OUT/'evidence/model-correspondence'
TESTS = {
'evidence/smartfix/fixed-failure-events.json':['tests/test_smartfix_recorded_failures_live.py'],
'evidence/smartfix/truncation-baseline-events.json':['tests/test_smartfix_recorded_failures_live.py'],
'evidence/petclinic/date-fixed-events.json':['tests/test_petclinic_date_live.py'],
'evidence/petclinic/gateway-fixed-events.json':['tools/cutover_petclinic_gateway.py'],
'evidence/travel/events.json':['tests/test_travel_live.py'],
'evidence/travel/agent-events.json':['tests/test_travel_agent_live.py'],
'evidence/shopping/events.json':['tests/test_shopping_live.py'],
'evidence/shopping/agent-order-explicit-events.json':['tests/test_shopping_agent_order_live.py'],
'evidence/smartfix/rag-events.json':['tests/test_smartfix_rag_live.py'],
'evidence/smartfix/orchestration-complete-events.json':['tests/test_smartfix_orchestration_live.py'],
'evidence/aks-store/events.json':['tests/test_aks_live.py'],
'evidence/aks-store/ai-events.json':['tests/test_aks_ai_live.py'],
'evidence/banking/events.json':['tests/test_banking_live.py'],
'evidence/banking/risk-baseline-events.json':['tests/test_banking_risk_live.py'],
'evidence/banking/risk-fixed-events.json':['tests/test_banking_risk_live.py'],
'evidence/eshop/events.json':['tests/test_eshop_live.py'],
'evidence/eshop/bff-events.json':['tests/test_eshop_bff_live.py'],
'evidence/boutique/events.json':['tests/test_boutique_live.py'],
'evidence/otel/events.json':['tests/test_otel_live.py'],
'evidence/otel/trace-readback-events.json':['tests/test_otel_trace_readback.py'],
'quarkus/events.json':['quarkus/tests/test_business_live.py','quarkus/test_business.py'],
'quarkus/precise-crud-events.json':['quarkus/tests/test_precise_crud_live.py'],
}
STATE_KEYS = {
'id','_id','orderid','order_id','ordernumber','bookingreference','ticket_id','petid','pet_id',
'status','orderstatus','balance','amount','quantity','stock','price','unitprice','total','totalvalue',
'date','visit_date','traveldate','checkindate','checkoutdate','rentalstartdate','rentalenddate',
'level','herowins','villainwins','numberoffights','score','done_reason','eval_count','riskScore'.lower(),
'count','chunk_count','sqlite_chunks','retrieved_chunks','retrieved_count','dimension','dimensions',
'embedding_dimensions','actual_rows','offset','offsets','content_id','topic','key','store','database',
'collection','table','schema','field','expected_status','basket_empty','statuses_observed',
'final_status','expected_balances','copied','safety_decision','successfully_generated_image'
}
SUPPORT = {'database_read','middleware_read','grpc','grpc_locations_direct','sql_actor_readback',
           'mariadb_location_readback','mongo_direct_readback','real_avro_event',
           'statistics_winners_ws','statistics_team_ws'}
STRONG = re.compile(r'^(?:[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}|[0-9a-fA-F]{24}|[0-9A-F]{8}|TKT-\d+|research-[0-9a-f]{32})$')


def load(path):
    return json.loads((OUT/path).read_text())


def digest(path):
    return hashlib.sha256((OUT/path).read_bytes()).hexdigest()


def events_of(doc):
    return doc['events'] if isinstance(doc,dict) else doc


def ptr(doc,index):
    return ('/events/' if isinstance(doc,dict) else '/')+str(index)


def resolve(doc,pointer):
    for part in pointer.strip('/').split('/') if pointer else []:
        doc=doc[int(part)] if isinstance(doc,list) else doc[part.replace('~1','/').replace('~0','~')]
    return doc


def walk(value,path=''):
    if isinstance(value,dict):
        for key,item in value.items():
            # Nested raw Mongo JSON remains raw evidence but can be parsed for presentation.
            if key=='raw' and isinstance(item,str):
                try:
                    yield from walk(json.loads(item),path+'/raw(parsed)')
                    continue
                except ValueError:
                    pass
            yield from walk(item,path+'/'+str(key))
    elif isinstance(value,list):
        for i,item in enumerate(value):
            yield from walk(item,path+'/'+str(i))
    else:
        yield path,value


def identifiers(value):
    return {v for _,v in walk(value) if isinstance(v,str) and STRONG.fullmatch(v)}


def states(value):
    rows=[]
    for path,atom in walk(value):
        key=path.rstrip('/').split('/')[-1].lower()
        parent=path.split('/')[-2].lower() if '/' in path else ''
        if key in STATE_KEYS or (key.isdigit() and parent in STATE_KEYS):
            rows.append(dict(path=path,value=atom))
    return rows


def marker(event):
    return event.get('kind')=='verified' or event.get('kind','').endswith('_pass')


def scenario_span(doc,model,case):
    events=events_of(doc)
    indexes=[int(step['evidence_pointer'].split('/')[-1]) for step in model['steps']]
    if isinstance(doc,dict) and 'cases' in doc:
        recorded=next(x for x in doc['cases'] if x['case_id']==case)
        return min(indexes),max(indexes),{'case_record':recorded}
    lo=0
    for i in range(min(indexes)):
        if marker(events[i]):
            lo=i+1
    end=next((i for i in range(max(indexes)+1,len(events)) if marker(events[i])),max(indexes))
    return lo,end,events[end] if marker(events[end]) else {}


def test_links(source):
    result=[]
    for path in TESTS.get(source,[]):
        assert (OUT/path).is_file(),path
        lines=(OUT/path).read_text().splitlines()
        result.append(dict(file=path,sha256=digest(path),
            assertions=[dict(line=i,text=s.strip()) for i,s in enumerate(lines,1) if re.search(r'\bassert\b',s)][:22]))
    return result


def main():
    DEST.mkdir(exist_ok=True)
    index=load('models/index.json')
    system_sources={}
    for item in index:
        system='quarkus' if item['source'].startswith('quarkus/') else Path(item['source']).parts[1]
        system_sources.setdefault(system,set()).add(item['source'])
    results=[]
    for item in index:
        system='quarkus' if item['source'].startswith('quarkus/') else Path(item['source']).parts[1]
        row=dict(system=system,case=item['case'],source=item['source'],
                 tests=test_links(item['source']),source_sha256=digest(item['source']))
        if 'rejected' in item:
            row['rejected']=item['rejected']
            results.append(row)
            continue
        model_path=str(Path(item['model']).with_name('behavior.json'))
        model=load(model_path)
        assert model['evidence_sha256']==row['source_sha256']
        doc=load(item['source']);events=events_of(doc)
        low,high,verified=scenario_span(doc,model,item['case'])
        selected=[resolve(doc,step['evidence_pointer']) for step in model['steps']]
        ids=identifiers(selected)|identifiers(verified)
        row.update(model=item['model'],model_json=model_path,model_sha256=digest(item['model']),
                   validator_exit=item['validator_exit'],verified=verified,steps=[],support=[],warnings=[])
        for step,event in zip(model['steps'],selected):
            assert event['status']==step['status'] and event['method']==step['method']
            url=urlsplit(step['endpoint'])
            row['steps'].append(dict(id=step['id'],method=step['method'],
                endpoint=url.scheme+'://'+url.netloc+url.path,
                query_names=sorted({k for k,v in parse_qsl(url.query)}),
                status=step['status'],source=item['source'],pointer=step['evidence_pointer'],
                request_states=states(event.get('request')),response_states=states(event.get('response')),
                start=step['start'],end=step['end']))
        for source in sorted(system_sources[system]):
            other=load(source)
            for i,event in enumerate(events_of(other)):
                if event.get('kind') not in SUPPORT:
                    continue
                local=source==item['source'] and low<=i<=high
                shared=ids & identifiers(event)
                if local or shared:
                    row['support'].append(dict(source=source,pointer=ptr(other,i),kind=event['kind'],
                        linkage='recorded_scenario_interval' if local else 'exact_identifier_join',
                        shared_identifiers=sorted(shared),
                        position=('区间内' if local else ('区间前' if i<low else '区间后')) if source==item['source'] else '跨文件同标识',
                        observed_time=event.get('time'),states=states(event),
                        summary_keys=list(event),source_sha256=digest(source)))
        row['database_evidence_count']=sum('read' in x['kind'] and x['kind']!='middleware_read' for x in row['support'])
        row['database_before_state']='未采集成对的数据库操作前快照；每条接口与数据库读回按记录时间展示。'
        if not row['database_evidence_count']:
            row['database_before_state']='该场景没有可关联的独立数据库读回。下表只显示接口观察或协议记录。'
        if item['case']=='petclinic_browser_gateway_date_fixed':
            offline=load('evidence/technical-data/offline-readback.json')
            expected=verified['facts']
            matches=[(i,v) for i,v in enumerate(offline['visits']) if v['id']==expected['visit_id'] and v['visit_date']==expected['stored_date'] and v['pet_id']==14]
            assert len(matches)==1
            i,v=matches[0]
            row['support'].append(dict(source='evidence/technical-data/offline-readback.json',pointer='/visits/'+str(i),
                kind='shutdown_database_file_read',linkage='exact_visit_id_pet_id_and_date',shared_identifiers=[],
                states=states(v),summary_keys=list(v),source_sha256=digest('evidence/technical-data/offline-readback.json')))
            row['database_evidence_count']+=1
            row['database_before_state']='操作前未独立查库；创建后接口 id、petId、date 与停机文件三字段一致。'
        if item['case']=='banking_reject_self_transfer':
            row['warnings'].append('400 证明拒绝响应。关联到同账户的成功转账快照属于此前场景，缺少本次拒绝前后的成对余额查询，不能据此断言拒绝请求没有副作用。')
        if item['case'].startswith('aks_'):
            row['warnings'].append('历史采集器保留了可变字典引用，两次 PUT 的归档请求体均变为 status=2；状态 0/1/2 的独立数据库快照仍分别保存。首次 PUT 原始请求值不从日志倒推。')
        if item['case']=='otel_order_trace_correlated':
            row['warnings'].append('此旧场景的汇总服务集合来自一批 trace；精确同一 trace 的结论应采用 otel_strict_same_trace_readback 场景。')
        if item['case']=='business_smoke_pass':
            row['warnings'].append('核心对战通过；同次旁白五段超过最多四段约束。场景末尾 pass 标记没有验证这项格式要求。')
        if item['source'] in {'evidence/smartfix/fixed-failure-events.json','evidence/smartfix/truncation-baseline-events.json'}:
            row['warnings'].append('本轮补入原请求的 live replay 脚本，运行环境已经停机，尚未执行新增脚本；本页依据历史实测记录及本轮离线一致性校验。')
        if not row['tests']:
            row['warnings'].append('留存了实测记录，但没有找到生成该记录的独立 live smoke 脚本。当前使用逐模型证据一致性测试，不能宣称已具备一键 live 复测。')
        results.append(row)
    output=dict(models=results,method='HTTP steps verified by SHA256 and JSON Pointer; side evidence linked by recorded scenario interval or exact strong identifier. No inferred internal transitions or probability.',
                limitations=['No database before-state fabricated','Current test source hash does not establish historical source hash at execution','SysML actions still represent observed external HTTP order; supplementary DB and middleware readbacks are evidence links'])
    (DEST/'behavior-evidence-map.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
    print('Mapped',sum('model' in x for x in results),'models and',sum('rejected' in x for x in results),'rejections')
    print('With DB readbacks',sum(x.get('database_evidence_count',0)>0 for x in results))
    print('No dedicated live script', [x['case'] for x in results if not x['tests']])


if __name__=='__main__':
    main()
