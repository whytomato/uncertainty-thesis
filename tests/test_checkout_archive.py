"""Check that local changes and synthetic Gitea repositories survive an archive checkout."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'data/repositories'


class CheckoutArchive(unittest.TestCase):
    def test_worktree_overlay_files_match(self):
        data = json.loads((CATALOG / 'checkouts.json').read_text())
        for repo in data['repositories']:
            for checkout in repo['checkouts']:
                patch = checkout.get('tracked_changes_patch')
                if patch:
                    file = CATALOG / patch
                    self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(), file.stem)
                for entry in checkout.get('untracked_files', []):
                    with self.subTest(source=checkout['local_source'], name=entry['path']):
                        self.assertFalse(Path(entry['path']).is_absolute())
                        self.assertNotIn('..', Path(entry['path']).parts)
                        path = ROOT / entry['archived_path']
                        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), entry['sha256'])

    def test_gitea_readback_bundles_clone_offline(self):
        records = json.loads((CATALOG / 'worktree-audit/audit.json').read_text())
        self.assertEqual(len(records['local_gitea_readbacks']), 3)
        for item in records['local_gitea_readbacks']:
            bundle = ROOT / item['archive']
            with self.subTest(commit=item['head']), tempfile.TemporaryDirectory() as checkout:
                self.assertEqual(hashlib.sha256(bundle.read_bytes()).hexdigest(), item['sha256'])
                subprocess.run(['git', 'clone', '-q', '-b', 'main', str(bundle), checkout], check=True)
                actual = subprocess.check_output(['git', '-C', checkout, 'rev-parse', 'HEAD'], text=True)
                self.assertEqual(actual.strip(), item['head'])
                self.assertEqual((Path(checkout) / 'README.md').read_text(),
                                 '# database-recovery\n\nSynthetic persistence and recovery acceptance')
