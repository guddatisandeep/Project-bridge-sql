# Radiology Operations Analytics — Healthcare SQL Reporting Portfolio

[![Radiology SQL tests](https://github.com/guddatisandeep/Project-bridge-sql/actions/workflows/radiology-analytics.yml/badge.svg)](https://github.com/guddatisandeep/Project-bridge-sql/actions/workflows/radiology-analytics.yml)

**Project type:** Reproducible, offline SQL reporting demonstration  
**Tools:** SQLite SQL, Python standard library, CSV, Markdown  
**Dataset:** 22 completely fictional radiology exam events, dated December 1–7, 2026  
**Scope:** Operational analytics only. No patient data, diagnosis, DICOM images, EHR access, live hospital data, or production Power BI deployment.

**Start here:** [View the sample dashboard](reports/dashboard.md) · [Read the SQL queries](sql/analysis.sql) · [Explore fictional exam data](data/synthetic_exams.csv) · [Run the demo](run_demo.py)

## 1. Business problem

A hospital radiology operations team may need a clear view of the number of imaging examinations scheduled versus completed, cancellations, no-shows, and the time between the end of an exam and finalization of its report. This simulated project models those operational questions using fictional data to demonstrate how SQL can power repeatable reports. It is **not** clinical decision support.

## 2. End-to-end architecture

```mermaid
flowchart TD
  A["Synthetic radiology appointment records<br/>CSV: 22 exams"] --> B["Ingest and validate<br/>Python CSV reader and SQLite constraints"]
  B --> C[("SQLite exams table<br/>modality, status and timestamps")]
  C --> D["SQL reporting queries<br/>KPI counts, modality mix,<br/>report turnaround and backlog"]
  D --> E["GitHub-viewable dashboard<br/>Markdown tables and chart"]
  C --> F["Data quality and regression tests"]
```

In a real healthcare setting, an authorized operational export might originate from a **Radiology Information System (RIS)** and related reporting records. This project intentionally uses a static, synthetic CSV instead. It does not integrate with RIS, PACS, EHR, or Power BI.

### What happens at each stage

1. **Data source:** `data/synthetic_exams.csv` provides one invented appointment per row. Its columns are `exam_id`, `modality`, `scheduled_at`, `completed_at`, `report_finalized_at`, and `status`. CT, MRI, XR (X-ray), and US (ultrasound) are represented.
2. **Data preparation:** `run_demo.py` reads the CSV and maps empty timestamps to SQL NULL. `sql/schema.sql` defines the SQLite table with a unique exam ID and status/modality rules.
3. **Storage:** Each exam is stored as one row in the `exams` table. Timestamps track key steps in the exam-to-report workflow.
4. **SQL analysis:** `sql/analysis.sql` has annotated queries calculating workload, completion rate, cancellation and no-show counts, report turnaround, pending reports, daily volumes, and chronological inconsistencies.
5. **Presentation and review:** `reports/dashboard.md` displays the sample figures and a simple chart on GitHub. `test_project.py` contains repeatable checks.

## 3. Sample operational findings

All figures are fictional examples, **not real hospital performance or healthcare benchmarks**.

| KPI | Result | Definition |
|---|---:|---|
| Scheduled exams | 22 | Count of all records |
| Completed exams | 17 | Exams with status `Completed` |
| Completion rate | 77.3% | 17 completed / 22 scheduled |
| Cancellations | 3 | Exams with status `Cancelled` |
| No-shows | 2 | Exams with status `No Show` |
| Finalized reports | 16 | Completed exams with finalized timestamps |
| Reports pending finalization | 1 | Completed exams without finalized timestamps |
| Average report turnaround | 2.73 hours | Average time from completion to report finalization, for finalized reports only |

An unfinished report is **not** included in the turnaround average. One fictional CT report is finalized after midnight; the elapsed time is still counted. This simplified dataset uses local timestamp strings without timezone conversions, so a real deployment would require consistent timestamps, authorization, privacy safeguards, defined metrics, and appropriate quality controls.

## 4. How to run this project

No external Python packages or database server are required. Use Python 3.9 or newer.

```bash
cd portfolio/radiology-operations-analytics
python run_demo.py
python -m unittest test_project.py
```

The first command imports the sample CSV into an in-memory SQLite database and prints the SQL query outputs. The second runs checks on record counts, pending finalizations, the average turnaround, and timestamp order.

## 5. Project files

| File | Purpose |
|---|---|
| [data/synthetic_exams.csv](data/synthetic_exams.csv) | Invented operational exam records |
| [sql/schema.sql](sql/schema.sql) | SQLite schema, allowed statuses and basic constraints |
| [sql/analysis.sql](sql/analysis.sql) | Six annotated SQL operational reports |
| [run_demo.py](run_demo.py) | Imports data and executes SQL queries |
| [test_project.py](test_project.py) | Python regression tests |
| [reports/dashboard.md](reports/dashboard.md) | Publicly viewable sample reporting dashboard |

## 6. Interview walkthrough (about 60 seconds)

> "I created a radiology operations SQL reporting project with fictional data to understand a common healthcare analytics workflow. I modeled 22 CT, MRI, X-ray, and ultrasound appointments, loaded them into a SQLite table, and wrote SQL queries for completion rates, cancellations, no-shows, report turnaround time, and pending reports. I defined turnaround as the interval from exam completion to final report, so pending reports are kept out of the average. I added a GitHub dashboard and validation tests so others can inspect the logic and reproduce the sample results. The project demonstrates healthcare operations reporting but does not use real patient data or connect to a hospital system."

## 7. Next improvements — not yet implemented

- Build a Microsoft Power BI dashboard with slicers, trend charts, and drilldowns.
- Split the single table into appointment, examination, and reporting tables and document the relationships.
- Add turnaround-time percentiles and more data quality checks.
- Expand the fictional dataset to support month-over-month trends.

**Portfolio integrity:** This is an educational SQL analytics prototype using invented records, not evidence of employment at a hospital, live production access, clinical certification, or deployed Power BI expertise.
