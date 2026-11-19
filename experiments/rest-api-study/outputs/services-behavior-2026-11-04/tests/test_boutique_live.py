"""Original frontend HTTP flow and independent Redis readback; no real payment gateway."""
import json,os,re,subprocess,time
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/services-behavior-2026-11-04/evidence/boutique'
BASE='http://127.0.0.1:45100'

def main():
 OUT.mkdir(parents=True,exist_ok=True);events=[];session=requests.Session()
 def save(): (OUT/'events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2))
 def request(method,path,data=None):
  start=time.time();r=session.request(method,BASE+path,data=data,timeout=90,allow_redirects=False)
  record_data=dict(data or {})
  for key in ['credit_card_number','credit_card_cvv']:
   if key in record_data:record_data[key]='synthetic-upstream-test-value'
  events.append(dict(kind='http',time=time.time(),seconds=time.time()-start,method=method,url=BASE+path,status=r.status_code,request=record_data,response=r.text,location=r.headers.get('Location')));save();return r
 def redis_bytes(user):
  cmd=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker','exec','research-boutique-redis-cart-1','redis-cli','--raw','HGET',user,'data']
  raw=subprocess.check_output(cmd,env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')})
  events.append(dict(kind='database_read',time=time.time(),store='Redis',command=['HGET',user,'data'],protobuf_hex=raw.hex()));save();return raw
 home=request('GET','/');assert home.status_code==200,home.text[:300]
 product=re.search(r'href="/product/([^"]+)"',home.text).group(1)
 r=request('POST','/cart',{'product_id':product,'quantity':'2'});assert r.status_code==302,(r.status_code,r.text[:300])
 cart=request('GET','/cart');assert cart.status_code==200 and product in cart.text
 user=next(v for k,v in session.cookies.get_dict().items() if 'session' in k)
 before=redis_bytes(user);assert product.encode() in before
 events.append(dict(kind='verified',case='boutique_cart_redis_readback',time=time.time(),facts={'product':product,'quantity':2,'session':user}));save()
 form={'email':'research@example.com','street_address':'123 Test Street','zip_code':'94043','city':'Mountain View','state':'CA','country':'United States','credit_card_number':'4242424242424242','credit_card_expiration_month':'12','credit_card_expiration_year':'2030','credit_card_cvv':'123'}
 order=request('POST','/cart/checkout',form);assert order.status_code==200 and 'Your order is complete!' in order.text,(order.status_code,order.text[:400])
 order_id=re.search(r'Confirmation #\s*</div>\s*<div[^>]*>\s*([^<\s]+)',order.text).group(1)
 after=redis_bytes(user);assert product.encode() not in after
 cart=request('GET','/cart');assert cart.status_code==200 and 'cart is empty' in cart.text.lower(),cart.text[:300]
 events.append(dict(kind='verified',case='boutique_checkout_and_cart_clear',time=time.time(),facts={'order_id':order_id,'payment_boundary':'Original payment service validates test card and generates transaction id; no external payment processor','email_boundary':'Original email service mock; confirmation page does not prove delivered email'}));save()
 print('Original checkout succeeded; Redis cart cleared:',order_id)

if __name__=='__main__':main()
