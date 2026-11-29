# Shift Handoff Operations — SQLite Tracker

**Portfolio prototype** for moving tasks between shifts, based on fictional service-shop handoffs. This is a **standalone Python/SQLite simulation**, not a live SharePoint or Microsoft Lists integration.

## Capabilities
- Import [sample handoff rows](../handoffs.csv) without duplicating records or overwriting edits on rerun.
- List open and in-progress handoffs with high-priority items first.
- Update ownership, next actions, and status; require final notes before closure.
- Record a simple timestamped audit history of updates.
- Reject edits to closed items; no employee or customer data used.

## Run from repository root
\`\`\`bash
python portfolio/shift-handoff-operations/handoff.py seed
python portfolio/shift-handoff-operations/handoff.py pending
python portfolio/shift-handoff-operations/handoff.py update "Verify pressure reading" --actor "Shift lead" --owner "Night shift"
python portfolio/shift-handoff-operations/handoff.py update "Verify pressure reading" --actor "Night lead" --status Closed --next-action "Gauge verified, task completed"
python portfolio/shift-handoff-operations/handoff.py history "Verify pressure reading"
python -m unittest discover -s portfolio/shift-handoff-operations/tests -v
\`\`\`

Python 3.10+, standard library only. For the original Microsoft Lists setup concept, see [handoffs.md](../handoffs.md).

## Boundaries
All records are synthetic. This is not real-time multiuser software and contains no authentication; it must not be used to track actual confidential operations.
