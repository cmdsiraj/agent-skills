---
name: renderer
description: Render a resume draft to Word and PDF, with the default layout or the user's template. Used by prep-resume.
---
# renderer

`<py> .agents/skills/renderer/scripts/render.py <data> <draft.json> [--template file.docx]`

User templates go in `<data>/templates/`. The template supplies styles (Title, Heading 1,
List Bullet, Normal) and page setup; its body text is replaced. Columns, tables or headers in a
template may fail review. With a template, the PDF needs Word or LibreOffice to match it.
