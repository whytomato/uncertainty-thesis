from pathlib import Path
import json,subprocess,hashlib
O=Path(__file__).resolve().parents[1];tool='/Users/whytomato/.agents/skills/archify/bin/archify.mjs';idx=json.loads((O/'evidence/figure-index.json').read_text());receipts=json.loads((O/"evidence/figure-receipts.json").read_text()) if (O/"evidence/figure-receipts.json").exists() else []
for item in idx:
 old=next((x for x in receipts if x['spec']==item['spec']),None)
 current_hash=hashlib.sha256((O/item['spec']).read_bytes()).hexdigest()
 if old and old['validation_exit']==0 and old['delivery_exit']==0 and old.get('spec_sha256')==current_hash:continue
 if old:receipts.remove(old)
 spec=O/item['spec'];out=O/item['html']
 v=subprocess.run(['node',tool,'validate','workflow',str(spec),'--quality','showcase','--json'],capture_output=True,text=True)
 d=subprocess.run(['node',tool,'deliver','workflow',str(spec),str(out),'--quality','showcase','--json'],capture_output=True,text=True) if v.returncode==0 else None
 row={'spec':item['spec'],'spec_sha256':current_hash,'validation_exit':v.returncode,'validation':json.loads(v.stdout),'delivery_exit':d.returncode if d else None,'delivery':json.loads(d.stdout) if d and d.stdout else None,'browser_review':'not performed: prior local-file browser access was denied; no alternate browser used'}
 receipts.append(row);(O/'evidence/figure-receipts.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2))
 print(spec.name,v.returncode,d.returncode if d else '-',flush=True)
 if v.returncode or (d and d.returncode):print('diagnostic retained in figure-receipts.json',flush=True)
