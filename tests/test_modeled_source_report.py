"""Check the reading editions against the versioned source directories."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/behavior-modeling"
SOURCES = ROOT / "data/repositories/modeled-systems"


class SourceLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            target = dict(attrs).get("href")
            if target:
                self.targets.append(target)


class ModeledSourceReport(unittest.TestCase):
    def test_both_editions_reach_each_pinned_project_and_a_business_file(self):
        editions = ROOT / "experiments/2026-11-16/ten-system-behavior"
        pages = json.loads((editions / "evidence/report-pages.json").read_text(encoding="utf-8"))["pages"]
        rows = json.loads((SOURCES / "versions.json").read_text(encoding="utf-8"))["systems"]
        projects = {row["system"]: row for row in rows}
        self.assertEqual(len(projects), 10)
        self.assertEqual(set(projects), {page["system"] for page in pages if page["system"]})
        for page in pages:
            key = page["system"]
            if not key:
                continue
            row = projects[key]
            directory = SOURCES / key
            for file in (REPORT / page["path"], REPORT / "report-print.html"):
                with self.subTest(system=key, edition=file.name):
                    links = SourceLinks()
                    links.feed(file.read_text(encoding="utf-8"))
                    self.assertIn(f"{row['upstream']}/tree/{row['commit']}", links.targets)
                    local = [(file.parent / p).resolve() for p in links.targets if p.startswith("../")]
                    self.assertTrue(directory.is_dir())
                    self.assertIn(directory, local)
                    self.assertTrue(any(p.is_relative_to(directory) and p.is_file() for p in local))
                    if row["patch"]:
                        patch = SOURCES.parent / row["patch"]
                        self.assertTrue(patch.is_file())
                        self.assertIn(patch, local)
