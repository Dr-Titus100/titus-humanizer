# Changelog

## Unreleased

- The repository is now a plugin for ChatGPT and Codex as well as Claude Code. A new `plugin.json` at the top of the repository describes the plugin in OpenAI's format, and `.agents/plugins/marketplace.json` lists it, so `codex plugin marketplace add Dr-Titus100/titus-humanizer` installs it in Codex and the ChatGPT desktop app. The README explains both.
- A new test, `tests/test_plugin_files.py`, checks that the Claude and OpenAI plugin files give the same name and version, that the CHANGELOG has a section for that version and that each file leads to the skill. A release now bumps the version in three files: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `plugin.json`.

## v1.5.0 (2026-12-03)

- A new Paraphrase mode restates a text in new words and a new order, the way paraphrasing tools such as QuillBot work, when the user asks for a paraphrase. It moves clauses and phrases, turns sentences around, swaps paired items, switches between verb and noun forms and between active and passive voice, splits and joins sentences and swaps in synonyms that keep the meaning. It keeps every fact, number, name and citation, adds no claims, follows the hard rules and avoids the Part 4 vocabulary that paraphrasing tools favor, such as "utilize" and "enhance". A paraphrase usually keeps 40% to 70% of the original's words in order, and the report's "Words kept from the original" line shows the figure.
- A new Target length mode edits, rewrites or paraphrases a text to an exact length or under a ceiling, in characters with or without spaces, words or pages. Pages are estimated at 500 words per page, or 250 for double-spaced text. It cuts padding before facts, never invents content to reach a longer target and asks the user for details when the text falls short.
- Script: a new `length` command counts characters with and without spaces, words and estimated pages. Given a target such as `500 chars`, `1000 words` or `2 pages`, with `--max` for a ceiling and `--words-per-page` for other layouts, it says whether the text meets it or how many characters or words to cut or add. It notes when Microsoft Word would show fewer characters because it leaves out paragraph breaks.
- Every mode works on files: plain text, Markdown, LaTeX, Word (.docx, plus .doc, .odt and .rtf with LibreOffice) and PDF. The script reads each one with the standard library and uses pypdf, pdftotext or pdfinfo when they're installed. LaTeX is scored on its body without comments. The skill gives back the same kind of file with its formatting, markup and LaTeX commands kept, and a PDF comes back as a Word or Markdown file.
- For a page target on a file, Target length mode uses the real page count and ignores the word count. The `length` command lays a Word file out with LibreOffice, compiles a .tex file with LaTeX and reads a PDF's own page count, then says how many pages to cut or add and the document's words per page. It falls back to the page count Word saved, or to the estimate, when no tool can lay the file out. The skill doesn't change fonts, margins or spacing to meet a page count unless the user allows it, and it asks for the source of a PDF.
- Both modes apply to the request where the user asked for them. The README, the ChatGPT instructions, the skill description and the plugin descriptions mention them, and SKILL.md has a worked example of each.
- Rare-word boost mode now aims for about 14% and stops by 20%, up from about 10% and 12%. A share under 8% still counts as low. The `rarity` command now says the mode aims for about 14%.
- New tests in `tests/test_documents.py` build small Word and PDF files and check reading, page counts and the fallbacks. New tests in `tests/test_length.py` cover the counts, targets, ceilings and the command's output. A new paraphrase example in `tests/fixtures/paraphrase/` and a 300-character version in `tests/fixtures/length/` must keep every number, and the paraphrase must keep 40% to 75% of the words and add no pattern.

## v1.4.0 (2026-12-01)

