-- SQLite schema for fictional radiology exam-operations records.
-- Each record is one scheduled exam; no patient identifiers or clinical images.
CREATE TABLE IF NOT EXISTS exams (
    exam_id INTEGER PRIMARY KEY,
    modality TEXT NOT NULL CHECK (modality IN ('CT','MRI','XR','US')),
    scheduled_at TEXT NOT NULL,
    completed_at TEXT,
    report_finalized_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('Completed','Cancelled','No Show')),
    CHECK (
      (status = 'Completed' AND completed_at IS NOT NULL)
      OR (status <> 'Completed' AND completed_at IS NULL AND report_finalized_at IS NULL)
    )
);
