"""Offline smoke: independent report pages, navigation and evidence links."""
import json
import pathlib
import unittest
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

OUT = pathlib.Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids, self.current, self.next, self.prev = [], set(), [], [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
            if a.get("aria-current") == "page":
                self.current.append(a["href"])
            if a.get("rel") == "next":
                self.next.append(a["href"])
            if a.get("rel") == "prev":
                self.prev.append(a["href"])


class ReportNavigation(unittest.TestCase):
    def test_all_pages_and_evidence_are_reachable(self):
        pages = json.loads((OUT / "report-pages.json").read_text())
        checked = 0
        for index, (key, title, filename, anchors) in enumerate(pages):
            with self.subTest(page=filename):
                text = (OUT / filename).read_text()
                page = Links(text)
                self.assertEqual(page.current, [filename])
                self.assertEqual(page.prev, [pages[index-1][2]] if index else [])
                self.assertEqual(page.next, [pages[index+1][2]] if index+1 < len(pages) else [])
                self.assertTrue(set(anchors) <= page.ids)
                for target in page.links:
                    url = urlsplit(target)
                    if url.scheme:
                        self.assertIn(url.scheme, ["http", "https"])
                        continue
                    file = OUT / unquote(url.path or filename)
                    self.assertTrue(file.is_file(), target)
                    if url.fragment and file.suffix == ".html":
                        self.assertIn(unquote(url.fragment), Links(file.read_text()).ids)
                    checked += 1
        self.assertGreater(checked, 100)
        print(f"Verified {len(pages)} pages and {checked} local links")


if __name__ == "__main__":
    unittest.main(verbosity=2)
