from pathlib import Path
import sys,uuid,urllib.parse,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 root=Path(__file__).resolve().parents[1]; explicit='--explicit' in sys.argv
 e=Evidence(root/('evidence/shopping/agent-order-explicit-events.json' if explicit else 'evidence/shopping/agent-order-events.json'))
 email='agent-'+uuid.uuid4().hex[:8]+'@example.com';conversation=str(uuid.uuid4())
 s,p=e.request('GET','http://127.0.0.1:45420/api/v1/products/1');assert s==200
 prompt=f'Create exactly one order now for customer Research Agent, email {email}, quantity 1 of product id 1. Use the actual catalog name and price. I confirm this local test order. Use the order tool and report the order id.'
 if explicit:
  prompt='Please call createOrder exactly once with this data, then return its orderId: '+json.dumps(dict(customerName='Research Agent',customerEmail=email,items=[dict(productId=1,productName=p['name'],quantity=1,unitPrice=p['price'])]))
 query=urllib.parse.urlencode(dict(conversationId=conversation,userInput=prompt))
 s,reply=e.request('GET','http://127.0.0.1:45500/api/v1/agent?'+query,timeout=600)
 s2,orders=e.request('GET','http://127.0.0.1:45430/api/v1/orders')
 match=[o for o in orders if o['customerEmail']==email]
 assert s==200 and s2==200 and len(match)==1,(s,reply,match)
 order=match[0];assert order['status']=='CREATED' and len(order['items'])==1
 item=order['items'][0];assert item['productId']==1 and item['unitPrice']==p['price'] and item['quantity']==1
 assert order['orderId'] in reply,reply
 e.verified('shopping_agent_order_readback',conversationId=conversation,orderId=order['orderId'],original_catalog=p)
 print('Real Agent order persisted in original order repository and read back:',order['orderId'])

if __name__ == "__main__":main()
