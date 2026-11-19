from pathlib import Path
import json,subprocess,hashlib,collections,re,sys,ast,time,yaml
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1];sys.path.insert(0,str(ROOT/'outputs/services-behavior-2026-11-04/tools'))
from audit_repository_scale import classify,PATTERNS,HTTP,test_file
def effective_category(rel,t):
 cat=classify(rel,t)
 if cat=='tools' and '/resources/static/scripts/' in rel:cat='non_test_source'
 if cat=='other' and Path(rel).suffix in ['.mjs','.cjs','.dart']:cat='test' if test_file(rel) else 'non_test_source'
 # A Java package named sample is application source, not an examples directory.
 if cat in ['non_test_source','tools'] and re.search(r'(^|/)(examples?|samples?|docs|documentation|website-docs)(/|$)',rel) and not re.search(r'/src/(main|test)/(java|kotlin|scala)/','/'+rel):
  cat='example_or_documentation_code'
 return cat
def graphql_root_fields(text):
 result=[]
 for match in re.finditer(r'(?:extend\s+)?type\s+(Query|Mutation|Subscription)\s*\{(.*?)\n\s*\}',text,flags=re.S):
  depth=0
  for offset,line in enumerate(match[2].splitlines()):
   clean=re.sub(r'"[^"\n]*"|#[^\n]*','',line)
   field=re.match(r'\s*(\w+)\s*(?:\(|:)',clean)
   if depth==0 and field:result.append({'kind':match[1],'name':field[1],'line':text[:match.start(2)].count('\n')+offset+1})
   depth+=clean.count('(')-clean.count(')')
 return result
