"""Original frontend proxy -> order queue -> make-line -> actual DocumentDB."""
from pathlib import Path
import sys,time,uuid,json
from pymongo import MongoClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 root=Path(__file__).resolve().parents[3];e=Evidence(root/'outputs/services-behavior-2026-11-04/evidence/aks-store/events.json')
 s,html=e.request('GET','http://127.0.0.1:45380');assert s==200 and '<html' in html
 s,products=e.request('GET','http://127.0.0.1:45380/api/products');assert s==200 and products,products
 product=products[0];customer='research-'+uuid.uuid4().hex
 payload={'customerId':customer,'items':[{'productId':product['id'],'quantity':2,'price':product['price']}]}
 s,b=e.request('POST','http://127.0.0.1:45380/api/orders',payload);assert s==201,b
 deadline=time.monotonic()+40
 while time.monotonic()<deadline:
  s,orders=e.request('GET','http://127.0.0.1:45309/order/fetch');assert s==200,orders
  matches=[o for o in (orders or []) if o['customerId']==customer]
  if matches:break
  time.sleep(1)
 else:raise AssertionError('Queue message did not become a persisted order')
 assert len(matches)==1;order=matches[0];assert order['status']==0 and order['items']==payload['items']
 config=json.load(open(root/'work/services-behavior-2026-11-04/config/aks.compose.json'))
 args=config['services']['documentdb']['command'];username=args[args.index('--username')+1];password=args[args.index('--password')+1]
 client=MongoClient('mongodb://127.0.0.1:45300',username=username,password=password,tls=True,tlsAllowInvalidCertificates=True,serverSelectionTimeoutMS=10000)
 stored=list(client.orderdb.orders.find({'customerid':customer},{'_id':0}));assert len(stored)==1 and stored[0]['orderid']==order['orderId'],stored
 e.events.append(dict(kind='database_read',database='DocumentDB',collection='orderdb.orders',records=stored));e.save()
 e.verified('aks_original_frontend_queue_database',orderId=order['orderId'],customerId=customer)
 for state in [1,2]:
  order['status']=state;s,b=e.request('PUT','http://127.0.0.1:45309/order',order);assert s==200,b
  s,read=e.request('GET','http://127.0.0.1:45309/order/'+order['orderId']);assert s==200 and read['status']==state,read
  persisted=client.orderdb.orders.find_one({'orderid':order['orderId']},{'_id':0});assert persisted['status']==state
  e.events.append(dict(kind='database_read',database='DocumentDB',record=persisted));e.save()
  e.verified('aks_order_state_'+str(state),orderId=order['orderId'],status=state)
 print('Original queue, DB persistence and Pending->Processing->Complete verified:',order['orderId'])
if __name__=='__main__':main()
