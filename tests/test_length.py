"""The length check: what it counts, exact targets and ceilings, the command's output, and the paraphrase example."""
import os
import re
import unittest

from support import FIXTURES, read, run_cli, tools

ORIGINAL = os.path.join(FIXTURES, "paraphrase", "well_survey.txt")
PARAPHRASE = os.path.join(FIXTURES, "paraphrase", "well_survey_paraphrase.txt")
CUT = os.path.join(FIXTURES, "length", "well_survey_300_chars.txt")


class Counting(unittest.TestCase):
    def test_characters_with_and_without_spaces(self):
        m = tools.measure("Two words.")
        self.assertEqual(m["chars"], 10)
        self.assertEqual(m["chars-no-spaces"], 9)
        self.assertEqual(m["words"], 2)

    def test_leading_and_trailing_blank_space_does_not_count(self):
        self.assertEqual(tools.measure("\n\n  Two words.  \n")["chars"], 10)

    def test_line_breaks_and_tabs_count_as_one_character(self):
        m = tools.measure("One.\r\nTwo.\tThree.")
        self.assertEqual(m["chars"], 16)
        self.assertEqual(m["chars-no-spaces"], 14)
        self.assertEqual(m["line_breaks"], 1)

    def test_words_are_runs_between_spaces(self):
        self.assertEqual(tools.measure("A two-stage U-Net, built in 2026 (at LBNL).")["words"], 8)

    def test_pages_use_the_words_per_page(self):
        text = "word " * 750
        self.assertAlmostEqual(tools.measure(text)["pages"], 1.5)
        self.assertAlmostEqual(tools.measure(text, words_per_page=250)["pages"], 3.0)


class Targets(unittest.TestCase):
    def test_exact_and_ceiling_ranges(self):
        self.assertEqual(tools.target_range("chars", 500), (500, 500))
        self.assertEqual(tools.target_range("words", 1000, at_most=True), (0, 1000))
        self.assertEqual(tools.target_range("pages", 2), (975, 1000))
        self.assertEqual(tools.target_range("pages", 20), (9975, 10000))
        self.assertEqual(tools.target_range("pages", 2, at_most=True, words_per_page=250), (0, 500))

    def test_report_says_how_many_to_cut_or_add(self):
        text = "word " * 120
        self.assertIn("so cut 20.", tools.length_report(text, "words", 100))
        self.assertIn("so add 30.", tools.length_report(text, "words", 150))
        self.assertIn("Target met with 120 words.", tools.length_report(text, "words", 150, at_most=True))

    def test_without_spaces(self):
        out = tools.length_report("ab cd", "chars-no-spaces", 4)
        self.assertIn("exactly 4 characters without spaces. Target met", out)

    def test_line_break_note(self):
        self.assertIn("Microsoft Word leaves paragraph breaks out", tools.length_report("A.\n\nB.", "chars", 4))
        self.assertNotIn("Microsoft Word", tools.length_report("A. B.", "chars", 5))

    def test_pages_note_and_range(self):
        out = tools.length_report("word " * 980, "pages", 2)
        self.assertIn("exactly 2 pages at 500 words per page, which is 975 to 1,000 words. Target met", out)
        self.assertIn("so add 475.", tools.length_report("word " * 9500, "pages", 20))
        self.assertIn("Pages are an estimate from the word count.", out)

    def test_bad_arguments(self):
        for args in (["5", "parsecs"], ["500"], ["0", "words"], ["500", "words", "--words-per-page", "0"]):
            with self.subTest(args=args), self.assertRaises(ValueError):
                tools.parse_length_args(args)
        self.assertEqual(tools.parse_length_args(["1,000", "words", "--max"]), ("words", 1000.0, True, 500))
        self.assertEqual(tools.parse_length_args([]), (None, None, False, 500))


class Command(unittest.TestCase):
    def test_counts_only(self):
        out, _ = run_cli("length", ORIGINAL)
        self.assertEqual(out.strip(), "Length: 73 words, 397 characters with spaces, 325 without spaces, "
                                      "about 0.1 pages at 500 words per page")

    def test_exact_target(self):
        out, _ = run_cli("length", CUT, "300", "chars")
        self.assertIn("Target: exactly 300 characters with spaces. Target met with 300 characters with spaces.", out)

    def test_ceiling(self):
        out, _ = run_cli("length", ORIGINAL, "300", "chars", "--max")
        self.assertIn("Target: at most 300 characters with spaces. Now 397 characters with spaces, so cut 97.", out)


def _numbers(text):
    return sorted(re.findall(r"\d+", text))


class Examples(unittest.TestCase):
    """The paraphrase and the cut version in SKILL.md's worked examples."""

    def test_both_keep_every_number(self):
        original = read(ORIGINAL)
        for path in (PARAPHRASE, CUT):
            with self.subTest(path=os.path.basename(path)):
                self.assertEqual(_numbers(read(path)), _numbers(original))

    def test_paraphrase_changes_enough_and_adds_no_pattern(self):
        original, para = read(ORIGINAL), read(PARAPHRASE)
        kept = tools.kept_share(original, para)
        self.assertGreaterEqual(kept, 0.40)
        self.assertLessEqual(kept, 0.75)
        before, after = tools.score(original), tools.score(para)
        self.assertEqual(after["tier"], before["tier"])
        self.assertEqual(after["patterns"], [])
        words = tools.measure(original)["words"]
        self.assertLessEqual(abs(tools.measure(para)["words"] - words), words * 0.10)

    def test_examples_match_skill_md(self):
        skill = read(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(tools.__file__))),
                                  "titus-humanizer", "SKILL.md"))
        for path in (ORIGINAL, PARAPHRASE, CUT):
            with self.subTest(path=os.path.basename(path)):
                self.assertIn(read(path).strip(), skill)


if __name__ == "__main__":
    unittest.main()