def main():
 sources=json.loads((O/'evidence/original-source-manifest.json').read_text())+json.loads((O/'evidence/source-manifest.json').read_text())
 results=[]
 for r in sources:
  root=Path(r['source_path']);counts=collections.Counter();files=[];decl=[];contracts=[];rpc=[];rpc_unique={};graphql=[];compose=[]
  tracked=sorted(set(subprocess.check_output(['git','-C',str(root),'ls-files','-z']).decode().split('\0'))-{''})
  for rel in tracked:
   p=root/rel
   if not p.is_file():continue
   raw=p.read_bytes()
   try:t=raw.decode()
   except UnicodeError:continue
   if '\0' in t[:8000]:continue
   cat=effective_category(rel,t)
   if cat=='other' and p.suffix in ['.mjs','.cjs','.dart']:cat='non_test_source'
   if re.search(r'(^|/)(__mocks__|fixtures|testdata|test-evidence|test-utils|tests_e2e)(/|\.)',rel):cat='test_fixture'
   if re.search(r'(^|/)(locales?|i18n|translations)(/|$)',rel):cat='localization'
   if cat in ['non_test_source','tools'] and re.search(r'(^|/)(migrations?|alembic)(/|$)',rel):cat='schema_migrations'
   if rel.endswith(('_pb.ts','_pb.js','.g.dart','.freezed.dart')):cat='generated'
   if cat in ['non_test_source','tools'] and re.search(r'(?i)(@generated|code generated|automatically generated|auto-generated file)',t[:500]):cat='generated'
   if cat in ['non_test_source','tools'] and any(x in Path(rel).parts for x in ['generated','gen','sdk','sdks']):cat='generated_or_sdk_separate'
   if cat!='other':
    n=sum(bool(x.strip()) for x in t.splitlines());counts[cat]+=n;files.append({'file':rel,'category':cat,'nonblank_lines':n,'sha256':hashlib.sha256(raw).hexdigest()})
   sha=hashlib.sha256(raw).hexdigest()
   if cat in ['non_test_source','tools','schema_migrations']:
    for i,line in enumerate(t.splitlines(),1):
     if line.strip().startswith(('//','# ','*','/*')):continue
     kind=next((k for k,pat in PATTERNS if pat.search(line)),None)
     if re.search(r'@(Get|Post|Put|Patch|Delete|Head|Options|All)\(',line):kind='nestjs_or_java_verb'
     if re.search(r'@(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b',line):kind='jaxrs_verb'
     if re.search(r'\.(HandleFunc|Handle)\("(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) /',line):kind='go_method_path'
     if re.search(r'\b(app|router|server|routes|group|api|v\d+)\.(GET|POST|PUT|PATCH|DELETE|Get|Post|Put|Patch|Delete|get|post|put|patch|delete)\(',line):kind='router_declaration_candidate'
     if p.name in ['urls.py','router.py','routers.py'] and re.search(r'\b(path|re_path)\(|\.register\(',line):kind='django_route_candidate'
     if p.suffix in ['.js','.ts','.mjs'] and re.search(r'export (?:async )?function (GET|POST|PUT|PATCH|DELETE)\b',line):kind='next_route_handler'
     if kind:decl.append({'file':rel,'line':i,'kind':kind,'text':line.strip()[:700],'sha256':sha})
   if p.suffix in ['.json','.yaml','.yml'] and re.search('openapi|swagger',rel,re.I):
    try:sp=json.loads(t) if p.suffix=='.json' else yaml.safe_load(t)
    except Exception:continue
    if isinstance(sp,dict) and ('swagger' in sp or 'openapi' in sp):
     for route,methods in (sp.get('paths') or {}).items():
      if isinstance(methods,dict):
       for method,op in methods.items():
        if method in HTTP:contracts.append({'file':rel,'method':method.upper(),'path':route,'sha256':sha})
   if p.suffix=='.proto' and not test_file(rel) and not any(x in Path(rel).parts for x in ['vendor','node_modules','testdata']):
    for i,line in enumerate(t.splitlines(),1):
     if re.search(r'^\s*rpc\s+\w+\s*\(',line):rpc.append({'file':rel,'line':i,'declaration':line.strip(),'sha256':sha})
    clean=re.sub(r'/\*.*?\*/|//[^\n]*','',t,flags=re.S)
    package=(re.search(r'\bpackage\s+([\w.]+)',clean) or [None,''])[1]
    for service,body in re.findall(r'\bservice\s+(\w+)\s*\{(.*?)(?=\n\s*service |\Z)',clean,flags=re.S):
     for method in re.findall(r'\brpc\s+(\w+)\s*\(',body):rpc_unique.setdefault(package+'.'+service+'/'+method,[]).append(rel)
   if cat in ['non_test_source','tools'] and re.search(r'graphql|resolver|schema',rel,re.I):
    for i,line in enumerate(t.splitlines(),1):
     if re.search(r'@(Query|Mutation|Subscription)\s*\(',line):graphql.append({'file':rel,'line':i,'text':line.strip(),'kind':'decorator_declaration_candidate'})
    graphql.extend({'file':rel,**field} for field in graphql_root_fields(t))
   if p.suffix in ['.yaml','.yml','.json'] and 'compose' in rel.lower():
    try:sp=yaml.safe_load(t)
    except Exception:continue
    if isinstance(sp,dict) and isinstance(sp.get('services'),dict):
     compose.append({'file':rel,'sha256':sha,'services':{name:{k:c[k] for k in ['image','build','command','entrypoint','ports','expose','depends_on','profiles','volumes'] if k in c} for name,c in sp['services'].items() if isinstance(c,dict)}})
  result=r|{'counted_at':time.time(),'counts':dict(counts),'tracked_file_count':len(tracked),'files':files,'declaration_candidates':decl,'contract_entries':contracts,'unique_contract_method_paths':len({(x['method'],x['path']) for x in contracts}),'rpc_declarations':rpc,'rpc_unique_methods':rpc_unique,'graphql_candidates':graphql,'compose_manifests':compose,'local_status':subprocess.check_output(['git','-C',str(root),'status','--porcelain'],text=True),'diff_sha256':hashlib.sha256(subprocess.check_output(['git','-C',str(root),'diff','HEAD'])).hexdigest()}
  results.append(result);(O/'evidence/repository-measurements.json').write_text(json.dumps({'method':'fixed tracked source; nonblank physical lines including comments, tests/generated/SDK/migrations/tools separate. Route declaration candidates are not runtime endpoints. OpenAPI versions/files may overlap. No inferred coverage percentage.','repositories':results},ensure_ascii=False,indent=2));print(r['system'],counts['non_test_source'],'decl',len(decl),'contract',result['unique_contract_method_paths'],'rpc',len(rpc_unique),'compose',len(compose),flush=True)

if __name__=="__main__":main()
