-- SQLite. Paste this entire file into a SQLite editor and run it.
-- A repeat is the same asset and fault recorded again within 30 days.
WITH repairs(asset, fault, serviced) AS (
  VALUES ('Pump A','pressure','2026-03-01'), ('Pump A','pressure','2026-03-14'),
         ('Pump A','seal','2026-03-16'), ('Pump B','pressure','2026-04-01'),
         ('Pump B','pressure','2026-05-04')
), visits AS (
  SELECT *, LAG(serviced) OVER (PARTITION BY asset, fault ORDER BY serviced) AS previous
  FROM repairs
)
SELECT asset, fault, previous, serviced,
       CAST(julianday(serviced) - julianday(previous) AS INTEGER) AS days_between
FROM visits WHERE julianday(serviced) - julianday(previous) BETWEEN 0 AND 30;
-- Expected: Pump A | pressure | 2026-03-01 | 2026-03-14 | 13
