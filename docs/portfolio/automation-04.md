# Automation 4 (optional) — Fee reminders

Platform: Make · Systems: Google Sheets, Make, Gmail
Status: planned

## Business problem
**Today:** office staff check a fees list and chase unpaid families by email or phone.
- How long by hand: [YOU FILL]

## Architecture

```mermaid
flowchart LR
  A[Schedule: Monday 09:00] --> B[Sheets: rows where Due date passed]
  B --> C{Router: Paid?}
  C -- paid --> D[Skip]
  C -- unpaid, no reminder in 7 days --> E[Gmail: polite reminder]
  E --> F[Sheet: Last reminder = today]
  C -- unpaid, 3+ reminders --> G[Email office: call the family]
  B -. error .-> H[Error handler: email me]
```

## Personal data
Fee status is financial information about a family. Invented families only; for real use the reminder would show no amounts in the subject line.
