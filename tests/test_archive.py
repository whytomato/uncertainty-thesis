"""Offline archive smoke checks; no credentials, application services or models required."""
import hashlib
import json
import re
import unittest
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / 'catalog/manifest.json').read_text(encoding='utf-8'))['files']
GENERATED = {'papers/README.md', 'proposal/选题记录.md'}
NAVIGATION = ['README.md', 'AGENTS.md', 'papers/README.md', 'proposal/选题记录.md',
              'catalog/文件目录.md', 'catalog/归档说明.md']
SECRET_PATTERNS = {
    'private key': rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'GitHub token': rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})',
    'API key': rb'\bsk-[A-Za-z0-9_-]{24,}',
    'AWS access key': rb'\bAKIA[A-Z0-9]{16}\b',
    'JWT': rb'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}',
}


class HTML(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src') and value:
                self.links.append(value)
            elif key == 'id':
                self.ids.add(value)


class ArchiveSmoke(unittest.TestCase):
    def test_upload_scope_is_documents_only(self):
        for row in MANIFEST:
            self.assertIn(Path(row['path']).suffix, {'.pdf', '.pptx', '.html', '.md'})
            self.assertNotIn('/evidence/', row['path'])
        allowed = {row['path'] for row in MANIFEST} | set(NAVIGATION) | {
            'catalog/manifest.json', 'catalog/local-evidence.html', '.gitignore',
            'tests/test_archive.py',
        }
        actual = {str(p.relative_to(ROOT)) for p in ROOT.rglob('*')
                  if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}
        self.assertEqual(actual, allowed)

    def test_manifest_integrity_and_coverage(self):
        paths = [row['path'] for row in MANIFEST]
        self.assertEqual(len(paths), len(set(paths)), 'Duplicate destination in manifest')
        for row in MANIFEST:
            with self.subTest(path=row['path']):
                path = ROOT / row['path']
                self.assertTrue(path.resolve().is_relative_to(ROOT))
                self.assertFalse(path.is_symlink())
                self.assertTrue(row['sources'])
                self.assertIn(row['transformation'], ('none', 'archive-html-navigation'))
                content = path.read_bytes()
                self.assertEqual(len(content), row['bytes'])
                self.assertEqual(hashlib.sha256(content).hexdigest(), row['sha256'])
        actual = {str(p.relative_to(ROOT))
                  for name in ['papers', 'proposal', 'reports', 'presentations', 'archive']
                  for p in (ROOT / name).rglob('*')
                  if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
        self.assertEqual(actual - GENERATED, set(paths), 'Unindexed or missing material')

    def test_all_nine_desktop_materials_have_provenance(self):
        sources = {s for row in MANIFEST for s in row['sources']}
        desktop = {
            'uncertainty-literature-overview.pptx', '开题选题-不确定性传播.pptx',
            'uncertest_jss_full.pdf', 'Uncertainty_Modeling_for_SysML_v2(1).pdf',
            'uncertainty-propagation-polished.pptx', 'uncertainty-propagation-healthcare.pptx',
            '开题/sysmlv2-uncertainty-thesis-report.html',
            '开题/sysmlv2-uncertainty-proposal-review-2026-10.html',
            '开题/restapi-uncertainty-research.html',
        }
        self.assertTrue({'Desktop/论文/' + n for n in desktop} <= sources)
        self.assertNotIn('Documents/Codex/2026-09-09/diao/work/se-research/re2012.pdf', sources)
        self.assertIn('Documents/Codex/2026-09-09/diao/work/se-research/re2012-complete.pdf', sources)

    def check_link(self, source, link):
        url = urlsplit(link)
        if url.scheme or url.netloc:
            self.assertNotEqual(url.scheme, 'file', f'Non-portable link: {source}: {link}')
            return
        target = (source.parent / unquote(url.path)).resolve() if url.path else source
        self.assertTrue(target.is_relative_to(ROOT), f'Escaping link: {source}: {link}')
        self.assertTrue(target.exists(), f'Missing link: {source}: {link}')
        if url.fragment and target.suffix == '.html':
            self.assertIn(unquote(url.fragment), HTML(target.read_text(encoding='utf-8')).ids,
                          f'Missing anchor: {source}: {link}')

    def test_html_pages_and_generated_navigation_links(self):
        count = 0
        for row in MANIFEST:
            source = ROOT / row['path']
            if source.suffix != '.html':
                continue
            for link in HTML(source.read_text(encoding='utf-8')).links:
                with self.subTest(source=row['path'], link=link):
                    self.check_link(source, link)
                count += 1
        for name in NAVIGATION:
            source = ROOT / name
            for link in re.findall(r'!?\[[^\]]*\]\(([^)\n]+)\)', source.read_text(encoding='utf-8')):
                with self.subTest(source=name, link=link):
                    self.check_link(source, link)
                count += 1
        self.assertGreater(count, 300)
        evidence = ROOT / 'catalog/local-evidence.html'
        for target in HTML(evidence.read_text(encoding='utf-8')).links:
            self.check_link(evidence, target)

    def test_zip_pptx_and_pdf_containers(self):
        for row in MANIFEST:
            path = ROOT / row['path']
            with self.subTest(path=row['path']):
                if path.suffix in ('.zip', '.pptx'):
                    with zipfile.ZipFile(path) as archive:
                        self.assertIsNone(archive.testzip(), 'Broken ZIP member')
                        for name in archive.namelist():
                            self.assertFalse(Path(name).is_absolute())
                            self.assertNotIn('..', Path(name).parts)
                        if path.suffix == '.pptx':
                            self.assertIn('[Content_Types].xml', archive.namelist())
                            self.assertIn('ppt/presentation.xml', archive.namelist())
                elif path.suffix == '.pdf':
                    data = path.read_bytes()
                    self.assertTrue(data.startswith(b'%PDF-'))
                    self.assertIn(b'%%EOF', data[-2048:])

    def test_no_common_secret_patterns_in_materials_including_zip_members(self):
        for row in MANIFEST:
            path = ROOT / row['path']
            if path.suffix in ('.zip', '.pptx'):
                with zipfile.ZipFile(path) as archive:
                    streams = [(n, archive.read(n)) for n in archive.namelist() if not n.endswith('/')]
            else:
                streams = [('', path.read_bytes())]
            for member, data in streams:
                for label, pattern in SECRET_PATTERNS.items():
                    self.assertIsNone(re.search(pattern, data),
                                      f'{label} detected in {row["path"]}:{member}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
