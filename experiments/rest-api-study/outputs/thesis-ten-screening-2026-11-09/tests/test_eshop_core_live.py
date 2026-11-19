"""Original OAuth + gRPC basket + REST order + original RabbitMQ processors + SQL readback."""
from pathlib import Path
import os,sys,time,json,uuid,subprocess
import requests,grpc
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'outputs/services-behavior-2026-11-04/tests/generated'))
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'outputs/services-behavior-2026-11-04/tools'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import basket_pb2 as pb,basket_pb2_grpc as rpc
from eshop_live_auth import token
from common import Deployment,Evidence
def main():
 root=Path(__file__).resolve().parents[3];d=Deployment('eshop',attach=True);e=Evidence(d,__file__)
 access,user,session=token(root,e,'orders',5224)
 basket_access,basket_user,session=token(root,e,'basket',5221,session);assert user==basket_user
 def http(method,url,body=None,headers=None):
  start=time.time();r=session.request(method,url,json=body,headers=headers,timeout=30);end=time.time()
  try:response=r.json()
  except ValueError:response=r.text
  e.events.append(dict(kind='http',start=start,end=end,seconds=end-start,method=method,url=url,status=r.status_code,request=body,response=response));e.save();return r.status_code,response
 s,catalog=http('GET','http://localhost:5222/api/catalog/items?api-version=1.0');assert s==200;item=catalog['data'][0]
 channel=grpc.insecure_channel('localhost:5221');client=rpc.BasketStub(channel);meta=[('authorization','Bearer '+basket_access)]
 before=client.GetBasket(pb.GetBasketRequest(),metadata=meta,timeout=20)
 if before.items:
  prior=[x for p in d.dest.glob('test-*/events.json') if p.parent!=e.dest for x in json.loads(p.read_text()) if x.get('kind')=='verified' and x.get('case')=='eshop_identity_and_grpc_basket' and x.get('facts',{}).get('subject')==user]
  assert prior and len(before.items)==1 and before.items[0].product_id==item['id'] and before.items[0].quantity==2,'Existing basket is not proven to belong to this experiment'
  e.record('recovery',action='reuse exact basket created by prior failed smoke',source_subject=user)

 start=time.time();updated=before if before.items else client.UpdateBasket(pb.UpdateBasketRequest(items=[pb.BasketItem(product_id=item['id'],quantity=2)]),metadata=meta,timeout=20);end=time.time()
 assert len(updated.items)==1 and updated.items[0].quantity==2
 read=client.GetBasket(pb.GetBasketRequest(),metadata=meta,timeout=20);assert read==updated
 e.events.append(dict(kind='grpc',start=start,end=end,service='BasketApi.Basket',method='UpdateBasket/GetBasket',product_id=item['id'],quantity=2,verified=True));e.save()
 e.verified('eshop_identity_and_grpc_basket',subject=user,productId=item['id'],quantity=2,created_this_attempt=not bool(before.items))
 headers={'Authorization':'Bearer '+access,'x-requestid':str(uuid.uuid4())}
 s,previous=http('GET','http://localhost:5224/api/orders/?api-version=1.0',headers=headers);assert s==200
 old={o['orderNumber'] for o in previous}
 before_sql=e.sql('SELECT \"Id\",\"OrderStatus\" FROM ordering.orders ORDER BY \"Id\"',db='orderingdb',role='postgres',label='before new order')
 payload=dict(userId=user,userName='alice',city='Research City',street='1 Research Road',state='Research',country='Test',zipCode='00000',cardNumber='XXXXXXXXXXXX0005',cardHolderName='Research User',cardExpiration='2029-12-31T00:00:00Z',cardSecurityNumber='000',cardTypeId=1,buyer=user,items=[dict(id=str(uuid.uuid4()),productId=item['id'],productName=item['name'],unitPrice=item['price'],oldUnitPrice=0,quantity=2,pictureUrl='')])
 s,b=http('POST','http://localhost:5224/api/orders/?api-version=1.0',payload,headers);assert s==200,b
 deadline=time.monotonic()+150;seen=[]
 while time.monotonic()<deadline:
  s,orders=http('GET','http://localhost:5224/api/orders/?api-version=1.0',headers=headers);assert s==200
  created=[o for o in orders if o['orderNumber'] not in old]
  if created:
   assert len(created)==1,created
   order=created[0];state=order['status']
   if not seen or seen[-1]!=state:seen.append(state)
   if state.lower()=='paid':break
   if state.lower()=='cancelled':raise AssertionError('Order cancelled: '+str(order))
  time.sleep(3)
 else:raise AssertionError('Order did not reach Paid: '+str(seen))
 number=order['orderNumber'];s,details=http('GET',f'http://localhost:5224/api/orders/{number}?api-version=1.0',headers=headers);assert s==200
 basket=client.GetBasket(pb.GetBasketRequest(),metadata=meta,timeout=20);assert not basket.items
 stored=e.sql('SELECT * FROM ordering.orders WHERE \"Id\"='+str(int(number)),db='orderingdb',role='postgres',label='actual Paid order')[0];assert stored['OrderStatus']=='Paid',stored
 e.events.append(dict(kind='database_read',database='PostgreSQL',table='ordering.orders',record=stored));e.save()
 e.verified('eshop_order_processors_sql_and_basket_clear',order_id=number,statuses_observed=seen,final_status=stored['OrderStatus'],basket_empty=True,payment_boundary='Original PaymentProcessor simulation; no external charge')
 e.finish(real_deepseek=False,core_dependencies=True)
 print('Original OAuth, gRPC, queue processors and SQL readback passed:',number,seen)
if __name__=='__main__':main()
