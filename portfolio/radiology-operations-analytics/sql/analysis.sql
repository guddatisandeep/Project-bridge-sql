-- Q1: Weekly exam volume and status mix. One row is one scheduled exam.
SELECT COUNT(*) AS scheduled_exams,
       SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) AS completed_exams,
       SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) AS cancelled_exams,
       SUM(CASE WHEN status='No Show' THEN 1 ELSE 0 END) AS no_shows,
       ROUND(100.0 * SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END)/COUNT(*),1) AS completion_pct
FROM exams;

-- Q2: Workload by imaging modality (CT, MRI, XR, US).
SELECT modality,
       COUNT(*) AS scheduled,
       SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) AS completed,
       SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) AS cancelled,
       SUM(CASE WHEN status='No Show' THEN 1 ELSE 0 END) AS no_show
FROM exams
GROUP BY modality
ORDER BY modality;

-- Q3: Report turnaround is from completed scan to FINAL report, in hours.
-- Pending reports are excluded from the average but counted separately.
SELECT COUNT(*) AS finalized_reports,
       ROUND(AVG((julianday(report_finalized_at)-julianday(completed_at))*24.0),2) AS avg_report_turnaround_hours,
       ROUND(MAX((julianday(report_finalized_at)-julianday(completed_at))*24.0),2) AS longest_turnaround_hours
FROM exams
WHERE status='Completed' AND report_finalized_at IS NOT NULL;

-- Q4: Completed exams still waiting for a finalized report.
SELECT exam_id, modality, completed_at
FROM exams
WHERE status='Completed' AND report_finalized_at IS NULL
ORDER BY completed_at;

-- Q5: Day-by-day appointment activity (based on scheduled date).
SELECT substr(scheduled_at,1,10) AS exam_day,
       COUNT(*) AS scheduled,
       SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) AS completed
FROM exams
GROUP BY substr(scheduled_at,1,10)
ORDER BY exam_day;

-- Q6: Data-quality exceptions. Expected: no rows.
SELECT exam_id, 'invalid chronology' AS issue
FROM exams
WHERE (completed_at IS NOT NULL AND completed_at < scheduled_at)
   OR (report_finalized_at IS NOT NULL AND
       (completed_at IS NULL OR report_finalized_at < completed_at));
