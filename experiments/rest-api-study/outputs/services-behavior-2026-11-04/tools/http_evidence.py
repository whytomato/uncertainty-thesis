import copy
import json,time,urllib.request,urllib.error
from pathlib import Path
class Evidence:
 def __init__(self,output):
  self.path=Path(output);self.path.parent.mkdir(parents=True,exist_ok=True);self.events=[]
 def save(self):self.path.write_text(json.dumps(self.events,ensure_ascii=False,indent=2))
 def request(self,method,url,body=None,timeout=300):
  start=time.time();data=None if body is None else json.dumps(body).encode()
  req=urllib.request.Request(url,data=data,method=method,headers={'Content-Type':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=timeout) as r:status,raw=r.status,r.read()
  except urllib.error.HTTPError as e:status,raw=e.code,e.read()
  except Exception as e:
   self.events.append(dict(kind='transport_error',time=time.time(),url=url,error=str(e)));self.save();raise
  try:response=json.loads(raw)
  except (ValueError,UnicodeError):response=raw.decode(errors='replace')
  end=time.time()
  self.events.append(dict(kind='http',start=start,end=end,time=end,seconds=end-start,method=method,url=url,status=status,request=copy.deepcopy(body),response=copy.deepcopy(response)));self.save()
  return status,response
 def verified(self,case,**facts):
  self.events.append(dict(kind='verified',case=case,time=time.time(),facts=facts));self.save()
