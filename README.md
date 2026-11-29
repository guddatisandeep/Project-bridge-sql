# Project Bridge — Practical IT, AI & Operations Portfolio

This repository contains **multiple separate portfolio project folders** built using fictional/synthetic data. They are not separate GitHub repositories. Each project has its own code and documentation.

## Project index

| Project | Main skills | Current scope |
| --- | --- | --- |
| **[1. Helpdesk Ticket Intelligence](ai-helpdesk-ticket-intelligence/)** | Python, SQL/SQLite, ML classification, ticket escalation, audit events | Functional offline MVP; includes `app.py`, `workflow.py`, synthetic tickets and tests; not a production AI agent or RAG system |
| **[2. Sensor Analytics & Anomaly Monitor](portfolio/sensor-analytics/)** | Python, SQLite, CSV validation, anomaly reporting | Data quality pipeline with test cases and configurable synthetic pressure thresholds |
| **[3. Shift Handoff Operations Tracker](portfolio/shift-handoff-operations/)** | Python, SQLite, state transitions, audit trail | Local command-line shift tracker; not connected to live SharePoint |
| **[4. SupportLens — AI Response Quality Lab](ai-response-quality-lab/)** | Python, scoring rubrics, safety gates, unit tests, CI | Synthetic evaluation of helpdesk-style AI answers; not a trained model |
| **[5. Repeat Repair Analysis](portfolio/repeat-repairs.sql)** | SQL, window functions, service operations | Query example identifying repeat service faults within 30 days |
| **[6. Employee Database — SQL Basics](creat-employees/table.sql)** | SQL, tables, inserts, queries | Original beginner SQL exercise |

## Additional starter examples
- [Earlier sensor CSV-to-SQLite pipeline](portfolio/sensor-pipeline.py)
- [Microsoft Lists / SharePoint handoff setup instructions](portfolio/handoffs.md) — instructions only, not a deployed integration

## How to explore
Open any project link above to see its files and README. Download code using **Code → Download ZIP** on the repository page. Most Python examples use only the Python standard library; follow the README inside each folder to run the tests and demos.

All examples are portfolio demonstrations using fictional data. They do not access production systems or confidential user information.
