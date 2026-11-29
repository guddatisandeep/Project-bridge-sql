import csv
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from monitor import ingest, open_db, summary


class SensorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        folder = Path(self.temp.name)
        self.csv = folder / "reading.csv"
        self.db = open_db(folder / "reading.sqlite")
        self.addCleanup(self.db.close)

    def write_rows(self, rows):
        with self.csv.open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow(["asset", "psi"])
            writer.writerows(rows)

    def test_accept_reject_and_outlier(self):
        self.write_rows([["A", 35], ["A", 48], ["B", "unknown"], ["B", 20]])
        stats = ingest(self.db, self.csv)
        self.assertEqual((stats["accepted"], stats["rejected"], stats["anomalies"]), (3, 1, 2))
        self.assertEqual(stats["assets"][0]["mean_psi"], 41.5)

    def test_rerun_replaces_snapshot(self):
        self.write_rows([["A", 33]])
        ingest(self.db, self.csv)
        ingest(self.db, self.csv)
        self.assertEqual(summary(self.db)["accepted"], 1)

    def test_boundaries_inclusive(self):
        self.write_rows([["A", 25], ["A", 45]])
        self.assertEqual(ingest(self.db, self.csv)["anomalies"], 0)

    def test_invalid_bounds_rejected(self):
        self.write_rows([["A", 32]])
        with self.assertRaises(ValueError):
            ingest(self.db, self.csv, 50, 20)

    def test_missing_header_rejected(self):
        self.csv.write_text("machine,value\nA,10\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            ingest(self.db, self.csv)

    def test_nonfinite_and_missing_asset_rejected(self):
        self.write_rows([["A", "nan"], ["", 40], ["A", "inf"]])
        stats = ingest(self.db, self.csv)
        self.assertEqual(stats["rejected"], 3)


if __name__ == "__main__":
    unittest.main()
