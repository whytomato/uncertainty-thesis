"""Conservative direct-interface binding, not full Java type or data-flow analysis.
Only exact qualified interface and parameter-type matches produce candidates.
Ambiguous imports, unresolved names and unsupported generics stay unresolved.
"""
import argparse,json,pathlib
PRIMITIVES={'boolean','byte','short','int','long','char','float','double','void'}
JAVA_LANG={'String','Object','Integer','Long','Boolean','Double','Float','Byte','Short','Character','Number','Void'}
def bind(data):
 facts=data['facts'];types={r['class']:r for r in facts if r['kind']=='type_declaration'}
 def resolve(raw,ctx,require_declared=False):
  if '<' in raw or '?' in raw:return None
  array=''
  while raw.endswith('[]'):array+='[]';raw=raw[:-2]
  if raw in PRIMITIVES:return raw+array
  if '.' in raw:return (raw+array) if not require_declared or raw in types else None
  explicit=[i for i in ctx['imports'] if not i.endswith('.*') and i.rsplit('.',1)[-1]==raw]
  same=ctx['package']+'.'+raw if ctx['package'] else raw
  candidates=set(explicit)
  if same in types:candidates.add(same)
  if not candidates:
   candidates={i[:-1]+raw for i in ctx['imports'] if i.endswith('.*') and i[:-1]+raw in types}
  if not candidates and raw in JAVA_LANG:candidates={'java.lang.'+raw}
  if len(candidates)!=1:return None
  full=next(iter(candidates))
  return full+array if not require_declared or full in types else None
 def signature(method,ctx):
  ps=[resolve(x,ctx) for x in method['parameter_types']]
  return None if any(p is None for p in ps) else (method['method_name'],tuple(ps))
 methods={}
 for row in facts:
  if row['kind']=='method':methods[(row['class'],row['method'])]=row
 links=[];unresolved=[]
 for cls in types.values():
  if cls['type_kind'] not in ['CLASS','RECORD'] or cls['role']=='client_contract':continue
  for interface in cls['implements']:
   target=resolve(interface,cls,True)
   if target is None:
    unresolved.append({'class':cls['class'],'interface':interface,'reason':'interface_not_resolved_in_selected_source'});continue
   contract=types[target]
   if contract['type_kind']!='INTERFACE':continue
   for mapping in [r for r in facts if r['kind']=='http_mapping' and r['class']==target]:
    declaration=methods[(target,mapping['method'])];sig=signature(declaration,contract)
    candidates=[r for (owner,_),r in methods.items() if owner==cls['class'] and sig is not None and signature(r,cls)==sig]
    # Never materialize a route when a direct implementation annotation conflicts.
    overrides=[r for r in facts if r['kind']=='http_mapping' and r['class']==cls['class'] and candidates and r['method']==candidates[0]['method']]
    if len(candidates)!=1 or mapping['paths'] is None or overrides:
     unresolved.append({'class':cls['class'],'interface':target,'method':mapping['method'],'reason':'missing_or_ambiguous_method_or_dynamic_path_or_override'});continue
    impl=candidates[0]
    links.append({'status':'source_bound_candidate','class':cls['class'],'implementation_method':impl['method'],
      'implementation_file':impl['file'],'implementation_line':impl['line'],'implementation_sha256':impl['sha256'],
      'contract_class':target,'contract_file':mapping['file'],'contract_line':mapping['line'],'contract_sha256':mapping['sha256'],
      'contract_method':mapping['method'],'verbs':mapping['verbs'],'paths':mapping['paths'],
      'server_role_evidence':cls['role'],'runtime_verified':False})
 return {'schema_version':1,'method':'explicit/same-package imports and exact direct-interface signatures',
  'bindings':links,'unresolved':unresolved,
  'limits':['No generic substitution, inheritance chains, bytecode or compiler symbol solving','A source binding does not prove framework registration; compare actual runtime mappings','No uncertainty probabilities or execution order inferred']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');a=p.parse_args()
 result=bind(json.loads(pathlib.Path(a.source).read_text()));pathlib.Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2))
 print(f"{len(result['bindings'])} direct-interface candidates; {len(result['unresolved'])} unresolved references")
