"""Live source-built Agent (VCR off), original shop, Valkey, Kafka and accounting PG."""
import sys,traceback,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
d=Deployment('otel',attach=True);e=Evidence(d,__file__);shop='http://127.0.0.1:45200';agent='http://127.0.0.1:47410/prompt'
def ask(prompt):
 s,result=e.http('POST',agent,{'message':prompt,'history':[]},timeout=240);assert s==200,(s,result);return result

def tools(result,name):
 return [m for m in result['response']['messages'] if m.get('type')=='tool' and m.get('name')==name]
def cache(user,label):
 r=d.role('valkey-cart').exec_run(['valkey-cli','--raw','HGET',user,'cart']);assert r.exit_code==0;e.record('database_read',database='Valkey',query=['HGET',user,'cart'],protobuf_hex=r.output.hex(),label=label);return r.output
try:
 s,products=e.http('GET',shop+'/api/products?currencyCode=USD');assert s==200 and products;product=products[0]['id'];user='agent-'+uuid.uuid4().hex
 before=cache(user,'before model add');assert product.encode() not in before
 result=ask(f'Use add_to_cart exactly once to add quantity 2 of product {product} to user {user}. Do not checkout or clear the cart.');assert tools(result,'add_to_cart'),result
 s,cart=e.http('GET',shop+'/api/cart?sessionId='+user+'&currencyCode=USD');assert s==200 and cart['userId']==user and any(x['productId']==product and x['quantity']==2 for x in cart['items']);after=cache(user,'after model add');assert product.encode() in after;e.verified('agent_tool_cart_write_valkey',user=user,product=product,before_hex=before.hex(),after_hex=after.hex(),api_readback=cart,tool_messages=tools(result,'add_to_cart'))
 before=cache(user,'before model read');result=ask(f'Use get_cart once to read the cart of user {user}, currency USD. Do not modify anything.');messages=tools(result,'get_cart');assert len(messages)==1;tool_cart=json.loads(messages[0]['content']);assert tool_cart['userId']==user and any(x['productId']==product and x['quantity']==2 for x in tool_cart['items']),tool_cart;after=cache(user,'after model read');assert before==after;e.verified('agent_cart_read_matches_database',tool_cart=tool_cart,cache_unchanged=True)
 before=cache(user,'before cart service outage');d.role('cart').stop(timeout=10);e.record('fault_injection',service='cart',action='stop original gRPC service')
 try:
  result=ask(f'Use add_to_cart exactly once to add quantity 1 of product {product} to user {user}. If the tool fails, report the error and do not retry.');messages=tools(result,'add_to_cart');assert messages and any('error' in x['content'].lower() for x in messages),result;failed=cache(user,'during cart service outage');assert failed==before
 finally:d.role('cart').start();e.record('recovery',service='cart',action='start');time.sleep(5)
 # Diagnostic reproduction: do not retry the failed mutation. Observe its late commit.
 deadline=time.time()+90
 while time.time()<deadline:
  s,cart=e.http('GET',shop+'/api/cart?sessionId='+user+'&currencyCode=USD')
  if s==200 and any(x['productId']==product and x['quantity']==3 for x in cart['items']):break
  time.sleep(3)
 else:raise AssertionError('Late commit not reproduced within 90 seconds: '+str(cart))
 after=cache(user,'after recovery without retry');assert after!=before
 e.verified('observed_timeout_late_commit_without_retry',before_hex=before.hex(),during_failure_hex=failed.hex(),after_hex=after.hex(),recovered_cart=cart,acceptance='DEFECT REPRODUCED: failed tool call later commits; retry safety NOT accepted',mutation_retry_count=0)

 before_orders=e.sql('SELECT order_id FROM accounting."order" ORDER BY order_id',db='astronomy_db',role='astronomy-db',label='before checkout orders')
 payload=dict(userId=user,userCurrency='USD',address=dict(streetAddress='123 Research Street',city='Mountain View',state='CA',country='United States',zipCode='94043'),email='research@example.com',creditCard=dict(creditCardNumber='4242424242424242',creditCardCvv=123,creditCardExpirationYear=2030,creditCardExpirationMonth=12))
 s,order=e.http('POST',shop+'/api/checkout?currencyCode=USD',payload);assert s==200 and order.get('orderId');ident=order['orderId'];assert re.fullmatch(r'[a-f0-9-]+',ident) and ident not in {x['order_id'] for x in before_orders};deadline=time.time()+75;rows=[]
 while time.time()<deadline:
  rows=e.sql('SELECT o.order_id,i.product_id,i.quantity FROM accounting."order" o JOIN accounting.orderitem i USING(order_id) WHERE o.order_id=\''+ident+'\'',db='astronomy_db',role='astronomy-db',label='accounting asynchronous readback')
  if rows:break
  time.sleep(3)
 assert len(rows)==1 and rows[0]['quantity']==3 and rows[0]['product_id']==product;cleared=cache(user,'after checkout');assert product.encode() not in cleared
 r=d.role('kafka').exec_run(['/opt/kafka/bin/kafka-get-offsets.sh','--bootstrap-server','kafka:9092','--topic','orders'],environment={'KAFKA_HEAP_OPTS':'-Xms32m -Xmx128m'});assert r.exit_code==0;e.record('middleware_read',store='Kafka',topic='orders',offsets=r.output.decode());e.verified('ai_cart_checkout_accounting_and_clear',order_id=ident,accounting=rows,cart_cleared=True,payment_boundary='original payment simulator, no real charge')
 e.finish(real_deepseek=True,VCR=False,agent_source_commit='85c2cb253ae3519ef2b3a02984c32614106de5ea',shop_source_image_consistency=False)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
# Leave the same system up on a failure for diagnosis; explicit final clean follows evidence collection.
