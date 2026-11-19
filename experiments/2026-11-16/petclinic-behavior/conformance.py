"""Fresh-process live transition-cover validation of the already frozen model."""
import json,traceback,time
from aalpy.automata import MealyMachine
from runtime import ROOT,Runtime,sha
from adapter import PetclinicSUL,ALPHABET,canonical
from audit import latest,jsonl,database_audit

def load_model(data):
    ids=[data['initial_state']]+[s['id'] for s in data['states'] if s['id']!=data['initial_state']]
    setup={s:{} for s in ids}
    for t in data['transitions']:setup[t['from']][t['input']]=(canonical(t['output']),t['to'])
    return MealyMachine.from_state_setup(setup)

def main():
    source=latest();data=json.loads((source/'model.json').read_text());frozen=sha(source/'model.json')
    previous={tuple(s['input'] for s in q['steps']) for q in jsonl(source/'queries.jsonl')}
    model=load_model(data);words=[]
    for state in data['states']:
        for a in ALPHABET:
            w=tuple(state['access_sequence'])+(a,'aggregate','read_visits')
            while w in previous:w+=('aggregate',)
            words.append(w)
    dest=ROOT/'evidence'/('conformance-'+time.strftime('%Y%m%d-%H%M%S'));rt=Runtime(dest);sul=None
    (dest/'plan.json').write_text(json.dumps({'model_sha256':frozen,'model_source':str(source/'model.json'),
        'method':'state-access-sequence + every input + observation suffix; new sequences on fresh service processes and databases',
        'words':words,'limit':'transition coverage, not exhaustive W-method equivalence proof; unknown true state bound'},indent=2))
    try:
        rt.start();sul=PetclinicSUL(dest);sul.phase='independent_conformance';results=[];coverage=set()
        for word in words:
            model.reset_to_initial();sul.pre();bad=[]
            for i,a in enumerate(word):
                state=model.current_state.state_id;predicted=model.step(a);actual=sul.step(a);coverage.add((state,a))
                if actual!=predicted:bad.append({'step':i,'predicted':predicted,'actual':actual})
            qid=sul.qid;sul.post();results.append({'query_id':qid,'word':word,'mismatches':bad})
        result={'model_sha256':frozen,'frozen_model_unchanged':sha(source/'model.json')==frozen,
                'sequences':len(results),'steps':sum(len(r['word']) for r in results),
                'covered_transitions':len(coverage),'total_transitions':len(data['transitions']),
                'mismatched_sequences':sum(bool(r['mismatches']) for r in results),'results':results}
        (dest/'result.json').write_text(json.dumps(result,indent=2))
        assert result['mismatched_sequences']==0 and len(coverage)==len(data['transitions'])
        (ROOT/'CONFORMANCE').write_text(str(dest.relative_to(ROOT))+'\n')
    except BaseException:
        (dest/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        if sul:sul.close()
        rt.close()
    database_audit(dest)
    print('CONFORMANCE COMPLETE',dest,flush=True)

if __name__=='__main__':main()
