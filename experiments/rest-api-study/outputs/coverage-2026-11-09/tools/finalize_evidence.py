"""Select successful immutable runs; retain partial attempts separately; map HTTP to observed state."""
from support import *
from trace_to_behavior import generate, scenarios
all_runs=[];accepted=[];models=[]
for system in ['smartfix','gitea']:
 runs=sorted((OUT/'evidence').glob(system+'-*'))
 good=[p for p in runs if (p/'result.json').exists() and json.loads((p/'result.json').read_text())['passed']]
 assert good,system
 chosen=good[-1]
 for p in runs:
  if not p.is_dir():continue
  all_runs.append({'system':system,'path':str(p.relative_to(OUT)),'completed':(p/'result.json').exists(),'selected':p==chosen,'cleanup':json.loads((p/'cleanup.json').read_text()) if (p/'cleanup.json').exists() else None})
 source=chosen/'events.json';events=json.loads(source.read_text());snapshots={r['label']:(i,r) for i,r in enumerate(events) if r['kind']=='state_snapshot'}
 result=json.loads((chosen/'result.json').read_text())
 test=OUT/'tests'/('test_'+system+'_database_recovery_live.py')
 assert result['test_sha256']==hashlib.sha256(test.read_bytes()).hexdigest(), 'tested file changed'
 accepted.append({'system':system,'source':str(source.relative_to(OUT)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'result':result,'test':str(test.relative_to(OUT)),'non_http_checks':[{'pointer':'/'+str(i),'observation':r} for i,r in enumerate(events) if r['kind']=='verified_non_http']})
 for case,rows in scenarios(events):
  dest=OUT/'models'/system/case
  model=generate(source,dest,case)
  verify=next((i,r) for i,r in enumerate(events) if r['kind']=='verified' and r['case']==case)
  labels=verify[1]['facts'].get('state_labels',[])
  states=[{'pointer':'/'+str(snapshots[label][0]),'snapshot':snapshots[label][1]} for label in labels]
  v=subprocess.run([ROOT/'work/services-behavior-2026-11-04/validator/sysml-darwin-arm64','-no-record-cache','-validate',dest/'behavior.sysml'],text=True,capture_output=True,timeout=60)
  (dest/'validation.txt').write_text(v.stdout+v.stderr);assert v.returncode==0,(case,v.stdout,v.stderr)
  models.append({'system':system,'case':case,'model':str((dest/'behavior.json').relative_to(OUT)),'sysml':str((dest/'behavior.sysml').relative_to(OUT)),'source':str(source.relative_to(OUT)),'evidence_sha256':model['evidence_sha256'],'test':str(test.relative_to(OUT)),'test_sha256_at_run':result['test_sha256'],'verification_pointer':'/'+str(verify[0]),'facts':verify[1]['facts'],'steps':model['steps'],'states':states,'scope':'observed serial HTTP only; state snapshots independently observed; no invented internal branch/transaction'})
(OUT/'evidence/accepted-model-sources.json').write_text(json.dumps(accepted,ensure_ascii=False,indent=2))
(OUT/'evidence/model-correspondence.json').write_text(json.dumps(models,ensure_ascii=False,indent=2))
(OUT/'evidence/run-attempts.json').write_text(json.dumps(all_runs,ensure_ascii=False,indent=2))
print('validated models',len(models),'non-HTTP checks',sum(len(r['non_http_checks']) for r in accepted))
