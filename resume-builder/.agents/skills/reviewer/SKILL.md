---
name: reviewer
description: Independently check a drafted resume for unsupported claims, confidential details and parsing problems. Used by prep-resume, or to review a resume draft.
---
# reviewer

Run this as a fresh sub-agent if your tool supports it. Otherwise reread everything from disk and
judge the draft as if someone else wrote it. Do not edit; report.

1. Exact checks (figures, confirmation, blocked words, files match the draft; not the meaning of words):
   `<py> .agents/skills/reviewer/scripts/check_resume.py <data> <draft.json> --docx <file> --pdf <file>`
2. Read each line against its cited facts. Flag overstatement ("helped" became "led"), merged
   facts that imply a new claim, and any tool, result or scope the facts do not contain.
3. Flag possible confidential details: client names, internal system names, unpublished figures,
   personal data. Ask the user; do not decide for them.
4. Read as a recruiter for the posting: is the strongest match in the top third? Vague bullets?
   Spelling and tense?
5. If you can view the PDF, check the layout and page breaks.

Report: blocking problems, suggestions, and gaps against the posting. No scores.
