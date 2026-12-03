"""Files the skill takes: Markdown, LaTeX, Word and PDF, and the real page count for a page target.

The Word and PDF files are built here with the standard library, so the tests need nothing installed.
Each test that uses LibreOffice, pypdf, pdfinfo or LaTeX turns them off first, so the results are the
same on any machine. One test runs a LaTeX compiler, and only where one is installed.
"""
import os
import shutil
import tempfile
import unittest
import zipfile
from unittest import mock

from support import run_cli, tools

DOCUMENT_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
    '<w:p><w:r><w:t>We sampled 120 wells</w:t></w:r><w:r><w:t xml:space="preserve"> over two summers.</w:t></w:r></w:p>'
    '<w:p><w:r><w:t>Nitrate</w:t></w:r><w:r><w:tab/><w:t>was high in 14.</w:t></w:r></w:p>'
    '</w:body></w:document>')
APP_XML = '<?xml version="1.0"?><Properties><Pages>3</Pages></Properties>'


def make_docx(path, pages=True):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types/>')
        z.writestr("word/document.xml", DOCUMENT_XML)
        if pages:
            z.writestr("docProps/app.xml", APP_XML)


def make_pdf(path, lines_per_page):
    """A plain PDF with one page per item in lines_per_page, each page showing its lines as literal strings."""
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in lines_per_page:
        ops = " T* ".join(f"({line}) Tj" for line in lines)
        stream = f"BT /F1 12 Tf 14 TL 72 720 Td {ops} ET"
        objects.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
        content = len(objects)
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {content} 0 R "
                       f"/Resources << /Font << /F1 3 0 R >> >> >>")
        kids.append(f"{len(objects)} 0 R")
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    out, offsets = b"%PDF-1.4\n", []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{obj}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += "".join(f"{o:010d} 00000 n \n" for o in offsets).encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    with open(path, "wb") as f:
        f.write(out)


def no_tools():
    """Turn off pypdf and every outside program, so only the standard-library code runs."""
    return mock.patch.multiple(tools, _pypdf=lambda: None, _soffice=lambda: None), \
        mock.patch.object(tools.shutil, "which", lambda name: None)


