import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from handoff import history, open_db, pending, seed, update


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        folder = Path(self.temp.name)
        self.csv = folder / "handoffs.csv"
        self.csv.write_text(
            "Title,Asset,Owner,Priority,Status,NextAction\n"
            "Check pump,A,Day,High,Open,Verify gauge\n"
            "Reconcile stock,B,Night,Normal,In progress,Count bins\n"
            "Completed task,C,Day,Normal,Closed,Archive work order\n", encoding="utf-8")
        self.con = open_db(folder / "handoffs.sqlite")
        self.addCleanup(self.con.close)

    def test_seed_and_pending(self):
        self.assertEqual(seed(self.con, self.csv), 3)
        self.assertEqual([row["title"] for row in pending(self.con)], ["Check pump", "Reconcile stock"])

    def test_rerun_preserves_existing_updates(self):
        seed(self.con, self.csv)
        update(self.con, "Check pump", actor="Technician", owner="Night")
        self.assertEqual(seed(self.con, self.csv), 0)
        self.assertEqual(pending(self.con)[0]["owner"], "Night")

    def test_history_and_closure(self):
        seed(self.con, self.csv)
        update(self.con, "Check pump", actor="Supervisor", status="Closed", next_action="Verified gauge")
        self.assertEqual(len(pending(self.con)), 1)
        self.assertEqual(len(history(self.con, "Check pump")), 1)

    def test_closure_requires_note(self):
        seed(self.con, self.csv)
        with self.assertRaises(ValueError):
            update(self.con, "Check pump", actor="Supervisor", status="Closed")

    def test_missing_item_rejected(self):
        with self.assertRaises(ValueError):
            update(self.con, "Missing", actor="Tech", owner="Night")

    def test_closed_item_cannot_change(self):
        seed(self.con, self.csv)
        with self.assertRaises(ValueError):
            update(self.con, "Completed task", actor="Tech", owner="Night")


if __name__ == "__main__":
    unittest.main()
