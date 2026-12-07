# Automation 2 — Absence follow-up with an AI-drafted note

Platform: Make · Systems: Google Sheets, Make, Google Gemini (AI), Gmail
Status: planned · Author: Asad Raza (technical parts drafted with Claude — see AI-usage log)

## Business problem
**Today:** when a pupil is absent, the class teacher writes a note or message to the parent by hand, and has to remember who has been off repeatedly so the principal can be told.

- Who does it: [YOU FILL]
- How often: [YOU FILL — e.g. absences per week in a class of 30]
- How long by hand: [YOU FILL — minutes per note, and checking the register for repeat absences]

**After:** the teacher marks the absence in the attendance sheet. A polite, specific draft note arrives in the teacher's inbox to approve, and repeat absences are flagged to the principal automatically.

## Trigger
Google Sheets — Watch New Rows on **MITS attendance**: Date · Class · Pupil · Parent email · Status (Absent / Late) · Teacher note · Absences this month (formula).

## Architecture

```mermaid
flowchart LR
  A[Teacher adds absence row] --> B[Make: Watch new rows]
  B --> C{Filter: required cells present?}
  C -- no --> X[Email teacher: row incomplete<br/>Sheet: Status = Needs info]
  C -- yes --> D[Gemini: draft note + urgency as JSON]
  D --> E{Valid JSON with allowed urgency?}
  E -- no --> Y[Use fixed fallback note<br/>Sheet: AI = failed, check]
  E -- yes --> F{Router: absences this month}
  F -- 3 or more --> G[Email principal: repeat absence alert]
  F -- 1–2 --> H[Email teacher: draft to approve]
  G --> I[Sheet: Follow-up = Principal alerted]
  H --> J[Sheet: Follow-up = Draft sent to teacher]
  D -. API error / quota .-> K[Error handler: email me,<br/>Sheet: AI = unavailable]
```

## Why an AI step and not a rule
A rule can fill a fixed template, but it cannot turn the teacher's free-text note ("off with a cold, mum rang") into a warm, specific message, or judge whether the note suggests something that needs urgent attention (e.g. "family emergency") versus routine. The AI does that; a rule then checks its output.

## Prompt strategy
Filled in only from real runs in Make (no invented versions).

| Version | Prompt (verbatim) | What happened | What I changed |
|---|---|---|---|
| v1 | [from real run] | | |
| v2 | [from real run] | | |
| v3 (final) | [from real run] | | |

## Failure handling (to evidence with screenshots)
| Input | Expected behaviour |
|---|---|
| Missing pupil or parent email | No AI call; teacher emailed; row marked Needs info |
| AI returns prose instead of JSON, or an unknown urgency | Fallback note used; row marked for checking |
| Gemini API error / quota exceeded | Error handler emails me; row marked AI unavailable |
| Teacher note empty | AI still drafts a neutral note (tested) |

## Credentials and personal data
- Gemini API key stored in Make's connection (not in the sheet, not in the repo). [YOU FILL: who can see it, how you would rotate it]
- Personal data: pupil name, parent email, absence reason — **sensitive (children's data)**. Portfolio uses invented names only. Before real use: school's lawful basis, data processing terms for Make and Google AI, and no pupil names sent to the AI (send first name only or an ID).
