# career-kit
Agent skills that keep a knowledge base of your work and build resumes from it, in Word and PDF.
Bullets must point to facts you confirmed. A script checks figures, blocked words and that the
files match the draft. It cannot judge wording, so read your resume before sending it.

## You need
- Windows, Python 3.9+, internet for the first setup
- An agent CLI (Claude Code, Codex, Gemini CLI or Cursor)

## Start
1. Open this folder in your agent CLI.
2. Run **/career-init** in Claude Code, or say **init career kit** in other CLIs.
3. Put old resumes, reports or notes in `career-data/inbox/`.

If your CLI does not pick up the skills, say "read AGENTS.md and run init".

## Commands
In Claude Code these are also slash commands: `/career-init`, `/init-kb`, `/update-kb`, `/prep-resume`.

| Say | What happens |
|---|---|
| init career kit | Installs packages and creates your data folder |
| init-kb | Reads your files and links, asks questions, builds the knowledge base |
| update-kb | Adds new work |
| prep-resume | Plans the resume, waits for your approval, then writes Word and PDF to `career-data/output/`. Paste a job description to tailor it |

## Your own template
Put a .docx in `career-data/templates/`. Its styles and page setup are used. Without Word or
LibreOffice installed, the PDF uses the default layout.

## Privacy
Your data stays in `career-data/`, which git ignores. Your CLI's AI provider receives what the
agent reads, so leave confidential material out. Never commit or share `career-data/`.

## Known limits
- Early version: the scripts are tested on Windows, the full flow has not been run in any CLI.
- Scanned (image-only) files cannot be read.

## Test (after init)
    .venv\Scripts\python -m unittest discover tests