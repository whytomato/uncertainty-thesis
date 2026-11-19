"""Run against original shopping processes; creates and cancels synthetic orders."""
import sys,uuid,urllib.parse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 root=Path(__file__).resolve().parents[1]
 e=Evidence(root/'evidence/shopping/events.json')
 s,products=e.request('GET','http://127.0.0.1:45420/api/v1/products');assert s==200 and len(products)>0
 p=products[0]
 body=dict(customerName='Research Verification',customerEmail='research@example.com',items=[dict(productId=p['id'],productName=p['name'],quantity=2,unitPrice=p['price'])])
 s,order=e.request('POST','http://127.0.0.1:45430/api/v1/orders',body);assert s in [200,201] and order['status']=='CREATED'
 url='http://127.0.0.1:45430/api/v1/orders/'+order['orderId']
 s,read=e.request('GET',url);assert s==200 and read==order
 s,cancel=e.request('DELETE',url);assert s==200 and cancel['status']=='CANCELLED'
 s,read=e.request('GET',url);assert s==200 and read['status']=='CANCELLED'
 e.verified('shopping_rest_order_cancel',orderId=order['orderId'],storage='original in-memory repository; not durable database')
 conversation=str(uuid.uuid4())
 query=urllib.parse.urlencode(dict(conversationId=conversation,userInput='Please use the products tool to list the current name, price and id of product 1. Do not place an order.'))
 s,reply=e.request('GET','http://127.0.0.1:45500/api/v1/agent?'+query,timeout=600)
 assert s==200,(s,reply)
 assert str(p['name']).lower() in reply.lower(),reply
 e.verified('shopping_agent_catalog',conversationId=conversation,expected_product=p)
 print('REST create/read/cancel and real Agent catalog verification passed')

if __name__ == "__main__":main()
