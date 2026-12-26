---
name: prep-resume
description: Create a new resume or update an existing one from the knowledge base, tailored to a job description if given. Use for prep-resume, 'make my resume' or 'update my resume'.
---
# prep-resume

Read `.career-kit.json` for `<py>` and the data folder (`<data>`). If there is no knowledge base, run init-kb first.

## New or update?
First list `<data>/jobs/*.draft.json` and read each one's `target` (and its posting, `<label>.md`).

| Situation | Do |
|---|---|
| No drafts yet | New |
| The user asks to change, fix or shorten a resume | Update that one |
| Same company and role as an existing draft, or a revised posting | Update it |
| A different company or role | New. You may start from the closest draft, but match facts again |
| No posting and a general resume exists | Update the general one |
| Knowledge base changed (after update-kb) | Ask which drafts to refresh |
| Unsure, or several could match | Ask |

Say which you chose and why. The user can overrule it.

**Updating:** keep the same `target` text and draft file, so the file names stay the same. Change only
what was asked or what the new facts require, and show what changed before rendering. Check that every
cited fact is still confirmed. If the user edited the Word file by hand, ask them for those changes;
new claims go through **fact-keeper** first. The renderer moves the previous files to `<data>/output/history/`.

**New:** use a `target` that names the company and role, different from every existing one.

## Steps
1. Ask for the job description (optional), country, and a template if they have one.
2. With a posting, run **jd-match**. Without one, ask the target role.
3. Choose section order and length from `references/structure.md`. The posting's rules win.
4. Show the plan: sections, items, facts used, what is left out, gaps. **Wait for approval.**
5. Run **writer**, then **renderer**.
6. Run **reviewer**. Fix blocking problems and render again; if it still fails after two rounds,
   show the user the problems.
7. Show the draft bullets, file paths, warnings and remaining gaps. Ask them to read it all
   before sending. The user submits applications; you never do.
