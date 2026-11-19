"""Read the actual prior order's current trace; never combine unrelated trace services."""
import datetime,json,sys,time,urllib.parse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 out=Path(__file__).resolve().parents[1]/'evidence/otel'
 events=json.loads((out/'events.json').read_text())
 ident=next(x['facts']['order_id'] for x in events if x.get('case')=='otel_checkout_cart_cleared')
 query=urllib.parse.urlencode({'query.service_name':'frontend','query.start_time_min':(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=4)).isoformat(),'query.start_time_max':datetime.datetime.now(datetime.timezone.utc).isoformat(),'query.search_depth':200})
 e=Evidence(out/'trace-readback-events.json')
 status,raw=e.request('GET','http://127.0.0.1:45266/jaeger/ui/api/v3/traces?'+query);assert status==200
 chunks=[json.loads(l) for l in raw.splitlines()] if isinstance(raw,str) else [raw]
 records=[(r['resource'],s) for c in chunks for r in c['result']['resourceSpans'] for scope in r['scopeSpans'] for s in scope['spans']]
 ids={s['traceId'] for r,s in records if ident in json.dumps(s)};assert ids
 services=sorted({a['value']['stringValue'] for r,s in records if s['traceId'] in ids for a in r['attributes'] if a['key']=='service.name'})
 assert {'frontend','checkout','payment','shipping','cart','product-catalog'}.issubset(services),services
 e.verified('otel_strict_same_trace_readback',order_id=ident,trace_ids=sorted(ids),services=services,correlation='Order ID must occur in a span; service set restricted to those exact trace IDs')
 print('PASS: exact order',ident,'trace',sorted(ids),'services',services)
if __name__=='__main__':main()
