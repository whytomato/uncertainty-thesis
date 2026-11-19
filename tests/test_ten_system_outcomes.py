"""Include both archived offline evidence suites in the project's normal test command."""
from pathlib import Path
from runpy import run_path
import unittest


EXPERIMENT = Path(__file__).resolve().parents[1] / 'experiments' / '2026-11-19-十系统状态与不确定性'


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for relative_path, case in [
        ('十系统业务流转/tests/test_evidence.py', 'Evidence'),
        ('状态与不确定性/tests/test_atlas_evidence.py', 'AtlasEvidence'),
    ]:
        test_class = run_path(str(EXPERIMENT / relative_path))[case]
        suite.addTests(loader.loadTestsFromTestCase(test_class))
    return suite
