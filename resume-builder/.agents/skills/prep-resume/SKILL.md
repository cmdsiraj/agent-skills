---
name: prep-resume
description: Create a resume from the knowledge base, tailored to a job description if given. Use for prep-resume or 'make my resume'.
---
# prep-resume

Read `.career-kit.json` for `<py>` and the data folder (`<data>`). If there is no knowledge base, run init-kb first.

1. Ask for the job description (optional), country, and a template if they have one.
2. With a posting, run **jd-match**. Without one, ask the target role.
3. Choose section order and length from `references/structure.md`. The posting's rules win.
4. Show the plan: sections, items, facts used, what is left out, gaps. **Wait for approval.**
5. Run **writer**, then **renderer**.
6. Run **reviewer**. Fix blocking problems and render again; if it still fails after two rounds,
   show the user the problems.
7. Show the draft bullets, file paths, warnings and remaining gaps. Ask them to read it all
   before sending. The user submits applications; you never do.
