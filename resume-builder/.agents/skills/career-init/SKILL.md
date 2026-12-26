---
name: career-init
description: Set up career-kit on this machine. Use when the user says init, set up or install career kit.
---
# career-init

1. Ask where `career-data/` should live (default: the project root). It holds private data. If the
   project is inside a synced folder such as OneDrive, say so.
2. Ask whether they want an optional list of words to block from resumes (off by default,
   because the list itself stores those words).
3. Run from the project root (`py -3` on Windows, `python3` elsewhere):
   `py -3 .agents/skills/career-init/scripts/init.py`
   Add `--claude` if you are Claude Code, `--data <folder>` for another location,
   `--blocklist` if they asked for the list.
4. Report what was created, then suggest init-kb.

Needs Python 3.9+. If it is missing, give the install command (`winget install Python.Python.3.13`)
and ask before running it.
