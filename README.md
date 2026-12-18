# Project Bridge — Practical IT, AI & Operations Portfolio

This repository contains **multiple separate portfolio project folders** built using fictional/synthetic data. They are not separate GitHub repositories. Each project has its own code and documentation.

## Project index

| Project | Main skills | Current scope |
| --- | --- | --- |
| **[Radiology Operations Analytics — Healthcare SQL](portfolio/radiology-operations-analytics/)** | SQL/SQLite, synthetic CT/MRI/X-ray/ultrasound data, operational KPIs, report turnaround | Runnable SQL and [GitHub dashboard](portfolio/radiology-operations-analytics/reports/dashboard.md), [interactive browser demo](portfolio/radiology-operations-analytics/reports/interactive-dashboard.html), [Power BI-ready DAX and guide](portfolio/radiology-operations-analytics/powerbi/BUILD_POWER_BI.md), automated tests; no live hospital system or finished PBIX |
| **[1. Helpdesk Ticket Intelligence](ai-helpdesk-ticket-intelligence/)** | Python, SQL/SQLite, ML classification, ticket escalation, audit events | Functional offline MVP; includes `app.py`, `workflow.py`, synthetic tickets and tests; not a production AI agent or RAG system |
| **[2. Sensor Analytics & Anomaly Monitor](portfolio/sensor-analytics/)** | Python, SQLite, CSV validation, anomaly reporting | Data quality pipeline with test cases and configurable synthetic pressure thresholds |
| **[3. Shift Handoff Operations Tracker](portfolio/shift-handoff-operations/)** | Python, SQLite, state transitions, audit trail | Local command-line shift tracker; not connected to live SharePoint |
| **[4. SupportLens — AI Response Quality Lab](ai-response-quality-lab/)** | Python, scoring rubrics, safety gates, unit tests, CI | Synthetic evaluation of helpdesk-style AI answers; not a trained model |
| **[5. Repeat Repair Analysis](portfolio/repeat-repairs.sql)** | SQL, window functions, service operations | Query example identifying repeat service faults within 30 days |
| **[6. Employee Database — SQL Basics](creat-employees/table.sql)** | SQL, tables, inserts, queries | Original beginner SQL exercise |
| **[7. Microsoft 365 and Intune Support Lab](portfolio/intune-support/)** | SQLite, device compliance, Microsoft Entra sign-in troubleshooting | Offline simulation with five fictional tickets |

## How the projects work

| Project | Implementation and example |
| --- | --- |
| Helpdesk | Python classifies a ticket from its text, retrieves local guidance and records the case in SQLite. A technician reviews the suggested action. |
| Sensor Analytics | Python validates CSV records and stores results in SQLite. A reading of 50 PSI exceeds the sample range. A missing reading fails validation. |
| Shift Handoff | Python tracks ownership and status in SQLite. Closing a task requires notes. SharePoint setup is documented separately. |
| SupportLens | Python compares rule-based scores against sample ratings for 12 scenarios. Continuous integration (CI) checks the evaluation code. |
| Repeat Repair | SQL uses `LAG` to compare service dates for the same asset and fault, then filters for repeat visits within 30 days. |

## Boomi and SQL walkthrough

**Design exercise.** The SQL below runs independently in SQLite. The proposed Boomi integration has not been deployed or tested in Boomi.

1. Read ticket records through a source connector. Map `Case Number` to `ticket_id`, `Assigned Group` to `team` and `State` to `status`.
2. Route missing IDs to an error log. Use a database connector to insert or update each valid ticket by its unique ID so retries do not inflate the counts.
3. Run this standalone SQL example on four fictional records to count open tickets by team.

```sql
WITH tickets(ticket_id, team, status) AS (
  VALUES (101, 'Network', 'Open'), (102, 'Desktop', 'Closed'),
         (103, 'Network', 'Open'), (104, 'Desktop', 'Open')
)
SELECT team, COUNT(*) AS open_tickets
FROM tickets
WHERE status = 'Open'
GROUP BY team
ORDER BY team;
```

Expected result after excluding the closed ticket is **Desktop 1, Network 2**.

### Cloud and CI/CD options

A future Helpdesk web service could run on Microsoft Azure or Amazon Web Services (AWS). A CI pipeline would run tests on changes. Continuous delivery (CD) could package a passing version for approval before release. Cloud hosting and automated deployment are proposed extensions.

## Additional starter examples
- [Earlier sensor CSV-to-SQLite pipeline](portfolio/sensor-pipeline.py)
- [Microsoft Lists / SharePoint handoff setup instructions](portfolio/handoffs.md) — instructions only, not a deployed integration

## How to explore
Open any project link above to see its files and README. Download code using **Code → Download ZIP** on the repository page. Most Python examples use only the Python standard library; follow the README inside each folder to run the tests and demos.

All examples are portfolio demonstrations using fictional data. They do not access production systems or confidential user information.
