from pathlib import Path
import sys,json,re,hashlib,yaml,subprocess
ROOT=Path(__file__).resolve().parents[3];O=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'outputs/services-behavior-2026-11-04/tools'))
from audit_repository_scale import PATTERNS,HTTP
scale=json.loads((O/'evidence/repository-scale.json').read_text());out=[]
for row in scale['systems']:
 root=Path(row['source_path']);decl=[];contracts=[];rpc=[]
 files={f['path']:f for f in row['files']}
 for rel in subprocess.check_output(['git','-C',str(root),'ls-files','-z']).decode().split('\0'):
  p=root/rel
  if not p.is_file():continue
  try:t=p.read_text()
  except (UnicodeError,OSError):continue
  sha=hashlib.sha256(p.read_bytes()).hexdigest()
  if files.get(rel,{}).get('category')=='non_test_source':
   for n,line in enumerate(t.splitlines(),1):
    kind=next((k for k,pat in PATTERNS if pat.search(line)),None)
    if row['system']=='kanboard' and rel.startswith('app/Api/Procedure/') and 'public function ' in line and '__construct' not in line:kind='jsonrpc_procedure_candidate'
    if row['system']=='freshrss' and rel=='p/api/greader.php' and re.search(r"case\s+'",line):kind='greader_dispatch_case_candidate'
    if row['system'] in ['paperless','linkding'] and (rel.endswith('urls.py') or rel.endswith('routers.py') or rel.endswith('api.py')) and re.search(r'path\(|register\(',line):kind='django_route_candidate'
    if re.search(r'\.HandleFunc\("(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) /',line):kind='go_method_path_registration'
    if row['system']=='linkding' and rel.startswith('bookmarks/api/') and re.search(r'@action\(|router.register\(',line):kind='drf_action_or_viewset_candidate'
    if kind:decl.append(dict(file=rel,line=n,kind=kind,text=line.strip(),sha256=sha))
  if p.suffix in ['.json','.yaml','.yml','.tmpl'] and re.search('openapi|swagger',rel,re.I):
   try:spec=json.loads(t) if p.suffix=='.json' else yaml.safe_load(t)
   except Exception:continue
   if isinstance(spec,dict) and ('openapi' in spec or 'swagger' in spec):
    for route,methods in (spec.get('paths') or {}).items():
     if isinstance(methods,dict):
      for method,op in methods.items():
       if method in HTTP:contracts.append(dict(file=rel,path=route,method=method.upper(),sha256=sha))
  if p.suffix=='.proto' and '/test' not in rel:
   for n,line in enumerate(t.splitlines(),1):
    if re.search(r'\brpc\s+\w+\s*\(',line):rpc.append(dict(file=rel,line=n,text=line.strip(),sha256=sha))
 out.append(dict(system=row['system'],declaration_candidates=decl,contract_entries=contracts,unique_contract_method_paths=len({(c['method'],c['path']) for c in contracts}),proto_rpc_candidates=rpc,limits='Source candidates are not verified runtime routes. Duplicate contract files are grouped by method/path, not added. JSON-RPC/GReader dispatch candidates are separate protocols. No coverage percentage inferred.'))
 print(row['system'],len(decl),len(contracts),out[-1]['unique_contract_method_paths'],len(rpc))
(O/'evidence/interface-source-inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
