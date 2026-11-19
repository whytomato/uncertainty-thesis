"""Diagnostic k-tails fit on archives; not a validated predictive model."""
from collections import deque
from importlib.metadata import version
from pathlib import Path
import hashlib
import inspect
import json
import sys

from aalpy.learning_algs import run_k_tails
import build


def encode(episodes):
    # Prefix closure is structural input, not an end-of-run success label.
    prefixes = set()
    for ep in episodes:
        trace = tuple((build.canonical(s['input']),build.canonical(s['output'])) for s in ep['steps'])
        for length in range(1,len(trace)+1):
            prefixes.add(trace[:length])
    return [list(t) for t in sorted(prefixes)]


def export(model, episodes):
    ids={state:i for i,state in enumerate(model.states)}
    result={'initial_state':ids[model.initial_state], 'states':list(range(len(ids))), 'transitions':[]}
    for state in model.states:
        for inp, targets in sorted(state.transitions.items()):
            for out, target in targets:
                result['transitions'].append({'from':ids[state], 'to':ids[target], 'input':json.loads(inp), 'output':json.loads(out), 'observed_occurrences':[]})
    for ep in episodes:
        current={result['initial_state']}
        for event in ep['steps']:
            matching=[e for e in result['transitions'] if e['from'] in current and e['input']==event['input'] and e['output']==event['output']]
            if not matching:
                raise AssertionError('Learned model rejected its source evidence')
            for edge in matching:
                edge['observed_occurrences'].append({'episode':ep['id'],'pointer':event['pointer']})
            current={e['to'] for e in matching}
    result['source_trace_replay_count']=len(episodes)
    result['semantics']='States and recombinations are algorithmic hypotheses. Edge occurrences are witnesses only; they do not establish every recombined path.'
    return result


def novelty_witness(candidate, tree):
    # Shortest candidate path absent from the exact observed prefix tree.
    queue=deque([(candidate['initial_state'],tree['initial_state'],[])])
    seen=set()
    while queue:
        state, observed, trace=queue.popleft()
        if (state, observed) in seen:
            continue
        seen.add((state,observed))
        for edge in candidate['transitions']:
            if edge['from']!=state:
                continue
            label={'input':edge['input'],'output':edge['output']}
            match=next((e for e in tree['transitions'] if e['from']==observed and e['input']==edge['input'] and e['output']==edge['output']),None)
            if match is None:
                return trace+[label]
            queue.append((edge['to'],match['to'],trace+[label]))
    return None


def run():
    source=build.build()
    implementation=Path(inspect.getfile(run_k_tails))
    result={'scope':'training fit and overgeneralization diagnostics only; no held-out test or fresh live runs',
            'aalpy_version':version('aalpy'), 'python_version':sys.version,
            'algorithm_file_sha256':hashlib.sha256(implementation.read_bytes()).hexdigest(),
            'input_completeness':None, 'k_selection':'1 and 2 diagnostics; neither selected using test results',
            'probabilities':'none; never call Onfsm.step() to estimate frequencies', 'models':{}}
    for system,episodes in source['episodes'].items():
        result['models'][system]={}
        for k in (1,2):
            fitted=run_k_tails(encode(episodes), automaton_type='mealy',k=k,input_completeness=None,print_info=False)
            candidate=export(fitted,episodes)
            witness=novelty_witness(candidate,source['models'][system])
            candidate['unobserved_path_witness']=witness
            result['models'][system][str(k)]=candidate
            print(system,'k',k,'states',len(candidate['states']),'edges',len(candidate['transitions']),'unobserved_path_length',len(witness) if witness else None)
    return result


if __name__=='__main__':
    (build.ROOT/'learned-candidates.json').write_text(json.dumps(run(),ensure_ascii=False,indent=2)+'\n')