- A new Word rarity mode runs when the user asks for a word-rarity check, for that request only unless the user asks to keep it on. The new `rarity` command reports the share of words outside the 5,000 most common English words, for one text or before and after a rewrite. It lists the less common words the rewrite dropped and added, and it lists Part 4 words separately as dropped on purpose. The skill puts back the writer's own words where they were exact and clear. It never adds rarer synonyms, new words or typos to raise the share. The check skips quoted text, code, links, paths, numbers and names, and it doesn't change the AI-habit score.
- The word list, `scripts/common_words.txt`, comes from wordfreq 3.1.1 by Robyn Speer and keeps its Creative Commons Attribution-ShareAlike 4.0 license. The README credits it, and the ChatGPT setup now uploads it as a third knowledge file.
- A rarity check on its own reports and changes nothing. The skill edits the text only when the user also asks for an edit.
- A new Rare-word boost mode runs when the user asks for less common words, for that request only unless the user asks to keep it on. When a text of 100 words or more has a rare-word share under 8%, it makes one pass over the whole text and swaps vague common words for exact, less common ones, aiming for about 10% and stopping by 12%. It keeps the meaning and register, changes at most one word per sentence, never uses Part 4 words and lists each change. The `rarity` command prints "Low for Rare-word boost mode" when a text is under the threshold.
- New tests in `tests/test_rarity.py` cover the list, what the check counts and skips, and the command's output.
- The skill edits lightly by default. It keeps each sentence that follows the rules, along with the writer's word choices, order and paragraphs, and changes only the wording that breaks a rule. A full rewrite happens when the user asks for one or says a model wrote the draft. The report says which kind of edit it made.
- After the report, the skill asks two or three questions about details only the writer knows and folds the answers into the next pass.
- A new Feedback mode quotes each problem and asks a question the writer can answer, with no replacement wording, for writers who want to revise the text themselves.
- The usual style keeps the writer's words unless they're inflated, unclear or on the Part 4 list. The swap list of everyday words (buy for purchase, get for obtain) moved back to Short and simple mode only.
- The skill keeps the writer's real hedges, opinions and reactions, such as "I think" or "probably", and cuts only stacked hedges and empty filler.
- The skill keeps the writer's order of ideas, paragraphs and rough length. It moves the main point to the front only in emails and answers to questions, and no longer says the result is usually shorter.
- Part 3 flags two tics that AI rewrites use in place of old ones: ", which suggests / means / shows" tails and offer closings such as "I'm happy to walk you through the numbers". Part 6 no longer fixes a stack of body sensations with a bare "She was afraid." line.
- The rhythm rule has a target: in about every 100 words, at least one sentence under 6 words and one over 25, and no three sentences in a row of about the same length.
- Short and simple mode says it suits readability, that its everyday words are easy to understand and predict, and that its short sentences may not suit formal writing.
- The worked examples, the README examples and the ChatGPT instructions follow these changes.
- Passive voice moved from the hard rules to Part 3 as a judgment call. The skill still names who acted when the passive hides it, and it allows the passive where the genre expects it, as in a methods section or a lab report. Part 1 now has six hard rules.
- The punctuation rule asks for the other plain marks where they fit: a real question, parentheses for an aside and a colon before a list.
- Short and simple mode applies to the request where the user asked for it. It stays on for later requests only when the user asks for that.
- The skill takes a second pass only when a hard-rule pattern is left. When none is left but the score is still high, it says so and asks the user whether they want a second pass.
- The score is now the AI-habit score. The `score` and `report` output ends with "titus-humanizer is a humanizer skill. It isn't an AI detector."
- Script: piping the output into a command that stops early, such as `head`, no longer prints a BrokenPipeError traceback.
- Script: a line break inside a sentence no longer ends the sentence, so text wrapped at a fixed width scores the same as unwrapped text. Blank lines, bullets and headings still end one.
- Script: the AI vocabulary pattern skips common technical uses ("robust standard errors", "robust to outliers", "landscape mode", "test harness", "elevated blood pressure") and literal ones ("desert landscape"). The passive-voice pattern skips participles that usually describe a state, such as "pleased", "located" and "tired". The output marks both patterns "check in context". The passive-voice label lost "(heuristic)".
- Script: three new patterns, ", which suggests / means / shows" tails ("explanation tail"), offer closings such as "I'm happy to walk you through" ("offer closing") and a bare one-line feeling such as "He was nervous." ("bare feeling line").
- Script: the `score` output and the report list any hard-rule pattern left and run the Part 5 rhythm check, which looks for a sentence under 6 words and one over 25 in each stretch of about 100 words, and for three sentences in a row of about the same length. The check doesn't change the score, since the rhythm part already measures sentence length.
- Script: resumes, slides and other text laid out as short lines skip the rhythm part of the score and the rhythm check.
- Script: the report gives the share of the original's words the rewrite kept, in order, as "Words kept from the original: 82%".
- Tests: new plain drafts in `tests/fixtures/drafts/`, each with a light edit and a full rewrite, check that a light edit keeps at least 85% of the words and every sentence that followed the rules. New tests cover each script change above. The email, story and nested-quotes rewrites no longer end with an offer, an explanation tail or a bare feeling line.

