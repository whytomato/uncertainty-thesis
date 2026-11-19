"""Real upstream IdentityServer form login and implicit OAuth client.
Credentials are read from the upstream test fixture only in memory; never logged.
"""
from html.parser import HTMLParser
from urllib.parse import urlencode,urljoin,urlsplit,parse_qs
import re,time,json,base64,uuid
import requests
class Form(HTMLParser):
 def __init__(self):super().__init__();self.fields={};self.action=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='form':self.action=a.get('action')
  if tag=='input' and a.get('name') and a.get('type')=='hidden':self.fields[a['name']]=a.get('value','')
def token(root,e,scope,port,session=None):
 session=session or requests.Session()
 source=(root/'work/services-behavior-2026-11-04/repos/eshop/src/Identity.API/UsersSeed.cs').read_text()
 secret=re.search(r'CreateAsync\(alice,\s*"([^"]+)"\)',source).group(1)
 url='http://localhost:5223/connect/authorize?'+urlencode(dict(client_id=scope+'swaggerui' if scope=='basket' else 'orderingswaggerui',redirect_uri=f'http://localhost:{port}/swagger/oauth2-redirect.html',response_type='token',scope=scope,state=uuid.uuid4().hex))
 if scope=='basket':url=url.replace('basketswaggerui','basketswaggerui')
 method='GET';data=None
 for _ in range(12):
  start=time.time();r=session.request(method,url,data=data,allow_redirects=False,timeout=30);end=time.time()
  e.events.append(dict(kind='http',start=start,end=end,seconds=end-start,method=method,url=urlsplit(url)._replace(query='',fragment='').geturl(),status=r.status_code,request={'authentication_fields_redacted':True},response={'redirect':bool(r.headers.get('Location')),'body_bytes':len(r.content)}));e.save()
  location=r.headers.get('Location')
  if location:
   fragment=parse_qs(urlsplit(location).fragment)
   if 'access_token' in fragment:
    access=fragment['access_token'][0];claims=json.loads(base64.urlsafe_b64decode(access.split('.')[1]+'==='));return access,claims['sub'],session
   url=urljoin(url,location);method='GET';data=None;continue
  form=Form();form.feed(r.text)
  if r.status_code==200 and 'name="Password"' in r.text:
   data=form.fields|{'Username':'alice','Password':secret,'button':'login'};url=urljoin(url,form.action or url);method='POST';continue
  raise RuntimeError('OAuth flow stopped: '+str(r.status_code)+' '+urlsplit(url).path)
 raise RuntimeError('OAuth redirect limit exceeded')
