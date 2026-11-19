from pathlib import Path
import json,hashlib,shutil,subprocess,sys,time
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1]
checks=[]
for pattern in ['test_screening_integrity.py','test_report_pagination.py']:
 r=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(O/'tests'),'-p',pattern,'-v'],capture_output=True,text=True)
 checks.append({'suite':pattern,'exit_code':r.returncode,'output':r.stdout+r.stderr})
(O/'evidence/report-validation.json').write_text(json.dumps({'time':time.time(),'exit_code':max(c['exit_code'] for c in checks),'checks':checks,'scope':'offline evidence integrity, pagination/navigation, model binding and metric regression; not business or browser tests'},ensure_ascii=False,indent=2));assert all(c['exit_code']==0 for c in checks)

files=[p for p in O.rglob('*') if p.is_file() and not any(x in p.parts for x in ['__pycache__','bin','obj']) and p.name not in ['package-manifest.json','desktop-delivery.json']]
manifest={str(p.relative_to(O)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files}
(O/'package-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
dest=Path('/Users/whytomato/Desktop/REST接口调研与实测/2026-11-09-十套样本筛选与实测复核')
if dest.exists():
 backup=dest.with_name(dest.name+'-更新前-'+time.strftime('%H%M%S'));shutil.copytree(dest,backup)
 shutil.copytree(O,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc','bin','obj'))
shutil.copytree(O,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc','bin','obj'))
for rel,entry in manifest.items():assert hashlib.sha256((dest/rel).read_bytes()).hexdigest()==entry['sha256'],rel
record={'time':time.time(),'folder':str(dest),'report':str(dest/'report.html'),'verified_files':len(manifest),'total_bytes':sum(x['bytes'] for x in manifest.values()),'page_count':json.loads((O/'evidence/report-pages.json').read_text())['page_count'],'original_sources_copied':False,'source_locations':'selection.json links to original fixed workspace checkouts'}
(O/'evidence/desktop-delivery.json').write_text(json.dumps(record,ensure_ascii=False,indent=2));print(json.dumps(record,ensure_ascii=False,indent=2))
