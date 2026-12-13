-- Offline SQLite exercise. All cases and device records are fictional.
WITH tickets(id, app, device) AS (
  VALUES (101,'Outlook','L1'), (102,'Teams','L2'), (103,'OneDrive','L3'),
         (104,'Outlook','L4'), (105,'Teams','L5')
), devices(device, hours_since_sync, compliance, finding) AS (
  VALUES ('L1',2,'Noncompliant','Encryption requirement failed'),
         ('L2',1,'Compliant',NULL),
         ('L3',48,'Noncompliant','OS version below minimum'),
         ('L5',24,'Unknown',NULL)
)
SELECT t.id, t.app, t.device, d.hours_since_sync, d.compliance, d.finding,
  CASE
    WHEN d.device IS NULL THEN 'Verify device ID and enrollment'
    WHEN d.hours_since_sync IS NULL OR d.hours_since_sync > 24 THEN 'Refresh device status'
    WHEN d.compliance = 'Noncompliant' THEN 'Review failed requirement'
    WHEN d.compliance = 'Compliant' THEN 'Check sign-in details'
    ELSE 'Investigate missing evaluation'
  END AS next_step
FROM tickets AS t
LEFT JOIN devices AS d ON d.device = t.device
ORDER BY t.id;
