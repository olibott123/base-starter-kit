-- Add the optional job tracker without touching existing notes.
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY, company TEXT NOT NULL, title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE, place TEXT, fit INTEGER CHECK (fit BETWEEN 0 AND 100),
    fit_why TEXT, status TEXT NOT NULL DEFAULT 'shortlist', filled_at TEXT,
    applied_at TEXT, added_at TEXT NOT NULL, apply_url TEXT, form TEXT, receipt TEXT
) STRICT;
