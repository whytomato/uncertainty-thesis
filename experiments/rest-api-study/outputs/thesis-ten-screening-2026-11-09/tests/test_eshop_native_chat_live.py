"""Original ChatState and service clients, real OAuth/gRPC/HTTP/Redis/DeepSeek; no UI acceptance claim."""
import sys,traceback,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
sys.path.insert(0,str(ROOT/'outputs/services-behavior-2026-11-04/tools'));from eshop_live_auth import token
d=Deployment('eshop',attach=True);e=Evidence(d,__file__);w=ROOT/'work/services-behavior-2026-11-04';project=O/'tests/eshop-native-chat';env=os.environ|{'DOTNET_ROOT':str(w/'dotnet'),'DOTNET_CLI_HOME':str(w/'dotnet-home')}
def cache(label):
 r=d.role('redis').exec_run(['sh','-c','export REDISCLI_AUTH="$REDIS_PASSWORD"; exec redis-cli -p 6380 --raw GET "$1"','--','/basket/'+subject]);assert r.exit_code==0;value=r.output.decode().strip();e.record('database_read',database='Redis',key='/basket/'+subject,value=value,label=label);return value

def ask(prompt,bad=False):
 start=time.time();p=subprocess.run([str(w/'dotnet/dotnet'),str(project/'bin/Debug/net10.0/ChatSmoke.dll')],input=json.dumps(dict(subject=subject,access=access,prompt=prompt,rejectCredential=bad))+'\n',capture_output=True,text=True,env=env,timeout=300);assert p.returncode==0,(p.stdout+p.stderr)[-2500:];last=None
 for line in p.stdout.splitlines():
  try:r=json.loads(line)
  except ValueError:continue
  if r.get('kind')=='http':r['seconds']=r['end']-r['start'];e.record(**r)
  elif r.get('kind')=='native_chat_result':last=r
 assert last;e.record('native_component_call',component='original WebApp.Chatbot.ChatState',start=start,end=time.time(),response=last);return last
try:
 p=subprocess.run([str(w/'dotnet/dotnet'),'build',str(project/'ChatSmoke.csproj'),'--nologo','--no-restore'],capture_output=True,text=True,env=env);(e.dest/'build.log').write_text(p.stdout+p.stderr);assert p.returncode==0
 access,subject,session=token(ROOT,e,'basket',5221);before=cache('before native chat');assert not before,'Refusing to overwrite existing basket'
 s,c=e.http('GET','http://localhost:5222/api/catalog/items?api-version=1.0');assert s==200;product=c['data'][0]['id']
 failed=ask('Please search the catalog for a waterproof jacket.',True);assert any('unexpected error' in m['text'].lower() for m in failed['messages']);after=cache('after rejected provider credential');assert before==after;e.verified('native_chat_provider_error_no_basket_write',before=before,after=after,response=failed,scope='original ChatState catch returns apology; no UI claim')
 result=ask(f'First search the catalog for waterproof mountain jacket. Then use AddToCart exactly once to add product ID {product} to my basket. Do not add any other item.');after=cache('after real model tool add');stored=json.loads(after);assert len(stored['Items'])==1 and stored['Items'][0]['ProductId']==product and stored['Items'][0]['Quantity']==1,stored;assert any('/withsemanticrelevance' in x.get('url','') for x in e.events if x['kind']=='http');e.verified('native_chat_real_search_and_grpc_cart_write',before=before,after=stored,response=result,scope='original compiled ChatState/BasketState/CatalogService called by smoke; not browser UI acceptance')
 e.finish(real_deepseek=True,native_components=True,ui_accepted=False)
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());d.logs();raise
