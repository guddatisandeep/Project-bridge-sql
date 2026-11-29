"""Local, explainable ML-assisted helpdesk ticket triage (Python standard library)."""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sqlite3
import sys
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATEGORIES = ("account_access", "hardware", "network", "printer", "software")
STOPWORDS = {"a", "an", "and", "are", "at", "be", "can", "for", "from", "i", "in", "is", "it", "my", "of", "on", "or", "the", "to", "we", "with"}
CRITICAL_PATTERNS = (
    r"\b(smoke|sparks?|burning smell|swollen battery|electrical shock)\b",
    r"\b(ransomware|suspected breach|stolen credentials|account compromised)\b",
)
HIGH_PATTERNS = (
    r"\b(entire office|all users|site[- ]wide|multiple buildings|production outage)\b",
    r"\b(phishing|suspicious login|unauthorized access)\b",
)


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS and len(t) > 1]


def load_data(filename: str) -> list[dict]:
    return json.loads((ROOT / filename).read_text(encoding="utf-8"))


class NaiveBayesTriage:
    """Multinomial naive Bayes trained only on fictional labeled examples."""

    def __init__(self, examples: list[dict]):
        self.doc_counts: Counter = Counter()
        self.word_counts: dict[str, Counter] = defaultdict(Counter)
        self.total_words: Counter = Counter()
        self.vocab: set[str] = set()
        for row in examples:
            label = row["category"]
            if label not in CATEGORIES:
                raise ValueError(f"Unsupported training category: {label}")
            self.doc_counts[label] += 1
            words = tokenize(row["text"])
            self.word_counts[label].update(words)
            self.total_words[label] += len(words)
            self.vocab.update(words)
        if not all(self.doc_counts[category] for category in CATEGORIES):
            raise ValueError("Training examples must cover all categories")
        self.n_docs = sum(self.doc_counts.values())

    def classify(self, description: str) -> tuple[str, float]:
        tokens = tokenize(description)
        if not tokens:
            return "software", 0.0
        scores: dict[str, float] = {}
        v = len(self.vocab) + 1
        for cat in CATEGORIES:
            score = math.log(self.doc_counts[cat] / self.n_docs)
            denom = self.total_words[cat] + v
            for token in tokens:
                score += math.log((self.word_counts[cat][token] + 1) / denom)
            scores[cat] = score
        best = max(scores, key=scores.get)
        m = max(scores.values())
        normalized = {k: math.exp(s - m) for k, s in scores.items()}
        confidence = normalized[best] / sum(normalized.values())
        return best, round(confidence, 3)


def priority_for(description: str) -> str:
    for pattern in CRITICAL_PATTERNS:
        if re.search(pattern, description, re.IGNORECASE):
            return "Critical"
    for pattern in HIGH_PATTERNS:
        if re.search(pattern, description, re.IGNORECASE):
            return "High"
    return "Normal"


def kb_match(description: str, category: str, docs: list[dict]) -> dict:
    """Transparent token overlap retrieval over curated local knowledge articles."""
    query = set(tokenize(description))
    candidates = [d for d in docs if d["category"] == category]
    def score(doc: dict) -> tuple[int, str]:
        terms = set(tokenize(doc["title"] + " " + doc["keywords"]))
        return len(query & terms), doc["id"]
    return max(candidates, key=score)


def get_connection(db_path: str | Path) -> sqlite3.Connection:
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_key TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            confidence REAL NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            kb_article TEXT NOT NULL,
            recommended_steps TEXT NOT NULL,
            escalation TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_tickets_priority_status ON tickets(priority, status);
    """)
    return con


def triage_text(description: str, classifier: NaiveBayesTriage, docs: list[dict]) -> dict:
    if not description or not description.strip():
        raise ValueError("Ticket description cannot be blank")
    if len(description) > 2000:
        raise ValueError("Use a description of 2000 characters or less")
    category, confidence = classifier.classify(description)
    kb = kb_match(description, category, docs)
    priority = priority_for(description)
    advice = kb["steps"]
    escalation = kb["escalation"]
    if priority == "Critical":
        advice = ["Do not attempt risky equipment or security changes.", "Notify the appropriate emergency/security response team immediately."]
        escalation = "Immediate escalation: safety/security lead; follow site emergency runbook."
    elif priority == "High":
        escalation = "Prompt escalation to the on-call support lead; verify impact. " + escalation
    elif confidence < 0.50:
        escalation = "Low ML confidence: request a technician review before action. " + escalation
    return {
        "description": description.strip(), "category": category, "confidence": confidence,
        "priority": priority, "kb_article": kb["id"],
        "recommended_steps": advice, "escalation": escalation,
        "human_approval_required": True,
    }


def save_ticket(con: sqlite3.Connection, result: dict, key: str | None = None) -> str:
    ticket_key = key or "DEMO-" + uuid.uuid4().hex[:10].upper()
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with con:
        con.execute("""
            INSERT OR IGNORE INTO tickets
              (ticket_key, description, category, confidence, priority, kb_article,
               recommended_steps, escalation, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ticket_key, result["description"], result["category"], result["confidence"],
              result["priority"], result["kb_article"], json.dumps(result["recommended_steps"]),
              result["escalation"], timestamp))
    return ticket_key


def import_samples(con: sqlite3.Connection, classifier: NaiveBayesTriage, docs: list[dict]) -> int:
    before = con.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    with (ROOT / "sample_tickets.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            result = triage_text(row["description"], classifier, docs)
            save_ticket(con, result, row["ticket_key"])
    return con.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] - before


def report(con: sqlite3.Connection) -> dict:
    rows = con.execute("SELECT category, priority, status, created_at FROM tickets").fetchall()
    categories = dict(Counter(row["category"] for row in rows))
    priorities = dict(Counter(row["priority"] for row in rows))
    statuses = dict(Counter(row["status"] for row in rows))
    return {"total_tickets": len(rows), "by_category": categories,
            "by_priority": priorities, "by_status": statuses,
            "open_high_or_critical": sum(row["status"] != "Closed" and row["priority"] in ("High", "Critical") for row in rows)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Explainable ML + SQLite IT helpdesk portfolio demo")
    parser.add_argument("--db", default=str(ROOT / "helpdesk.sqlite"), help="SQLite path (default: project folder)")
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("demo", help="Import synthetic tickets (idempotent) and print reporting metrics")
    triage_cmd = subs.add_parser("triage", help="Triage and store a new fictional ticket")
    triage_cmd.add_argument("description", help="Plain text problem description; avoid private data")
    subs.add_parser("report", help="Print aggregate ticket KPIs")
    args = parser.parse_args(argv)
    classifier = NaiveBayesTriage(load_data("training.json"))
    docs = load_data("knowledge.json")
    with get_connection(args.db) as con:
        if args.command == "demo":
            added = import_samples(con, classifier, docs)
            print(f"Imported {added} new synthetic tickets.")
            print(json.dumps(report(con), indent=2))
        elif args.command == "triage":
            result = triage_text(args.description, classifier, docs)
            result["ticket_key"] = save_ticket(con, result)
            print(json.dumps(result, indent=2))
        else:
            print(json.dumps(report(con), indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, sqlite3.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
