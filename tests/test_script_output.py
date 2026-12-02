"""The script's output and the parts of the score that don't come from a single pattern.

Covers piping the output, soft-wrapped lines, resumes and slides, the rhythm check, the
kept-words share, the hard-rule line, and the plain drafts in tests/fixtures/drafts.
"""
import os
import subprocess
import sys
import unittest

from support import FIXTURES, SCRIPT, draft_sets, hard_rule_labels, read, run_cli, tools

PROSE = ("We moved the reading group to Thursdays because Tuesdays clashed with the methods seminar, "
         "which half of the group has to attend this term. The room is the same. We still start at four, "
         "and we still end whenever the last argument runs out. Bring a question or a complaint about the "
         "readings, or both if you have them. Snacks are on me this week. After that we take turns again.")


def wrap(text, width=60):
    """Hard-wrap text at a fixed width, the way some email clients and editors do."""
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return "\n".join(lines + [cur])


class Piping(unittest.TestCase):
    def test_closing_the_pipe_early_prints_no_traceback(self):
        path = os.path.join(FIXTURES, "prose", "story.txt")
        proc = subprocess.Popen([sys.executable, SCRIPT, "score", path], stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE)
        proc.stdout.readline()
        proc.stdout.close()
        err = proc.stderr.read().decode("utf-8")
        proc.stderr.close()
        proc.wait()
        self.assertNotIn("Traceback", err)


class LineBreaks(unittest.TestCase):
    def test_a_soft_wrap_does_not_end_a_sentence(self):
        flat, wrapped = tools.score(PROSE), tools.score(wrap(PROSE))
        self.assertEqual(wrapped["sentences"], flat["sentences"])
        self.assertEqual(wrapped["score"], flat["score"])

    def test_blank_lines_and_bullets_still_end_a_sentence(self):
        self.assertEqual(len(tools._sentences("A title without a period\n\nThe first sentence starts here")), 2)
        self.assertEqual(len(tools._sentences("We need three things for the trip\n- a tent\n- a stove")), 3)

    def test_a_heading_stays_apart_from_the_next_line(self):
        self.assertEqual(len(tools._sentences("# Results\nThe plots watered at dawn kept more water.")), 2)


class ListLayout(unittest.TestCase):
    def test_a_resume_is_a_list_and_skips_rhythm(self):
        r = tools.score(read(os.path.join(FIXTURES, "resume", "human_resume.txt")))
        self.assertTrue(r["list_layout"])
        self.assertIsNone(r["rhythm"])
        self.assertIsNone(r["sentence_cv"])

    def test_slides_skip_rhythm(self):
        slides = "\n".join(["Q3 results", "- Revenue up 8% on the quarter", "- Two new clinics opened in Boise",
                            "- Churn fell to 3%", "Next steps", "- Hire two analysts by March",
                            "- Move reporting to Snowflake", "- Review pricing in April"])
        self.assertTrue(tools.is_list_layout(slides))
        r = tools.score(slides)
        self.assertIsNone(r["rhythm"])

    def test_an_email_with_a_greeting_and_sign_off_is_prose(self):
        r = tools.score(read(os.path.join(FIXTURES, "prose", "email_rewrite.txt")))
        self.assertFalse(r["list_layout"])
        self.assertIsNotNone(r["rhythm"])


class Rhythm(unittest.TestCase):
    def test_three_sentences_of_the_same_length_are_flagged(self):
        sents = ["We met at nine to plan the week.", "The team agreed on three new goals.",
                 "Everyone left the room at ten sharp."]
        self.assertIn("1 run of three sentences of about the same length", tools.rhythm_check(sents))

    def test_varied_sentences_pass(self):
        sents = tools._sentences(read(os.path.join(FIXTURES, "drafts", "garden_post_full.txt")))
        self.assertEqual(tools.rhythm_check(sents), [])

    def test_a_flat_stretch_is_flagged(self):
        sents = ["The team met on Monday to talk about the plan for the next quarter."] * 2 + \
                ["We agreed to spend more time on the reporting work and less on meetings."] * 6
        problems = tools.rhythm_check(sents)
        self.assertIn("no sentence under 6 words", problems)
        self.assertIn("no sentence over 25 words", problems)
        self.assertIn("no sentence under 6 words in 2 of 2 stretches of about 100 words", tools.rhythm_check(sents * 2))


class OutputLines(unittest.TestCase):
    def test_score_output(self):
        out, _ = run_cli("score", os.path.join(FIXTURES, "prose", "report.txt"))
        self.assertTrue(out.startswith("AI-habit score: "))
        self.assertIn("AI vocabulary (check in context)", out)
        self.assertIn("Hard-rule patterns left: reject-then-assert x1", out)
        self.assertIn("Rhythm check: ", out)
        self.assertEqual(out.rstrip("\n").splitlines()[-1], tools.NOT_A_DETECTOR)
        self.assertNotIn("AI-pattern", out)

    def test_report_output(self):
        path = os.path.join(FIXTURES, "prose", "report.txt")
        out, _ = run_cli("report", path, path)
        self.assertIn("Words kept from the original: 100%", out)
        self.assertEqual(out.rstrip("\n").splitlines()[-1], tools.NOT_A_DETECTOR)

    def test_the_detector_line_is_plain(self):
        self.assertEqual(tools.score(tools.NOT_A_DETECTOR * 4)["patterns"], [])

    def test_hard_rules_are_part_1(self):
        labels = hard_rule_labels()
        self.assertEqual(labels[0], "em dash")
        self.assertEqual(labels[-1], "chatbot residue")
        self.assertNotIn("passive voice", labels)

    def test_kept_share(self):
        self.assertEqual(tools.kept_share("one two three four", "one two three four"), 1.0)
        self.assertEqual(tools.kept_share("one two three four", "one two five six"), 0.5)
        self.assertIsNone(tools.kept_share("", "anything"))


class PlainDrafts(unittest.TestCase):
    """Drafts a person wrote, each with a light edit and a full rewrite."""

    def test_there_are_drafts(self):
        self.assertGreaterEqual(len(draft_sets()), 2)

    def test_both_edits_score_no_higher_and_leave_no_hard_rule(self):
        hard = set(hard_rule_labels())
        for draft, light, full in draft_sets():
            before = tools.score(read(os.path.join(FIXTURES, draft)))
            for edit in (light, full):
                with self.subTest(edit=edit):
                    after = tools.score(read(os.path.join(FIXTURES, edit)))
                    self.assertLessEqual(after["score"], before["score"])
                    self.assertEqual(after["tier"], "low")
                    self.assertEqual([h for h in after["patterns"] if h[0] in hard], [])

    def test_a_light_edit_keeps_most_words_and_a_full_rewrite_keeps_fewer(self):
        for draft, light, full in draft_sets():
            with self.subTest(draft=draft):
                original = read(os.path.join(FIXTURES, draft))
                kept_light = tools.kept_share(original, read(os.path.join(FIXTURES, light)))
                kept_full = tools.kept_share(original, read(os.path.join(FIXTURES, full)))
                self.assertGreaterEqual(kept_light, 0.85)
                self.assertLess(kept_full, kept_light)

    def test_a_light_edit_keeps_every_sentence_that_follows_the_rules(self):
        for draft, light, _ in draft_sets():
            edited = read(os.path.join(FIXTURES, light))
            for sentence in tools._sentences(read(os.path.join(FIXTURES, draft))):
                if not tools.score(sentence)["patterns"]:
                    with self.subTest(draft=draft, sentence=sentence):
                        self.assertIn(sentence, edited)


if __name__ == "__main__":
    unittest.main()
