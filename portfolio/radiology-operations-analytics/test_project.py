"""Basic regression tests for the synthetic radiology portfolio data."""
import unittest
from run_demo import build_connection

class TestRadiologyAnalytics(unittest.TestCase):
    def setUp(self):
        self.con = build_connection()

    def tearDown(self):
        self.con.close()

    def test_status_counts(self):
        got = dict(self.con.execute(
            "SELECT status, COUNT(*) FROM exams GROUP BY status").fetchall())
        self.assertEqual(got, {"Completed": 17, "Cancelled": 3, "No Show": 2})

    def test_report_backlog(self):
        pending = self.con.execute(
            "SELECT COUNT(*) FROM exams WHERE status='Completed' AND report_finalized_at IS NULL"
        ).fetchone()[0]
        self.assertEqual(pending, 1)

    def test_turnaround(self):
        result = self.con.execute(
            "SELECT ROUND(AVG((julianday(report_finalized_at)-julianday(completed_at))*24.0),2) "
            "FROM exams WHERE status='Completed' AND report_finalized_at IS NOT NULL"
        ).fetchone()[0]
        self.assertAlmostEqual(result, 2.73, places=2)

    def test_chronology(self):
        bad = self.con.execute(
            "SELECT COUNT(*) FROM exams WHERE "
            "(completed_at IS NOT NULL AND completed_at < scheduled_at) OR "
            "(report_finalized_at IS NOT NULL AND report_finalized_at < completed_at)"
        ).fetchone()[0]
        self.assertEqual(bad, 0)

if __name__ == "__main__":
    unittest.main()
