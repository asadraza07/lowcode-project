# AI-usage log

## Week 1 – Flask hello app
Tool: Claude (claude.ai)   Date: 23 Nov 2026

Prompt (verbatim):
Write a minimal Flask web application in a single file called app.py. Use Flask 3.x. It should serve one route at / that returns an HTML page saying "Hello from Asad". Include a requirements.txt pinned to the versions you used. Tell me exactly how to run it on Windows using Git Bash.

Outcome: Accepted. Ran after I saved app.py properly (my mistake: file was empty at first).Modified: AI only pinned Flask, so I used pip freeze to pin all dependencies.Noted debug=True – OK locally, must not be used in production.

Outcome: Rejected. I had already built the Week 1 app in October; this duplicate overwrote it during a merge, so I restored my original app.py and README. Kept: fully pinned requirements.txt (pip freeze) and the extended .gitignore.


Here is my application specification in docs/specification.md (the version just pushed to the feature/school-app-scaffold branch of asadraza07/lowcode-project). Generate the complete application for this week's scope, file by file, with the file path above each code block. Follow every technical constraint exactly. Keep the existing /about route unchanged. Do not add features that are not in this week's scope. After the code, list any decisions you made that the specification did not tell you to make.


## Week 3 – code review
Tool: Gemini   Date: 1 Dec 2026
Prompt (verbatim):
Review this Flask application for correctness, structure and security. List concrete problems with file and line. Do not rewrite it.
(code from app.py, db.py, schema.sql and templates/ pasted underneath)
Outcome: 4 findings checked by running the app: 2 real and fixed (dates crashed the app; class-name matching hid homework), 2 real but low impact and left. Gemini gave no line numbers, under-rated the date crash, praised the random SECRET_KEY and missed CSRF.
Claude checked each finding with tests, wrote fixes 5c4f72d and f03b6d7, and drafted the judgement sections of docs/week03-review.md; I reviewed and agreed (declared in that file).