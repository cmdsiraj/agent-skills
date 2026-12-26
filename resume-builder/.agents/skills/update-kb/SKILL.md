---
name: update-kb
description: Add new work, projects or achievements to the existing knowledge base. Use for update-kb or 'I did something new'.
---
# update-kb

1. Ask what is new: files in `<data>/inbox/`, links, or just a description.
2. Run **ingest** (unchanged files are skipped), then **fact-keeper** and **interview** for the new material only.
3. Update existing items instead of creating duplicates. If a role ended, set `end`.
4. Run check_kb.py, then `ingest.py <data> --done` (see init-kb for the commands).
5. If drafts exist in `<data>/jobs/`, offer to refresh them with **prep-resume**.
