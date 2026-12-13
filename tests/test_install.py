"""Offline acceptance checks. All records and files live in a temporary copy."""
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from docx import Document
import pymupdf

ROOT = Path(__file__).resolve().parents[1]


class StarterKit(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "fresh kit"
        for path in ("core", ".claude/skills"):
            shutil.copytree(ROOT / path, self.root / path, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("CLAUDE.md", "HARD_LINES.md"):
            shutil.copyfile(ROOT / name, self.root / name)
        self.db = self.root / "data/base.sqlite"
        self.jobs = self.root / "data/files/jobs"

    def cli(self, *args, fail=False):
        result = subprocess.run([sys.executable, "core/run.py", *args], cwd=self.root,
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(bool(result.returncode), fail, result.stderr)
        return result.stdout

    def test_blank_start_and_interview_resume(self):
        self.assertIn("all within limits", self.cli("status"))
        self.assertIn("no jobs", self.cli("jobs", "list", "all"))
        self.assertFalse(self.jobs.exists())
        self.assertIn("Roles", self.cli("profile", "start"))
        answers = self.jobs / "answers.md"
        answers.write_text(answers.read_text().replace("[ask]", "Selected contact", 1))
        self.assertIn("Eligibility", self.cli("profile", "start"))
        self.assertIn("Selected contact", answers.read_text())
        self.assertIn("no jobs", self.cli("jobs", "list", "all"))

    def test_linkedin_without_a_job_or_login(self):
        self.cli("profile", "linkedin")
        review = self.jobs / "linkedin-review.md"
        self.assertIn("Projects and Featured", review.read_text())
        review.write_text("My review")
        self.cli("profile", "linkedin")
        self.assertEqual(review.read_text(), "My review")
        self.assertFalse((self.jobs / "resume.md").exists())

    def test_existing_database_and_backup(self):
        # Use the unchanged first migration to reproduce the original installation.
        cmd = ("import sys;sys.path.insert(0,'core');import db;"
               "db.MIGRATIONS=db.MIGRATIONS[:1];c=db.connect();"
               "c.execute(\"INSERT INTO notes(kind,text,added_at) VALUES('todo','Keep this',?)\",(db.now(),));c.close()")
        subprocess.run([sys.executable, "-c", cmd], cwd=self.root, check=True)
        self.assertIn("Keep this", self.cli("status"))
        self.assertIn("no jobs", self.cli("jobs", "list"))
        for path, version in ((self.db, 2), (self.db.parent / "before-migration-2.sqlite", 1)):
            self.assertTrue(path.is_file())
            c = sqlite3.connect(path)
            try:
                self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], version)
                self.assertEqual(c.execute("SELECT text FROM notes").fetchone()[0], "Keep this")
            finally:
                c.close()

    def test_one_application(self):
        self.cli("profile", "start")
        role = ("jobs", "add", "Test employer", "Test role", "https://example.invalid/1", "Local", "60", "Test only")
        self.assertIn("added", self.cli(*role))
        self.assertIn("already there", self.cli(*role))
        self.cli("profile", "draft", "1", fail=True)
        for file in self.jobs.glob("*.md"):
            file.write_text(file.read_text().replace("[ask]", "Ask when relevant"))
        (self.jobs / "resume.md").write_text("NAME: Test Person\nCONTACT: Selected contact\n## Projects\n- Verified work")
        self.cli("profile", "draft", "1")
        self.cli("profile", "documents", "1", fail=True)
        dest = self.jobs / "1"
        (dest / "cover-note.md").write_text("Approved wording")
        self.cli("profile", "documents", "1")
        self.assertIn("Verified work", [p.text for p in Document(dest / "Resume.docx").paragraphs])
        self.assertEqual(Document(dest / "Cover Letter.docx").paragraphs[0].text, "Approved wording")
        self.assertIn("prepped", self.cli("jobs", "list"))
        self.cli("jobs", "applied", "1", "confirm-1-missing.pdf", fail=True)
        self.assertIn("no jobs", self.cli("jobs", "list", "applied"))
        receipt = "confirm-1-test.pdf"
        with pymupdf.open() as pdf:
            pdf.new_page().insert_text((50, 50), "Application submitted for test role")
            pdf.save(self.jobs / receipt)
        self.assertIn("recorded", self.cli("jobs", "applied", "1", receipt))
        self.assertIn("No change", self.cli("jobs", "applied", "1", receipt))
        self.assertIn("applications confirmed: 1", self.cli("status"))
        self.cli("jobs", "skip", "1", fail=True)
