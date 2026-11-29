import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import get_connection, save_ticket, triage_text, NaiveBayesTriage, load_data
from workflow import history, setup, transition


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.classifier = NaiveBayesTriage(load_data("training.json"))
        cls.docs = load_data("knowledge.json")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.con = get_connection(Path(self.temp.name) / "test.sqlite")
        self.addCleanup(self.con.close)
        setup(self.con)

    def add_ticket(self, text, key="CASE-01"):
        save_ticket(self.con, triage_text(text, self.classifier, self.docs), key)

    def test_assignment_and_audit(self):
        self.add_ticket("printer offline queue")
        result = transition(self.con, "CASE-01", "assign", "Tech A", assignee="Desk team")
        self.assertEqual(result["status"], "In progress")
        self.assertEqual(len(history(self.con, "CASE-01")), 1)

    def test_high_priority_escalation(self):
        self.add_ticket("Entire office network is down")
        result = transition(self.con, "CASE-01", "escalate", "Tech", "Network-wide outage")
        self.assertEqual(result["status"], "Escalated")

    def test_critical_cannot_close_without_escalation(self):
        self.add_ticket("Swollen battery with burning smell")
        with self.assertRaises(ValueError):
            transition(self.con, "CASE-01", "close", "Tech", "Problem resolved")
        transition(self.con, "CASE-01", "escalate", "Tech", "Safety team contacted")
        result = transition(self.con, "CASE-01", "close", "Lead", "Safety team handled the battery")
        self.assertEqual(result["status"], "Closed")

    def test_closed_ticket_immutable(self):
        self.add_ticket("Printer print queue stuck")
        transition(self.con, "CASE-01", "close", "Tech", "Cleared queue with authorization")
        with self.assertRaises(ValueError):
            transition(self.con, "CASE-01", "assign", "Lead", assignee="Team B")

    def test_missing_actor_rejected(self):
        self.add_ticket("VPN network connection fails")
        with self.assertRaises(ValueError):
            transition(self.con, "CASE-01", "escalate", "", "Needs review")

    def test_schema_migration_is_idempotent(self):
        setup(self.con)
        setup(self.con)
        self.assertIn("assignee", {x["name"] for x in self.con.execute("PRAGMA table_info(tickets)")})


if __name__ == "__main__":
    unittest.main()
