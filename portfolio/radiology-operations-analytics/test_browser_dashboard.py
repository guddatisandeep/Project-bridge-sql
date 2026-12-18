"""Check that the standalone browser dashboard embeds the exact synthetic CSV data."""
import csv
import json
import re
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def embedded_exams():
    html = (ROOT / "reports" / "interactive-dashboard.html").read_text(encoding="utf-8")
    match = re.search(r"const EXAMS\s*=\s*(\[.*?\]);", html, flags=re.DOTALL)
    if match is None:
        raise ValueError("Browser dashboard has no embedded EXAMS array")
    return json.loads(match.group(1))


class TestBrowserDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = embedded_exams()
        with (ROOT / "data" / "synthetic_exams.csv").open(
            newline="", encoding="utf-8"
        ) as handle:
            cls.csv_rows = list(csv.DictReader(handle))

    def test_dashboard_matches_source_csv_exactly(self):
        self.assertEqual(len(self.rows), len(self.csv_rows))
        for actual, source in zip(self.rows, self.csv_rows):
            self.assertEqual(
                actual,
                {
                    "id": int(source["exam_id"]),
                    "modality": source["modality"],
                    "scheduled": source["scheduled_at"],
                    "completed": source["completed_at"],
                    "finalized": source["report_finalized_at"],
                    "status": source["status"],
                },
            )

    def test_dashboard_baseline_matches_sql_report(self):
        complete = [r for r in self.rows if r["status"] == "Completed"]
        finalized = [r for r in complete if r["finalized"]]
        durations = [
            (
                datetime.strptime(r["finalized"], "%Y-%m-%d %H:%M")
                - datetime.strptime(r["completed"], "%Y-%m-%d %H:%M")
            ).total_seconds() / 3600
            for r in finalized
        ]
        self.assertEqual(len(self.rows), 22)
        self.assertEqual(len(complete), 17)
        self.assertEqual(sum(r["status"] == "Cancelled" for r in self.rows), 3)
        self.assertEqual(sum(r["status"] == "No Show" for r in self.rows), 2)
        self.assertEqual(len(finalized), 16)
        self.assertEqual(len(complete) - len(finalized), 1)
        self.assertEqual(round(sum(durations) / len(durations), 2), 2.73)

    def test_filter_controls_exist(self):
        html = (ROOT / "reports" / "interactive-dashboard.html").read_text(encoding="utf-8")
        for control in ("modality", "status", "from", "to", "reset", "export"):
            self.assertIn('id="' + control + '"', html)
        self.assertIn("Export filtered CSV", html)
        self.assertNotIn("http://", html)
        self.assertNotIn("<script src=", html)


if __name__ == "__main__":
    unittest.main()
