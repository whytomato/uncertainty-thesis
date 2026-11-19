"""Offline acceptance of actual evidence, with durable results."""
import subprocess,sys,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];results=[]
for name,folder in [('ten_system',ROOT/'tests'),('petclinic',ROOT.parent/'petclinic-behavior/tests'),('eshop_domain',ROOT.parent/'eshop-uml-behavior/tests')]:
 command=[sys.executable,'-m','unittest','discover','-s',str(folder),'-p','test_*.py','-v'];r=subprocess.run(command,capture_output=True,text=True);output=r.stdout+r.stderr;dest=ROOT/'evidence'/('smoke-'+name+'.log');dest.write_text(output);results.append({'suite':name,'command':command,'returncode':r.returncode,'log':str(dest)});print(name,r.returncode,flush=True)
(ROOT/'evidence/smoke-results.json').write_text(json.dumps({'time':time.time(),'passed':all(x['returncode']==0 for x in results),'suites':results,'kind':'offline replay of preserved real service evidence; fresh live outcomes separately recorded'},indent=2));raise SystemExit(0 if all(x['returncode']==0 for x in results) else 1)
