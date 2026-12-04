# Tests

These tests check `skills/titus-humanizer/scripts/titus_tools.py`, the script behind the hidden-character cleanup and the AI-habit score. They use only the Python standard library, so you need Python 3.9 or later and nothing else. GitHub runs them on every push and pull request.

## Running them

From the top of the repository:

```
python3 -m unittest discover -s tests -v
```

## What they check

| File | What it covers |
| --- | --- |
| `test_cleanup.py` | What the cleanup removes (zero-width spaces, text-direction controls, stray tag characters, odd spaces, look-alike letters, including inside quotations) and what it keeps (emoji, flags, Persian and Russian text, code, URLs, aligned resume columns) |
| `test_plugin_files.py` | The plugin files for Claude Code, ChatGPT and Codex: each one is valid JSON, names the plugin `titus-humanizer`, gives the same version as the others and leads to the skill folder. It also checks that the CHANGELOG has a section for that version and that `plugin.json` uses only the fields OpenAI's plugin format allows. |
| `test_patterns.py` | One sentence each pattern must catch and one it must leave alone, plus the score's thresholds, the 30-word minimum, the dampening of short texts and the check that the score skips code, quoted text, links, file paths and emoji but still counts apostrophes ("don't", "students'") and inch marks ("a 12" tablet"). A new pattern without an example here fails the suite. |
| `test_examples.py` | The resume and prose examples in `fixtures/`, compared with the stored output in `expected/`. It also checks that every rewrite scores lower than its original, keeps no hard-rule pattern and keeps every quotation word for word, and that plain human writing scores low. It also checks the report's "Left as-is" and "Changed in the rewrite" lines: each of the five kinds (quotations, code, file paths, links, emoji) kept and changed, a link or path that only gained characters, code inside a quote, a link that ends in a bracket and a flag emoji. |
| `test_documents.py` | Reading Markdown, LaTeX (body only, no comments), Word and PDF files with the standard library alone, real page counts for a page target, the fallbacks when LibreOffice, pypdf or LaTeX are missing, and every command run on a Word file and a PDF. The test files are built inside the tests. |
| `test_length.py` | The length check: characters with and without spaces, words and pages, exact targets and ceilings, the command's output, and the paraphrase and target-length examples in `fixtures/paraphrase/` and `fixtures/length/`, which must keep every number and fact. |
| `test_rarity.py` | The word-rarity check: the 5,000-word list and its credit line, what the check counts and skips (quoted text, code, links, numbers, names and possessives), and the `rarity` command's output for one text and for a before-and-after pair. |
| `test_script_output.py` | Piping the output into `head` without an error, line breaks inside a sentence, resumes and slides (which skip the rhythm check), the rhythm check itself, the "Words kept from the original" share, the hard-rule line and the closing line of every report. It also checks the plain drafts in `fixtures/drafts/`: both edits leave no hard-rule pattern, the light edit keeps at least 85% of the words and every sentence that already followed the rules, and the full rewrite keeps fewer words than the light edit. |

## The examples

`fixtures/resume/`, `fixtures/prose/`, `fixtures/drafts/`, `fixtures/paraphrase/` and `fixtures/length/` hold short documents written for these tests. The people and companies in them are fictional.

- A file ending in `_rewrite.txt` is a hand-edited rewrite of the file with the same name. Each pair has a stored before-and-after report.
- A file starting with `human_` is plain writing that should pass. `human_resume.txt` uses date ranges such as "Fall 2018 – Spring 2020" and bullets at the start of lines, which the punctuation rules allow. `human_pasted_feedback.txt` contains zero-width spaces, a non-breaking space and a Cyrillic "а" inside an English word, so it tests the cleanup on a whole document.
- `paraphrase/well_survey.txt` has a paraphrase in `well_survey_paraphrase.txt` and a version cut to exactly 300 characters with spaces in `length/well_survey_300_chars.txt`.
- `nested_quotes.txt` is an email with quotes inside quotes. Its rewrite keeps every quotation word for word and fixes only the text around them.
- `fixtures/drafts/` holds plain drafts a person might write, with only a few habits the skill edits out. Each draft has a `_light.txt` light edit and a `_full.txt` full rewrite, and each edit has a stored report.
- The other files are drafts full of AI-writing patterns.

For each example, `expected/` stores what the script prints for it, followed by every pattern it found and the line it found it on:

```
Hits by line:
  line 9: AI vocabulary: "robust"
  line 10: semicolon: ";"
```

## When you change the script

If your change moves a score, a pattern count or a hit, `test_examples.py` fails and prints a diff of the stored output against the new output. For example, taking "robust" out of the AI vocabulary list shows:

```
--- tests/expected/resume__ai_resume.score.txt (stored)
+++ tests/expected/resume__ai_resume.score.txt (script now)
-Pattern density: 13.26 per 100 words, sentence-length variation: None, word variety: 0.91
-  AI vocabulary (check in context) x10, e.g. "leveraging"
+Pattern density: 12.84 per 100 words, sentence-length variation: None, word variety: 0.91
+  AI vocabulary (check in context) x9, e.g. "leveraging"
```

If the change is what you meant, save the new output and commit it with your change:

```
python3 tests/update_expected.py           # show the diff, then save it
python3 tests/update_expected.py --check   # show the diff and save nothing
```

The diff in `expected/` then becomes the before-and-after record in your pull request.

## Reporting a bug

A bug report is easiest to act on when it names a fixture and a line, for example "`tests/fixtures/resume/ai_resume.txt`, line 15: the script doesn't count 'Additionally' as a sentence opener after a bullet." If the text that shows the bug isn't in a fixture yet, add a short one to `fixtures/` and run `python3 tests/update_expected.py`. A fix then shows up as a change to that line in `expected/`.

To add a new example, put a `.txt` file in `fixtures/resume/` or `fixtures/prose/`, add a `_rewrite.txt` file next to it if you want a before-and-after pair, and run `python3 tests/update_expected.py`.
