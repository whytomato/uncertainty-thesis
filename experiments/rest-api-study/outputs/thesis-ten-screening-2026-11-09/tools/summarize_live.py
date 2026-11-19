from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parents[1];sel=json.loads((O/'selection.json').read_text());attempts=[];images=[];good=[]
for p in sorted((O/'evidence/immich').glob('*')):
 if not p.is_dir() or not (p/'events.json').exists():continue
 ev=json.loads((p/'events.json').read_text());result=json.loads((p/'result.json').read_text()) if (p/'result.json').exists() else None
 test_at_start=next((e['sha256_at_start'] for e in ev if e['kind']=='executed_test'),None)
 passed=bool(result and result.get('passed') and result.get('ml_verified'))
 if passed:assert result['test_sha256']==test_at_start,'Executed test changed while running';good.append(result)
 attempts.append({'run':str(p.relative_to(O)),'strict_business_and_ml_pass':passed,'verified_cases':[e['case'] for e in ev if e['kind']=='verified'],'execution_test_sha256':test_at_start,'result':result,'failure':(p/'failure.txt').read_text() if (p/'failure.txt').exists() else None})
 for e in ev:
  if e['kind']=='image':
   labels=e.get('labels') or {};rev=labels.get('org.opencontainers.image.revision');match=None
   if 'immich-server:' in e['reference'] or 'immich-machine-learning:' in e['reference']:
    expected=next(s['source']['commit'] for s in sel['selected'] if s['system']=='immich');match=rev==expected if rev else None
   images.append({'run':p.name,'reference':e['reference'],'id':e['id'],'architecture':e.get('architecture'),'repo_digests':e['repo_digests'],'declared_version':labels.get('org.opencontainers.image.version'),'declared_revision':rev,'matches_fixed_app_commit':match,'limit':'OCI 声明与摘要可复核，但不是独立可复现构建证明。'})
for s in sel['selected']:
 if s['system']=='immich':s['runtime_status']='current_business_and_ml_partial_scope_pass' if good else 'current_run_incomplete';s['runtime_cases']=good[-1]['cases'] if good else []
(O/'selection.json').write_text(json.dumps(sel,ensure_ascii=False,indent=2))
for name,d in [('image-source-identity',images),('run-summary',attempts),('scope-and-progress',{'selected':10,'original_retained':6,'new_selected':4,'source_screened':10,'fresh_business_ml_pass_systems':['immich'] if good else [],'new_systems_not_executed':['onyx','weknora','wrenai'],'all_ten_dependencies_accepted':False,'status':'选择完成，完整依赖验收未完成；失败尝试保留。'})]:
 p=O/('' if name=='scope-and-progress' else 'evidence')/(name+'.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
print('strict Immich accepted runs',len(good),'attempts',len(attempts))
