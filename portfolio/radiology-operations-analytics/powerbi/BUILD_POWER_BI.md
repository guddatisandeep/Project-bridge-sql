# Build the Radiology Operations report in Power BI Desktop

This guide and the accompanying [DAX measures](measures.dax) are **Power BI-ready assets**, not an exported `.pbix`. A genuine interactive Power BI file still needs to be built and saved in Power BI Desktop.

## What already works without Power BI

[**Interactive browser dashboard**](../reports/interactive-dashboard.html): a self-contained HTML demonstration with imaging-modality, status, and date filters; KPI cards; modality bars; an exam-level table; and filtered CSV export. **GitHub displays HTML source rather than running it.** To interact, open the file in GitHub, click **Download raw file**, and open the downloaded `.html` file in a browser. No external scripts, patient information, server, or internet connection are required after downloading.

[**SQL results and static dashboard**](../reports/dashboard.md): a viewable GitHub Markdown report backed by the CSV and SQL queries.

## 1. Import the synthetic CSV

1. Download [`data/synthetic_exams.csv`](../data/synthetic_exams.csv) from this repository.
2. Open **Power BI Desktop** → **Home** → **Get data** → **Text/CSV** → choose the downloaded file → **Transform Data**.
3. In Power Query, change the query name to **`Exams`**. Ensure the 22 rows are intact.
4. Check/assign these column types:
   - `exam_id` → Whole Number
   - `modality`, `status` → Text
   - `scheduled_at`, `completed_at`, `report_finalized_at` → Date/Time
5. Verify the empty completion and finalized timestamps remain **null**, not zero or the current date. Use **Using Locale…** → English (United States) if date parsing does not recognize `YYYY-MM-DD HH:MM`.
6. Click **Close & Apply**. Leave the query table named **`Exams`** so the DAX formulas work.

The sample uses local timestamp strings without timezone information. A real dataset would require documented timezone handling and authorized access; this file is **entirely invented**.

## 2. Create the DAX measures

Open [`measures.dax`](measures.dax). In **Modeling → New measure**, paste **one named measure at a time** (do not paste the entire file at once; it contains several definitions and explanatory comments).

Required measures:
- **Scheduled Exams** — all 22 records
- **Completed Exams** — 17
- **Completion Rate** — 77.3% (format as Percentage, one decimal)
- **Cancelled Exams** — 3
- **No Shows** — 2
- **Finalized Reports** — 16
- **Pending Reports** — 1
- **Avg Report Turnaround Hours** — 2.73 (format as decimal, two decimals)

Optionally create the separate **Turnaround Hours** and **Scheduled Date** calculated columns in **Modeling → New column**. A completed but non-finalized exam must have a blank turnaround, and the average must **exclude** it.

## 3. Build one report page

Suggested report name: **Radiology Operations — Synthetic Reporting Demonstration**.

| Visual | Fields |
|---|---|
| 8 KPI cards | Use the eight measures above |
| Clustered bar chart | X-axis: `modality`; Y-axis: `Scheduled Exams` |
| Stacked column chart | X-axis: `Scheduled Date`; Legend: `status`; Y-axis: `Scheduled Exams` |
| Exam-level table | `exam_id`, `modality`, `status`, `scheduled_at`, `completed_at`, `report_finalized_at`, optional `Turnaround Hours` |
| Slicers | `modality`, `status`, and `Scheduled Date` |

For the status slicer, remember the KPI cards respond to the current filter. The **Completion Rate** denominator then becomes the filtered scheduled count; label the view clearly when demonstrating it.

## 4. Quality check

Before sharing a screenshot or using the result in your resume, clear all filters and compare with the **baseline results** above and the [SQL dashboard](../reports/dashboard.md). Test these scenarios:

- Select **CT** only: 7 scheduled, 6 completed, 1 cancelled.
- Select **MRI** only: 5 scheduled, 4 completed, 1 cancelled.
- Select **No Show** only: 2 scheduled; 0 completed.
- Clear all filters: 22 scheduled and 2.73-hour average finalized report turnaround.

Power BI calculations and the browser dashboard should agree with the SQLite outputs. Data is static and has no refresh connection to hospital systems.

## 5. Share responsibly

Save the report locally as a `.pbix` file once you have built it. Do not upload or publish actual patient data. A screenshot of the completed synthetic dashboard can be added to this repository, and your resume can then truthfully mention a **Power BI report**. Until that happens, describe the project as a **SQL reporting portfolio project with an HTML interactive dashboard and Power BI-ready DAX measures**.

This is not a clinical workflow integration, a PACS/RIS/EHR deployment, or proof of professional hospital experience.
