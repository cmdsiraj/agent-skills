"""Turn a draft (references/draft-format.md) into a .docx and a .pdf.

Names, contact details, titles, employers and dates come from the knowledge base, never from the draft.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def clean(text):
    """Drop control characters (common in text copied from PDFs) and collapse spaces."""
    return " ".join(re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", str(text)).split())


def month(value):
    if value == "present":
        return "Present"
    return f"{MONTHS[int(value[5:7]) - 1]} {value[:4]}" if value else ""


def blocks(data, draft):
    """Return the resume as (kind, text) pairs, in reading order."""
    profile = read(data / "profile.json")
    contact = profile.get("contact", {})
    parts = [contact.get(k) for k in ("email", "phone", "location")] + list(contact.get("links") or [])
    out = [("name", profile["name"]), ("contact", " | ".join(p for p in parts if p))]
    if draft.get("summary"):
        out += [("heading", "Summary"), ("text", draft["summary"]["text"])]
    for section in draft.get("sections", []):
        out.append(("heading", section["heading"]))
        for entry in section.get("items", []):
            item = read(data / "items" / f"{entry['item']}.json")
            title = ", ".join(v for v in (item.get("title"), item.get("organization")) if v)
            dates = " - ".join(v for v in (month(item.get("start")), month(item.get("end"))) if v)
            out.append(("entry", " | ".join(v for v in (title, dates) if v)))
            out += [("bullet", b["text"]) for b in entry.get("bullets", [])]
        out += [("text", line["text"]) for line in section.get("lines", [])]
    return [(kind, clean(text)) for kind, text in out if clean(text)]


def write_docx(path, content, template, paper, name):
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor

    doc = Document(template) if template else Document()
    if template:  # keep the user's styles and page setup, drop the sample text
        body = doc.element.body
        for child in list(body):
            if not child.tag.endswith("}sectPr"):
                body.remove(child)
        for section in doc.sections:  # sample names and numbers often sit in headers and footers
            for part in (section.header, section.footer, section.first_page_header,
                         section.first_page_footer, section.even_page_header, section.even_page_footer):
                if not part.is_linked_to_previous:
                    part.is_linked_to_previous = True
    else:
        section = doc.sections[0]
        section.page_width, section.page_height = (
            (Inches(8.27), Inches(11.69)) if paper == "a4" else (Inches(8.5), Inches(11)))
        section.left_margin = section.right_margin = Inches(0.7)
        section.top_margin = section.bottom_margin = Inches(0.6)
        for style_name, size in (("Normal", 10.5), ("Title", 18), ("Heading 1", 12), ("List Bullet", 10.5)):
            style = doc.styles[style_name]
            style.font.name, style.font.size = "Calibri", Pt(size)
            style.font.color.rgb = RGBColor(0, 0, 0)
            style.paragraph_format.space_after = Pt(2)
        doc.styles["Heading 1"].paragraph_format.space_before = Pt(8)

    wanted = {"name": "Title", "heading": "Heading 1", "bullet": "List Bullet"}
    available = {s.name for s in doc.styles}
    for kind, text in content:
        style = wanted.get(kind, "Normal")
        paragraph = doc.add_paragraph(style=style if style in available else None)
        if kind == "bullet" and style not in available:
            text = "- " + text
        run = paragraph.add_run(text)
        if kind == "entry" or (kind in ("name", "heading") and style not in available):
            run.bold = True
    props = doc.core_properties
    props.author = props.last_modified_by = name
    props.title = f"{name} - Resume"
    props.subject = props.keywords = props.comments = props.category = ""
    doc.save(str(path))


def pick_fonts(text, pdfmetrics, TTFont):
    """Return the first installed font pair that has every character in the text."""
    fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    needed = {ord(c) for c in text if not c.isspace()}
    for index, (regular, bold) in enumerate((("calibri.ttf", "calibrib.ttf"), ("arial.ttf", "arialbd.ttf"),
                                             ("msyh.ttc", "msyhbd.ttc"), ("malgun.ttf", "malgunbd.ttf"))):
        if not ((fonts / regular).exists() and (fonts / bold).exists()):
            continue
        body = TTFont(f"Body{index}", str(fonts / regular))
        if needed - set(body.face.charToGlyph):
            continue
        pdfmetrics.registerFont(body)
        pdfmetrics.registerFont(TTFont(f"Bold{index}", str(fonts / bold)))
        return f"Body{index}", f"Bold{index}"
    if all(c < 256 or c in (0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d, 0x2022) for c in needed):
        return "Helvetica", "Helvetica-Bold"
    raise SystemExit("No installed font has all the characters in this resume. Use Word to export the PDF.")


def write_pdf(path, content, paper, name):
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate

    regular, bold = pick_fonts("".join(text for _, text in content), pdfmetrics, TTFont)

    def style(font, size, before=0, **extra):
        return ParagraphStyle(f"{font}{size}{before}", fontName=font, fontSize=size,
                              leading=size * 1.22, spaceBefore=before, spaceAfter=2, **extra)

    styles = {"name": style(bold, 18), "contact": style(regular, 10.5), "heading": style(bold, 12, 8),
              "entry": style(bold, 10.5, 3), "text": style(regular, 10.5),
              "bullet": style(regular, 10.5, leftIndent=14, bulletIndent=3, bulletFontName=regular)}
    story = [Paragraph(escape(text), styles[kind], bulletText="\u2022" if kind == "bullet" else None)
             for kind, text in content]
    SimpleDocTemplate(str(path), pagesize=A4 if paper == "a4" else letter, leftMargin=50, rightMargin=50,
                      topMargin=43, bottomMargin=43, title=f"{name} - Resume", author=name).build(story)


def convert_with_office(docx, pdf):
    """Convert with LibreOffice or Word, if either is installed."""
    soffice = shutil.which("soffice")
    default = Path("C:/Program Files/LibreOffice/program/soffice.exe")
    soffice = soffice or (str(default) if default.exists() else None)
    try:
        if soffice:
            subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(pdf.parent), str(docx)],
                           check=True, capture_output=True, timeout=120)
        elif os.name == "nt":
            script = ("$ErrorActionPreference='Stop'; $w=New-Object -ComObject Word.Application; "
                      "try { $d=$w.Documents.Open($env:CK_IN,$false,$true); $d.ExportAsFixedFormat($env:CK_OUT,17); "
                      "$d.Close($false) } finally { $w.Quit() }")
            subprocess.run(["powershell", "-NoProfile", "-Command", script], check=True, capture_output=True,
                           timeout=120, env={**os.environ, "CK_IN": str(docx), "CK_OUT": str(pdf)})
    except (OSError, subprocess.SubprocessError):
        return False
    return pdf.exists()


def archive(files):
    """Move an earlier version aside so a resume that was already sent is never lost."""
    old = [f for f in files if f.exists()]
    if old:
        folder = old[0].parent / "history" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        folder.mkdir(parents=True)
        for f in old:
            f.replace(folder / f.name)
        print(f"Previous version moved to {folder}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("data")
    parser.add_argument("draft")
    parser.add_argument("--template", help="a .docx whose styles and page setup should be used")
    parser.add_argument("--out")
    args = parser.parse_args()
    data, draft = Path(args.data).resolve(), read(args.draft)
    out = Path(args.out).resolve() if args.out else data / "output"
    out.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "fact-keeper" / "scripts"))
    from check_kb import check
    problems = check(data)[0]
    if problems:
        sys.exit("Fix the knowledge base first:\n" + "\n".join(problems))
    content = blocks(data, draft)
    name = content[0][1]
    label = re.sub(r"[^\w\- ]", "", f"{name} {draft.get('target', 'resume')}").strip().replace(" ", "_")[:80]
    docx, pdf = out / f"{label}.docx", out / f"{label}.pdf"
    paper = draft.get("paper", "letter")
    snapshot = out / f"{label}.draft.json"
    archive([docx, pdf, snapshot])
    write_docx(docx, content, args.template, paper, name)
    if not (args.template and convert_with_office(docx, pdf)):
        write_pdf(pdf, content, paper, name)
        if args.template:
            print("WARNING: no Word or LibreOffice found, so the PDF uses the default layout, not your template.")
    shutil.copyfile(args.draft, snapshot)
    print(f"DOCX {docx}\nPDF  {pdf}")


if __name__ == "__main__":
    sys.exit(main())
