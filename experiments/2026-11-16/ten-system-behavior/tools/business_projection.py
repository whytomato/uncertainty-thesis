"""Read-only epsilon closure, subset construction and Mealy partition refinement.
Projection is a derived view of the frozen model, not a new learned model.
No missing transition is completed. Read transitions must preserve observations.
"""
import json,collections
from audit_novelty import READS
def canonical(x):return json.dumps(x,sort_keys=True)
def project(system,model,evidence):
 reads=READS.get(system,{'observe'});states={s['id']:s for s in model['states']};alphabet=sorted({e['input'] for e in evidence}-reads);by=collections.defaultdict(list)
 for e in evidence:
  by[e['from']].append(e)
  if e['input'] in reads and states[e['from']]['observation']!=states[e['to']]['observation']:raise ValueError('Cannot hide a read that changes business observations')
 def closure(seed):
  found=set(seed);todo=list(found)
  while todo:
   for edge in by[todo.pop()]:
    if edge['input'] in reads and edge['to'] not in found:found.add(edge['to']);todo.append(edge['to'])
  return tuple(sorted(found))
 first=closure([model['initial']]);subsets=[first];index={first:0};queue=collections.deque([first]);transitions={};observations={}
 while queue:
  ss=queue.popleft();i=index[ss];obs={canonical(states[s]['observation']) for s in ss}
  if len(obs)!=1:raise ValueError('Epsilon closure has conflicting observations')
  observations[i]=json.loads(next(iter(obs)))
  for action in alphabet:
   origins=[e for s in ss for e in by[s] if e['input']==action]
   if not origins:continue
   outputs={canonical(e['output']) for e in origins}
   if len(outputs)!=1:raise ValueError('Projection introduces output ambiguity; preserve conflict, do not select an outcome')
   target=closure(e['to'] for e in origins)
   if target not in index:index[target]=len(subsets);subsets.append(target);queue.append(target)
   transitions[i,action]={'to':index[target],'output':origins[0]['output'],'origins':origins}
 # Partition refinement includes observation, output, missing input, and target block.
 blocks={i:0 for i in range(len(subsets))}
 while True:
  signatures={};updated={}
  for i in range(len(subsets)):
   signature=(canonical(observations[i]),tuple((a,canonical(transitions[i,a]['output']),blocks[transitions[i,a]['to']]) for a in alphabet if (i,a) in transitions))
   if signature not in signatures:signatures[signature]=len(signatures)
   updated[i]=signatures[signature]
  if updated==blocks:break
  blocks=updated
 groups=collections.defaultdict(list)
 for i,b in blocks.items():groups[b].append(i)
 outstates=[];outedges=[]
 for b,members in groups.items():
  ident='b'+str(b);outstates.append({'id':ident,'observation':observations[members[0]],'original_context_sets':[list(subsets[i]) for i in members]})
  for action in alphabet:
   routes=[transitions[i,action] for i in members if (i,action) in transitions]
   if not routes:continue
   if len(routes)!=len(members):raise ValueError('Minimization lost an undefined-input distinction')
   origins={ (e['from'],e['input']):e for r in routes for e in r['origins']};originlist=list(origins.values());r=routes[0]
   outedges.append({'from':ident,'input':action,'output':r['output'],'to':'b'+str(blocks[r['to']]),'origins':originlist,'witnesses':originlist[0]['witnesses']})
 return {'initial':'b'+str(blocks[0]),'states':outstates,'transitions':outedges,'projection':{'hidden_reads':sorted(reads),'algorithm':'epsilon closure + subset construction + deterministic Mealy partition refinement','subset_states_before_minimization':len(subsets),'original_states':len(states),'scope':'Business action/output language projected from the frozen model. Hidden read paths remain in original evidence; no inference of unrecorded internal phases.'}}
