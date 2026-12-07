# Week 3 — AI Code Review

Reviewed by: Gemini    Date: 1 Dec 2026
Code reviewed: commit b1747cb ("Generate app scaffold from spec using Claude")

Prompt (verbatim):
> Review this Flask application for correctness, structure and security. List concrete problems with file and line. Do not rewrite it.

## Findings

Each finding was checked by running the app with a test client, not taken on trust.

| # | File:line | What Gemini says is wrong | Is it real? (how I checked) | Action |
|---|---|---|---|---|
| 1 | app.py:20–25, 41–53 | `date.fromisoformat()` accepts formats other than YYYY-MM-DD | **Yes — worse than reported.** `date_set=20261123` with a due date crashed the app with a 500 error (SQLite CHECK `due_date >= date_set` compares text). `date_set=2026-W48-1` was saved as-is and never appears in the diary. | Fix |
| 2 | app.py:114–127 | `/diary` matches class name exactly | **Yes.** Homework for `3rd Class B` is not shown for `3rd class b` or `3rd  Class B` (double space). A parent would see an empty diary. | Fix |
| 3 | app.py:14, db.py:169–177 | Database is created when `app.py` is imported | Yes, but low impact: only affects tests. Week 5's migration tool replaces this. | Leave (Week 5) |
| 4 | db.py:149–160 | Invalid `DATABASE_PATH` raises an error at startup | Yes, but a wrong config should fail loudly at startup. | Leave |
| 5 | — | (missed by Gemini) Forms have no CSRF protection | Real, low risk now: no logins and no sessions yet. | Leave (when logins are added) |
| 6 | app.py:13 | (Gemini called this good) Random `SECRET_KEY` fallback | It is not hard-coded, but it changes on every restart, which will log everyone out once logins exist. | Leave (set SECRET_KEY in the environment when logins are added) |

> **Declaration:** the three sections below were drafted with Claude from the tested results in the table. I checked each point and agree with it.

## What I fixed, and why
- **Finding 1 (dates), commit 5c4f72d.** A date such as `20261123` passed the Python check but crashed the page with a 500 error, so a teacher would lose what they typed with no explanation. Dates are now always saved as YYYY-MM-DD.
- **Finding 2 (class names), commit f03b6d7.** A parent typing `3rd class b` saw an empty diary even though homework existed for "3rd Class B", so they would think there was no homework. Class names are now tidied and matched regardless of case.

## What I am knowingly leaving, and why
- **Findings 3 and 4** only affect testing or a wrong configuration, not teachers or parents. Week 5 replaces how the database is created with migrations.
- **Findings 5 and 6** only matter once people log in, and the app has no logins yet. I will add CSRF protection and set SECRET_KEY in the environment when logins are added.

## What the reviewer got wrong
- It gave no file and line numbers, although the prompt asked for them, and said I "didn't include a specific question".
- It described finding 1 as "inconsistent behaviour"; in testing it crashed the app.
- It praised the random SECRET_KEY fallback without noticing it changes on every restart.
- It missed the lack of CSRF protection completely.
