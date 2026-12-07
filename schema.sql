-- MITS School Daily Diary - Week 3 schema (homework only)
CREATE TABLE IF NOT EXISTS homework (
    id          INTEGER PRIMARY KEY,
    class_name  TEXT    NOT NULL CHECK (length(trim(class_name)) BETWEEN 1 AND 50),
    subject     TEXT    NOT NULL CHECK (length(trim(subject)) BETWEEN 1 AND 100),
    title       TEXT    NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 200),
    details     TEXT             CHECK (details IS NULL OR length(details) <= 2000),
    date_set    TEXT    NOT NULL,
    due_date    TEXT             CHECK (due_date IS NULL OR due_date >= date_set),
    status      TEXT    NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published')),
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);
