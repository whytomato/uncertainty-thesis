"""Collect only non-secret Aspire resource state. Raw describe output stays in memory."""
from pathlib import Path
import subprocess,os,json
def main():
 root=Path(__file__).resolve().parents[3];w=root/'work/services-behavior-2026-11-04'
 env=os.environ|{'DOTNET_ROOT':str(w/'dotnet'),'DOTNET_CLI_HOME':str(w/'dotnet-home')}
 args=[str(w/'dotnet/dotnet'),'dnx','--yes','aspire.cli@13.6.0','--','describe','--apphost',str(w/'repos/eshop/src/eShop.AppHost/eShop.AppHost.csproj'),'--format','Json','--non-interactive','--nologo']
 p=subprocess.run(args,capture_output=True,text=True,env=env,timeout=60);p.check_returncode()
 d=json.loads(p.stdout);rows=[{k:r.get(k) for k in ['name','displayName','resourceType','state','healthStatus','urls','volumes','relationships']} for r in d['resources']]
 (root/'outputs/services-behavior-2026-11-04/evidence/eshop/resources-current.json').write_text(json.dumps(rows,indent=2))
 print([(r['displayName'],r['state'],r['healthStatus']) for r in rows])
if __name__=='__main__':main()
