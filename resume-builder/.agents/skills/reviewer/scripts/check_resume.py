"""Exact checks on a draft and its rendered files. Wording is judged by the reviewer skill.

usage: check_resume.py <career-data> <draft.json> [--docx FILE] [--pdf FILE]
"""
import argparse
import html
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
for folder in ("fact-keeper", "renderer"):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / folder / "scripts"))
from check_kb import check as check_kb  # noqa: E402
from render import blocks  # noqa: E402

HEADINGS = {"Experience", "Education", "Skills", "Projects", "Certifications", "Licensure", "Awards",
            "Volunteer Experience", "Publications", "Clinical Experience", "Teaching Experience",
            "Research Experience", "Additional Experience", "Activities"}
NUMBER = re.compile(r"[$\u20ac\u00a3\u20b9]?\d+(?:[.,]\d+)*(?:\s?(?:%|percent|k|m|bn|b|x|\+)(?![a-z]))?", re.I)
QUANTITY = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
                      r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
                      r"hundred|thousand|million|billion|dozen|hundreds|thousands|millions|double[ds]?|triple[ds]?|"
                      r"quadrupled|half|halved|percent)\b", re.I)
MAX_BYTES = 2_500_000


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def numbers(text):
    """Figures with their currency and unit, plus spelled-out quantities."""
    found = {re.sub(r"[,\s]", "", n).lower() for n in NUMBER.findall(text)}
    return found | {w.lower() for w in QUANTITY.findall(text)}


def normal(text):
    """Lower case, with punctuation and accents-form differences removed."""
    text = unicodedata.normalize("NFKC", text).casefold()
    return " " + " ".join(re.sub(r"[\W_]+", " ", text).split()) + " "


def read_text(path):
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def squash(text):
    return re.sub(r"[\s\u2022\u00ad\x7f]+", "", unicodedata.normalize("NFKC", text))


def check_draft(data, draft, errors):
    facts = {}
    for path in (data / "items").glob("*.json"):
        for fact in read(path).get("facts", []):
            facts[fact["id"]] = (path.stem, fact)

    def claim(entry, where, item=None):
        extra = set(entry) - {"text", "facts"}
        if extra:
            errors.append(f"{where}: unknown keys {sorted(extra)}")
        text, cited = entry.get("text", ""), entry.get("facts") or []
        if not text.strip() or not cited:
            errors.append(f"{where}: needs text and at least one fact id")
        supported = set()
        for fid in cited:
            if fid not in facts:
                errors.append(f"{where}: fact {fid} does not exist")
                continue
            owner, fact = facts[fid]
            if fact.get("status") != "confirmed":
                errors.append(f"{where}: fact {fid} is {fact.get('status')}, not confirmed")
            if item and owner != item:
                errors.append(f"{where}: fact {fid} belongs to {owner}, not {item}")
            supported |= numbers(fact.get("text", ""))
        for number in sorted(numbers(text) - supported):
            errors.append(f"{where}: number {number} is not in the cited facts: {text!r}")

    unknown = set(draft) - {"target", "paper", "max_pages", "summary", "sections"}
    if unknown:
        errors.append(f"draft: unknown keys {sorted(unknown)}")
    if draft.get("summary"):
        claim(draft["summary"], "summary")
    for section in draft.get("sections", []):
        heading = section.get("heading")
        if heading not in HEADINGS:
            errors.append(f"heading {heading!r} is not a standard heading")
        if set(section) - {"heading", "items", "lines"}:
            errors.append(f"{heading}: unknown keys in section")
        if section.get("items") and section.get("lines"):
            errors.append(f"{heading}: a section has items or lines, not both")
        for entry in section.get("items", []):
            item = entry.get("item", "")
            if set(entry) - {"item", "bullets"}:
                errors.append(f"{item}: only 'item' and 'bullets' are allowed")
            if not (data / "items" / f"{item}.json").exists():
                errors.append(f"{heading}: item {item!r} does not exist")
            elif not read(data / "items" / f"{item}.json").get("confirmed_on"):
                errors.append(f"{item}: title, employer and dates are not confirmed (no confirmed_on)")
            for index, bullet in enumerate(entry.get("bullets", []), 1):
                claim(bullet, f"{item} bullet {index}", item)
        for index, line in enumerate(section.get("lines", []), 1):
            claim(line, f"{heading} line {index}")


