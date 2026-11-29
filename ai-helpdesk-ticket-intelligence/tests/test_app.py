import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import (NaiveBayesTriage, get_connection, import_samples, kb_match, load_data,
                 priority_for, report, save_ticket, triage_text)


class TriageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.classifier = NaiveBayesTriage(load_data("training.json"))
        cls.docs = load_data("knowledge.json")

    def test_predicts_network_ticket(self):
        result = triage_text("Wifi internet network connection keeps dropping", self.classifier, self.docs)
        self.assertEqual(result["category"], "network")
        self.assertEqual(result["kb_article"], "KB-NET-01")
        self.assertTrue(result["human_approval_required"])

    def test_critical_safety_overrides_normal_support_advice(self):
        result = triage_text("Laptop swollen battery emitting burning smell", self.classifier, self.docs)
        self.assertEqual(result["priority"], "Critical")
        self.assertIn("Immediate escalation", result["escalation"])
        self.assertNotIn("Check connections", " ".join(result["recommended_steps"]))

    def test_high_priority_outage(self):
        self.assertEqual(priority_for("entire office network unavailable"), "High")

    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            triage_text("  ", self.classifier, self.docs)

    def test_seed_is_idempotent_and_reports(self):
        with tempfile.TemporaryDirectory() as folder:
            with get_connection(Path(folder) / "test.sqlite") as con:
                self.assertEqual(import_samples(con, self.classifier, self.docs), 10)
                self.assertEqual(import_samples(con, self.classifier, self.docs), 0)
                result = report(con)
                self.assertEqual(result["total_tickets"], 10)
                self.assertGreaterEqual(result["open_high_or_critical"], 2)
                self.assertIn("Critical", result["by_priority"])

    def test_ticket_persistence_and_duplicate_protection(self):
        with tempfile.TemporaryDirectory() as folder:
            with get_connection(Path(folder) / "test.sqlite") as con:
                result = triage_text("Printer print queue stuck", self.classifier, self.docs)
                save_ticket(con, result, "TKT-EXAMPLE")
                save_ticket(con, result, "TKT-EXAMPLE")
                self.assertEqual(report(con)["total_tickets"], 1)


if __name__ == "__main__":
    unittest.main()
