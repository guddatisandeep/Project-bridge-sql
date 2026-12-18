"""Reproducible, offline radiology SQL demo. Only synthetic data is used."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def build_connection():
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
    with (ROOT / "data" / "synthetic_exams.csv").open(newline="", encoding="utf-8") as handle:
        records = list(csv.DictReader(handle))
    for record in records:
        for name in ("completed_at", "report_finalized_at"):
            if record[name] == "":
                record[name] = None
    con.executemany(
        """INSERT INTO exams
           (exam_id, modality, scheduled_at, completed_at, report_finalized_at, status)
           VALUES (:exam_id, :modality, :scheduled_at, :completed_at, :report_finalized_at, :status)""",
        records,
    )
    con.commit()
    return con

def main():
    con = build_connection()
    text = (ROOT / "sql" / "analysis.sql").read_text(encoding="utf-8")
    # Each SQL statement is a separate read-only report, terminated by a semicolon.
    for statement in text.split(";"):
        statement = statement.strip()
        if not statement:
            continue
        comment = [line[3:].strip() for line in statement.splitlines()
                   if line.startswith("-- Q")]
        label = comment[0] if comment else "Additional query"
        cursor = con.execute(statement)
        columns = [column[0] for column in cursor.description]
        print("\n" + label)
        print(" | ".join(columns))
        for record in cursor:
            print(" | ".join("NULL" if value is None else str(value) for value in record))
    con.close()

if __name__ == "__main__":
    main()
