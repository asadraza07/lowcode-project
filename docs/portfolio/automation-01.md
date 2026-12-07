# Automation 1 — Post today's homework from a phone form

Platform: Make · Systems: Google Forms + Google Sheets, Make, MITS Daily Diary app (webhook), Gmail
Status: built Week 4 · Author: Asad Raza (technical parts drafted with Claude — see AI-usage log)

## Business problem
**Today:** at the end of the school day the class teacher types the day's homework into the parents' WhatsApp group.

- Who does it: [YOU FILL — e.g. each class teacher at MITS]
- How often: [YOU FILL — e.g. every school day, ~180 days a year]
- How long it takes by hand: [YOU FILL — your honest estimate in minutes per day, and how you got the number]
- What goes wrong: the teacher can forget to post it; messages get buried in the group; there is no record of what was set.

**After:** the teacher fills a 5-field form on their phone (about 1 minute). The homework is checked and saved in the diary app, parents are emailed a link to the day's diary, and every submission is logged in a sheet.

Time saved: [YOU FILL — before minus after, per day and per school year. Be honest: CA1 marks the honesty of this number.]

## Trigger
A new response to the Google Form **"MITS — Post today's homework"**, which lands as a new row in its linked Google Sheet.
Make watches that sheet on a schedule (a **polling** trigger), so each check uses Make operations even when nothing is new. The schedule is every 15 minutes during school hours.

## Architecture

```mermaid
flowchart LR
  A[Teacher submits Google Form] --> B[(Google Sheet: new row)]
  B -->|Make polls every 15 min| C[Make: Watch new rows]
  C --> D[HTTP POST /hooks/homework<br/>with X-Hook-Token]
  D --> E{Router: response status}
  E -- 201 saved --> F[Gmail: email parents<br/>with diary link]
  F --> G[Sheet: Status = Saved, Reference]
  E -- 400 invalid --> H[Gmail: tell teacher<br/>what to fix]
  H --> I[Sheet: Status = Rejected, error]
  E -- 401 / 503 --> J[Gmail: alert me<br/>token or server problem]
  D -. app offline / timeout .-> K[Error handler: email me,<br/>Sheet: Status = Retry]
```

## Steps
1. **Google Sheets — Watch New Rows** on the form's response sheet.
2. **HTTP — Make a request:** `POST https://<app address>/hooks/homework`, header `X-Hook-Token`, JSON body built from the row (class, subject, title, details, due date, publish = true).
3. **Router (branching step)** on the HTTP status code:
   - **201** → Gmail to the parents' address with the diary link and reference → update the row: Status = Saved, Reference.
   - **400** → Gmail to the teacher listing the fields to fix (from the response's `fields`) → update the row: Status = Rejected.
   - **401 or 503** → Gmail to me: the token or server set-up is wrong → update the row: Status = Config error.
4. **Error handler** on the HTTP module (app unreachable or timeout) → email me → update the row: Status = Retry.

## The step the visual tool cannot do: the webhook handler
`POST /hooks/homework` in `app.py` (commit 40cfcb7) applies the same validation as the web form, tidies the class name, stores dates as YYYY-MM-DD, creates the entry and returns a reference such as `HW-20261207-0001` plus the diary link. Make alone cannot check our date and class rules or write to the app's database.

## Prompt strategy
This automation has **no AI step** (the AI step is in automation 2). The handler code was generated with Claude:

> [YOU FILL — paste the prompt from the AI-usage log, verbatim]

What changed after testing: [YOU FILL — e.g. "I asked for a shared-secret header after realising anyone with the URL could post homework."]

## Failure handling (evidence: scripts/test_hook.sh output, screenshots in img/)
| Input | What happens | HTTP |
|---|---|---|
| Good request | Saved, reference returned, appears in diary | 201 |
| Wrong or missing token | Rejected, nothing saved | 401 |
| Server has no HOOK_TOKEN | Webhook disabled, nothing saved | 503 |
| Empty body / not JSON | Rejected with message | 400 |
| Missing class, subject or title | Rejected, names the fields | 400 |
| Malformed date / due before date set | Rejected, names the field | 400 |
| Number instead of text | Rejected | 400 |
| Title over 200 characters | Rejected | 400 |
| Body over 16 KB | Rejected | 413 |
| App offline | Make error handler emails me, row marked Retry | — |

## Failure questions
- **What if it fires twice?** Make could re-read a row (e.g. after a scenario error), creating duplicate homework. Mitigation now: the row's Status column is set after a successful post, and the watch only picks up new rows. Not yet handled: a true duplicate check in the app (stretch goal: idempotency key = sheet row number).
- **What if a step fails halfway?** If the homework is saved but the email fails, the row says Saved with no email sent; Make's execution log shows the failed Gmail step and it can be re-run.
- **What data crosses a third party, and is any of it personal?** Homework text and class names pass through Google and Make. The parents' email address list is personal data. For this portfolio only made-up addresses are used. Before real use: a lawful basis from the school, a data processing agreement with Make (EU region), and parents' consent to email.

## Credentials
- `HOOK_TOKEN` lives in the app's environment (never in the repository; `.env` is git-ignored, `.env.example` has a placeholder).
- In Make, the token is stored in the HTTP module's header. Anyone with edit access to the scenario can see it. [YOU FILL — what you would change for real use.]
- Google and Gmail access use Make's OAuth connections, not passwords.

## Run evidence
- [ ] Screenshot: the Google Form
- [ ] Screenshot: Make scenario canvas
- [ ] Screenshot: Make execution history showing at least 2 successful runs
- [ ] Screenshot: the email received by the (test) parents' address
- [ ] Screenshot: the diary page showing the homework
- [ ] Output of `bash scripts/test_hook.sh`
- [ ] Make blueprint export (Scenario → ⋯ → Export blueprint) saved as `docs/portfolio/automation-01-blueprint.json`
