"""Run: python portfolio/sensor-pipeline.py (Python 3, standard library only)."""
import csv
import math
import sqlite3
from pathlib import Path


def main():
    folder = Path(__file__).resolve().parent
    db = sqlite3.connect(folder / "sensor-demo.sqlite")
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS raw_readings (asset TEXT, psi TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS clean_readings (asset TEXT, psi REAL)")
        db.execute("CREATE TABLE IF NOT EXISTS rejects (asset TEXT, psi TEXT)")
        # Replace the snapshot atomically so reruns do not double-count rows.
        for table in ("raw_readings", "clean_readings", "rejects"):
            db.execute(f"DELETE FROM {table}")
        with (folder / "readings.csv").open(newline="") as source:
            for row in csv.DictReader(source):
                asset, raw = row["asset"], row["psi"]
                db.execute("INSERT INTO raw_readings VALUES (?, ?)", (asset, raw))
                try:
                    pressure = float(raw)
                    if not asset.strip() or not math.isfinite(pressure):
                        raise ValueError
                except ValueError:
                    db.execute("INSERT INTO rejects VALUES (?, ?)", (asset, raw))
                else:
                    db.execute("INSERT INTO clean_readings VALUES (?, ?)", (asset, pressure))
        db.execute("CREATE VIEW IF NOT EXISTS asset_summary AS SELECT asset, COUNT(*) AS samples, AVG(psi) AS mean_psi FROM clean_readings GROUP BY asset")
    for record in db.execute("SELECT * FROM asset_summary ORDER BY asset"):
        print(*record)
    print("Rejected rows:", db.execute("SELECT COUNT(*) FROM rejects").fetchone()[0])
    db.close()


if __name__ == "__main__":
    main()
