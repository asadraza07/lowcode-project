# CA1 — Workflow Automation Portfolio (working folder)

Everything for CA1 is built here as we go; at the end it is assembled into one Word/PDF for Moodle.

## Requirements checklist (from the CA1 brief)

| Requirement | Where it is met | Status |
|---|---|---|
| 3–4 genuine manual processes, each saying what it replaces and the time it used to cost | automation-01 … 04, "Business problem" sections | 1 built, 3 planned |
| ≥ 2 different SaaS systems across the portfolio | Google Forms/Sheets, Gmail, Make, Gemini, the MITS app | planned |
| ≥ 2 systems inside one process | automation-01 (Forms/Sheets + Make + app + Gmail) | built (Make part in progress) |
| ≥ 1 branching step | automation-01 router on HTTP status; automation-02 router on absence count; automation-04 paid/unpaid | planned |
| ≥ 1 AI step (classify / summarise / extract / generate) and why a rule could not do it | automation-02: Gemini drafts the parent note and classifies urgency | planned |
| Architecture diagram per process with trigger, systems, decision points and **failure paths** | Mermaid diagram in each automation-0X.md | 1 done |
| Prompt strategy for every AI step, verbatim, including versions that failed | automation-02 "Prompt strategy" (filled from real runs only) | planned |
| Failure handling shown: empty field, malformed input, API error | automation-01 test table + screenshots; each later file has its own | 1 done |
| Credentials and personal data across the portfolio | credentials-and-data.md | to write |
| Run evidence + scenario export per process | img/ screenshots + automation-0X-blueprint.json | in progress |
| Reflective commentary ≈ 1,200 words | **Written by Asad only** (AI not permitted for this section) | Asad |
| AI Fluency declaration appendix | Asad completes; Claude can explain each box | Asad |
| CCT cover page, Harvard references | Final document | at the end |

## Test data rule
Only made-up pupils, parents and staff. "Parent" emails go to Asad's own Gmail as a stand-in.
