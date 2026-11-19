"""Real probe positive and negative controls, using tools already in the image."""
import json,os,subprocess,time
from pathlib import Path
def main():
 root=Path(__file__).resolve().parents[3];w=root/'work/services-behavior-2026-11-04'
 cfg=json.loads((w/'config/aks.compose.json').read_text())
 command=cfg['services']['product-service']['healthcheck']['test'][1:]
 command[-1]=command[-1].replace('$$','$')
 docker=[str(root/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp','services-lab','docker','exec','research-aks-product-service-1']
 rows=[]
 for path,expected in [('/health',0),('/not-a-real-health-route',1)]:
  cmd=command[:-1]+[command[-1].replace('GET /health ','GET '+path+' ')]
  r=subprocess.run(docker+cmd,capture_output=True,text=True,env=os.environ|{'LIMA_HOME':str(root/'work/lima')},timeout=15)
  rows.append(dict(path=path,exit_code=r.returncode));assert r.returncode==expected,rows
 (root/'outputs/services-behavior-2026-11-04/evidence/aks-store/health-probe-controls.json').write_text(json.dumps({'time':time.time(),'results':rows},indent=2))
 print('PASS: HTTP 200 accepted and HTTP 404 rejected by actual container probe')
if __name__=='__main__':main()
