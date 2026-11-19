"""Audit fixed checkout source size separately from API contract size and live coverage."""
from support import *
from collections import Counter
import audit_repository_scale as audit
manifest=json.loads((OLD/'patches/index.json').read_text())
manifest.append({'system':'gitea','source_path':str(WORK/'repos/gitea')})
rows=[]
for entry in manifest:
 root=Path(entry['source_path']);files=[];counts=Counter();countfiles=Counter()
 for relative in filter(None,subprocess.check_output(['git','-C',str(root),'ls-files','-z']).decode().split('\0')):
  p=root/relative
  if not p.is_file():continue
  try:raw=p.read_bytes();content=raw.decode('utf-8')
  except UnicodeError:continue
  if '\0' in content[:8000]:continue
  category=audit.classify(relative,content)
  if category=='other' and p.suffix=='.tmpl':category='contract_template' if 'swagger' in p.parts else 'view_template'
  if category=='other':continue
  n=sum(bool(line.strip()) for line in content.splitlines());counts[category]+=n;countfiles[category]+=1
  files.append({'path':relative,'category':category,'nonblank_physical_lines':n,'sha256':hashlib.sha256(raw).hexdigest()})
 contract=[]
 for p in [*root.rglob('*swagger*.json'),*root.glob('templates/swagger/v1_json.tmpl')]:
  if any(x in {'node_modules','.git','bin'} for x in p.parts):continue
  try:doc=json.loads(p.read_text())
  except (ValueError,UnicodeError):continue
  if isinstance(doc,dict) and 'paths' in doc:
   operations=[{'method':m.upper(),'path':route} for route,methods in doc['paths'].items() for m in methods if m in audit.HTTP]
   contract.append({'file':str(p.relative_to(root)),'operations':operations,'count':len(operations),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 readme=root/'README.md'
 text=readme.read_text(errors='replace') if readme.exists() else ''
 snippets=[{'line':i,'text':line[:350]} for i,line in enumerate(text.splitlines(),1) if any(x in line.lower() for x in ['sample','demo','reference application','week 3','week 4','self-hosted git'])][:12]
 rows.append({'system':entry['system'],'path':str(root),'commit':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'working_tree':subprocess.check_output(['git','-C',str(root),'status','--porcelain'],text=True),'counts':dict(counts),'files_by_category':dict(countfiles),'file_evidence':files,'contracts':contract,'readme_evidence':snippets,'qualification':'formal_product_candidate' if entry['system']=='gitea' else 'legacy_exploratory_only','reason':'self-hosted Git product; test issue/repository persistence subset; monolith, not microservices sample' if entry['system']=='gitea' else 'original example/reference/tutorial application; retained evidence does not qualify it under strict no-demo rule'})
(OUT/'evidence/repository-scale.json').write_text(json.dumps({'measured_at':time.time(),'method':'git tracked current checkout; nonblank physical lines INCLUDING comments; tests/styles/tools/generated/dependencies separate. Not executable SLOC. Contracts not runtime routes.','systems':rows},ensure_ascii=False,indent=2))
for r in rows:print(r['system'],r['counts'].get('non_test_source'),r['counts'].get('test'),[(c['file'],c['count']) for c in r['contracts']])
