"""Learn the original eShop Order domain; never encode status transitions here."""
import hashlib,json,os,random,subprocess,time
from pathlib import Path
from aalpy.base import SUL
from aalpy.learning_algs import run_Lstar
from aalpy.oracles import StatePrefixEqOracle

ROOT=Path(__file__).resolve().parent
DOTNET=os.environ.get('ESHOP_DOTNET','/Users/whytomato/Documents/Codex/2026-10-28/zai/work/services-behavior-2026-11-04/dotnet/dotnet')
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

class DomainSUL(SUL):
    def __init__(self,dest):
        super().__init__();self.dest=dest;self.phase='learning';self.queries=[];self.current=None
        self.log=(dest/'raw.jsonl').open('w');self.stderr=(dest/'harness.stderr').open('w')
        self.proc=subprocess.Popen([DOTNET,str(ROOT/'harness/bin/Debug/net10.0/Harness.dll')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.stderr,text=True)
        self.alphabet=self.call('alphabet');self.initial=None
    def call(self,op):
        self.proc.stdin.write(json.dumps({'op':op})+'\n');self.proc.stdin.flush()
        line=self.proc.stdout.readline()
        if not line:raise RuntimeError('Original domain harness terminated; see harness.stderr')
        result=json.loads(line);self.log.write(json.dumps({'phase':self.phase,'op':op,'raw':result})+'\n');self.log.flush();return result
    def pre(self):
        initial=self.call('reset')['status']
        if self.initial is not None and initial!=self.initial:raise ValueError('Nondeterministic reset')
        self.initial=initial;self.current={'phase':self.phase,'initial':initial,'steps':[]}
    def step(self,letter):
        raw=self.call(letter)
        output={k:raw[k] for k in ('status','exception','events')}
        if raw['input']!=letter:raise ValueError('Input association mismatch')
        self.current['steps'].append(raw)
        return canonical(output)
    def post(self):
        self.queries.append(self.current)
        with (self.dest/'queries.jsonl').open('a') as f:f.write(json.dumps(self.current)+'\n')
        self.current=None
    def close(self):
        self.proc.stdin.close();self.proc.wait(timeout=10)
        self.log.close();self.stderr.close()
        (self.dest/'cleanup.json').write_text(json.dumps({'pid':self.proc.pid,'exit_code':self.proc.returncode,'ports_opened':False}))

def main():
    dest=ROOT/'evidence'/('domain-'+time.strftime('%Y%m%d-%H%M%S'));dest.mkdir()
    sul=DomainSUL(dest)
    try:
        random.seed(2026111701)
        model,info=run_Lstar(sul.alphabet,sul,StatePrefixEqOracle(sul.alphabet,sul,walks_per_state=20,walk_len=15),automaton_type='mealy',return_data=True,print_level=1)
        data={'method':'AALpy 2.0.0 L*','scope':'original Order aggregate, fixed item and payload; no services or event consumers',
              'initial':model.initial_state.state_id,'alphabet':sul.alphabet,'learning_info':info,
              'states':[{'id':s.state_id,'access':list(s.prefix),'status':json.loads(s.output_fun['Read'])['status']} for s in model.states],
              'transitions':[{'from':s.state_id,'input':a,'to':s.transitions[a].state_id,'output':json.loads(s.output_fun[a])} for s in model.states for a in sul.alphabet],
              'source_manifest_sha256':sha(ROOT/'source-manifest.json'),'harness_sha256':sha(ROOT/'harness/bin/Debug/net10.0/Harness.dll')}
        path=dest/'model.json';path.write_text(json.dumps(data,indent=2));frozen=sha(path)
        seen={tuple(s['input'] for s in q['steps']) for q in sul.queries};words=[]
        # A new access/transition/read sequence for every learned edge, then unseen long words.
        for state in data['states']:
            for a in sul.alphabet:
                w=tuple(state['access'])+(a,'Read')
                while w in seen or w in words:w+=('Read',)
                words.append(w)
        rng=random.Random(2026111702)
        while len(words)<250:
            w=tuple(rng.choice(sul.alphabet) for _ in range(rng.randint(8,30)))
            if w not in seen and w not in words:words.append(w)
        (dest/'validation-plan.json').write_text(json.dumps({'frozen_sha256':frozen,'words':words},indent=2))
        sul.phase='validation';failures=[];covered=set();steps=0
        for w in words:
            model.reset_to_initial();sul.pre()
            for a in w:
                covered.add((model.current_state.state_id,a));pred=model.step(a);actual=sul.step(a);steps+=1
                if pred!=actual:failures.append({'word':w,'step':steps,'predicted':pred,'actual':actual})
            sul.post()
        result={'passed':not failures and sha(path)==frozen,'states':len(data['states']),'transitions':len(data['transitions']),
                'validation_sequences':len(words),'validation_steps':steps,'covered_transitions':len(covered),
                'model_sha256':frozen,'failures':failures,'fresh_process_domain_execution':True,'full_stack_rerun':False}
        (dest/'result.json').write_text(json.dumps(result,indent=2))
        if not result['passed']:raise AssertionError('Counterexamples retained; model not modified')
        (ROOT/'LATEST').write_text(str(dest.relative_to(ROOT))+'\n');print(json.dumps(result))
    finally:sul.close()

if __name__=='__main__':main()
