import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "experiments/rest-api-study"
DATA = STUDY / "work/coverage-2026-11-09/data"


def records(tables, name):
    table = tables[name]
    return [dict(zip(table["columns"], row, strict=True)) for row in table["rows"]]


class RecoveredData(unittest.TestCase):
    def test_gitea_database_contains_one_recovered_write_per_completed_run(self):
        completed = 0
        empty = 0
        for snapshot in DATA.glob("gitea-*/gitea.db.business.json"):
            tables = json.loads(snapshot.read_text())["tables"]
            repositories = records(tables, "repository")
            issues = records(tables, "issue")
            if not repositories:
                self.assertEqual(issues, [])
                empty += 1
                continue
            self.assertEqual(repositories[0]["num_issues"], len(issues))
            self.assertEqual(repositories[0]["num_closed_issues"], 1)
            self.assertEqual(sum(issue["name"] == "Recovered after real SQLite write lock"
                                 for issue in issues), 1)
            completed += 1
        self.assertEqual((completed, empty), (3, 1))

    def test_smartfix_failure_and_recovery_link_to_input_and_stored_vector(self):
        run = DATA / "smartfix-20261109-144049-1b24a1"
        kb = json.loads((run / "knowledge-base.db.business.json").read_text())["tables"]
        vector_store = json.loads((run / "chroma/chroma.sqlite3.business.json").read_text())["tables"]
        docs = {r["status"]: r for r in records(kb, "documents")}
        self.assertEqual(docs["error"]["chunk_count"], 0)
        self.assertEqual(docs["processed"]["chunk_count"], 1)
        chunk, = records(kb, "chunks")
        self.assertEqual(chunk["document_id"], docs["processed"]["id"])
        self.assertEqual(chunk["text"], (run / "documents/uploads/recovery.txt").read_text().strip())
        vector, = records(vector_store, "embeddings_queue")
        self.assertEqual(vector["id"], chunk["vector_id"])
        self.assertEqual(vector["encoding"], "FLOAT32")
        self.assertEqual(len(bytes.fromhex(vector["vector_hex"])), 4 * chunk["embedding_dimensions"])

    def test_archive_matches_the_recorded_source_or_export(self):
        rows = json.loads((STUDY / "recheck-files.json").read_text())["items"]
        for row in rows:
            if row["status"] == "本地":
                self.assertTrue(row["reason"])
                continue
            path = (ROOT / row["file"]).resolve()
            self.assertTrue(path.is_relative_to(ROOT))
            expected = row["sha256"] if row["status"] == "原件" else row["archive_sha256"]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, row["file"])
