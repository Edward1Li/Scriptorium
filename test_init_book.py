"""Offline CLI regression tests. Never run the importer against the real library."""
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://stripe.press/poor-charlies-almanack/book"
NAME = "Poor-Charlies-Almanack"


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and not p.is_symlink()}


class ImportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copy(ROOT / "init_book.py", self.root)
        shutil.copytree(ROOT / "Templates", self.root / "Templates")
        self.pdf = self.root / "input.pdf"
        self.pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")
        self.book = self.root / NAME

    def cli(self, *args, fails=False):
        result = subprocess.run([sys.executable, "-B", "init_book.py", *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode != 0, fails, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def test_shared_concepts_and_independent_progress(self):
        template = self.root / "Templates/Book"
        for name, args in (("PDF-Book", (self.pdf,)), (NAME, ("--web", URL))):
            with self.subTest(name=name):
                self.cli(name, *args)
                book = self.root / name
                concepts = book / "Concepts.md"
                self.assertEqual(concepts.read_bytes(), (template / concepts.name).read_bytes())
                self.assertTrue(concepts.read_text().startswith("# Concepts\n"))
                nav = (book / "README.md").read_text()
                for stem in ("Concepts", "Progress"):
                    self.assertEqual(nav.count(f"]({stem}.md)"), 1)
                for old in ("Definitions.md", "Theorems.md"):
                    self.assertNotIn(old, nav)
                    self.assertFalse((book / old).exists())
                concepts.unlink()
                self.cli(name, *args)
                self.assertEqual(concepts.read_bytes(), (template / concepts.name).read_bytes())
                concepts.write_text("# Concepts\n\n[Definition 1](Chapters/01.md#s1)\n")
                with (book / "Progress.md").open("a") as stream:
                    stream.write("\nUnit 1 completed\n")
                before = snapshot(book)
                self.cli(name, *args)
                self.assertEqual(snapshot(book), before)

    def test_legacy_notes_require_review_before_writes(self):
        for name, args in (("PDF-Book", (self.pdf,)), (NAME, ("--web", URL))):
            self.cli(name, *args)
            book = self.root / name
            (book / "Concepts.md").unlink()
            (book / "Questions.md").unlink()
            for old in ("Definitions.md", "Theorems.md"):
                legacy = book / old
                legacy.write_text("original notes")
                before = snapshot(self.root)
                self.cli(name, *args, fails=True)
                self.assertEqual(snapshot(self.root), before)
                legacy.unlink()

    def test_pdf_legacy_cli_and_copy(self):
        data = self.pdf.read_bytes()
        self.assertIn(hashlib.sha256(data).hexdigest(), self.cli(NAME, self.pdf))
        copy = self.book / "PCA Source.pdf"
        self.assertEqual(copy.read_bytes(), data)
        self.assertFalse(copy.samefile(self.pdf))
        self.assertEqual(self.pdf.read_bytes(), data)
        for path in (self.root / "Templates/Book").glob("*.md"):
            self.assertEqual(path.read_bytes(), (self.book / path.name).read_bytes())
        self.assertNotIn("toc-web", (self.book / "Table-of-Contents.md").read_text().splitlines()[0])
        copy.rename(self.book / "PCA-Source.pdf")
        (self.book / "Progress.md").write_text("existing notes")
        before = snapshot(self.root)
        self.cli(NAME, self.pdf)
        self.cli("Duplicate", self.pdf, fails=True)
        self.assertEqual(snapshot(self.root), before)

    def test_pdf_checksums_and_header(self):
        self.cli(NAME, self.pdf)
        before = snapshot(self.book)
        for data in (b"broken", b"%PDF-1.5"):
            self.pdf.write_bytes(data)
            self.cli(NAME, self.pdf, fails=True)
        self.assertEqual(snapshot(self.book), before)

    def test_web_new_and_resume(self):
        self.cli(NAME, "--web", URL, "--accessed", "2026-12-25")
        self.assertTrue((self.book / "Chapters").is_dir())
        self.assertEqual(list((self.book / "Chapters").iterdir()), [])
        self.assertFalse(list(self.book.rglob("*.pdf")))
        for path in self.book.glob("*.md"):
            self.assertNotRegex(path.read_text(), r"PDF|SHA-256|页码|\{\{")
        for name in ("README.md", "Progress.md"):
            text = (self.book / name).read_text()
            self.assertIn(URL, text)
            self.assertIn("2026-12-25", text)
        toc = (self.book / "Table-of-Contents.md").read_text()
        self.assertIn('class="scriptorium-toc toc-web"', toc)
        self.assertIn(URL, toc)
        for path in ("Mental-Models.md", "Chapters/01.md", "Questions.md"):
            (self.book / path).write_text("keep me")
        before = snapshot(self.root)
        (self.book / "Concepts.md").unlink()
        self.cli(NAME, "--web", URL)
        self.assertEqual(snapshot(self.root), before)
        (self.book / "README.md").unlink()
        self.cli(NAME, "--web", URL, "--accessed", "2026-12-25")
        self.assertEqual(snapshot(self.root), before)

    def test_web_legacy_registration_and_conflicts(self):
        self.book.mkdir()
        (self.book / "README.md").write_text(f"[book]: {URL}\n[other]: https://example.org")
        self.cli(NAME, "--web", URL)
        before = snapshot(self.root)
        self.cli(NAME, "--web", URL + "/edition2", fails=True)
        self.cli("Other", "--web", URL.replace("stripe.press", "STRIPE.PRESS:443"), fails=True)
        self.cli(NAME, self.pdf, fails=True)
        self.assertEqual(snapshot(self.root), before)

    def test_no_fallback_or_mixed_modes(self):
        for args in ((), ("missing.pdf",), (URL,), (self.pdf, "--web", URL),
                     ("--web", URL, "--accessed", "2025-02-29"), (self.pdf, "--accessed", "2026-01-01")):
            self.cli(NAME, *args, fails=True)
            self.assertFalse(self.book.exists())
        self.cli(NAME, self.pdf)
        before = snapshot(self.root)
        self.cli(NAME, "--web", URL, fails=True)
        self.assertEqual(snapshot(self.root), before)

    def test_invalid_input_and_links(self):
        for url in ("file:///tmp/a", "https://", "http://u:p@host/", URL + "\n# fake",
                    "https://example.org:99999", "not a URL"):
            self.cli(NAME, "--web", url, fails=True)
        self.assertFalse(self.book.exists())
        for name in ("../escape", "Templates", "Inbox", ".hidden", "styles"):
            self.cli(name, "--web", URL, fails=True)
        self.book.mkdir()
        (self.book / "Chapters").symlink_to(self.root / "Templates")
        before = snapshot(self.root)
        self.cli(NAME, "--web", URL, fails=True)
        self.cli(NAME, self.pdf, fails=True)
        self.assertEqual(snapshot(self.root), before)

    def test_mismatched_source_history(self):
        self.cli(NAME, "--web", URL)
        progress = self.book / "Progress.md"
        progress.write_text(progress.read_text().replace(URL, URL + "/older"))
        (self.book / "References.md").unlink()
        before = snapshot(self.root)
        self.cli(NAME, "--web", URL, fails=True)
        self.assertEqual(snapshot(self.root), before)

    def test_registered_pdf_missing_copy(self):
        self.book.mkdir()
        checksum = hashlib.sha256(self.pdf.read_bytes()).hexdigest()
        (self.book / "README.md").write_text(f"SHA-256：`{checksum}`")
        self.cli(NAME, "--web", URL, fails=True)
        self.cli("Other", self.pdf, fails=True)
        self.cli(NAME, self.pdf)
        self.assertTrue((self.book / "PCA Source.pdf").is_file())

    def test_independent_books(self):
        self.cli("A-Book", self.pdf)
        before = snapshot(self.root / "A-Book")
        self.cli(NAME, "--web", URL)
        self.assertEqual(snapshot(self.root / "A-Book"), before)
        web = snapshot(self.book)
        self.cli("A-Book", self.pdf)
        self.assertEqual(snapshot(self.book), web)


if __name__ == "__main__":
    unittest.main()
