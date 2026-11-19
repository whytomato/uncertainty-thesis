"""Join real integration-event publish/handle lines by event UUID, not guessed order."""
import collections,json,re,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
 dest=ROOT/(ROOT/'LATEST').read_text().strip();messages=collections.defaultdict(lambda:{'publish':[],'handle':[]});pattern=re.compile(r'(Publishing|Handling) integration event: ([a-f0-9-]+) - \((\w+) \{(.*)\}\)')
 for p in dest.glob('*.log'):
  for number,line in enumerate(p.read_text(errors='replace').splitlines(),1):
   m=pattern.search(line)
   if not m:continue
   op,eid,typ,body=m.groups();order=re.search(r'OrderId = (\d+)',body)
   entry={'file':p.name,'line':number,'service':p.stem,'type':typ,'order_id':int(order.group(1)) if order else None,'raw':line.strip()}
   messages[eid]['publish' if op=='Publishing' else 'handle'].append(entry)
 correlations=[]
 for eid,data in messages.items():
  for pub in data['publish']:
   for handled in data['handle']:
    if pub['type']!=handled['type']:raise ValueError('Event ID associated with conflicting types')
    correlations.append({'event_id':eid,'type':pub['type'],'order_id':pub['order_id'],'from':pub['service'],'to':handled['service'],'publish_source':{'file':pub['file'],'line':pub['line']},'handle_source':{'file':handled['file'],'line':handled['line']}})
 (dest/'message-correlations.json').write_text(json.dumps({'messages':dict(messages),'matched_deliveries':correlations,'unmatched_are_not_fabricated':True},indent=2))
 # Partial order from each service's retained log positions; topological sort event IDs.
 selected={e['event_id'] for e in correlations if e['order_id']==2};edges=set()
 for service in {x['service'] for d in messages.values() for k in ['publish','handle'] for x in d[k]}:
  sequence=sorted((x['line'],eid) for eid in selected for k in ['publish','handle'] for x in messages[eid][k] if x['service']==service)
  ids=list(dict.fromkeys(eid for _,eid in sequence))
  edges.update(zip(ids,ids[1:]))
 ordered=[];left=set(selected)
 while left:
  available=sorted(e for e in left if not any(t==e and f in left for f,t in edges))
  if not available:raise ValueError('Cyclic log-order evidence; do not invent global order')
  ordered.extend(available);left.difference_update(available)
 lines=['@startuml','skinparam defaultFontName PingFang SC','skinparam shadowing false','title eShop 订单 2｜真实跨服务事件交互','queue RabbitMQ']
 for name in ['OrderProcessor','Ordering.API','Catalog.API','PaymentProcessor']:lines.append('participant "'+name+'" as '+name.replace('.','_'))
 lines+=['note over OrderProcessor,PaymentProcessor','2026-11-17 新数据库、新服务进程。发布与处理按事件 UUID 连接。','图中总次序是各服务日志偏序的一种拓扑排列，不宣称精确的跨服务时间。','end note']
 for eid in ordered:
  records=[c for c in correlations if c['event_id']==eid];pub=records[0]
  lines.append(pub['from'].replace('.','_')+' ->> RabbitMQ : '+pub['type']+'\\n'+eid[:8])
  for item in records:lines.append('RabbitMQ ->> '+item['to'].replace('.','_')+' : 相同事件 UUID / OrderId=2')
 lines.append('@enduml');folder=ROOT/'diagrams';folder.mkdir(exist_ok=True);(folder/'live-sequence.puml').write_text('\n'.join(lines)+'\n')
 print('Correlated real deliveries:',len(correlations),'normal-order events:',len(selected))
if __name__=='__main__':main()
