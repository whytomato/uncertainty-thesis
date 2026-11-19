"""Offline checks for a copied evidence package. No runtime or third-party modules needed."""
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '证据'
NS = {'s': 'http://www.w3.org/2000/svg'}


def read(name):
    return json.loads((DATA / name).read_text())


def json_lines(name):
    return [json.loads(line) for line in (DATA / name).read_text().splitlines()]


class AtlasEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = json.loads((ROOT / '状态与边.json').read_text())
        cls.witnesses = read('模型转移见证.json')

    def test_every_svg_edge_and_witness(self):
        states = edges = 0
        for key, m in self.models.items():
            with self.subTest(system=key):
                steps = {(e['from'], e['input']): e for e in m['knownEdges']}
                starts = [s['id'] for s in m['knownStates'] if not s['prefix']]
                self.assertEqual(len(starts), 1)
                states += len(m['knownStates'])
                edges += len(steps)
                for mode, rows, nodes in [('full', m['knownEdges'], m['knownStates']), ('probe', m['probeEdges'], m['nodes'])]:
                    root = ET.parse(ROOT / '图源' / f'{key}-{mode}.svg')
                    gv = {g.attrib['id']: g for g in root.findall('.//s:g[@class="edge"]', NS)}
                    self.assertEqual(set(gv), {f'e{i}' for i in range(len(rows))})
                    self.assertEqual(len(root.findall('.//s:g[@class="node"]', NS)), len(nodes))
                    for i,e in enumerate(rows):
                        a,b=(e['from'],e['to']) if mode=='full' else (e['start'],e['end'])
                        self.assertEqual(gv[f'e{i}'].find('s:title', NS).text.replace(r'\n','\n'), a+'->'+b)
                        if mode=='probe':self.assertTrue(e['records'])
                for e in steps.values():
                    for w in e['witnesses'].values():
                        q = self.witnesses[key][Path(w['source']).parent.name][str(w['line'])]
                        self.assertEqual(q['phase'], w['phase'])
                        state = starts[0]
                        for step in q['steps'][:w['step_index']]:
                            state = steps[state, step['input']]['to']
                        s = q['steps'][w['step_index']]
                        self.assertEqual((state, s['input'], s['output']), (e['from'], e['input'], e['output']))
        self.assertEqual((len(self.models),states,edges), (10,78,305))

    def test_fixed_model_on_fresh_sequences(self):
        stats = read('实测计数.json')
        for key in ['eshop','banking','petclinic']:
            m = self.models[key]
            rows = json_lines(key+'-probe.jsonl')
            queries = read(key+'-原始记录摘录.json')
            ix = {(e['from'],e['input']):e for e in m['knownEdges']}
            offset = 0
            for query in queries:
                state = next(s['id'] for s in m['knownStates'] if not s['prefix'])
                for a in query['word']:
                    e=ix[state,a]
                    r=rows[offset]
                    self.assertEqual((state,a,e['to'],e['output']), (r['start'],r['action'],r['end'],r['actual']))
                    state=e['to']
                    offset+=1
                self.assertEqual(offset,query['last_probe_line'])
            self.assertEqual((len(queries),offset), (stats[key]['sequences'],stats[key]['steps']))

    def test_independent_first_deletes(self):
        predictions=json_lines('onyx-first-predictions.jsonl')
        checks=read('onyx-first-原始记录摘录.json')
        self.assertEqual(len({r['file'] for r in predictions}),4)
        self.assertEqual(len({json.dumps(r['before'],sort_keys=True) for r in predictions}),1)
        self.assertEqual({r['predict_exists'] for r in predictions},{False,True})
        for p,events in zip(predictions,checks,strict=True):
            self.assertEqual(p['file'],events['file'])
            self.assertEqual(events['lists'],p['predict_exists'])
            self.assertEqual(p['predict_exists'],events['exists_after'])
            self.assertEqual(events['ids'],sorted(events['ids']))

    def test_observation_windows_and_downstream_results(self):
        photos=json_lines('immich-probe.jsonl')
        raw=read('immich-原始记录摘录.json')
        for r,e in zip(photos,raw,strict=True):
            self.assertEqual((r['asset'],r['hit'],r['album']),(e['target'],e['hit'],e['album']))
        immediate=[r for r in photos if not r['attempt'] and r['delay']==0]
        self.assertEqual(len(immediate),4)
        self.assertTrue(all(not r['hit'] and r['after_search']['embedding_persisted'] for r in immediate))
        weknora=read('weknora-原始记录摘录.json')
        self.assertEqual(sum(bool(r['matched_chunks']) and r['before']==r['after']=='processing' for r in weknora),2)
        self.assertEqual(sum(bool(r['matched_chunks']) and r['before']==r['after']=='finalizing' for r in weknora),7)
        fights=read('quarkus-原始记录摘录.json')
        self.assertEqual(len({r['fight'] for r in fights}),32)
        tally={'heroes':0,'villains':0}
        for f in fights:
            tally[f['team']]+=1
            self.assertEqual((tally['heroes'],tally['villains']),(f['scores']['heroWins'],f['scores']['villainWins']))
        self.assertEqual(tally,{'heroes':30,'villains':2})
        orders=json_lines('otel-probe.jsonl')
        data=read('otel-原始记录摘录.json')
        for r,db in zip(orders,data,strict=True):
            self.assertEqual((r['order'],1 if r['clear_and_add'] else r['n']),(db['order'],db['quantity']))
        self.assertEqual([r['match'] for r in json_lines('wrenai-probe.jsonl')],[True,True,True,False,True,False])
        for r in json_lines('aks-store-probe.jsonl'):
            self.assertIsNone(r['alone'])
            self.assertEqual([e['orderId'] for e in r['together']],[r['other']])
            self.assertNotEqual(r['target'],r['other'])


if __name__ == '__main__':
    unittest.main()
