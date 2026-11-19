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

    def test_every_proposal_has_source_paper_controls_and_oracle(self):
        design = read('top-three-analysis.json')
        self.assertEqual(design['runtime_actions'], 0)
        self.assertEqual(design['status'], 'design-only; not executed')
        sources = read('deep-source-index.json')
        papers = {p['id'] for p in read('paper-index.json')}
        self.assertEqual(set(design['systems']), set(read('priority-ranking.json')['recommended']))
        ids = []
        for repo, proposals in design['systems'].items():
            page = (OUT/f'research-{repo}.html').read_text()
            for proposal in proposals:
                ids.append(proposal['id'])
                self.assertIn(f'id="{proposal["id"]}"', page)
                for field in ['setup','change','observe','oracle','measure']:
                    self.assertTrue(proposal[field])
                    self.assertIn(proposal[field], page)
                self.assertTrue(proposal['papers'])
                for paper in proposal['papers']:
                    self.assertIn(paper, papers)
                    self.assertIn(f'research-papers.html#{paper}', page)
                self.assertTrue(proposal['sources'])
                for key in proposal['sources']:
                    self.assertEqual(sources[key]['repo'], repo)
                    self.assertIn(sources[key]['url'], page)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 10)

    def test_user_papers_are_preserved_and_all_locators_rendered(self):
        index = read('paper-index.json')
        self.assertEqual({p['id'] for p in index}, {'psum','uncertest','hyppotest','saup','uprop'})
        page = (OUT/'research-papers.html').read_text()
        for paper in index:
            self.assertIn(f'id="{paper["id"]}"', page)
            self.assertIn(paper['locator'], page)
            self.assertIn(paper['limit'], page)
            if 'local' in paper:
                self.assertEqual(hashlib.sha256((OUT/paper['local']).read_bytes()).hexdigest(), paper['sha256'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
