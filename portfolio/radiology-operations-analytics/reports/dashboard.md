# Radiology Operations — Sample Dashboard

**Illustrative data only.** One fictional radiology department, 1–7 December 2026. Every record is invented. This is a static GitHub-viewable dashboard, *not* a live hospital connection or a deployed Power BI dashboard.

## Executive KPI snapshot

| Measure | Sample result | Calculation |
|---|---:|---|
| Scheduled exams | **22** | Total exam rows |
| Completed exams | **17** | `status = Completed` |
| Completion rate | **77.3%** | 17 / 22 |
| Cancellations | **3** | `status = Cancelled` |
| No-shows | **2** | `status = No Show` |
| Finalized reports | **16** | Completed with report timestamp |
| Pending finalized report | **1** | Completed without report timestamp |
| Average report turnaround | **2.73 hours** | Average finalization minus completion, finalized reports only |

## Modality workload

| Modality | Scheduled | Completed | Cancelled | No-show |
|---|---:|---:|---:|---:|
| CT | 7 | 6 | 1 | 0 |
| MRI | 5 | 4 | 1 | 0 |
| XR (X-ray) | 5 | 4 | 0 | 1 |
| US (ultrasound) | 5 | 3 | 1 | 1 |
| **Total** | **22** | **17** | **3** | **2** |

```mermaid
pie showData
    title Scheduled exam mix (synthetic)
    "CT" : 7
    "MRI" : 5
    "X-ray" : 5
    "Ultrasound" : 5
```

## Operational interpretation

- CT has the largest sample volume, with 7 scheduled exams.
- One completed exam has no finalized report yet. It is listed as a reporting backlog item; it is **not** counted as zero-hour turnaround.
- The 2.73-hour average applies only to the 16 finalized reports. It is not a hospital performance benchmark.
- Cancellations and no-shows reduce completed volume; this project does not investigate clinical reasons or measure radiologist productivity.

## How to reproduce these results

In the project root, run `python run_demo.py`, then `python -m unittest test_project.py`. The output derives directly from `data/synthetic_exams.csv` using `sql/schema.sql` and `sql/analysis.sql`.

See [the architecture and interview walkthrough](../README.md).
