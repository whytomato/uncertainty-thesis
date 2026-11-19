"""Classify saved validation by actual business projection, retaining all original tests."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
READS={'petclinic':{'aggregate','read_visits'},'eshop':{'Read'},'aks-store':{'read_order'},'banking':{'read_balances'}}
def jsonl(p):return [json.loads(x) for x in p.read_text().splitlines()]
def audit():
 reports={}
 for name,reads in READS.items():
  base=ROOT.parent/('petclinic-behavior' if name=='petclinic' else 'eshop-uml-behavior') if name in ['petclinic','eshop'] else ROOT/'systems'/name
  d=base/(base/'LATEST').read_text().strip();qs=jsonl(d/'queries.jsonl');model=json.loads((d/'model.json').read_text());initial=model['initial_state'] if name=='petclinic' else model['initial'];edges={(t['from'],t['input']):t for t in model['transitions']}
  def project(q):return tuple(s['input'] for s in q['steps'] if s['input'] not in reads)
  seen={project(q) for q in qs if q['phase'] not in ['heldout','validation']}
  validation=[(d/'queries.jsonl',i+1,q) for i,q in enumerate(qs) if q['phase'] in ['heldout','validation']]
  if name=='petclinic':
   cd=base/(base/'CONFORMANCE').read_text().strip();validation += [(cd/'queries.jsonl',i+1,q) for i,q in enumerate(jsonl(cd/'queries.jsonl'))]
  novel=[];controls=[];coverage=set();step_count=0
  for file,line,q in validation:
   word=project(q);ref={'source':str(file),'line':line,'business_word':word}
   if not word or word in seen:controls.append(ref);continue
   seen.add(word);novel.append(ref);state=initial;step_count+=len(q['steps'])
   for s in q['steps']:coverage.add((state,s['input']));state=edges[state,s['input']]['to']
  if not novel:raise AssertionError(name+' has no new business sequence after removing reads')
  reports[name]={'model_sha256':hashlib.sha256((d/'model.json').read_bytes()).hexdigest(),'ignored_read_actions':sorted(reads),'validation_sequences_total':len(validation),'business_novel_sequences':len(novel),'business_novel_steps':step_count,'business_novel_covered_transitions':len(coverage),'all_model_transitions':len(edges),'uncovered_by_business_novel_subset':[list(x) for x in sorted(set(edges)-coverage)],'novel':novel,'other_conformance_sequences':controls,'rule':'Non-empty business action projection must differ from all training and all preceding accepted validation projections; reads never establish novelty.'}
 return reports
if __name__=='__main__':
 result=audit();(ROOT/'evidence/business-novelty.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print({k:{n:v[n] for n in ['validation_sequences_total','business_novel_sequences','business_novel_covered_transitions']} for k,v in result.items()})
