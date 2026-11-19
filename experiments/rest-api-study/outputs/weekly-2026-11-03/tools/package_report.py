"""Rebuild, verify and package only this week's deliverables."""
import hashlib,json,pathlib,subprocess,sys,zipfile
O=pathlib.Path(__file__).resolve().parents[1];ROOT=O.parents[1]
subprocess.run([sys.executable,str(O/'build_report.py')],check=True)
files=[p for p in sorted(O.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='manifest-sha256.json']
(O/'manifest-sha256.json').write_text(json.dumps({str(p.relative_to(O)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},ensure_ascii=False,indent=2))
subprocess.run([sys.executable,str(O/'tests/test_week_report.py')],check=True)
files.append(O/'manifest-sha256.json')
archive=O.parent/'restapi-research-package-2026-11-03.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for path in files:z.write(path,str(path.relative_to(ROOT)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert z.read(str((O/'report.html').relative_to(ROOT)))==(O/'report.html').read_bytes()
print(json.dumps({'archive':str(archive),'files':len(files),'bytes':archive.stat().st_size},ensure_ascii=False))
