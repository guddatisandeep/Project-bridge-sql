"""Human-controlled case workflow and audit history for the local helpdesk MVP."""
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app import get_connection, import_samples, NaiveBayesTriage, load_data


def setup(con):
    """Add a safe, additive schema extension to existing helpdesk databases."""
    columns = {row["name"] for row in con.execute("PRAGMA table_info(tickets)")}
    if "assignee" not in columns:
        con.execute("ALTER TABLE tickets ADD COLUMN assignee TEXT NOT NULL DEFAULT 'Unassigned'")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS ticket_events (
            id INTEGER PRIMARY KEY,
            ticket_key TEXT NOT NULL,
            action TEXT NOT NULL,
            actor TEXT NOT NULL,
            details TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(ticket_key) REFERENCES tickets(ticket_key)
        );
        CREATE INDEX IF NOT EXISTS idx_ticket_events_key ON ticket_events(ticket_key, id);
    """)


def _find(con, key):
    ticket = con.execute("SELECT * FROM tickets WHERE ticket_key = ?", (key,)).fetchone()
    if ticket is None:
        raise ValueError("Ticket not found")
    return ticket


def _event(con, key, action, actor, details):
    con.execute(
        "INSERT INTO ticket_events(ticket_key, action, actor, details, created_at) VALUES (?,?,?,?,?)",
        (key, action, actor, details, datetime.now(timezone.utc).isoformat(timespec="seconds")),
    )


def transition(con, key, action, actor, note="", assignee=None):
    if not actor or not actor.strip():
        raise ValueError("Actor is required for audit history")
    if action not in {"assign", "escalate", "close"}:
        raise ValueError("Unsupported action")
    ticket = _find(con, key)
    if ticket["status"] == "Closed":
        raise ValueError("Closed tickets cannot be changed")
    note = note.strip()
    if action == "assign":
        if not assignee or not assignee.strip():
            raise ValueError("Assignment needs a nonblank assignee")
        status = "In progress"
        new_owner = assignee.strip()
        details = f"Assigned to {new_owner}. {note}".strip()
    elif action == "escalate":
        if not note:
            raise ValueError("Escalation needs a reason")
        status = "Escalated"
        new_owner = ticket["assignee"]
        details = note
    else:
        if not note:
            raise ValueError("Closure needs a resolution note")
        if ticket["priority"] == "Critical":
            has_escalation = con.execute(
                "SELECT 1 FROM ticket_events WHERE ticket_key=? AND action='escalate' LIMIT 1",
                (key,),
            ).fetchone()
            if not has_escalation:
                raise ValueError("Critical ticket requires documented escalation before closure")
        status = "Closed"
        new_owner = ticket["assignee"]
        details = note
    with con:
        con.execute("UPDATE tickets SET status=?,assignee=? WHERE ticket_key=?",
                    (status, new_owner, key))
        _event(con, key, action, actor.strip(), details)
    return {"ticket_key": key, "status": status, "assignee": new_owner, "action": action}


def history(con, key):
    _find(con, key)
    return [dict(row) for row in con.execute("""
        SELECT action, actor, details, created_at FROM ticket_events
        WHERE ticket_key=? ORDER BY id
    """, (key,))]


def main():
    parser = argparse.ArgumentParser(description="Auditable workflow for synthetic helpdesk tickets")
    parser.add_argument("--db", type=Path, default=Path(__file__).resolve().parent / "helpdesk.sqlite")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed")
    change = commands.add_parser("change")
    change.add_argument("ticket_key")
    change.add_argument("action", choices=["assign", "escalate", "close"])
    change.add_argument("--actor", required=True)
    change.add_argument("--note", default="")
    change.add_argument("--assignee")
    audit = commands.add_parser("history")
    audit.add_argument("ticket_key")
    args = parser.parse_args()
    with get_connection(args.db) as con:
        setup(con)
        if args.command == "seed":
            n = import_samples(con, NaiveBayesTriage(load_data("training.json")), load_data("knowledge.json"))
            print(json.dumps({"new_synthetic_tickets": n}))
        elif args.command == "change":
            print(json.dumps(transition(con, args.ticket_key, args.action, args.actor, args.note, args.assignee), indent=2))
        else:
            print(json.dumps(history(con, args.ticket_key), indent=2))


if __name__ == "__main__":
    main()
