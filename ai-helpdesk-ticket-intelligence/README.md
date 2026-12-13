# Helpdesk Ticket Intelligence — ML + SQL Portfolio MVP

An **offline, explainable Python and SQLite support-ticket triage demo** using synthetic IT tickets. This portfolio project demonstrates entry-level machine learning classification, local knowledge-base retrieval, incident escalation guardrails, persistent case records, and operational metrics.

**Status: working MVP, not a deployed enterprise AI agent.** The classifier is a simple multinomial Naive Bayes model trained on 30 hand-written examples. Knowledge retrieval is keyword overlap (not RAG with embeddings or an LLM). It does not call external AI APIs, execute fixes, read real employee data, or integrate with ServiceNow. All troubleshooting guidance requires a human technician's approval. Do not input real user credentials or confidential incident data.

## Tech stack

| Technology | Role in the demo |
| --- | --- |
| Python 3.10+ | [Command-line app](app.py) for triage and reporting |
| Machine learning | Multinomial Naive Bayes predicts the issue category from ticket text |
| SQL and SQLite | Store cases locally and query operational metrics |
| Testing | [Unit tests](tests/test_app.py) cover classification, escalation and database behavior |

**Example workflow** — A technician enters a VPN issue. The app estimates a category, checks escalation rules, suggests matching guidance and records the case for review.

**Possible extensions** — [Boomi field mapping and SQL reporting](../README.md#boomi-and-sql-walkthrough), Azure or AWS hosting and a CI/CD release pipeline are design options for this offline demo.

## For recruiters — 30-second project overview

**Problem:** Helpdesk teams need consistent first-pass ticket categorization, safe escalation, and visible workload metrics.

**Solution:** A runnable, offline Python command-line demo that takes a fictional support request, predicts one of five issue categories, matches a relevant local troubleshooting article, assigns priority, stores the result in SQLite, and summarizes ticket counts.

**Skills demonstrated:** Python, SQLite/SQL, basic supervised machine learning (multinomial Naive Bayes), data validation, knowledge-base matching, safety-first workflow design, troubleshooting documentation, unit testing, and CI configuration.

**Review the evidence:**
- [Application code](app.py) — ticket classification, priority guardrails, SQLite persistence, and reporting.
- [Six unit tests](tests/test_app.py) — classification, safety escalation, invalid input, idempotent import, and persistence.
- [Sample support tickets](sample_tickets.csv) — 10 synthetic scenarios for a repeatable demo.
- [Training data](training.json) — 30 fictional labeled examples; [knowledge articles](knowledge.json) — five curated examples.
- [GitHub Actions workflow](../.github/workflows/helpdesk-tests.yml) — automated test and demo commands configured; check the Actions tab for actual run status.

**Important boundaries:** This is a portfolio prototype, not a live helpdesk integration, a production AI agent, or an LLM/RAG system. It uses no customer data, does not automatically repair systems, and requires technician review before troubleshooting action.

## Use case

A helpdesk receives a message such as *"Office Wi-Fi connection drops during meetings."* The tool predicts a ticket category, finds a matching approved-style knowledge article, assigns a safety-based priority, recommends non-destructive checks, records the ticket in SQLite, and reports ticket counts and high-priority backlog.

## Quick start (Python 3.10+, no packages required)

```bash
python app.py demo
python app.py triage "VPN network connection fails for remote employee"
python app.py report
python -m unittest discover -s tests -v
```

For a disposable demo database, specify `--db` **before** the subcommand:

```bash
python app.py --db /tmp/helpdesk-demo.sqlite demo
```

The `demo` import is idempotent: rerunning it does not duplicate its 10 fictional records. A new `triage` run creates a separate ticket with a unique ID.

## How it works

1. **Classification:** Train a standard-library multinomial Naive Bayes model from 30 synthetic descriptions in `training.json`, across account access, hardware, network, printer and software categories. Report a model probability, **not** a calibrated confidence or accuracy claim.
2. **Knowledge retrieval:** Find the best matching local article from `knowledge.json` within the predicted category using transparent token overlap. This is a baseline retrieval method, not production RAG.
3. **Safety and escalation:** Critical phrases such as swollen battery or ransomware force immediate escalation and replace ordinary support steps. Widespread outages and suspicious login messages are high priority. Low-confidence guesses request review.
4. **Ticket persistence:** Insert classified tickets and suggested steps into a local SQLite database using parameterized queries. Stored records have unique IDs to prevent duplicate sample imports.
5. **Reporting:** Print totals by category, priority, status, and the number of open high/critical tickets.
6. **Automated tests:** The `unittest` suite exercises categorization, critical overrides, high-priority outages, invalid input, import idempotency, and database persistence.

## Project files

| File | Purpose |
|---|---|
| `app.py` | ML classification, rules, retrieval, SQLite, CLI and reporting |
| `training.json` | 30 hand-authored fictional training examples |
| `knowledge.json` | Five local troubleshooting knowledge articles |
| `sample_tickets.csv` | 10 fictional support incidents |
| `tests/test_app.py` | Repeatable unit tests |

## Limits and future iterations

- Synthetic, small, manually authored data; **no measured real-world performance**. The probability output may be overconfident.
- Retrieval is lexical and provides one local article, not an LLM-generated answer; it has not been independently evaluated for safety or accuracy.
- Escalation keywords are illustrative, not an exhaustive safety system. An authorized technician must verify each decision.
- Next upgrades: independent labeled test set and F1/precision/recall evaluation; actual ticket state updates; curated runbooks with citation links; optional authenticated API/RAG integration; reporting dashboard; expand CI coverage (workflow configuration is included).

## Interview / resume wording

> Built a Python/SQLite helpdesk triage portfolio MVP using a Naive Bayes classifier trained on synthetic scenarios, knowledge-base lookup, safety/escalation guardrails, persistent ticket records, KPI reporting, and automated tests.

This project demonstrates foundational concepts relevant to IT Support, Data Center Operations, AI Evaluation, and graduate automation roles; it is **not** evidence of live customer support automation or production AI deployment.