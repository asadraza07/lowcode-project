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

## What I fixed, and why
[YOU WRITE — two or three sentences per fix, in your own words. Which findings did you fix (1 and 2), what was the risk to a teacher or parent, and what commit fixed each one?]

## What I am knowingly leaving, and why
[YOU WRITE — for findings 3–6: why it is acceptable to leave each one for now, and when you will deal with it.]

## What the reviewer got wrong
[YOU WRITE — reviewers hallucinate and miss things too. Points to consider: Gemini said "you didn't include a specific question" and gave no line numbers although the prompt asked for them; it under-rated finding 1 (it causes a crash, not just "inconsistent behaviour"); it praised the random SECRET_KEY; it missed CSRF.]
