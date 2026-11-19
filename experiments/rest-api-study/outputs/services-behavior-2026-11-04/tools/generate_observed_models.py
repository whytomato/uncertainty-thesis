"""Regenerate only verified recorded scenarios; retain rejection reasons."""
from pathlib import Path
import json,subprocess
import trace_to_behavior as g
out=Path(__file__).resolve().parents[1];root=out.parents[1]
files=[out/p for p in json.loads((out/'evidence/accepted-model-sources.json').read_text())['files']]
index=[]
for f in files:
 document=json.loads(f.read_text());events=document.get('events',[]) if isinstance(document,dict) else document
 cases=[x['case_id'] for x in document['cases']] if isinstance(document,dict) and 'cases' in document else [n for n,_ in g.scenarios(events)]
 for case in cases:
  dest=out/'models'/f.parent.name/(f.stem+'-'+g.ident(case));row={'source':str(f.relative_to(out)),'case':case}
  try:
   m=g.generate(f,dest,case)
   p=subprocess.run([str(root/'work/services-behavior-2026-11-04/validator/sysml-darwin-arm64'),'-no-record-cache','-validate',str(dest/'behavior.sysml')],capture_output=True,text=True,timeout=30)
   row.update(model=str((dest/'behavior.sysml').relative_to(out)),steps=len(m['steps']),validator_exit=p.returncode,validation_output=p.stdout+p.stderr)
  except Exception as exc:row['rejected']=str(exc)
  index.append(row)
(out/'models/index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
print('Validated models:',sum(x.get('validator_exit')==0 for x in index),'Rejected:',sum('rejected' in x for x in index))
