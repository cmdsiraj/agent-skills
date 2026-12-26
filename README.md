# Agent skills

| Skill | What it does | Status |
|---|---|---|
| [resume-builder](resume-builder/) | Builds a career knowledge base and Word/PDF resumes from it | Early |

## Setup

**You need:** Windows, Git, Python 3.9+, an agent tool (below), and internet for the first run.

```
git clone https://github.com/cmdsiraj/agent-skills.git
cd agent-skills\resume-builder
```

**Always open the skill's folder (`resume-builder`), not the repo root.** There is nothing to copy
or install by hand: the skills are already inside the folder.

## Start it in your tool

| Tool | Open the folder | First thing to type | See the skills |
|---|---|---|---|
| Claude Code | run `claude` | `/career-init` | type `/` |
| Antigravity CLI | run `agy` | `/career-init` | `/skills` (`/skills reload` if missing) |
| Codex CLI | run `codex` | `$career-init` | `/skills` |
| Cursor | File > Open Folder | `/career-init` in Agent chat | type `/` |
| Gemini CLI | run `gemini` | `use the career-init skill` | `/skills` |
| Anything else | open the folder | `read AGENTS.md and run init` | |

## Use resume-builder

The names are the same in every tool. Use `/name`, `$name` or plain words, as in the table above.

1. `career-init`: run once. Installs packages and creates `career-data/`.
2. Put old resumes, reports or notes in `career-data/inbox/`.
3. `init-kb`: reads them, asks you questions, builds your knowledge base.
4. `prep-resume`: paste a job description (optional), approve the plan, get Word and PDF files in
   `career-data/output/`.
5. `update-kb`: run later to add new work.

More detail, privacy and limits: [resume-builder/README.md](resume-builder/README.md).

## If something does not work

- **Command not listed:** check you opened `resume-builder`, then restart the tool.
- **Still not listed:** type `read AGENTS.md and run init`.
- **Skills listed twice (Cursor):** it reads both `.agents` and `.claude`. Either entry works.

The setup steps follow each tool's documentation. The full flow has not yet been tested in any of them.

## Adding a skill

Give it its own folder with a `README.md` and `.agents/skills/`, then add a row to the table at the top.
