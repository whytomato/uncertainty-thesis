"""Render real fight-message-consumer correlations with log line references."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'tools'))
from uml import emit
base=ROOT/(ROOT/'LATEST').read_text().strip()
events=[json.loads(x) for x in (base/'events.jsonl').read_text().splitlines()]
log=(base/'event-statistics.log').read_text().splitlines()
refs=[]
for e in events:
 if e['kind']!='message_read':continue
 fid=e['event']['id'];matches=[i+1 for i,s in enumerate(log) if '[computeTeamStats] - Got message:' in s and fid in s]
 if len(matches)!=1:raise ValueError('Missing or ambiguous actual consumer correlation: '+fid)
 refs.append({'fight_id':fid,'query_id':e['query_id'],'phase':e['phase'],'kafka_event_id':e['event_id'],'consumer_log':'event-statistics.log','consumer_log_line':matches[0]})
accepted='validation-v'+str(json.loads((base/'result.json').read_text())['accepted_revision'])
selected=next(r for r in refs if r['phase']==accepted)
fid=selected['fight_id'];qid=selected['query_id'];message=next(e for e in events if e['event_id']==selected['kafka_event_id'])
api=next(e for e in events if e['kind']=='http' and e['method']=='POST' and e['url'].endswith('/api/fights') and e['response']['id']==fid)
read=next(e for e in events if e['kind']=='database_read' and e.get('database')=='MongoDB' and e['query_id']==qid and any(r['_id']==fid for r in e['rows']))
ws=next(e for e in events if e['kind']=='websocket_read' and e['url'].endswith('/stats/team') and e['correlated_fight_id']==fid)
lines=['title Quarkus｜真实战斗事件与统计消费','actor "实验客户端" as Client','participant "战斗服务" as Fights','database "MongoDB" as Mongo','queue "Kafka fights" as Kafka','participant "独立消息观察者" as Observer','participant "统计服务" as Stats',
'note over Client, Stats','原统计流需要订阅团队统计和胜者榜；此处选取一个新验证中的战斗。','箭头来自真实 HTTP、数据库回读、Kafka 消费及原生消费日志。','关联战斗 ID：'+fid,'end note',
'Client -> Fights : POST /api/fights [事件 '+str(api['event_id'])+']','Fights --> Client : 200 / 战斗 ID',
'Client -> Mongo : 独立回读当前角色战斗 [事件 '+str(read['event_id'])+']','Mongo --> Client : 同一战斗 ID、胜者、败者',
'Kafka -> Observer : 真实 Avro 事件 [事件 '+str(message['event_id'])+']','Kafka -> Stats : 同一战斗 ID [原生消费日志第 '+str(selected['consumer_log_line'])+' 行]',
'Stats --> Client : /stats/team 胜场累计 [事件 '+str(ws['event_id'])+']',
'note over Observer, Stats','仅按战斗 ID 关联观测，图中横向排列不宣称不同观察者的时间先后。','未记录到的生产调用、数据库内部调用不补画。','end note']
emit(ROOT/'diagrams','message-sequence',lines)
(ROOT/'message-correlations.json').write_text(json.dumps({'evidence':str(base),'selected_fight_id':fid,'correlations':refs},indent=2))
p=ROOT/'report.html';s=p.read_text();section='<h2>战斗消息与统计消费</h2><p>同一战斗 ID 关联 Kafka 原事件与原生消费者日志，累计胜场独立核对。</p><div class="canvas"><img src="diagrams/message-sequence.svg"></div><a href="message-correlations.json">逐条消息与日志行依据</a>'
if '<h2>战斗消息与统计消费</h2>' not in s:s=s.replace('<h2>完整转移表</h2>',section+'<h2>完整转移表</h2>');p.write_text(s)
print('Correlated',len(refs),'actual fight events')