class Documents(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        a, b = no_tools()
        a.start(), b.start()
        self.addCleanup(a.stop)
        self.addCleanup(b.stop)

    def path(self, name):
        return os.path.join(self.dir, name)

    def test_word_text_keeps_paragraphs_runs_and_tabs(self):
        make_docx(self.path("a.docx"))
        self.assertEqual(tools.read_document(self.path("a.docx")),
                         "We sampled 120 wells over two summers.\nNitrate\twas high in 14.")

    def test_word_page_count_falls_back_to_the_saved_count(self):
        make_docx(self.path("a.docx"))
        pages, how = tools.count_pages(self.path("a.docx"))
        self.assertEqual(pages, 3)
        self.assertIn("as Word last saved it", how)
        make_docx(self.path("b.docx"), pages=False)
        self.assertEqual(tools.count_pages(self.path("b.docx")), (None, ""))

    def test_old_word_formats_need_libreoffice(self):
        with open(self.path("a.doc"), "wb") as f:
            f.write(b"not really a doc")
        with self.assertRaises(ValueError) as e:
            tools.read_document(self.path("a.doc"))
        self.assertIn("LibreOffice", str(e.exception))

    def test_pdf_pages_and_text_with_the_standard_library(self):
        make_pdf(self.path("a.pdf"), [["First page (one)."], ["Second page.", "Another line."]])
        self.assertEqual(tools.count_pages(self.path("a.pdf")), (2, "counted in the PDF"))
        self.assertEqual(tools.read_document(self.path("a.pdf")),
                         "First page (one).\nSecond page.\nAnother line.")

    def test_pdf_page_count_follows_the_current_page_tree(self):
        path = self.path("a.pdf")
        make_pdf(path, [["One."], ["Two."]])
        with open(path, "ab") as f:
            # An incremental update that drops the second page. Its old page object stays in the file.
            f.write(b"2 0 obj\n<< /Type /Pages /Kids [5 0 R] /Count 1 >>\nendobj\n"
                    b"trailer\n<< /Size 8 /Root 1 0 R >>\n%%EOF\n")
        self.assertEqual(tools.count_pages(path), (1, "counted in the PDF"))

    def test_pdf_page_count_unreadable_tree(self):
        with open(self.path("a.pdf"), "wb") as f:
            f.write(b"%PDF-1.5\n1 0 obj\n<< /Type /ObjStm /N 3 >>\nendobj\n%%EOF\n")
        self.assertEqual(tools.count_pages(self.path("a.pdf")), (None, ""))

    def test_pdf_string_escapes(self):
        lines = tools._pdf_text_block(rb"(We sampled\040120 wells) Tj T* (a \(b\) c\\d\101\12) Tj")
        self.assertEqual(lines, ["We sampled 120 wells", "a (b) c\\dA\n"])

    def test_pdf_with_no_readable_text(self):
        make_pdf(self.path("a.pdf"), [[]])
        with self.assertRaises(ValueError) as e:
            tools.read_document(self.path("a.pdf"))
        self.assertIn("pypdf", str(e.exception))

    def test_latex_is_read_without_preamble_or_comments(self):
        with open(self.path("a.tex"), "w", encoding="utf-8") as f:
            f.write("\\documentclass{article}\n\\usepackage{amsmath} % math\n\\begin{document}\n"
                    "We kept 50\\% of the wells. % a note\n\\end{document}\n")
        self.assertEqual(tools.read_document(self.path("a.tex")).strip(), "We kept 50\\% of the wells.")
        self.assertEqual(tools.count_pages(self.path("a.tex")), (None, ""))

    def test_markdown_is_read_as_text(self):
        with open(self.path("a.md"), "w", encoding="utf-8") as f:
            f.write("# Wells\n\nWe sampled **120** wells.\n")
        self.assertEqual(tools.read_document(self.path("a.md")), "# Wells\n\nWe sampled **120** wells.\n")
        self.assertEqual(tools.count_pages(self.path("a.md")), (None, ""))


class RealPages(unittest.TestCase):
    """A page target on a document uses its real page count, whatever the word count."""

    def test_exact_page_target(self):
        out = tools.length_report("word " * 100, "pages", 3, pages=5, how="counted in the PDF")
        self.assertIn("Pages in the document: 5 (counted in the PDF), about 20 words per page", out)
        self.assertIn("exactly 3 pages, counted in the document. Now 5 pages, so cut 2 (about 40 words", out)
        self.assertNotIn("estimate", out)

    def test_met_and_ceiling(self):
        self.assertIn("Target met with 2 pages.", tools.length_report("word " * 9000, "pages", 2, pages=2, how="x"))
        self.assertIn("Target met with 1 page.", tools.length_report("word", "pages", 2, at_most=True, pages=1, how="x"))
        self.assertIn("so add 1 (about 50 words)", tools.length_report("word " * 100, "pages", 3, pages=2, how="x"))

    def test_other_units_still_count_words_and_characters(self):
        out = tools.length_report("word " * 100, "words", 90, pages=2, how="x")
        self.assertIn("exactly 90 words. Now 100 words, so cut 10.", out)


class Command(unittest.TestCase):
    def test_every_command_takes_a_word_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.docx")
            make_docx(path)
            for cmd in ("score", "rarity", "length"):
                with self.subTest(cmd=cmd):
                    out, _ = run_cli(cmd, path)
                    self.assertTrue(out.strip())
            out, _ = run_cli("report", path, path)
            self.assertIn("Words kept from the original: 100%", out)

    def test_page_target_on_a_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.pdf")
            make_pdf(path, [["One."], ["Two."], ["Three."]])
            out, _ = run_cli("length", path, "2", "pages", "--max")
            self.assertIn("Pages in the document: 3 (counted in the PDF)", out)
            self.assertIn("at most 2 pages, counted in the document. Now 3 pages, so cut 1", out)


@unittest.skipUnless(shutil.which("pdflatex") or shutil.which("latexmk"), "no LaTeX compiler installed")
class CompileLatex(unittest.TestCase):
    def test_compiled_page_count(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.tex")
            with open(path, "w", encoding="utf-8") as f:
                f.write("\\documentclass{article}\\begin{document}One.\\newpage Two.\\end{document}\n")
            self.assertEqual(tools.count_pages(path), (2, "compiled with LaTeX"))


if __name__ == "__main__":
    unittest.main()
