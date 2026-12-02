"""The word-rarity check: the common-word list, what it counts and what the rarity command prints."""
import os
import unittest

from support import FIXTURES, SCRIPT, read, run_cli, tools

COMMON = tools.load_common_words()


class WordList(unittest.TestCase):
    def test_the_list_has_five_thousand_words(self):
        self.assertEqual(len(COMMON), tools.COMMON_LIST_SIZE)

    def test_the_list_credits_its_source(self):
        with open(os.path.join(os.path.dirname(SCRIPT), tools.COMMON_WORDS_FILE), encoding="utf-8") as f:
            head = f.read(1500)
        self.assertIn("wordfreq", head)
        self.assertIn("Attribution-ShareAlike 4.0", head)
        self.assertIn("SUBTLEX", head)

    def test_everyday_words_are_common_and_inflated_ones_are_not(self):
        for word in ("the", "use", "buy", "don't", "nervous"):
            self.assertIn(word, COMMON)
        for word in ("utilize", "leverage", "commence", "delve"):
            self.assertNotIn(word, COMMON)


class WhatItCounts(unittest.TestCase):
    def test_share_of_rare_words(self):
        r = tools.rarity("We utilize the shared freezer every day.", COMMON)
        self.assertEqual(r["rare"], ["utilize", "freezer"])
        self.assertAlmostEqual(r["share"], 2 / 7)

    def test_skips_quotes_code_links_and_numbers(self):
        r = tools.rarity('She said "we leverage synergy" and ran `pytest` at https://example.com/delve in 2024.', COMMON)
        self.assertEqual(r["rare"], [])

    def test_skips_names_but_not_capitalized_sentence_openers(self):
        r = tools.rarity("Moreover, Dr. Okafor and Priya met. Okafor left early.", COMMON)
        self.assertNotIn("okafor", r["rare"])
        self.assertNotIn("priya", r["rare"])
        self.assertIn("moreover", r["rare"])

    def test_skips_whole_words_with_digits(self):
        self.assertEqual(tools.rarity("We measured 25mg and 30mg.", COMMON)["rare"], [])

    def test_sentence_openers_after_indents_and_bullets(self):
        for text in ("Moreover, we utilize the freezer.", "  Moreover, we utilize the freezer.",
                     "- Moreover, we utilize the freezer.", "Fine.\n\n  - Moreover, we utilize the freezer."):
            with self.subTest(text=text):
                self.assertIn("moreover", tools.rarity(text, COMMON)["rare"])
        self.assertNotIn("okafor", tools.rarity("- Ask Okafor first.", COMMON)["rare"])

    def test_possessives_and_curly_apostrophes(self):
        r = tools.rarity("The freezer’s door and the team’s plan don’t match.", COMMON)
        self.assertEqual(r["rare"], ["freezer"])

    def test_no_words(self):
        self.assertIsNone(tools.rarity("2024 `code`", COMMON)["share"])


class Output(unittest.TestCase):
    def test_one_text(self):
        out, _ = run_cli("rarity", os.path.join(FIXTURES, "drafts", "lab_update.txt"))
        lines = out.rstrip("\n").splitlines()
        self.assertTrue(lines[0].startswith("Rare-word share: "))
        self.assertIn("outside the 5,000 most common English words", lines[0])
        self.assertTrue(lines[1].startswith("Rare words: "))
        self.assertIn("There is no normal range.", out)
        self.assertEqual(lines[-1], tools.NOT_A_DETECTOR)

    def test_before_and_after(self):
        out, _ = run_cli("rarity", os.path.join(FIXTURES, "prose", "email.txt"),
                         os.path.join(FIXTURES, "prose", "email_rewrite.txt"))
        self.assertIn(" before, ", out.splitlines()[0])
        self.assertIn("Rare words the rewrite dropped: fieldwork, preliminary, retained", out)
        self.assertIn("Dropped on purpose (Part 4 words): testament, additionally, underscores, pivotal", out)
        self.assertIn("Rare words the rewrite added: readings", out)

    def test_low_share_line(self):
        plain = ("We moved the reading group to Thursday because the old day did not work for most of us. "
                 "The room is the same and we still start at four. Bring a question or two about the book. "
                 "I will bring tea this week, and after that we can take turns again like we used to do. ") * 2
        r = tools.rarity(plain, COMMON)
        self.assertTrue(tools.is_low_share(r))
        self.assertIn("Low for Rare-word boost mode: under 8%.", tools.rarity_report(plain, common=COMMON))
        self.assertFalse(tools.is_low_share(tools.rarity(plain[:200], COMMON)))
        out, _ = run_cli("rarity", os.path.join(FIXTURES, "drafts", "garden_post.txt"))
        self.assertNotIn("Low for", out)

    def test_part_4_words(self):
        for word in ("leverage", "pivotal", "moreover", "utilize"):
            self.assertTrue(tools.is_part4_word(word), word)
        for word in ("fieldwork", "freezer"):
            self.assertFalse(tools.is_part4_word(word), word)

    def test_rarity_is_separate_from_the_score(self):
        text = read(os.path.join(FIXTURES, "drafts", "lab_update.txt"))
        self.assertNotIn("rarity", tools.score(text))
        out, _ = run_cli("score", os.path.join(FIXTURES, "drafts", "lab_update.txt"))
        self.assertNotIn("Rare", out)


if __name__ == "__main__":
    unittest.main()
