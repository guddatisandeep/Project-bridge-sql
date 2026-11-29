"""Sensor pressure quality monitoring demo. Standard-library Python + SQLite."""
import argparse
import csv
import json
import math
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = ROOT.parent / "readings.csv"
DEFAULT_DB = ROOT / "sensor-monitor.sqlite"


def open_db(path):
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    con.executescript("""
        CREATE TABLE IF NOT EXISTS readings (
            source_row INTEGER PRIMARY KEY, asset TEXT NOT NULL,
            psi REAL NOT NULL, anomaly INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS rejected (
            source_row INTEGER PRIMARY KEY, asset TEXT, raw_value TEXT,
            reason TEXT NOT NULL
        );
    """)
    return con


def ingest(con, csv_path, lower=25.0, upper=45.0):
    if not (math.isfinite(lower) and math.isfinite(upper) and lower < upper):
        raise ValueError("Specify finite bounds with lower < upper")
    with open(csv_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not {"asset", "psi"}.issubset(reader.fieldnames):
            raise ValueError("CSV must contain asset and psi columns")
        with con:
            con.execute("DELETE FROM readings")
            con.execute("DELETE FROM rejected")
            for line, row in enumerate(reader, start=2):
                asset = (row.get("asset") or "").strip()
                raw = (row.get("psi") or "").strip()
                try:
                    value = float(raw)
                    if not math.isfinite(value):
                        raise ValueError("nonfinite")
                    if not asset:
                        raise ValueError("missing_asset")
                except ValueError:
                    con.execute(
                        "INSERT INTO rejected VALUES (?, ?, ?, ?)",
                        (line, asset, raw, "missing_asset" if not asset else "invalid_pressure"),
                    )
                    continue
                is_anomaly = int(value < lower or value > upper)
                con.execute(
                    "INSERT INTO readings VALUES (?, ?, ?, ?)",
                    (line, asset, value, is_anomaly),
                )
    return summary(con)


def summary(con):
    totals = con.execute("""
        SELECT COUNT(*) AS accepted, COALESCE(SUM(anomaly), 0) AS anomalies
        FROM readings
    """).fetchone()
    rejected = con.execute("SELECT COUNT(*) FROM rejected").fetchone()[0]
    by_asset = [dict(row) for row in con.execute("""
        SELECT asset, COUNT(*) AS samples, ROUND(AVG(psi), 2) AS mean_psi,
               MIN(psi) AS min_psi, MAX(psi) AS max_psi, SUM(anomaly) AS anomalies
        FROM readings GROUP BY asset ORDER BY asset
    """)]
    return {"accepted": totals["accepted"], "anomalies": totals["anomalies"],
            "rejected": rejected, "assets": by_asset}


def main():
    parser = argparse.ArgumentParser(description="Synthetic sensor pressure QA / anomaly reporting")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--lower", type=float, default=25.0)
    parser.add_argument("--upper", type=float, default=45.0)
    args = parser.parse_args()
    with open_db(args.db) as con:
        print(json.dumps(ingest(con, args.csv, args.lower, args.upper), indent=2))


if __name__ == "__main__":
    main()
