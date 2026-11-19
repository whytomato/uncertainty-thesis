"""New live challenges. Each process owns one fresh environment."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import sys
import time
import unittest
import uuid

CASE=os.environ.get('LAB_CASE')
@unittest.skipUnless(CASE,'select a named live lab')
class Probes(unittest.TestCase):
    def test_live(self):
        root=Path(os.environ['TEN_SYSTEM_ROOT']).resolve()
        out=Path(os.environ['OUTCOME_EVIDENCE']).resolve()
        self.out=out
        if CASE!='petclinic':out.mkdir(exist_ok=False)
        sys.path.insert(0,str(root/'systems'/CASE))
        if CASE=='eshop':
            sys.path.insert(0,str(root.parent/'eshop-uml-behavior'))
            from learn import DomainSUL
            s=DomainSUL(out)
        elif CASE=='petclinic':
            sys.path.insert(0,str(root.parent/'petclinic-behavior'))
            from adapter import PetclinicSUL
            from runtime import Runtime
            rt=Runtime(out); self.addCleanup(rt.close); rt.start()
            s=PetclinicSUL(out)
        else:
            import run
            if CASE=='banking':rt=run.BankingRuntime(out,CASE)
            elif CASE=='aks-store':rt=run.AKSRuntime(out,CASE)
            elif CASE=='otel':rt=run.OTEL(out,CASE)
            else:rt=run.Stack(out)
            if CASE=='weknora':
                from lab_embedding import start_embedding
                start_embedding(self,out)
            self.addCleanup(rt.close);rt.start()
            if CASE=='banking':s=run.BankingSUL(out,rt)
            elif CASE=='aks-store':s=run.AKSSUL(out)
            elif CASE=='quarkus':
                class FixedProfiles(run.SUL):
                    def call(self,method,path,body=None,port=49502):
                        if method=='POST' and path in ['/api/heroes','/api/villains']:
                            body=body|{'level':25}
                        return super().call(method,path,body,port)
                s=FixedProfiles(out,rt)
            else:s=run.SUL(out,rt)
        if hasattr(s,'close'):self.addCleanup(s.close)
        s.phase='fresh-challenge'
        self.s=s
        if CASE in ('banking','eshop','petclinic'):
            self.challenge_model(root)
        else:getattr(self,'probe_'+CASE.replace('-','_'))()

    def emit(self,**row):
        with (self.out/'probe.jsonl').open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')

    def challenge_model(self,root):
        a=json.loads((root/'systems'/CASE/'activity-evidence.json').read_text())
        path=Path(a['model_source'])
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),a['model_sha256'])
        m=json.loads(path.read_text())
        edges={(t['from'],t['input']):t for t in m['transitions']}
        keys=m['alphabet']
        # Append a mutating suffix rather than only another read.
        mutations=[k for k in keys if k not in ['aggregate','read_visits','read_balances','Read']]
        words=[]
        if CASE=='eshop':
            words=list(itertools.product(keys,repeat=3))
            for st in m['states']:
                for act in keys:
                    words.append([*st['access'],act,'SetPaidStatus','SetShippedStatus','Read'])
        else:
            rng=random.Random(191126)
            for st in m['states']:
                for act in keys:
                    words.append(st.get('access',st.get('access_sequence'))+[act]+rng.choices(mutations,k=3))
        for word in words:
            state=m.get('initial',m.get('initial_state'))
            self.s.pre()
            for a in word:
                got=json.loads(self.s.step(a))
                t=edges[state,a]
                self.emit(start=state,action=a,end=t['to'],actual=got,match=(got==t['output']))
                self.assertEqual(got,t['output'])
                state=t['to']
            self.s.post()

    def probe_quarkus(self):
        s=self.s;s.pre()
        digest=hashlib.sha256(json.dumps([s.actors,s.location],sort_keys=True).encode()).hexdigest()
        for i in range(32):
            s.step('fight')
            self.emit(index=i,request_hash=digest,fight=s.selected['id'],team=s.selected['winnerTeam'],scores=dict(s.team_totals))
        s.post()

    def probe_immich(self):
        s=self.s;rng=random.Random(614)
        for group in range(4):
            delays=[0,.25,2];rng.shuffle(delays)
            for delay in delays:
                s.pre()
                response=s.call('POST','/assets',data=s.meta,files={'assetData':('square.png',s.pic,'image/png')})
                start=time.monotonic();s.aid=response['id']
                self.assertEqual(response['status'],'created')
                time.sleep(delay)
                for attempt in range(15):
                    offset=time.monotonic()-start
                    result=s.call('POST','/search/smart',{'query':'red square','page':1,'size':20})
                    returned=time.monotonic()-start
                    target=[a['id'] for a in result['assets']['items'] if a['id']==s.aid]
                    obs=s.snapshot()
                    if target:s.call('PUT','/albums/'+s.album+'/assets',{'ids':target})
                    after=s.snapshot()
                    self.emit(query=s.qid,group=group,delay=delay,attempt=attempt,asset=s.aid,offset=offset,returned=returned,hit=bool(target),after_search=obs,album=after['album_linked'])
                    if target:break
                    time.sleep(.5)
                self.assertEqual(after['album_linked'],bool(target));s.post()

    def probe_onyx(self):
        s=self.s
        for i in range(2):
            s.pre();s.step('upload')
            other=s.call('POST','/user/projects/create?name=Second-'+s.tag)['id']
            s.call('POST',f'/user/projects/{other}/files/{s.fid}')
            s.step('unlink')
            before=s.snapshot()
            blocked=json.loads(s.step('delete_file'))
            s.call('DELETE',f'/user/projects/{other}/files/{s.fid}')
            mid=s.snapshot()
            deleted=json.loads(s.step('delete_file'))
            self.emit(file=s.fid,primary=s.pid,other=other,before=before,blocked=blocked,mid=mid,deleted=deleted)
            self.assertEqual(before,mid)
            self.assertTrue(blocked['has_associations'])
            self.assertFalse(deleted['observed']['selected_file_exists']);s.post()

    def probe_weknora(self):
        s=self.s
        for rep in range(3):
            s.pre();s.fact='VAULT-'+uuid.uuid4().hex[:14];s.case=uuid.uuid4().hex[:12]
            data=f'Inventory case {s.case}. The retrieval code is {s.fact}.'.encode()
            s.fid=s.api('POST','/knowledge-bases/'+s.kid+'/knowledge/file',files={'file':(s.case+'.txt',data,'text/plain')})['id']
            for delay in [0,.5,2,5]:
                time.sleep(delay)
                before=s.snapshot()
                result=s.api('POST','/knowledge-search',{'query':'What is the retrieval code for case '+s.case+'?','knowledge_base_ids':[s.kid],'disable_keywords_match':True,'match_count':5})
                after=s.snapshot()
                self.emit(doc=s.fid,delay_since_previous=delay,before=before['parse_status'],after=after['parse_status'],hit=s.fact in json.dumps(result))
            s.post()

    def probe_aks_store(self):
        s=self.s
        for value in ['status_processing','status_unknown','status_completed']:
            s.pre();s.step('submit_order');target=s.ident;s.step(value)
            _,alone,_=s.call('GET','http://127.0.0.1:48309/order/fetch')
            s.step('submit_order');other=s.ident
            _,together,_=s.call('GET','http://127.0.0.1:48309/order/fetch')
            s.step('status_completed')
            self.emit(status=value,target=target,other=other,alone=alone,together=together)
            self.assertNotEqual(target,other);self.assertIsNone(alone)
            self.assertEqual([r['orderId'] for r in together],[other]);s.post()

    def probe_otel(self):
        s=self.s
        for n in [2,3,5]:
            for clear in [False,True]:
                s.pre()
                for i in range(n):s.step('add_one')
                before=s.snapshot()
                if clear:
                    s.step('clear_cart');s.step('add_one')
                end=json.loads(s.step('checkout'))
                self.emit(n=n,clear_and_add=clear,before=before,end=end,order=s.orders[-1])
                s.post()
if __name__=='__main__':unittest.main()
