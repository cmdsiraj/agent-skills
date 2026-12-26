---
name: init-kb
description: Build the career knowledge base from files and links, then interview for gaps. Use for init-kb or 'build my knowledge base'.
---
# init-kb

Read `.career-kit.json` for the Python path (`<py>`) and data folder (`<data>`). If it is missing, run career-init first.

1. Ask for files (to put in `<data>/inbox/`), links (GitHub, blog, portfolio), their
   profession and target roles. Remind them to leave out confidential material.
2. Run **ingest**.
3. Fill `<data>/profile.json` from what the sources say, and have the user confirm it.
4. Create one item per job, project, degree and certification, using **fact-keeper**.
5. Run **interview** to confirm facts and fill gaps.
6. Run `<py> .agents/skills/fact-keeper/scripts/check_kb.py <data>` and fix all errors.
7. Run `<py> .agents/skills/ingest/scripts/ingest.py <data> --done`.
8. Summarize: items, confirmed and pending facts, and the biggest gaps.
