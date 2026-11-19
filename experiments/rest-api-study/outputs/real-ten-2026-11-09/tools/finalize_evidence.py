from pathlib import Path
import json,hashlib,subprocess,sys
from urllib.parse import urlsplit
from trace_to_behavior import generate,scenarios
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1]
products=[r['system'] for r in json.loads((O/'evidence/repository-scale.json').read_text())['systems']]
accepted=[];attempts=[];models=[];interfaces=[]
for name in products:
 runs=sorted((O/'evidence'/name).glob('*'))
 good=[]
 for p in runs:
  if not p.is_dir():continue
  c=json.loads((p/'cleanup.json').read_text()) if (p/'cleanup.json').exists() else {}
  passed=(p/'result.json').exists() and json.loads((p/'result.json').read_text()).get('passed')
  clean=bool(c) and not c.get('errors') and not c.get('remaining_running') and not (any(c['listening'].values()) if isinstance(c.get('listening'),dict) else c.get('listening'))
  attempts.append(dict(system=name,path=str(p.relative_to(O)),passed=bool(passed),clean=clean,failure=(p/'failure.txt').read_text() if (p/'failure.txt').exists() else None))
  if passed and clean:good.append(p)
 assert good,name+' has no accepted complete run'
 p=good[-1];source=p/'events.json';ev=json.loads(source.read_text());result=json.loads((p/'result.json').read_text());test=O/'tests'/('test_'+name+'_live.py')
 assert hashlib.sha256(test.read_bytes()).hexdigest()==result['test_sha256'],name+' executed test changed'
 selected=dict(system=name,source=str(source.relative_to(O)),sha256=hashlib.sha256(source.read_bytes()).hexdigest(),result=result,test=str(test.relative_to(O)),run=json.loads((p/'run.json').read_text()),cleanup=json.loads((p/'cleanup.json').read_text()),non_http_checks=[dict(pointer='/'+str(i),observation=r) for i,r in enumerate(ev) if r['kind']=='verified_non_http'])
 accepted.append(selected)
 previous_verified=-1
 snapshots={r['label']:(i,r) for i,r in enumerate(ev) if r['kind']=='state_snapshot'}
 for case,rows in scenarios(ev):
  dest=O/'models'/name/case;m=generate(source,dest,case);vi,vr=next((i,r) for i,r in enumerate(ev) if r['kind']=='verified' and r['case']==case)
  side=[dict(pointer='/'+str(i),observation=e) for i,e in enumerate(ev) if previous_verified<i<=vi and e['kind'] in ['fault_injection','recovery','database_read','task_database_snapshot','synthetic_audio_input']]
  previous_verified=vi
  states=[dict(pointer='/'+str(snapshots[label][0]),snapshot=snapshots[label][1]) for label in vr['facts'].get('state_labels',[])]
  v=subprocess.run([str(ROOT/'work/services-behavior-2026-11-04/validator/sysml-darwin-arm64'),'-no-record-cache','-validate',str(dest/'behavior.sysml')],capture_output=True,text=True,timeout=60)
  (dest/'validation.txt').write_text(v.stdout+v.stderr);assert v.returncode==0,(name,case,v.stdout,v.stderr)
  models.append(dict(system=name,case=case,source=selected['source'],evidence_sha256=m['evidence_sha256'],verification_pointer='/'+str(vi),test=selected['test'],test_sha256_at_run=result['test_sha256'],facts=vr['facts'],states=states,side_evidence=side,steps=m['steps'],model=str((dest/'behavior.json').relative_to(O)),sysml=str((dest/'behavior.sysml').relative_to(O))))
 for i,r in enumerate(ev):
  if r['kind']=='http':
   protocol='HTTP';operation=urlsplit(r['url']).path
   if name=='kanboard':protocol='JSON-RPC';operation=(r['request'] or {}).get('method',operation)
   elif name=='navidrome' and '/rest/' in operation:protocol='Subsonic'
   elif name=='freshrss':protocol='Google Reader compatible'
   interfaces.append(dict(system=name,method=r['method'],path=urlsplit(r['url']).path,protocol=protocol,operation=operation,status=r['status'],seconds=r['seconds'],source=selected['source'],pointer='/'+str(i)))
for file,value in [('accepted-model-sources',accepted),('run-attempts',attempts),('model-correspondence',models),('http-interface-observations',interfaces)]:
 (O/'evidence'/(file+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2))
print('accepted',len(accepted),'models',len(models),'requests',len(interfaces))
