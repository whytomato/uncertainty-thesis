"""Offline integrity checks for the report; these never call candidate applications."""
import hashlib
import json
from pathlib import Path
import unittest

OUT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((OUT/name).read_text())


class ResearchDesign(unittest.TestCase):
    def test_deep_claim_sources_have_exact_snapshot_and_commit(self):
        repos = {r['id']:r for r in read('repositories.json')}
        index = read('deep-source-index.json')
        self.assertEqual(set(r['repo'] for r in index.values()), {'petclinic','heroes','travel'})
        for key, ref in index.items():
            with self.subTest(source=key):
                data = (OUT/'evidence/sources'/ref['repo']/ref['path']).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), ref['sha256'])
                self.assertIn(ref['term'], data.decode('utf-8-sig').splitlines()[ref['line']-1])
                self.assertEqual(ref['commit'], repos[ref['repo']]['commit'])
                self.assertEqual(ref['url'], repos[ref['repo']]['remote'].removesuffix('.git')+
                                 f'/blob/{ref["commit"]}/{ref["path"]}#L{ref["line"]}')

    def test_selection_goal_and_source_boundaries_are_in_all_details(self):
        selection = read('repository-modeling.json')
        self.assertEqual(selection['runtime_actions'], 0)
        self.assertEqual(selection['status'], 'source-screening; extraction and generation not implemented')
        self.assertIn('SysML v2', selection['purpose'])
        ranking = read('priority-ranking.json')
        self.assertEqual(list(selection['items']), [r['id'] for r in ranking['items']])
        top = read('top-three-analysis.json')
        self.assertEqual(list(top['systems']), ranking['recommended'])
        for repo, assessment in selection['items'].items():
            page = (OUT/f'research-{repo}.html').read_text()
            self.assertIn('id="modeling-fit"', page)
            for field in ['reason','extract','boundary']:
                self.assertTrue(assessment[field])
                self.assertIn(assessment[field], page)
            for key in assessment.get('sources', []):
                source = read('deep-source-index.json')[key]
                self.assertEqual(source['repo'], repo)
                self.assertIn(source['url'], page)
        for _, _, filename, _ in read('report-pages.json'):
            page = (OUT/filename).read_text()
            for stale in ['怎样设计不确定性实验','id="experiments"','id="shared-design"','10 个待执行实验方案','论文与实验设计','>实验方法<']:
                self.assertNotIn(stale, page)
        criteria = (OUT/'research-method.html').read_text()
        self.assertIn('选库依据', criteria)
        self.assertIn('尚未验证自动提取器或 SysML v2 生成器', criteria)

    def test_user_papers_are_preserved_and_all_locators_rendered(self):
        index = read('paper-index.json')
        self.assertEqual({p['id'] for p in index}, {'psum','uncertest','hyppotest','saup','uprop'})
        page = (OUT/'research-papers.html').read_text()
        for paper in index:
            self.assertIn(f'id="{paper["id"]}"', page)
            self.assertIn(paper['locator'], page)
            self.assertIn(paper['selection_relevance'], page)
            self.assertIn(paper['selection_limit'], page)
            if 'local' in paper:
                self.assertEqual(hashlib.sha256((OUT/paper['local']).read_bytes()).hexdigest(), paper['sha256'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
