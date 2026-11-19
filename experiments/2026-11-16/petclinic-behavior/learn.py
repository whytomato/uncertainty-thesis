"""Real SUL -> AALpy L* Mealy -> frozen model -> independent live sequences."""
import json,random,time,traceback,hashlib,inspect
from importlib.metadata import version
from aalpy.learning_algs import run_Lstar
from aalpy.oracles import StatePrefixEqOracle
from adapter import ALPHABET,PetclinicSUL,canonical
from runtime import ROOT,Runtime,sha
from history import archive

def export(model,info):
    return {'method':'AALpy L* active Mealy learning','aalpy_version':version('aalpy'),'alphabet':ALPHABET,
            'initial_state':model.initial_state.state_id,'learning_info':info,
            'states':[{'id':s.state_id,'access_sequence':list(s.prefix)} for s in model.states],
            'transitions':[{'from':s.state_id,'input':a,'output':json.loads(s.output_fun[a]),'to':s.transitions[a].state_id}
                           for s in model.states for a in ALPHABET]}

def validate(model,sul,dest):
    # Freeze first; do not feed any validation output back to learning.
    frozen=sha(dest/'model.json');training_words={tuple(s['input'] for s in q['steps']) for q in sul.completed}
    rng=random.Random(2026111602)
    words=[]
    # Longer repeats specifically test the declared count saturation, plus branch permutations.
    for n in (3,5,8):
        words += [('new_owner',)+('add_pet',)*n+('add_visit',)*n+('aggregate','rename_pet','aggregate'),
                  ('add_visit',)*n+('read_visits','new_owner','add_pet','aggregate')]
    for _ in range(100):
        prefix=('new_owner','add_pet') if rng.random()<0.6 else ()
        words.append(prefix+tuple(rng.choice(ALPHABET) for _ in range(rng.randint(8,18))))
    words=list(dict.fromkeys(w for w in words if w not in training_words))
    (dest/'validation-plan.json').write_text(json.dumps({'seed':2026111602,'model_sha256':frozen,'words':words},indent=2))
    sul.phase='heldout';results=[]
    for word in words:
        sul.pre();model.reset_to_initial();mismatches=[]
        for i,a in enumerate(word):
            predicted=model.step(a);actual=sul.step(a)
            if predicted!=actual:mismatches.append({'index':i,'input':a,'predicted':json.loads(predicted),'actual':json.loads(actual)})
        qid=sul.qid;sul.post();results.append({'query_id':qid,'word':word,'mismatches':mismatches})
    result={'model_sha256':frozen,'model_unchanged':sha(dest/'model.json')==frozen,'new_sequences':len(results),
            'steps':sum(len(r['word']) for r in results),'failed_sequences':sum(bool(r['mismatches']) for r in results),'results':results,
            'limit':'finite alphabet/data abstraction; bounded tests are not proof of equivalence to all Petclinic behavior'}
    (dest/'validation.json').write_text(json.dumps(result,indent=2))
    if result['failed_sequences']:raise AssertionError('Held-out counterexamples retained; no model edits permitted')
    return result

def main():
    dest=ROOT/'evidence'/('learn-'+time.strftime('%Y%m%d-%H%M%S'));rt=Runtime(dest);sul=None
    try:
        history=archive();rt.start();sul=PetclinicSUL(dest)
        sequence=tuple(s['input'] for s in history['steps']);outputs=sul.query(sequence)
        if [json.loads(o)['status'] for o in outputs]!=[s['status'] for s in history['steps']]:raise AssertionError('Historical chain no longer matches')
        (dest/'history-replay.json').write_text(json.dumps({'history_sha256':history['sha256'],'query_id':sul.qid,'sequence':sequence,'status_match':True},indent=2))
        random.seed(2026111601)
        oracle=StatePrefixEqOracle(ALPHABET,sul,walks_per_state=5,walk_len=8)
        model,info=run_Lstar(ALPHABET,sul,oracle,automaton_type='mealy',samples=[(sequence,outputs)],return_data=True,print_level=2)
        data=export(model,info)
        # Exact algorithm and adapter fingerprints accompany every result.
        data['implementation_sha256']={str(p):sha(p) for p in [ROOT/'adapter.py',ROOT/'learn.py',inspect.getfile(run_Lstar)]}
        (dest/'model.json').write_text(json.dumps(data,indent=2))
        result=validate(model,sul,dest)
        (dest/'result.json').write_text(json.dumps({'passed':True,'states':len(model.states),'transitions':len(data['transitions']),
             'heldout_sequences':result['new_sequences'],'heldout_steps':result['steps'],'queries':sul.qid,'http_events':sul.event_id},indent=2))
        (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n')
        print('COMPLETE',dest,flush=True)
    except BaseException:
        (dest/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        if sul:sul.close()
        rt.close()

if __name__=='__main__':main()
