"""Astronomy Shop: original HTTP -> gRPC -> Valkey -> Kafka -> accounting PostgreSQL -> Jaeger."""
import json,os,subprocess,sys,time,uuid,datetime,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 e=Evidence(ROOT/'outputs/services-behavior-2026-11-04/evidence/otel/events.json');base='http://127.0.0.1:45200'
 docker=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker'];env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
 def run(*args):return subprocess.check_output(docker+list(args),env=env,timeout=30)
 s,html=e.request('GET',base);assert s==200
 s,products=e.request('GET',base+'/api/products?currencyCode=USD');assert s==200 and len(products)>0,products
 product=products[0]['id'];user='research-'+uuid.uuid4().hex
 s,cart=e.request('POST',base+'/api/cart',{'userId':user,'item':{'productId':product,'quantity':2}});assert s==200 and cart['items'][0]['quantity']==2,cart
 raw=run('exec','research-otel-valkey-cart-1','valkey-cli','--raw','HGET',user,'cart');assert product.encode() in raw,raw
 e.events.append(dict(kind='database_read',time=time.time(),store='Valkey',key=user,field='cart',protobuf_hex=raw.hex()));e.save()
 e.verified('otel_cart_valkey',user_id=user,product_id=product,quantity=2)
 payload=dict(userId=user,userCurrency='USD',address=dict(streetAddress='123 Research Street',city='Mountain View',state='CA',country='United States',zipCode='94043'),email='research@example.com',creditCard=dict(creditCardNumber='4242424242424242',creditCardCvv=123,creditCardExpirationYear=2030,creditCardExpirationMonth=12))
 s,order=e.request('POST',base+'/api/checkout?currencyCode=USD',payload);assert s==200 and order.get('orderId'),order
 ident=order['orderId'];assert order['items'][0]['item']['quantity']==2
 s,cart=e.request('GET',base+'/api/cart?sessionId='+user+'&currencyCode=USD');assert s==200 and cart['items']==[],cart
 assert product.encode() not in run('exec','research-otel-valkey-cart-1','valkey-cli','--raw','HGET',user,'cart')
 e.verified('otel_checkout_cart_cleared',order_id=ident)
 # Query original accounting schema; local PostgreSQL Unix socket peer connection.
 query='SELECT row_to_json(t) FROM (SELECT o.order_id,i.product_id,i.quantity FROM accounting."order" o JOIN accounting.orderitem i USING(order_id) WHERE o.order_id=\''+ident+'\') t;'
 deadline=time.monotonic()+60;rows=[]
 while time.monotonic()<deadline:
  text=run('exec','research-otel-astronomy-db-1','psql','-U','postgres','-d','astronomy_db','-tAc',query).decode()
  rows=[json.loads(x) for x in text.splitlines() if x.startswith('{')]
  if rows:break
  time.sleep(2)
 assert len(rows)==1 and rows[0]['quantity']==2 and rows[0]['product_id']==product,rows
 e.events.append(dict(kind='database_read',time=time.time(),store='PostgreSQL',schema='accounting',rows=rows));e.save()
 kafka=run('exec','research-otel-kafka-1','/opt/kafka/bin/kafka-get-offsets.sh','--bootstrap-server','kafka:9092','--topic','orders').decode()
 assert any(int(l.rsplit(':',1)[1])>0 for l in kafka.splitlines() if l.startswith('orders:')),kafka
 e.events.append(dict(kind='middleware_read',time=time.time(),store='Kafka',topic='orders',offsets=kafka));e.save()
 e.verified('otel_kafka_accounting_persistence',order_id=ident,accounting_rows=rows,kafka_offsets=kafka)
 # Trace evidence must name this order and contain actual downstream services.
 deadline=time.monotonic()+90;match=[]
 query=urllib.parse.urlencode({'query.service_name':'frontend','query.start_time_min':(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=1)).isoformat(),'query.start_time_max':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=2)).isoformat(),'query.search_depth':100})
 while time.monotonic()<deadline:
  s,traces=e.request('GET','http://127.0.0.1:45266/jaeger/ui/api/v3/traces?'+query);assert s==200,traces
  chunks=[json.loads(line) for line in traces.splitlines()] if isinstance(traces,str) else [traces]
  match=[t['result'] for t in chunks if ident in json.dumps(t)]
  if match:break
  time.sleep(3)
 assert match,'No Jaeger trace was correlated to the tested order'
 # One streamed chunk can contain MANY unrelated traces. Correlate at span level.
 trace_ids=sorted({s['traceId'] for t in match for r in t.get('resourceSpans',[]) for scope in r['scopeSpans'] for s in scope['spans'] if ident in json.dumps(s)})
 assert trace_ids,'Order ID was not present in an actual span'
 services=sorted({a['value']['stringValue'] for t in match for r in t.get('resourceSpans',[]) if any(s['traceId'] in trace_ids for scope in r['scopeSpans'] for s in scope['spans']) for a in r['resource']['attributes'] if a['key']=='service.name'})
 assert {'frontend','checkout','payment','shipping','cart'}.issubset(services),services
 e.verified('otel_order_trace_correlated',order_id=ident,trace_ids=trace_ids,services=services)
 print('PASS: order',ident,'PostgreSQL accounting + Kafka + trace services',services)
if __name__=='__main__':main()
