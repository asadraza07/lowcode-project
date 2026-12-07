# Automation 3 — Friday homework digest for parents

Platform: Make · Systems: Google Sheets, Make, Gmail
Status: planned · Author: Asad Raza (technical parts drafted with Claude — see AI-usage log)

## Business problem
**Today:** at the end of the week the teacher re-posts or summarises the week's homework for parents who missed the daily messages.
- How long by hand: [YOU FILL]

**After:** every Friday at 15:00 Make collects the week's saved homework per class and emails one tidy summary.

## Trigger
Schedule: Fridays 15:00 (Europe/Dublin).

## Architecture

```mermaid
flowchart LR
  A[Schedule: Friday 15:00] --> B[Sheets: search rows this week, Status = Saved]
  B --> C{Any rows?}
  C -- no --> D[Email teacher: nothing posted this week]
  C -- yes --> E[Aggregate rows per class into a list]
  E --> F[Gmail: digest to parents of that class]
  F --> G[Sheet log: digest sent, count]
  B -. Sheets API error .-> H[Error handler: email me]
```

## Failure handling
| Case | Behaviour |
|---|---|
| No homework this week | Teacher told; no empty email to parents |
| Row with missing title | Skipped and listed in the teacher email |
| Sheets/Gmail error | Error handler emails me; scenario run marked incomplete |
