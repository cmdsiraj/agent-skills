"""Set up career-kit: data folders, a virtual environment and optional Claude Code copies."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SKILLS = ROOT / ".agents" / "skills"
MARKER = ".career-kit"
REVIEWER_AGENT = """---
name: resume-reviewer
description: Independent review of a drafted resume. Use from prep-resume after rendering.
---
Follow `.agents/skills/reviewer/SKILL.md`. You did not write the draft. Report findings; do not edit files.
"""


def write_new(path, text):
    if not path.exists():
        path.write_text(text, encoding="utf-8")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(ROOT / "career-data"))
    parser.add_argument("--claude", action="store_true", help="copy skills to .claude for Claude Code")
    parser.add_argument("--blocklist", action="store_true", help="create an opt-in list of words to scan for")
    parser.add_argument("--no-install", action="store_true")
    args = parser.parse_args()
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 or newer is required.")

    data = Path(args.data).resolve()
    for name in ("items", "inbox", "templates", "jobs", "output", "tmp"):
        (data / name).mkdir(parents=True, exist_ok=True)
    write_new(data / "profile.json", json.dumps(
        {"name": "", "profession": "", "target_roles": [],
         "contact": {"email": "", "phone": "", "location": "", "links": []}}, indent=2))
    if args.blocklist:
        write_new(data / "blocklist.txt", "# One word or phrase per line that must never appear on a resume.\n")

    python = Path(sys.executable)
    if not args.no_install:
        venv = ROOT / ".venv"
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not python.exists():
            subprocess.check_call([sys.executable, "-m", "venv", str(venv)])
        subprocess.check_call([str(python), "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                               "-r", str(SKILLS / "career-init" / "requirements.txt")])
    (ROOT / ".career-kit.json").write_text(json.dumps({"python": str(python), "data": str(data)}, indent=2),
                                           encoding="utf-8")

    if args.claude:
        for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            target = ROOT / ".claude" / "skills" / skill.name
            if target.exists() and not (target / MARKER).exists():
                print(f"SKIPPED {target}: a skill with this name already exists")
                continue
            shutil.copytree(skill, target, dirs_exist_ok=True)
            (target / MARKER).write_text("copied by career-init\n", encoding="utf-8")
        agents = ROOT / ".claude" / "agents"
        agents.mkdir(parents=True, exist_ok=True)
        write_new(agents / "resume-reviewer.md", REVIEWER_AGENT)

    ignore = ROOT / ".gitignore"
    lines = ignore.read_text(encoding="utf-8").splitlines() if ignore.exists() else []
    wanted = [".venv/", "__pycache__/"]
    if ROOT in data.parents:
        wanted.append(data.relative_to(ROOT).as_posix() + "/")
    wanted.append(".career-kit.json")
    lines += [w for w in wanted if w not in lines]
    ignore.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Ready.\n  data:   {data}\n  python: {python}\n  next:   put files in {data / 'inbox'}, then run init-kb")


if __name__ == "__main__":
    main()