## v1.3.0 (2026-11-29)

- A new Short and simple mode writes with small words, short sentences, no filler and lists of three bullets at most, when the user asks for it. It stays on until the user asks for the usual style again. Facts, quoted text, numbers, paths and code stay exact, and the hard rules still apply. The README, the ChatGPT instructions and the skill description mention it.
- The usual style now also picks the shortest everyday word that keeps the meaning, drops filler such as "really" and "actually", and gives the answer first when the text answers a question. Rows of short sentences, dropped articles and the three-bullet limit stay in Short and simple mode.
- The score skips links and file paths, as it already skipped code and quoted text, so a word such as "robust" in `https://example.com/robust-guide` or `~/notes/robust-plan.md` doesn't count. A sentence that ends with a link or path still ends there.
- The `score` command's last line names what it left as-is and didn't score, such as "Left as-is and not scored: 3 quotations, 1 code snippet and 1 link". It replaces the "Quoted text" line.
- The ChatGPT instructions and the README say "The cleanup removes invisible characters, but it does not remove file metadata" in place of "removes invisible characters only", to match the titus-web site.
- New tests check that links, file paths and emoji don't count toward the score and that the score line lists each kind.

## v1.2.0 (2026-11-13)

- The report's "Left as-is" line covers quotations, code snippets, file paths, links and emoji, such as "Left as-is: 3 quotations, 1 code snippet and 1 link". It replaces the "Quoted text" line. The script finds each item in the original and the same kind of item in the rewrite and compares them whole, so a link that changed from `/guide` to `/guide2` counts as changed. When anything changed, a "Changed in the rewrite" line says what to restore. The script counts each piece of text once, so a link inside code counts as code.
- Words with a curly apostrophe, such as "don’t", count as one word, the same as "don't". Before, the script split them in two, which threw off the word count, sentence lengths and word variety.
- The script compares a quotation with any code inside it still in place, so swapping the code inside a quote counts as a change. A link keeps a closing bracket it opened, as in `.../Function_(mathematics)`. A flag such as 🇺🇸 counts as one emoji, so changing it to 🇸🇺 counts as a change.
- New tests check one item of each kind kept and one of each kind changed. They also cover items that only gained characters (`/guide` to `/guide2`), code inside a quote, links that end in a bracket, flags, words with slashes that aren't paths and emoji sequences. Another test checks that curly apostrophes don't change the word count.

## v1.1.0 (2026-11-10)

- Quoted text stays exactly as written. Quotations, block quotes, quoted titles and dialogue keep their wording and punctuation, whoever wrote them. The skill rewrites the text around a quote and mentions problems inside one in its notes.
- The score skips text in quotation marks and block quotes, as it already skipped code. It counts a quotation only when the opening mark comes after a space or the start of a line and the closing mark comes before a space or punctuation, in the same paragraph. Single and double quotes follow the same rule, so apostrophes ("don't", "students'") and inch marks ("a 12" tablet") stay in the score.
- When the text has quotations, the report adds a line saying how many were left as written and not scored. If any changed, it says so.
- Tests for quoted text in the score and the cleanup, including quotes nested inside other quotes, and a before-and-after example (`tests/fixtures/prose/nested_quotes.txt`) whose rewrite must keep every quotation word for word.

## v1.0.0 (2026-11-07)

First public release.

- Rewrite and review modes for AI-writing patterns at the word, sentence and story level.
- Story-level rules (Part 6) based on the StoryScope study of AI fiction.
- Hidden-character cleanup (Part 0). The skill removes zero-width spaces, byte-order marks, text-direction controls, unusual spaces and look-alike letters before it rewrites, and checks the rewrite again afterwards. Emoji, other alphabets, code and URLs stay as they are.
- AI-pattern score and report (Part 7). `scripts/titus_tools.py` scores the original and the rewrite from 0 to 1, and every default rewrite ends with a four-line report. When the rewrite still scores high, the skill takes another pass at the flagged spots.
- Review mode starts with the score and can compare a revised draft with the earlier one.
- Date ranges with spaces ("Jul 2020 – Jun 2021") and bullets at the start of a line pass the punctuation rules, so resumes keep their layout.
- A test suite in `tests/` with resume and prose examples, run on every push and pull request.
- Install options for Claude Code, claude.ai, the ChatGPT app, Codex and Custom GPTs. The Custom GPT instructions run the script through Code Interpreter.
