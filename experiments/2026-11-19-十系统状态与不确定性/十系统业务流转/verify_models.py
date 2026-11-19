"""Verify both transition witnesses against the actual recorded step and model prefix."""
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=6)
def lines(path):
    return Path(path).read_text().splitlines()

def verify(root):
    result={}
    for path in sorted(root.glob('systems/*/activity-evidence.json')):
        audit=json.loads(path.read_text())
        model_path=Path(audit['model_source'])
        data=model_path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=audit['model_sha256']:
            raise ValueError(model_path)
        model=json.loads(data)
        transitions={(e['from'],e['input']):e for e in model['transitions']}
        checked=[]
        obs={}
        for edge in audit['transitions']:
            key=(edge['from'],edge['input'])
            ref=transitions[key]
            for field in ('to','output'):
                if edge[field]!=ref[field]:raise ValueError((path,key,field))
            state=edge['output'].get('observed',edge['output'].get('status'))
            if obs.setdefault(edge['to'],state)!=state:raise ValueError((path,key,'state'))
            for kind in ['training','validation']:
                w=edge['witnesses'][kind]
                q=json.loads(lines(w['source'])[w['line']-1])
                if q['phase']!=w['phase']:raise ValueError((path,key,'phase'))
                start=model.get('initial',model.get('initial_state'))
                steps=q['steps']
                for previous in steps[:w['step_index']]:
                    start=transitions[start,previous['input']]['to']
                step=steps[w['step_index']]
                actual=step.get('output')
                if isinstance(actual,str):actual=json.loads(actual)
                if actual is None:actual={k:step[k] for k in ['status','events','exception']}
                if (start,step['input'],actual)!=(key[0],key[1],ref['output']):
                    raise ValueError((path,key,w))
            checked.append(edge)
        if {(e['from'],e['input']) for e in checked}!=set(transitions) or len(checked)!=len(transitions):raise ValueError(path)
        states=[]
        for s in model['states']:
            value=obs[s['id']]
            given=s.get('observation',s.get('status',value))
            if given!=value:raise ValueError((path,s))
            states.append({'id':s['id'],'observation':value,'prefix':s.get('access',s.get('access_sequence'))})
        result[path.parent.name]={'states':states,'edges':checked,'model':str(model_path),'sha256':audit['model_sha256']}
    if len(result)!=10:raise ValueError('expected ten systems')
    return result
if __name__=='__main__':
    result=verify(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=1))
