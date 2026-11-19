import json
from pathlib import Path
p=next(Path('../..').glob('2026-11-16/new-chat/outputs/ten-system-behavior/inventory.json'))
items={
'petclinic':('provider_failure_no_write_and_recovery','自然语言入口调用模型失败时仍返回 HTTP 200。测试核对主人数据，没有观察到这次请求写入。'),
'quarkus':('narration_outage_visible_and_recovery','战报生成服务不可用时请求报错，恢复后可再次生成战报。战斗和战报有各自的结果。'),
'banking':('account_outage_recovery_cosmos_unchanged','账户服务不可用时出现 502，服务恢复后从 Cosmos 与接口读到的余额与故障前一致。'),
'eshop':('native_chat_provider_error_no_basket_write','从购物助手入口加购时，模型服务报错，前后购物篮读数相同。该记录属于加购环节。'),
'otel':('agent_downstream_failure_no_write_and_recovery','购物助手下游故障的一次运行中，错误返回前后购物车底层读数相同。另一次历史运行在错误返回后观察到稍晚的数量变化。单看报错无法判定车内最终数量。'),
'aks-store':('ai_outage_visible_recovery_orders_unchanged','商品描述生成失败时出现错误，恢复前后订单记录仍然一致。故障影响商品文案入口，测试中没有观察到订单被改写。'),
'onyx':('provider_failure_is_not_default_success','模型服务鉴权失败时，有一条带错误信息的消息写入会话，回答字段为空。因此，会话多了一条消息也不能确认用户已拿到答案。'),
'weknora':('docreader_reparse_vectors_and_retrieval','独立记录中，解析服务故障时文档进入 failed。恢复后重解析同一文档，状态变为 completed，分块和向量可读，检索找回了文档内容。'),
'wrenai':('database_read_outage_and_recovery','业务数据库不可用期间预览失败，恢复后同一业务问题再次查得 200.75。'),
'immich':('database_failure_no_phantom_album_and_recovery','此前还有一次独立的相册创建实验：数据库故障时创建失败，恢复后回读并检查相册，再执行创建。')}
out={}
for entry in json.loads(p.read_text())['systems']:
 k=entry['system']; case,statement=items[k]
 match=next(x for x in entry['evidence_inventory'] if x['run_passed'] and case in x['cases'])
 f=Path(match['path']); events=json.loads(f.read_text())
 idx=next(i for i,v in enumerate(events) if v.get('kind')=='verified' and v.get('case')==case)
 out[k]={'case':case,'statement':statement,'source':str(f),'json_pointer':'/'+str(idx)}
Path('outputs/十系统业务流转/历史对照索引.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
