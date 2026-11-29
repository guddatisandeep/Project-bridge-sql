"""Local shift handoff tracker with SQLite state changes and audit history."""
import argparse
import csv
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = ROOT.parent / "handoffs.csv"
DEFAULT_DB = ROOT / "handoffs.sqlite"
STATES = {"Open", "In progress", "Closed"}


def open_db(path):
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS handoffs(
            id INTEGER PRIMARY KEY, title TEXT NOT NULL UNIQUE, asset TEXT NOT NULL,
            owner TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL,
            next_action TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS history(
            id INTEGER PRIMARY KEY, handoff_id INTEGER NOT NULL, action TEXT NOT NULL,
            actor TEXT NOT NULL, details TEXT NOT NULL, occurred_at TEXT NOT NULL,
            FOREIGN KEY(handoff_id) REFERENCES handoffs(id)
        );
    """)
    return con


def seed(con, csv_path):
    inserted = 0
    with open(csv_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = {"Title", "Asset", "Owner", "Priority", "Status", "NextAction"}
        if reader.fieldnames is None or not fields.issubset(reader.fieldnames):
            raise ValueError("CSV missing required handoff columns")
        with con:
            for row in reader:
                if row["Status"] not in STATES or not all((row[k] or "").strip() for k in fields):
                    raise ValueError("Invalid or blank handoff data")
                result = con.execute(
                    "INSERT OR IGNORE INTO handoffs(title,asset,owner,priority,status,next_action) VALUES (?,?,?,?,?,?)",
                    tuple(row[k].strip() for k in ["Title", "Asset", "Owner", "Priority", "Status", "NextAction"]),
                )
                inserted += result.rowcount
    return inserted


def record(con, handoff_id, action, actor, details):
    con.execute("INSERT INTO history(handoff_id,action,actor,details,occurred_at) VALUES (?,?,?,?,?)",
                (handoff_id, action, actor, details, datetime.now(timezone.utc).isoformat(timespec="seconds")))


def update(con, title, actor, status=None, owner=None, next_action=None):
    if not actor or not actor.strip():
        raise ValueError("Actor is required")
    row = con.execute("SELECT * FROM handoffs WHERE title = ?", (title,)).fetchone()
    if row is None:
        raise ValueError("Handoff not found")
    if row["status"] == "Closed":
        raise ValueError("Closed handoffs cannot be modified")
    if status is not None and status not in STATES:
        raise ValueError("Unknown status")
    if any(value is not None and not value.strip() for value in (owner, next_action)):
        raise ValueError("Owner/next action cannot be empty")
    new_status = status if status is not None else row["status"]
    new_owner = owner if owner is not None else row["owner"]
    new_action = next_action if next_action is not None else row["next_action"]
    if new_status == "Closed" and not next_action:
        raise ValueError("Closing requires a final action note")
    with con:
        con.execute("UPDATE handoffs SET status=?, owner=?, next_action=? WHERE id=?",
                    (new_status, new_owner, new_action, row["id"]))
        record(con, row["id"], "updated", actor,
               f"status={new_status};owner={new_owner};next_action={new_action}")
    return dict(con.execute("SELECT * FROM handoffs WHERE id=?", (row["id"],)).fetchone())


def pending(con):
    return [dict(row) for row in con.execute(
        "SELECT title,asset,owner,priority,status,next_action FROM handoffs WHERE status != 'Closed' ORDER BY CASE priority WHEN 'High' THEN 0 ELSE 1 END,title"
    )]


def history(con, title):
    return [dict(row) for row in con.execute("""
        SELECT h.action,h.actor,h.details,h.occurred_at FROM history h
        JOIN handoffs t ON t.id=h.handoff_id WHERE t.title=? ORDER BY h.id
    """, (title,))]


def main():
    p = argparse.ArgumentParser(description="Fictional shift handoff SQLite CLI")
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    cmds = p.add_subparsers(dest="command", required=True)
    init = cmds.add_parser("seed")
    init.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    cmds.add_parser("pending")
    edit = cmds.add_parser("update")
    edit.add_argument("title")
    edit.add_argument("--actor", required=True)
    edit.add_argument("--status", choices=sorted(STATES))
    edit.add_argument("--owner")
    edit.add_argument("--next-action")
    audit = cmds.add_parser("history")
    audit.add_argument("title")
    args = p.parse_args()
    with open_db(args.db) as con:
        if args.command == "seed":
            print(json.dumps({"inserted": seed(con, args.csv)}))
        elif args.command == "pending":
            print(json.dumps(pending(con), indent=2))
        elif args.command == "update":
            print(json.dumps(update(con, args.title, args.actor, args.status, args.owner, args.next_action), indent=2))
        elif args.command == "history":
            print(json.dumps(history(con, args.title), indent=2))


if __name__ == "__main__":
    main()
