"""Extract text from new or changed source files.

usage: ingest.py <career-data> [files...]   writes text to career-data/tmp
       ingest.py <career-data> --done       remember processed files and delete tmp
"""
import hashlib
import json
import re
import sys
from pathlib import Path

SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----|"
    r"\b\d{3}-\d{2}-\d{4}\b|"
    r"""(?i:password|api[_-]?key|secret|token)["']?\s*[:=]\s*(?:"[^"\n]*"|'[^'\n]*'|\S+))""")
TEXT_TYPES = {".txt", ".md", ".json", ".yaml", ".yml", ".csv", ".html", ".htm", ".py", ".ipynb"}


def extract(path):
    kind = path.suffix.lower()
    if kind == ".docx":
        from docx import Document
        doc = Document(str(path))
        parts = [p.text for p in doc.paragraphs]
        parts += [c.text for t in doc.tables for r in t.rows for c in r.cells]
        for section in doc.sections:
            parts += [p.text for p in section.header.paragraphs + section.footer.paragraphs]
        return "\n".join(parts)
    if kind == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    if kind in TEXT_TYPES:
        text = path.read_text(encoding="utf-8", errors="replace")
        return re.sub(r"<[^>]+>", " ", text) if kind in {".html", ".htm"} else text
    raise ValueError("unsupported file type")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    data = Path(sys.argv[1])
    tmp, seen_path, pending_path = data / "tmp", data / "ingested.json", data / "tmp" / "pending.json"
    tmp.mkdir(parents=True, exist_ok=True)
    seen = json.loads(seen_path.read_text(encoding="utf-8")) if seen_path.exists() else {}
    pending = json.loads(pending_path.read_text(encoding="utf-8")) if pending_path.exists() else {}

    if "--done" in sys.argv:
        seen.update(pending)
        seen_path.write_text(json.dumps(seen, indent=2), encoding="utf-8")
        for path in tmp.iterdir():
            if path.is_file():
                path.unlink()
        print(f"Recorded {len(pending)} file(s) and cleared tmp.")
        return

    files = [Path(f) for f in sys.argv[2:]] or sorted(p for p in (data / "inbox").rglob("*") if p.is_file())
    for path in files:
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if seen.get(str(path.resolve())) == digest:
                continue
            text, hits = SECRET.subn("[REDACTED]", extract(path))
        except Exception as exc:  # one bad file must not stop the rest
            print(f"SKIPPED {path.name}: {exc}")
            continue
        if not text.strip():
            print(f"SKIPPED {path.name}: no text found (scanned image?)")
            continue
        out = tmp / f"{path.stem}-{digest[:8]}.txt"
        out.write_text(text, encoding="utf-8")
        pending[str(path.resolve())] = digest
        print(f"NEW {path.name} -> {out}" + (f" ({hits} secret(s) redacted)" if hits else ""))
    pending_path.write_text(json.dumps(pending), encoding="utf-8")


if __name__ == "__main__":
    main()
