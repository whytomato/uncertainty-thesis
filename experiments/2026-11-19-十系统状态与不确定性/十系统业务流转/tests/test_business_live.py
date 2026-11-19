"""One isolated process per system. LAB_CASE chooses the system, OUTCOME_EVIDENCE a new directory."""
import json
import os
from pathlib import Path
import sys
import unittest

CASE=os.getenv('LAB_CASE')
@unittest.skipUnless(CASE,'requires an explicitly selected live lab')
class BusinessOutcome(unittest.TestCase):
    def test_business_branch(self):
        root=Path(os.environ['TEN_SYSTEM_ROOT']).resolve()
        dest=Path(os.environ['OUTCOME_EVIDENCE']).resolve()
        dest.mkdir(exist_ok=False) if CASE!='petclinic' else None
        sys.path.insert(0,str(root/'systems'/CASE))
        if CASE=='eshop':
            sys.path.insert(0,str(root.parent/'eshop-uml-behavior'))
            from learn import DomainSUL
            s=DomainSUL(dest)
        elif CASE=='petclinic':
            sys.path.insert(0,str(root.parent/'petclinic-behavior'))
            from adapter import PetclinicSUL
            from runtime import Runtime
            rt=Runtime(dest)
            self.addCleanup(rt.close)
            rt.start()
            s=PetclinicSUL(dest)
        else:
            import run
            if CASE=='banking': rt=run.BankingRuntime(dest,CASE)
            elif CASE=='aks-store': rt=run.AKSRuntime(dest,CASE)
            elif CASE=='otel': rt=run.OTEL(dest,CASE)
            else: rt=run.Stack(dest)
            self.addCleanup(rt.close)
            rt.start()
            if CASE=='aks-store': s=run.AKSSUL(dest)
            elif CASE=='banking': s=run.BankingSUL(dest,rt)
            elif CASE=='quarkus':
                class Fighters(run.SUL):
                    def call(self,method,path,body=None,port=49502):
                        if method=='POST' and path in ['/api/heroes','/api/villains']:
                            hero=path=='/api/heroes'
                            body=body|{'level':80 if hero==self.hero_stronger else 1}
                        return super().call(method,path,body,port)
                s=Fighters(dest,rt)
            else: s=run.SUL(dest,rt)
        if hasattr(s,'close'): self.addCleanup(s.close)
        s.phase='outcome-control'
        def sequence(*actions):
            s.pre()
            observed=[json.loads(s.step(action)) for action in actions]
            s.post()
            with (dest/'outcomes.jsonl').open('a') as f:
                f.write(json.dumps({'actions':actions,'outputs':observed})+'\n')
            return observed
        if CASE=='petclinic':
            for create in ['add_pet','invalid_pet']:
                _,p,v,a=sequence('new_owner',create,'add_visit','aggregate')
                self.assertEqual(p['status'],201 if create=='add_pet' else 400)
                self.assertEqual(v['status'],201)
                self.assertEqual(v['observed']['selected_pet_visit_count'],'1')
                self.assertEqual(a['aggregate']['selected_pet_visits'],'1' if create=='add_pet' else None)
        elif CASE=='banking':
            good=sequence('a_to_b','b_to_a')
            bad=sequence('self_transfer','b_to_a')
            self.assertEqual([x['http_status'] for x in good],[201,201])
            self.assertEqual([x['http_status'] for x in bad],[400,400])
            self.assertEqual(good[-1]['observed'],bad[-1]['observed'])
        elif CASE=='aks-store':
            for status,value in [('status_pending',0),('status_processing',1),('status_unknown',99)]:
                s.pre()
                s.step('submit_order')
                first=json.loads(s.step(status))
                code,listing,event=s.call('GET','http://127.0.0.1:48309/order/fetch')
                self.assertEqual(code,200)
                self.assertTrue(listing is None or isinstance(listing,list))
                listed=None if listing is None else any(x['orderId']==s.ident for x in listing)
                second=json.loads(s.step('status_completed'))
                s.post()
                with (dest/'list-outcomes.jsonl').open('a') as f:
                    f.write(json.dumps({'order':s.ident,'status':value,'listed':listed,'response':listing,'event':event,'final':second})+'\n')
                self.assertEqual(first['observed']['status'],value)
                self.assertEqual(second['observed']['status'],2)
            missing=sequence('status_unknown','status_completed')
            self.assertEqual(missing[-1]['http_status'],200)
            self.assertFalse(missing[-1]['observed']['selected_exists'])
        elif CASE=='eshop':
            for stock,final in [('SetStockConfirmedStatus','Shipped'),('SetCancelledStatusWhenStockIsRejected','Cancelled')]:
                steps=sequence('SetAwaitingValidationStatus',stock,'SetPaidStatus','SetShippedStatus')
                self.assertEqual(steps[-1]['status'],final)
                self.assertEqual(bool(steps[-1]['exception']),final=='Cancelled')
        elif CASE=='onyx':
            _,blocked,_,deleted=sequence('upload','delete_file','unlink','delete_file')
            self.assertTrue(blocked['has_associations'])
            self.assertTrue(blocked['observed']['selected_file_exists'])
            self.assertFalse(deleted['observed']['selected_file_exists'])
        elif CASE=='otel':
            for qty in [1,2,3]:
                end=sequence(*(['add_one']*qty),'checkout')[-1]
                self.assertEqual(end['observed']['completed_orders'],'1')
                self.assertEqual(end['observed']['cart_quantity'],'0')
        elif CASE=='quarkus':
            for hero in [True,False,True,False]:
                s.hero_stronger=hero
                sequence('fight')
            self.assertGreater(s.team_totals['heroWins'],0)
            self.assertGreater(s.team_totals['villainWins'],0)
        else: self.fail('unknown case')
if __name__=='__main__': unittest.main()
