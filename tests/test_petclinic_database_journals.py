"""Compare Petclinic's HSQL transaction journals with independent database reads."""
import csv
from pathlib import Path
import re
import unittest


EVIDENCE = (Path(__file__).resolve().parents[1] / "experiments" / "2026-11-16"
            / "petclinic-behavior" / "evidence")


class PetclinicDatabaseJournals(unittest.TestCase):
    def test_owner_pet_and_visit_rows_match_the_recorded_readbacks(self):
        # The short probe has no independent TSV readback.
        for run in ("learn-20261116-182437", "conformance-20261116-182659"):
            for table, service in (("OWNERS", "customers"), ("PETS", "customers"),
                                   ("VISITS", "visits")):
                with self.subTest(run=run, table=table):
                    folder = EVIDENCE / run
                    log = folder / "database" / f"{service}.log"
                    rows = {}
                    for line in log.read_text().splitlines():
                        added = re.fullmatch(rf"INSERT INTO {table} VALUES\((.*)\)", line)
                        if added:
                            row = next(csv.reader([added[1]], quotechar="'"))
                            self.assertNotIn(row[0], rows)
                            rows[row[0]] = row
                        deleted = re.fullmatch(rf"DELETE FROM {table} WHERE ID=(\d+)", line)
                        if deleted:
                            del rows[deleted[1]]
                    with (folder / f"{table.lower()}-readback.tsv").open() as data:
                        reader = csv.reader(data, delimiter="\t")
                        self.assertEqual(next(reader)[0], "ID")
                        recorded = list(reader)
                    self.assertTrue(recorded)
                    self.assertEqual(len(rows), len(recorded))
                    for row in recorded:
                        self.assertEqual(rows[row[0]], row)
