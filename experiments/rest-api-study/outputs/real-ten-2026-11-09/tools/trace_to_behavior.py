"""Generate observed external behavior only; never infer unseen server control flow.
Existing event logs are immutable evidence. Concurrent intervals are rejected
instead of turning response arrival order into a causal sequence.
"""
import argparse,hashlib,json,pathlib,re,math

def ident(value):
 value=re.sub('[^a-zA-Z0-9_]','_',value)
 return ('n_'+value) if not value or value[0].isdigit() else value

def scenarios(events):
 current=[]
 for index,row in enumerate(events):
  if row.get('kind')=='http':current.append((index,row))
  if row.get('kind')=='verified' or row.get('kind','').endswith('_pass'):
   case=row.get('case') or row['kind']+('_'+row['service'] if row.get('service') else '')
   if current:yield case,current
   current=[]

def generate(source,out,case):
 source=pathlib.Path(source);out=pathlib.Path(out);raw=source.read_bytes();document=json.loads(raw)
 events=document['events'] if isinstance(document,dict) else document
 pointer_prefix='/events' if isinstance(document,dict) else ''
 if isinstance(document,dict) and 'cases' in document:
  found=[]
  for recorded in document['cases']:
   if recorded.get('case_id')!=case:continue
   if recorded.get('verified') is not True:raise ValueError('Case was not verified')
   indexes=recorded['event_indexes']
   if indexes!=sorted(set(indexes)):raise ValueError('Case indexes must preserve unique evidence order')
   selected=[(i,events[i]) for i in indexes]
   if any(row.get('kind')!='http' or row.get('case_id')!=case for _,row in selected):raise ValueError('Case indexes reference unrelated evidence')
   found.append(selected)
 else:found=[rows for name,rows in scenarios(events) if name==case]
 if len(found)!=1:raise ValueError('Expected exactly one recorded scenario: '+case)
 rows=found[0];previous_end=None;steps=[]
 for index,row in rows:
  end=row.get('end',row.get('time'));duration=row.get('seconds')
  if not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<0:raise ValueError('Missing or invalid request duration; order not established')
  if not isinstance(end,(int,float)) or not math.isfinite(end):raise ValueError('Invalid request timestamp')
  begin=row.get('start',end-duration)
  if not isinstance(begin,(int,float)) or not math.isfinite(begin) or begin>end:raise ValueError('Invalid request start')
  if 'start' in row and end-begin!=duration:raise ValueError('Explicit interval disagrees with duration')
  if previous_end is not None and begin<previous_end:raise ValueError('Overlapping or rounded ambiguous requests: cannot generate a serial action flow')
  previous_end=end
  endpoint=row.get('url') or ('http://127.0.0.1:'+str(row['port'])+row['path'])
  steps.append(dict(id=f'request_{len(steps)+1}',method=row['method'],endpoint=endpoint,status=row['status'],
    evidence_pointer=f'{pointer_prefix}/{index}',request_sha256=hashlib.sha256(json.dumps(row.get('request'),sort_keys=True).encode()).hexdigest(),
    response_sha256=hashlib.sha256(json.dumps(row.get('response'),sort_keys=True).encode()).hexdigest(),start=begin,end=end))
 if not steps:raise ValueError('No HTTP evidence')
 model=dict(schema_version=1,kind='observed_external_behavior',scenario=case,evidence_file=str(source.resolve()),evidence_sha256=hashlib.sha256(raw).hexdigest(),steps=steps,
  limits=['Only observed external HTTP sequence, not internal server causality','No inferred branches, probabilities, transaction boundaries or state machines','A response code alone does not establish business success'])
 lines=['package ObservedBehavior {',f'    action def {ident(case)} {{','        doc /* Generated from immutable HTTP observations; external sequence only. */','        first start;']
 for step in steps:
  description=f"{step['method']} {step['endpoint']}; observed HTTP {step['status']}; evidence {step['evidence_pointer']}"
  description=description.replace('*/','* /')
  lines.extend([f"        then action {step['id']} {{",f'            doc /* {description} */','        }'])
 lines.extend(['        then done;','    }','}'])
 out.mkdir(parents=True,exist_ok=True)
 (out/'behavior.json').write_text(json.dumps(model,ensure_ascii=False,indent=2))
 (out/'behavior.sysml').write_text('\n'.join(lines)+'\n')
 return model
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('events');p.add_argument('out');p.add_argument('--case',required=True);a=p.parse_args();m=generate(a.events,a.out,a.case);print(len(m['steps']),'observed requests generated')