def check_docx(path, errors, warnings):
    from docx import Document
    with zipfile.ZipFile(path) as archive:
        xml = {n: archive.read(n).decode("utf-8", "replace") for n in archive.namelist()
               if n.startswith(("word/", "docProps/", "customXml/")) and n.endswith((".xml", ".rels"))}
    body = xml.get("word/document.xml", "")
    for pattern, label in ((r"<w:tbl[ >]", "tables"), (r"<w:txbxContent", "text boxes"),
                           (r"<w:drawing|<w:pict", "images or drawings"), (r"<w:vanish\s*/>", "hidden text"),
                           (r'<w:color w:val="(?i:FFFFFF)"', "white text"), (r'<w:sz w:val="[0-7]"', "tiny text"),
                           (r'<w:cols [^>]*w:num="(?:[2-9])"', "multiple columns")):
        if re.search(pattern, body):
            errors.append(f"docx contains {label}")
    for part, content in xml.items():
        if re.match(r"word/(header|footer)\d*\.xml", part):
            if "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", content)).strip():
                errors.append(f"docx has text in {part}")
    visible = [p.text for p in Document(str(path)).paragraphs if p.text.strip()]
    everything = []
    for content in xml.values():  # join runs within a paragraph so split words are still found
        for paragraph in re.split(r"</w:p>", content):
            everything.append("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", paragraph)))
        everything.append(re.sub(r"<[^>]+>", " ", content))
        everything += re.findall(r'Target="([^"]*)"', content)
    return visible, html.unescape("\n".join(everything))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("data")
    parser.add_argument("draft")
    parser.add_argument("--docx")
    parser.add_argument("--pdf")
    args = parser.parse_args()
    data, draft = Path(args.data), read(args.draft)
    errors, warnings = list(check_kb(data)[0]), []
    if errors:
        for error in errors:
            print("ERROR", error)
        print(f"{len(errors)} error(s) in the knowledge base")
        return 1
    check_draft(data, draft, errors)
    profile = read(data / "profile.json")
    if not profile.get("confirmed_on"):
        errors.append("profile.json is not confirmed by the user (no confirmed_on)")
    email = profile["contact"].get("email", "")
    if not email:
        errors.append("profile.json needs an email")
    try:
        expected = [line for _, line in blocks(data, draft)]
    except (OSError, KeyError, ValueError, IndexError, TypeError) as exc:
        errors.append(f"draft cannot be rendered: {exc!r}")
        expected = []
    texts = {"draft": "\n".join(expected)}

    for kind, path in (("docx", args.docx), ("pdf", args.pdf)):
        if not path:
            continue
        if Path(path).stat().st_size > MAX_BYTES:
            errors.append(f"{kind} is larger than 2.5 MB")
        if kind == "docx":
            paragraphs, texts[kind] = check_docx(path, errors, warnings)
            same = [squash(p.removeprefix("- ")) for p in paragraphs] == [squash(e) for e in expected]
            visible = "\n".join(paragraphs)
        else:
            from pypdf import PdfReader
            reader = PdfReader(path)
            visible = "\n".join(page.extract_text() or "" for page in reader.pages)
            texts[kind] = visible + " " + " ".join(str(v) for v in (reader.metadata or {}).values())
            for page in reader.pages:
                for ref in page.get("/Annots") or []:
                    texts[kind] += " " + str(ref.get_object().get("/A", ""))
            same = squash(visible) == squash("".join(expected))
            limit = draft.get("max_pages", 2)
            if limit and len(reader.pages) > limit:
                errors.append(f"pdf has {len(reader.pages)} pages; the limit is {limit}")
        if not same:
            errors.append(f"the {kind} does not match the draft; render it again and do not edit it by hand")
        flat = squash(visible)
        for label, value in (("name", profile.get("name", "")), ("email", email)):
            if value and squash(value) not in flat:
                errors.append(f"{label} cannot be read from the {kind} body")

    blocklist = data / "blocklist.txt"
    if blocklist.exists():
        terms = [t.strip() for t in read_text(blocklist).splitlines()]
        for term in (t for t in terms if t and not t.startswith("#") and normal(t).strip()):
            for kind, found in texts.items():
                if normal(term) in normal(found):
                    errors.append(f"blocked term {term!r} appears in the {kind}")

    for warning in warnings:
        print("WARNING", warning)
    for error in errors:
        print("ERROR", error)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
