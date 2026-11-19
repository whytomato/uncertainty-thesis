"""Offline regression for published cases; the live entry points are separate."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models=json.loads((ROOT/'模型与逐条证据.json').read_text())
        cls.runs=json.loads((ROOT/'实验读回与来源.json').read_text())

    def test_model_inventory(self):
        self.assertEqual(set(self.models),set(self.runs))
        self.assertEqual(len(self.runs),10)
        self.assertEqual(sum(len(m['states']) for m in self.models.values()),78)
        self.assertEqual(sum(len(m['edges']) for m in self.models.values()),305)
        for m in self.models.values():
            states={s['id'] for s in m['states']}
            for edge in m['edges']:
                self.assertTrue({edge['from'],edge['to']}<=states)
                self.assertEqual(set(edge['witnesses']),{'training','validation'})

    def test_search_path(self):
        rows=self.runs['immich']['records']
        self.assertEqual(len({r['asset'] for r in rows}),3)
        for r in rows:
            self.assertFalse(r['early'])
            self.assertFalse(r['early_state']['album_linked'])
            self.assertTrue(r['direct_member'] and r['late'] and r['after']['album_linked'])

    def test_documents(self):
        s=self.runs['weknora']['records']
        self.assertEqual(len(s),2)
        self.assertTrue(all(r['before'] and not r['after'] for r in s))
        _,blocked,unlinked,deleted=self.runs['onyx']['records'][0]['outputs']
        self.assertTrue(blocked['has_associations'])
        self.assertFalse(unlinked['observed']['selected_linked'])
        self.assertFalse(deleted['observed']['selected_file_exists'])

    def test_financial_paths(self):
        data=self.runs
        self.assertEqual([[r['http_status'] for r in x['outputs']] for x in data['banking']['records']],[[201,201],[400,400]])
        self.assertEqual([x['quantity'] for x in data['otel']['order_items']],[1,2,3])
        self.assertEqual([x['outputs'][-1]['status'] for x in data['eshop']['records']],['Shipped','Cancelled'])
        rows=data['wrenai']['records']
        self.assertEqual([r['match'] for r in rows],[True,False])
        self.assertTrue(all(r['persisted'] for r in rows))

    def test_case_state_readbacks(self):
        p=self.runs['petclinic']['records']
        self.assertEqual([q['outputs'][-1]['aggregate']['selected_pet_visits'] for q in p],['1',None])
        q=self.runs['quarkus']
        self.assertEqual({x['fight'] for x in q['winners']},{x['fight'] for x in q['scores']})
        self.assertEqual({x['team'] for x in q['winners']},{'heroes','villains'})
        rows=self.runs['aks-store']['list_outcomes']
        self.assertEqual([r['status'] for r in rows],[0,1,99])
        self.assertTrue(all(r['final']['observed']['status']==2 for r in rows))
if __name__=='__main__':unittest.main()
