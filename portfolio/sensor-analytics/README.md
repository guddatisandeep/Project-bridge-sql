# Sensor Analytics — Data Quality and Anomaly Monitor

A small **Python + SQLite operational data project** using fictional pressure readings. It is independent of the older [sensor-pipeline.py](../sensor-pipeline.py) starter example.

## What it does
- Reads a CSV with \`asset\` and \`psi\` fields; rejects missing asset IDs, nonnumeric pressure and NaN/infinity.
- Separates valid readings from rejected records in SQLite and flags readings outside the configurable inclusive operating band (defaults: 25–45 PSI).
- Reports accepted/rejected/anomalous counts and per-asset averages/ranges.
- Replacing the latest snapshot on reruns avoids accidental double counting.
- **Not** a predictive-maintenance model or a live connected sensor feed.

## Run
From the repository root, using Python 3.10+ and no third-party packages:

\`\`\`bash
python portfolio/sensor-analytics/monitor.py
python portfolio/sensor-analytics/monitor.py --lower 30 --upper 40
python -m unittest discover -s portfolio/sensor-analytics/tests -v
\`\`\`

Sample source: [readings.csv](../readings.csv). Defaults write a local \`sensor-monitor.sqlite\` file (excluded by the root \`.gitignore\`). Tests create disposable databases.

## Scope
Synthetic four-row example; thresholds are illustrative only, **not** equipment safety limits. Technician review is required for any real operational interpretation.
