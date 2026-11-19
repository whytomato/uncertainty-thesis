"""Status/start/restart only the seven task-owned JVMs. Never stops databases/VM/Ollama."""
import argparse,json,os,pathlib,signal,subprocess,sys,time,urllib.request,urllib.error
import run_stack as stack
P=argparse.ArgumentParser(description=__doc__);P.add_argument('action',choices=['status','start','restart']);P.add_argument('modules',nargs='*',help='Explicit module names, or all. Restart requires explicit selection.');args=P.parse_args()
known={x[0]:x for x in stack.SPECS}
if args.action=='restart' and not args.modules:P.error('restart requires explicit module names or all')
names=list(known) if not args.modules or args.modules==['all'] else args.modules
if any(n not in known for n in names):P.error('Unknown module. Choose '+', '.join(known))
state=json.loads(stack.PIDS.read_text()) if stack.PIDS.exists() else {}
def owned(n):
 x=state.get(n)
 if not x:return False
 r=subprocess.run(['ps','-p',str(x['pid']),'-o','command='],capture_output=True,text=True)
 return r.returncode==0 and str(stack.REPO/n/'target/quarkus-app/quarkus-run.jar') in r.stdout and f'-Dquarkus.http.port={known[n][1]}' in r.stdout
if args.action=='status':
 result={}
 for n in names:
  row={'pid':state.get(n,{}).get('pid'),'owned_process_alive':owned(n),'url':f'http://127.0.0.1:{known[n][1]}'}
  try:
   with urllib.request.urlopen(row['url']+known[n][3],timeout=5) as r:row['http_status']=r.status
  except Exception as e:row['http_error']=str(e)
  result[n]=row
 print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(0 if all(x['owned_process_alive'] and x.get('http_status')==200 for x in result.values()) else 1)
if args.action=='restart':
 for n in names:
  if not owned(n):continue
  os.kill(state[n]['pid'],signal.SIGTERM)
  deadline=time.monotonic()+30
  while owned(n) and time.monotonic()<deadline:time.sleep(.25)
  if owned(n):raise RuntimeError(n+' did not exit gracefully; no force kill was issued')
subprocess.run([sys.executable,str(stack.OUT/'run_stack.py'),*names],check=True)
