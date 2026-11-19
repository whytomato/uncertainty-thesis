"""Offline checks for catalog coverage and pinned source evidence; no app execution."""
import hashlib
import json
import pathlib
import re
import unittest

OUT = pathlib.Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((OUT / name).read_text())


class CatalogEvidence(unittest.TestCase):
    def test_ten_systems_have_detail_pages_and_source_evidence(self):
        candidates = read("candidate-analysis.json")
        systems = read("system-details.json")
        refs = read("source-index.json")
        ids = [c["id"] for c in candidates]
        self.assertEqual(len(ids), 10)
        self.assertEqual(len(set(ids)), 10)
        self.assertEqual(set(ids), set(systems))
        for candidate in candidates:
            key = candidate["id"]
            with self.subTest(system=key):
                self.assertTrue((OUT / f"research-{key}.html").is_file())
                self.assertTrue(any(r["repo"] == key for r in refs))
                self.assertTrue(systems[key]["services"])
                self.assertTrue(systems[key]["flows"])
                self.assertTrue(candidate["test"])
                for service, language, role, source_path in systems[key]["services"]:
                    self.assertTrue(all([service, language, role, source_path]))
        screening = read("selection-screening.json")
        self.assertEqual(len(screening["candidates"]), 10)
        for candidate in screening["candidates"]:
            self.assertIn(candidate["id"], ids)
            self.assertEqual(candidate["review_this_revision"], "static-source-only")
            self.assertFalse(candidate["application_tests_this_revision"])

    def test_ranking_agrees_with_overview_pages_and_navigation(self):
        ranking = read("priority-ranking.json")
        ranked = ranking["items"]
        ids = [item["id"] for item in ranked]
        self.assertEqual([item["rank"] for item in ranked], list(range(1, 11)))
        self.assertEqual(len(set(ids)), 10)
        self.assertEqual(ranking["recommended"], ids[:3])
        self.assertEqual(ranking["extended"], ids[3:5])
        self.assertEqual(ranking["runtime_actions_this_revision"], 0)
        self.assertEqual([r["id"] for r in read("candidate-analysis.json")], ids)
        self.assertEqual([r["id"] for r in read("selection-screening.json")["candidates"]], ids)
        pages = read("report-pages.json")
        self.assertEqual([p[0] for p in pages[1:11]], ids)
        overview = (OUT / "restapi-uncertainty-research.html").read_text()
        self.assertEqual(re.findall(r'<tr data-candidate="([^"]+)"', overview), ids)
        refs = read("source-index.json")
        for item in ranked:
            with self.subTest(system=item["id"]):
                for field in ["microservices", "rest", "internal_ai", "reason", "research_question", "limit"]:
                    self.assertTrue(item[field])
                self.assertGreaterEqual(len(item["evidence"]), 2)
                for ref in item["evidence"]:
                    self.assertIn(ref, refs)
                    self.assertEqual(ref["repo"], item["id"])
                detail = (OUT / f"research-{item['id']}.html").read_text()
                self.assertIn(f"第 {item['rank']} 位 · {item['tier']}", detail)
        for _, _, filename, _ in pages:
            page = (OUT / filename).read_text()
            nav = re.search(r'<nav class="topnav".*?</nav>', page, re.S)[0]
            self.assertEqual(re.findall(r'href="([^"]+)"', nav), [p[2] for p in pages])
            for stale in ["新增优先", "新增候选中", "本轮再补充五个", "优先选择 <strong>Petclinic 和 AKS Store"]:
                self.assertNotIn(stale, page)

    def test_source_snapshots_match_hashes_lines_and_pinned_urls(self):
        repos = {r["id"]: r for r in read("repositories.json")}
        refs = read("source-index.json")
        for ref in refs:
            with self.subTest(repo=ref["repo"], path=ref["path"], line=ref["line"]):
                snapshot = OUT / "evidence/sources" / ref["repo"] / ref["path"]
                data = snapshot.read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), ref["sha256"])
                self.assertIn(ref["term"], data.decode("utf-8-sig").splitlines()[ref["line"] - 1])
                repo = repos[ref["repo"]]
                expected = repo["remote"].removesuffix(".git") + f"/blob/{repo['commit']}/{ref['path']}#L{ref['line']}"
                self.assertEqual(ref["url"], expected)
        print(f"Verified {len(refs)} pinned source references and snapshot hashes")


if __name__ == "__main__":
    unittest.main(verbosity=2)
