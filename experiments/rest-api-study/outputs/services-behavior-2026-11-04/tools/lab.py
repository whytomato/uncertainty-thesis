"""Persistent entry point for existing local builds. Never resets data or fabricates missing providers."""
import argparse,json,os,subprocess,sys,datetime,shutil
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];W=ROOT/'work/services-behavior-2026-11-04'
PY=W/'venv/bin/python';LIMA=ROOT/'work/runtime/lima/bin/limactl'
ENV=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')}
SYSTEMS=['petclinic','travel','quarkus','boutique','aks-store','banking','eshop','otel','shopping','smartfix']
CONFIG={'boutique':'boutique','aks-store':'aks','banking':'banking-cosmos','otel':'otel'}
SMOKES={'petclinic':['test_petclinic_date_live.py'],'travel':['test_travel_live.py','test_travel_agent_live.py'],'boutique':['test_boutique_live.py'],'aks-store':['test_aks_live.py','test_aks_ai_live.py','test_aks_product_health_live.py'],'banking':['test_banking_gateway_live.py','test_banking_live.py','test_banking_risk_live.py'],'eshop':['test_eshop_live.py','test_eshop_bff_live.py'],'otel':['test_otel_live.py','test_otel_trace_readback.py'],'shopping':['test_shopping_live.py'],'smartfix':['test_smartfix_rag_live.py','test_smartfix_orchestration_live.py']}
def run(args):subprocess.run(list(map(str,args)),cwd=ROOT,env=ENV,check=True)
def start(system):
 if system in CONFIG:
  args=[LIMA,'shell','--workdir=/tmp','services-lab','docker','compose','-f',W/'config'/f'{CONFIG[system]}.compose.json','up','-d','--no-build']
  if system=='banking':
   print('Banking core only: Foundry worker and banker copilot remain BLOCKED until real Azure configuration is supplied.',flush=True)
   args+=['cosmos','redis','user-service','account-service','transaction-service','transfer-service','authority-service','event-processor','budget-service','ai-service','chatbot-service','account-opening-service','gateway','ui-app']
  run(args)
 elif system in ['petclinic','travel']:run([PY,Path('/Users/whytomato/Desktop/REST接口调研与实测/browser_demo.py'),system])
 elif system=='quarkus':run([PY,OUT/'quarkus/infra.py']);run([PY,OUT/'quarkus/run_stack.py'])
 else:run([PY,OUT/'tools'/f'start_{system}.py'])
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['start','status','smoke','models']);p.add_argument('--system',choices=['all']+SYSTEMS,default='all');a=p.parse_args()
 if a.action=='status':
  run([PY,OUT/'tools/collect_runtime.py'])
  snapshot=json.loads((OUT/'evidence/runtime-snapshot.json').read_text())
  for row in snapshot['endpoints']:print(row['system'],row['url'],'HTTP',row.get('status',row.get('error')))
  for row in snapshot['containers']:
   if row['state']['Status']!='running' or row.get('health')=='unhealthy':print('NOT READY:',row['name'],row['state']['Status'],row.get('health'))
  result=subprocess.run([str(PY),str(OUT/'tools/collect_eshop.py')],cwd=ROOT,env=ENV)
  if result.returncode:print('eShop resource state unavailable. This status command does not establish business acceptance.')
  return
 if a.action=='models':run([PY,OUT/'tools/generate_observed_models.py']);return
 selected=SYSTEMS if a.system=='all' else [a.system]
 if a.action=='start':
  for vm in ['travel-atlas','services-lab']:run([LIMA,'start','--tty=false',vm])
  # This swap file was provisioned after measured VM pressure; no host OS changes.
  run([LIMA,'shell','--workdir=/tmp','services-lab','sh','-c','if test -f /var/tmp/research-services.swap && ! grep -q research-services.swap /proc/swaps; then sudo swapon /var/tmp/research-services.swap; fi'])
  if 'travel' in selected:selected.remove('travel');selected.insert(0,'travel')
  for system in selected:start(system)
  print('Start commands finished. Run status and smoke; process startup is not business acceptance.');return
 archive=OUT/'evidence/archive'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');archive.mkdir(parents=True)
 # Preserve current evidence before tests update canonical files. Model hashes are regenerated afterward.
 for system in selected:
  source=OUT/'evidence'/system
  if source.is_dir():shutil.copytree(source,archive/system)
 failures=[]
 for system in selected:
  try:
   if system=='quarkus':run([ROOT/'work/runtime/quarkus-smoke-venv/bin/python',OUT/'quarkus/tests/test_business_live.py'])
   else:
    if system=='eshop':run([PY,OUT/'tools/collect_eshop.py'])
    for test in SMOKES[system]:run([PY,OUT/'tests'/test])
  except subprocess.CalledProcessError:failures.append(system)
 run([PY,OUT/'tools/generate_observed_models.py'])
 if failures:raise SystemExit('Failed systems: '+', '.join(failures))
 print('Selected core smoke tests passed; optional provider and known contract failures remain separately documented.')
if __name__=='__main__':main()
