from pathlib import Path
import json,collections,re,subprocess,hashlib
O=Path(__file__).resolve().parents[1];measure=json.loads((O/'evidence/repository-measurements.json').read_text())['repositories'];by={r['system']:r for r in measure};s=json.loads((O/'selection.json').read_text())
for selected in s['selected']:
 r=by[selected['system']];selected['counts']=r['counts'];cats=collections.Counter();dirs=collections.Counter()
 for f in r['files']:
  if f['category']!='non_test_source':continue
  rel=f['file'];dirs['/'.join(rel.split('/')[:2])]+=f['nonblank_lines'];kind='enterprise_source' if any(x in Path(rel).parts for x in ['ee','enterprise']) else ('client_or_web' if re.match(r'^(frontend|web|mobile|web-app|wren-ui)(/|$)',rel) or '/static/' in rel else 'server_or_other_implementation');cats[kind]+=f['nonblank_lines']
 selected['implementation_split']=dict(cats);selected['top_implementation_directories']=dirs.most_common(16)
 root=r['source_path'];selected['source']['local_diff_sha256']=hashlib.sha256(subprocess.check_output(['git','-C',root,'diff','HEAD','--'])).hexdigest();selected['source']['local_status']=subprocess.check_output(['git','-C',root,'status','--short']).decode()
(O/'selection.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
