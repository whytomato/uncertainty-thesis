"""Native AI admin proxy, real queue orders/DocumentDB, actual outage and restart."""
import sys,traceback,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
from pymongo import MongoClient
d=Deployment('aks-store',attach=True);e=Evidence(d,__file__);mc=MongoClient('mongodb://127.0.0.1:45300',username='username',password='password',tls=True,tlsAllowInvalidCertificates=True,serverSelectionTimeoutMS=10000)
def db(label,customer=None):
 q={} if customer is None else {'customerid':customer};rows=list(mc.orderdb.orders.find(q,{'_id':0}));e.record('database_read',database='DocumentDB orderdb.orders',query=q,rows=rows,label=label);return rows
try:
 for previous in sorted(d.dest.glob('test-*/events.json')):
  if previous.parent==e.dest or not (previous.parent/'failure.txt').exists():continue
  snapshots=[(i,x) for i,x in enumerate(json.loads(previous.read_text())) if x.get('kind')=='database_read' and x.get('label')=='before database restart']
  if snapshots:
   i,snapshot=snapshots[-1];expected=snapshot['rows'];customer=expected[0]['customerid'];e.record('state_snapshot',source=str(previous.relative_to(O)),pointer='/'+str(i),description='actual before-state from prior failed restart attempt',rows=expected);actual=db('recovered same-volume order from failed restart',customer);assert actual==expected
   status,order=e.http('GET','http://127.0.0.1:45309/order/'+expected[0]['orderid']);assert status==200 and order['status']==2;e.verified('previous_failed_restart_data_recovered',before_source=str(previous.relative_to(O)),before=expected,after=actual)
 e.record('database_runtime',build_info=mc.admin.command('buildInfo'),stats=mc.orderdb.command('dbStats'))
 s,products=e.http('GET','http://127.0.0.1:45380/api/products');assert s==200 and products
 before=db('before AI description');name='Research Pet Brush '+uuid.uuid4().hex[:6];s,b=e.http('POST','http://127.0.0.1:45381/api/ai/generate/description',{'name':name,'tags':['pet','brush']});assert s==200 and b.get('description') and name.lower() not in b['description'].lower() and not re.search(r'\b(pet|brush)\b',b['description'],re.I),(s,b)
 s,new=e.http('POST','http://127.0.0.1:45312/',{'id':0,'name':name,'price':12.50,'description':b['description'],'image':'/placeholder.png'});assert s in [200,201],(s,new)
 s,current=e.http('GET','http://127.0.0.1:45380/api/products');matches=[p for p in current if p['name']==name];assert len(matches)==1 and matches[0]['description']==b['description'];after=db('after AI description');assert before==after
 e.verified('deepseek_description_and_product_readback',description=b['description'],product=matches[0],orders_unchanged=True,storage_scope='product catalog is native in-memory; order database unchanged')
 customer='ai-order-'+uuid.uuid4().hex;product=matches[0];before=db('before order',customer);payload={'customerId':customer,'items':[{'productId':product['id'],'quantity':2,'price':product['price']}]};s,b=e.http('POST','http://127.0.0.1:45380/api/orders',payload);assert s==201;deadline=time.time()+60
 while time.time()<deadline:
  s,orders=e.http('GET','http://127.0.0.1:45309/order/fetch');matches=[r for r in orders or [] if r['customerId']==customer]
  if matches:break
  time.sleep(2)
 assert len(matches)==1;order=matches[0];after=db('order persisted',customer);assert len(after)==1 and after[0]['orderid']==order['orderId'];e.verified('queue_consumption_real_documentdb',before=before,after=after,order=order)
 for state in [1,2]:
  before=db('before status '+str(state),customer);order['status']=state;s,b=e.http('PUT','http://127.0.0.1:45309/order',order);assert s==200;after=db('after status '+str(state),customer);assert after[0]['status']==state;e.verified('order_status_'+str(state),before=before,after=after)
 before=db('before AI outage',customer);d.role('ai-service').stop(timeout=10);e.record('fault_injection',service='ai-service',action='stop')
 try:s,fail=e.http('POST','http://127.0.0.1:45381/api/ai/generate/description',{'name':name,'tags':['brush']});assert s>=500,(s,fail)
 finally:d.role('ai-service').start();time.sleep(5);e.record('recovery',service='ai-service',action='start')
 s,recovered=e.http('POST','http://127.0.0.1:45381/api/ai/generate/description',{'name':name,'tags':['brush']});assert s==200 and recovered.get('description');after=db('after AI outage recovery',customer);assert before==after;e.verified('ai_outage_visible_recovery_orders_unchanged',before=before,after=after,failed_response=fail,recovered=recovered)
 before=db('before database restart',customer);d.role('db').restart(timeout=20);e.record('restart',service='documentdb');deadline=time.time()+180
 while time.time()<deadline:
  try:
   if mc.admin.command('ping').get('ok'):break
  except Exception:pass
  time.sleep(3)
 after=db('after database restart',customer);assert before==after;s,order=e.http('GET','http://127.0.0.1:45309/order/'+after[0]['orderid']);assert s==200 and order['status']==2;e.verified('documentdb_restart_persistence',before=before,after=after,api_readback=order)
 e.finish(real_deepseek=True,excluded='image generation not accepted; product catalog remains in-memory')
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());raise
finally:mc.close();d.clean()
