from pathlib import Path
import json,hashlib,shutil,subprocess,sys,time
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1]
r=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(O/'tests'),'-p','test_screening_integrity.py','-v'],capture_output=True,text=True)
(O/'evidence/report-validation.json').write_text(json.dumps({'time':time.time(),'exit_code':r.returncode,'output':r.stdout+r.stderr,'scope':'offline provenance/diagram/metric regression, not business tests'},ensure_ascii=False,indent=2));assert r.returncode==0
files=[p for p in O.rglob('*') if p.is_file() and not any(x in p.parts for x in ['__pycache__','bin','obj']) and p.name not in ['package-manifest.json','desktop-delivery.json']]
manifest={str(p.relative_to(O)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files}
(O/'package-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
dest=Path('/Users/whytomato/Desktop/REST接口调研与实测/2026-11-09-十套样本筛选与实测复核')
if dest.exists():
 backup=dest.with_name(dest.name+'-更新前-'+time.strftime('%H%M%S'));shutil.copytree(dest,backup)
 shutil.copytree(O,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc','bin','obj'))
shutil.copytree(O,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc','bin','obj'))
for rel,entry in manifest.items():assert hashlib.sha256((dest/rel).read_bytes()).hexdigest()==entry['sha256'],rel
record={'time':time.time(),'folder':str(dest),'report':str(dest/'report.html'),'verified_files':len(manifest),'total_bytes':sum(x['bytes'] for x in manifest.values()),'original_sources_copied':False,'source_locations':'selection.json links to original fixed workspace checkouts'}
(O/'evidence/desktop-delivery.json').write_text(json.dumps(record,ensure_ascii=False,indent=2));print(json.dumps(record,ensure_ascii=False,indent=2))
