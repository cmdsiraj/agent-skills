import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"


def run(script, *args):
    result = subprocess.run([sys.executable, "-B", str(SKILLS / script), *map(str, args)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    return result.returncode, result.stdout + result.stderr


class Flow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name) / "career data"  # space on purpose
        shutil.copytree(ROOT / "examples" / "career-data", self.data)
        self.draft = {"target": "Charge Nurse", "max_pages": 1, "sections": [
            {"heading": "Experience", "items": [{"item": "clinic-nurse", "bullets": [
                {"text": "Trained 6 new nurses on the charting system.", "facts": ["clinic-nurse-01"]}]}]}]}

    def tearDown(self):
        self.temp.cleanup()

    def build(self, *extra):
        path = self.data / "draft.json"
        path.write_text(json.dumps(self.draft), encoding="utf-8")
        code, out = run("renderer/scripts/render.py", self.data, path, *extra)
        self.assertEqual(code, 0, out)
        docx = next((self.data / "output").glob("*.docx"))
        return run("reviewer/scripts/check_resume.py", self.data, path, "--docx", docx,
                   "--pdf", docx.with_suffix(".pdf"))

    def bullet(self):
        return self.draft["sections"][0]["items"][0]["bullets"][0]

    def test_good_draft_passes(self):
        code, out = self.build()
        self.assertEqual(code, 0, out)

    def test_invented_number_fails(self):
        self.bullet()["text"] = "Trained 60 new nurses."
        self.assertIn("number 60", self.build()[1])

    def test_pending_fact_fails(self):
        self.bullet()["facts"] = ["clinic-nurse-02"]
        self.assertIn("not confirmed", self.build()[1])

    def test_unknown_fact_fails(self):
        self.bullet()["facts"] = ["nope"]
        self.assertIn("does not exist", self.build()[1])

    def test_stale_file_fails(self):
        _, out = self.build()
        path = self.data / "draft.json"
        docx = next((self.data / "output").glob("*.docx"))
        from docx import Document
        document = Document(str(docx))
        document.add_paragraph("Led 40 staff.")
        document.save(str(docx))
        self.assertIn("does not match", run("reviewer/scripts/check_resume.py", self.data, path, "--docx", docx)[1])

    def test_unconfirmed_title_fails(self):
        path = self.data / "items" / "clinic-nurse.json"
        item = json.loads(path.read_text(encoding="utf-8"))
        del item["confirmed_on"]
        path.write_text(json.dumps(item), encoding="utf-8")
        self.assertIn("not confirmed", self.build()[1])

    def test_unit_and_word_quantities_fail(self):
        self.bullet()["text"] = "Trained 6x more nurses and tripled output."
        out = self.build()[1]
        self.assertIn("number 6x", out)
        self.assertIn("number tripled", out)

    def test_lines_under_a_job_fail(self):
        self.draft["sections"][0]["lines"] = [{"text": "Trained 6 new nurses.", "facts": ["clinic-nurse-01"]}]
        self.assertIn("not both", self.build()[1])

    def test_punctuation_does_not_hide_blocked_term(self):
        (self.data / "blocklist.txt").write_bytes("Charting-System\n".encode("cp1252"))
        self.assertIn("blocked term", self.build()[1])

    def test_non_latin_name(self):
        path = self.data / "profile.json"
        profile = json.loads(path.read_text(encoding="utf-8"))
        profile["name"] = "\u738b\u4f1f"
        path.write_text(json.dumps(profile), encoding="utf-8")
        code, out = self.build()
        self.assertEqual(code, 0, out)

    def test_rerender_keeps_previous_version(self):
        self.build()
        self.bullet()["text"] = "Trained 6 nurses on the charting system."
        code, out = self.build()
        self.assertEqual(code, 0, out)
        old = list((self.data / "output" / "history").glob("*/*"))
        self.assertEqual(sorted(p.suffix for p in old), [".docx", ".json", ".pdf"])

    def test_blocked_term_fails(self):
        (self.data / "blocklist.txt").write_text("charting system\n", encoding="utf-8")
        self.assertIn("blocked term", self.build()[1])

    def test_user_template(self):
        from docx import Document
        template = self.data / "template.docx"
        document = Document()
        document.add_paragraph("SAMPLE TEXT TO REMOVE")
        document.save(str(template))
        self.build("--template", template)
        output = Document(str(next((self.data / "output").glob("*.docx"))))
        self.assertNotIn("SAMPLE TEXT", "\n".join(p.text for p in output.paragraphs))

    def test_ingest_redacts_and_skips_seen(self):
        (self.data / "inbox").mkdir(exist_ok=True)
        (self.data / "inbox" / "notes.md").write_text("Built a tool. password: hunter2", encoding="utf-8")
        self.assertIn("redacted", run("ingest/scripts/ingest.py", self.data)[1])
        text = next((self.data / "tmp").glob("*.txt")).read_text(encoding="utf-8")
        self.assertNotIn("hunter2", text)
        run("ingest/scripts/ingest.py", self.data, "--done")
        self.assertNotIn("NEW", run("ingest/scripts/ingest.py", self.data)[1])


if __name__ == "__main__":
    unittest.main()
