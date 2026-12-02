# Changelog

## Unreleased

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
