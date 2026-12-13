# Microsoft 365 support lab | Intune device compliance

**Why can’t an employee open Outlook on their laptop?** Work through five fictional tickets and decide what evidence to collect next. This offline SQLite simulation uses made-up fields and records. It requires no tenant and makes no changes to devices or accounts.

## Try it

Open [triage.sql](triage.sql), copy the full query into a SQLite editor and run it. Or, from this folder with the SQLite CLI installed, run `sqlite3 :memory: < triage.sql` in Bash.

The query joins each ticket to its device snapshot. A LEFT JOIN keeps ticket 104 visible even when inventory has no match. The 24-hour freshness cutoff is a local exercise rule. Exactly 24 hours counts as fresh.

| Ticket | Evidence | First action |
| --- | --- | --- |
| 101 · Outlook | Recent encryption compliance failure | Review the failed requirement and confirm whether it affected the sign-in. |
| 102 · Teams | Device reported compliant an hour ago | Match the error time and device ID to the Entra sign-in event. |
| 103 · OneDrive | OS finding is 48 hours old | Request a device sync and reassess before recommending an update. |
| 104 · Outlook | No inventory match | Verify the device ID and enrollment before drawing conclusions. |
| 105 · Teams | Unknown status at 24 hours | Check policy assignment and evaluation status. |

## Practice ticket 101

**Employee message** “Outlook works on my phone, but my laptop says I can’t get access.”

1. Confirm the affected account, laptop, exact error and time. Ask whether other Microsoft 365 apps fail on that laptop.
2. Compare the device ID and latest Intune evaluation with the corresponding Microsoft Entra sign-in event. Ask an authorized administrator for the event if needed. A compliance failure alone does not prove why access was denied.
3. If the event confirms a compliant-device requirement blocked access, route the encryption finding to endpoint support for approved remediation. After the device checks in, verify compliance and have the employee retry Outlook.
4. Document the outcome. If access still fails, escalate with the timestamp, error code and correlation ID.

**Sample ticket note** · Outlook fails on L1. Intune snapshot shows a failed encryption requirement two hours ago. Sign-in evidence pending. Keep open until access is confirmed.

## Change the evidence

In the L3 row, change 48 to 2 and rerun. Ticket 103 should switch to “Review failed requirement.” Change L5 from 24 to 25 hours and its next step becomes “Refresh device status.” Explain why stale evidence takes priority.

## Microsoft Learn

- [Device compliance policies in Intune](https://learn.microsoft.com/en-us/intune/intune-service/protect/device-compliance-get-started)
- [Troubleshoot Conditional Access](https://learn.microsoft.com/en-us/troubleshoot/mem/intune/device-protection/troubleshoot-conditional-access)
