"""Render only OTLP parent-span relationships actually present in one saved trace."""
import json,collections,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 base=ROOT/'systems/otel';d=base/(base/'LATEST').read_text().strip();traces=collections.defaultdict(dict)
 for line in (d/'jaeger-traces.json').read_text().splitlines():
  root=json.loads(line)['result']
  for resource in root['resourceSpans']:
   attrs={a['key']:a['value'] for a in resource['resource']['attributes']};name=attrs['service.name']['stringValue']
   for scope in resource.get('scopeSpans',[]):
    for span in scope['spans']:traces[span['traceId']][span['spanId']]=span|{'service':name}
 # Select the richest checkout/accounting trace, retain missing parents instead of joining by time.
 selected=max(traces.values(),key=lambda t:(sum(s['service'] in ['checkout','accounting','cart','payment','shipping'] for s in t.values()),len({s['service'] for s in t.values()})))
 ids={name:'p'+str(i) for i,name in enumerate(sorted({s['service'] for s in selected.values()}))};relationships=[];missing=[]
 for sid,span in selected.items():
  parent=span.get('parentSpanId')
  if parent and parent not in selected:missing.append({'span':sid,'parent':parent})
  elif parent:
   p=selected[parent]
   if p['service']!=span['service']:relationships.append({'from':p['service'],'to':span['service'],'operation':span['name'],'span_id':sid,'parent_span_id':parent,'start':span['startTimeUnixNano']})
 if not relationships:raise ValueError('No observed cross-service parent relationships')
 lines=['@startuml','skinparam defaultFontName PingFang SC','title OTel｜实际 trace 的跨服务父子关系']
 for name,ident in ids.items():lines.append('participant "'+name+'" as '+ident)
 lines+=['note over '+list(ids.values())[0]+','+list(ids.values())[-1],'消息箭头仅由同一 traceId 的 parentSpanId 连接。','展示顺序按记录时间排列；不从时间先后推断缺失调用。','end note']
 for r in sorted(relationships,key=lambda x:int(x['start'])):lines.append(ids[r['from']]+' -> '+ids[r['to']]+' : '+r['operation'].replace('\n',' ')+'\\nspan '+r['span_id'][:8])
 lines.append('@enduml');(base/'diagrams/trace-sequence.puml').write_text('\n'.join(lines)+'\n');(d/'span-correlations.json').write_text(json.dumps({'trace_id':next(iter(selected.values()))['traceId'],'edges':relationships,'missing_parents':missing},indent=2));print('Observed span links',len(relationships))
if __name__=='__main__':main()
