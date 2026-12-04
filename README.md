# titus-humanizer

titus-humanizer is an editing skill for Claude and ChatGPT. It edits text so it reads like a careful, plain-spoken person wrote it, and it keeps every fact, number and name from the original. By default it edits lightly. It keeps each sentence that already works, along with your word choices, hedges and opinions, and changes only the wording that breaks a rule. Before editing, it strips hidden characters such as zero-width spaces. After editing, it gives the original and the new version an AI-habit score from 0 to 1, so you can see what changed. It can also review a draft and list each pattern it finds, with a plainer version of each line, paraphrase a text, or fit it to an exact or maximum length in characters, words or pages. Every mode works on pasted text or on a PDF, Word, Markdown or LaTeX file.

It works on emails, reports, slide decks, resumes, papers, cover letters, personal statements, blog posts and fiction.

You can also try it without installing anything at [titusnyarkonde.com](https://titusnyarkonde.com/tools/titus-humanizer/). The checker there scores text in your browser for free, and the rewrite page works with your own Gemini, Claude or OpenAI key.

## What it changes

**Before:**
> In today's fast-paced academic landscape, our new lab notebook template isn't just a form — it's a gateway to more reproducible science, fostering transparency and driving meaningful impact.

**After:**
> The new lab notebook template gives every experiment the same structure, so results are easier to reproduce.

**Before (email):**
> I hope this message finds you well! I wanted to reach out to touch base regarding the proposal, which was reviewed by our team last week. It's not just a budget request — it's a roadmap for sustainable growth. Please let me know if you have any questions!

**After:**
> Our team reviewed the proposal last week. It sets out the budget we're requesting and what it would cover.

The report under that rewrite, as the script printed it:

```
AI-habit score: 0.56 (medium) before, not scored (19 words, needs at least 30) after
Patterns before: em dash x1, reject-then-assert x1, chatbot residue x1, passive voice (check in context) x1
Patterns left after: none
Hard-rule patterns left: none
Rhythm check on the rewrite: passed
Words kept from the original: 11%
Hidden characters removed: none
Note: the text is short, so the script dampened the score and it is less reliable.
titus-humanizer is a humanizer skill. It isn't an AI detector.
```

**Before (story):**
> Elena stood at the window as the rain fell, mirroring the storm inside her. Her chest tightened, ice crawled down her spine, and the scent of wet earth and old memories filled her lungs. She realized, at last, that letting go was not the same as forgetting. It was a way of carrying him with her.

**After:**
> Elena stood at the window and watched the rain, afraid. She decided she could let him go without forgetting him.

None of the rewrites add facts. When a draft is vague and the details aren't available, the skill writes the plainest honest sentence. After the report, it asks two or three questions about details only you know, such as "How many students used the room last term?", and folds your answers into the next pass.

## How it works

The skill cleans the text, checks it at three levels, fixes what it finds and then measures the result.

1. Hidden-character cleanup. Text pasted from AI tools, PDFs and web pages often carries characters you can't see: zero-width spaces, byte-order marks, text-direction controls, odd spaces and look-alike letters such as a Cyrillic "а" inside an English word. They break search, spell-check and word counts. The skill removes them and leaves emoji, other alphabets, code, links and file paths as they are.
2. Six hard rules for patterns that never appear in the output. The punctuation rule bans em dashes, semicolons, en dashes or hyphens used as a break between clauses, dots and vertical bars used to separate items on one line, and arrows in prose, and it asks for the other marks where they fit: a real question, parentheses for an aside, a colon before a list. The other five cover "it's not X, it's Y" framing, command-style titles, slogans, hedges such as "illustrative" on real numbers, and chatbot lines such as "I hope this helps".
3. Judgment calls on wording, sorted into five categories: awkward, flowery, vague, unnecessary and illogical. Each category comes with a test, such as "would you say this out loud to a colleague?", and examples of wording that passes and wording that fails. The skill names who acted where passive voice hides it, and allows the passive where the genre expects it, as in a methods section or a lab report. It also cuts inflated significance ("a pivotal moment"), promotional tone, unnamed authorities ("experts say"), stock AI vocabulary such as "delve", "leverage" and "seamless", and formulaic habits such as stock openers, canned endings and reflexive lists of three.
4. Story-level patterns for narrative and reflective writing. AI-written stories tend to state their moral, show fear through a stack of body sensations, make the weather match the mood and tie up every thread. The skill cuts these, keeps the writer's real names and odd details, and suggests bigger structural changes without making them unless you ask.
5. An AI-habit score from 0 to 1, run on the original and on the rewrite. Most of the score comes from how densely the text uses the patterns above. Sentence rhythm, repeated sentence openings and word variety make up the rest, and resumes and slides skip the rhythm part. Scores of 0.60 and up count as high. The report also lists any hard-rule pattern left, checks the rewrite's sentence rhythm and gives the share of your words the rewrite kept. The skill takes a second pass only when a hard-rule pattern is left. When none is left but the score is still high, it says so and asks whether you want a second pass.

Each rewrite ends with a self-check against the original, so no fact, number, name or real qualification goes missing.

Date ranges such as "Jul 2020 – Jun 2021" and bullets at the start of a line pass the punctuation rules, so resumes come through intact.

Quoted text stays exactly as written. Text in quotation marks, block quotes and dialogue keeps its wording and punctuation, whoever wrote it. The skill rewrites only the text around a quote and mentions any problem inside one in its notes. The score skips quoted text too, so a quotation full of AI phrasing doesn't count against your rewrite. It also skips code, links, file paths and emoji, and the `score` command lists what it skipped in a line such as "Left as-is and not scored: 3 quotations and 1 link". The script counts a quotation only when it finds an opening mark after a space or the start of a line and a closing mark before a space or punctuation, in the same paragraph. So it still scores apostrophes, as in "don't" and "students'", and inch marks, as in "a 12" tablet". Quotes nested inside other quotes work too, as long as the levels alternate between double and single marks. When the text has quotations, code, file paths, links or emoji, the report adds a line such as "Left as-is: 3 quotations, 1 code snippet and 1 link". If the rewrite changed any of them, a "Changed in the rewrite" line says which, so you can restore them.

The script has two known limits, and both are rare in real writing. In both, part of a quotation may count toward the score, but the rewrite still leaves the whole quotation untouched.

- Three levels of quotes that reuse straight double quotes, as in "Ama said, 'Kofi said "fine" twice.'"
- A straight double quote used as an inch mark inside a quotation, as in "the 12" model is robust". The script reads 12" as the end of the quotation.

The skill aims at clear, specific writing. titus-humanizer is a humanizer skill. It isn't an AI detector. The score counts patterns. It doesn't measure quality, and a low score doesn't prove a person wrote the text. The cleanup removes invisible characters, but it does not remove file metadata. This skill does not target AI watermarks.

## Using it

Once it's installed, ask in plain words. The skill loads when the request fits.

| You ask | You get |
| --- | --- |
| "Humanize this:" followed by your text | A light edit that keeps your sentences where they already work, a short report (the scores before and after, the patterns left, a rhythm check, the share of your words kept and the hidden characters removed) and two or three questions about details that would make the text more specific |
| "Rewrite this fully" | A full rewrite in plain wording, with every fact kept. Use it for a draft a model wrote |
| "Rewrite this and tell me what you changed" | The rewrite, then a short list of what changed and why |
| "Does this sound like AI?" or "Review this" | The score, then a list of problems, each quoted with its location, category and a plainer version |
| "Give me feedback only" | Each problem quoted with its location, plus a question that helps you fix it yourself. No replacement wording |
| "Here's my revised draft" after a review | Old and new scores, plus which problems the revision fixed, which remain and which are new |
| "Keep it short and simple" or "Use small words" | Short sentences and everyday words, with every fact kept. It suits readability and may not suit formal writing. The style applies to that request. Say "keep it simple from now on" to keep it on until you ask for the usual style again |
| "Check word rarity" or "Run the rarity check" | The share of words outside the 5,000 most common English words, before and after, and the less common words the rewrite dropped, so the skill can put your own words back. A check on its own reports and changes nothing. It applies to that request. Say "run the rarity check every time" to keep it on |
| "Use less common words", "Boost the rare words" or "Use rare-word boost mode" | A pass over the whole text that swaps vague common words for exact, rarer synonyms when the rare-word share is under 8%, aiming for about 14% and stopping by 20%. It keeps the meaning and register, never uses AI vocabulary such as "delve" or "leverage" and lists each change so you can undo it. It applies to that request unless you ask to keep it on |
| "Paraphrase this" or "Use paraphrase mode" | The same content in new words and a new order, the way paraphrasing tools such as QuillBot work: clauses moved, sentences turned around, paired items swapped and synonyms that keep the meaning. Every fact, number, name and citation stays, and it never adds AI vocabulary such as "utilize" or "enhance". It applies to that request |
| "Make this exactly 500 characters", "Cut this to 1,000 words" or "Keep it to at most 2 pages" | An edit, full rewrite or paraphrase (whichever you ask for) that meets the length exactly or stays under the ceiling. Characters count with spaces unless you say "without spaces". For a Word, LaTeX or PDF file, pages are the document's real page count. For pasted text, pages are estimated at 500 words per page, or 250 if you say double-spaced. It never invents content to reach a longer target and asks you for details instead. It applies to that request unless you ask to keep it on |
| Any of these with a PDF, Word (.docx), Markdown or LaTeX file attached | The same result, given back as the same kind of file with its formatting, markup and LaTeX commands kept. A PDF comes back as a Word or Markdown file, since a PDF can't be edited in place. For a page limit on a PDF, the skill asks for the Word or LaTeX source |
| "Do a deeper rewrite of this story" | A rewrite that may also reorder or trim scenes, using only material already in the draft |

## Installation

The simplest way to install is to copy this repository's link, https://github.com/Dr-Titus100/titus-humanizer.git, into Claude, Claude Code, ChatGPT or Codex and ask it to help you install the skill. It will handle the installation for you, or walk you through any step it can't do itself. To install it yourself, follow the steps below.

Each release on the [Releases page](https://github.com/Dr-Titus100/titus-humanizer/releases) includes `titus-humanizer.zip`. The same zip works in claude.ai, the Claude desktop app and ChatGPT. Upload it as it is, without unzipping it.

### Claude (claude.ai and the desktop app)

1. In Settings, open Capabilities, and turn on Create and edit files ("Code execution and file creation" in older layout).
2. Open [Plugins > Skills](https://claude.ai/plugins), choose "Skills", click "Add" > "Upload plugin" and select `titus-humanizer.zip`.
3. Turn the skill on in your skills list.

Team and Enterprise owners may need to allow user-created skills first. Anthropic's guide is [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Claude Code

Add this repository as a plugin marketplace and install the plugin:

```
/plugin marketplace add Dr-Titus100/titus-humanizer
/plugin install titus-humanizer@titus-humanizer
```

You can also copy the skill folder in by hand:

```
git clone https://github.com/Dr-Titus100/titus-humanizer.git
cp -r titus-humanizer/skills/titus-humanizer ~/.claude/skills/
```

### Codex

Add this repository as a plugin marketplace and install the plugin:

```
codex plugin marketplace add Dr-Titus100/titus-humanizer
codex plugin add titus-humanizer@titus-humanizer
```

The second command installs the plugin. To install it from a menu instead, after the first command:

1. Run `codex` in your terminal to start a Codex session.
2. Type `/plugins` in that session to open the plugin browser, which lists plugins by marketplace.
3. Find Titus Humanizer in the list, under its own marketplace of the same name, and install it.

To update it later, run `codex plugin marketplace upgrade titus-humanizer`. OpenAI's guide is [Package your plugin](https://developers.openai.com/plugins/build/plugins).

To copy the skill folder in by hand instead, put it in `~/.agents/skills` in your home folder, or in `.agents/skills` inside a project:

```
git clone https://github.com/Dr-Titus100/titus-humanizer.git
mkdir -p ~/.agents/skills
cp -r titus-humanizer/skills/titus-humanizer ~/.agents/skills/
```

### ChatGPT

ChatGPT has two ways in. If neither is open to your plan, use the Custom GPT below.

- **Upload the skill.** In the sidebar, select Plugins, open the Skills tab, select Add, then select "Upload from your computer" and choose `titus-humanizer.zip`. OpenAI lists skills for Business, Enterprise, Healthcare and Edu workspaces, and a workspace admin may need to turn them on. OpenAI's guide is [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
- **Install the plugin in the desktop app.** In Work mode, open the Plugins Directory, select Add, then Add Marketplace, and enter `Dr-Titus100/titus-humanizer`. Titus Humanizer then appears under its own source, ready to install. If you already ran the Codex command above, the source is there already. Restart the app if it doesn't appear.

The plugin isn't in OpenAI's public Plugins Directory, so ChatGPT on the web can't install it from a search.

### A Custom GPT, or any other chat assistant

If your plan doesn't support skills, build a Custom GPT:

1. Paste the contents of [chatgpt/gpt-instructions.md](chatgpt/gpt-instructions.md) into the Instructions field. It fits within the 8,000-character limit.
2. Upload [SKILL.md](skills/titus-humanizer/SKILL.md), [titus_tools.py](skills/titus-humanizer/scripts/titus_tools.py) and [common_words.txt](skills/titus-humanizer/scripts/common_words.txt) as Knowledge files. The last one is the word list for the rarity check.
3. Turn on Code Interpreter under Capabilities, so the GPT can run the cleanup and the score.

For Gemini, Copilot or another assistant, paste the contents of `SKILL.md` at the start of a chat or into the assistant's custom instructions. Without a way to run Python, the assistant applies the rules by hand and reports the score as not available.

## Repository layout

```
titus-humanizer/
├── skills/titus-humanizer/
│   ├── SKILL.md                      the rules and workflow
│   ├── scripts/titus_tools.py        hidden-character cleanup, the AI-habit score, the rarity check and the length check
│   └── scripts/common_words.txt      the 5,000 most common English words, for the rarity check
├── .claude-plugin/                   Claude Code plugin and marketplace files
├── plugin.json                       ChatGPT and Codex plugin file
├── .agents/plugins/marketplace.json  ChatGPT and Codex marketplace file
├── chatgpt/gpt-instructions.md       short instructions for a Custom GPT
├── tests/                            checks for the script, with resume and prose examples
├── .github/workflows/tests.yml       runs the tests on every push and pull request
├── .github/workflows/release.yml     builds titus-humanizer.zip for each release
├── CHANGELOG.md
└── LICENSE
```

The skill folder holds everything the skill needs. The plugin files point to it and the release workflow zips it, so a change to the rules or the script happens in that folder only. The script uses only the Python standard library. The release zip leaves out `tests/`.

## Sources

The rules draw on three sources.

- Professional writing standards for editing AI-generated text: a five-category taxonomy of weak wording (awkward, flowery, vague, unnecessary and illogical) and a set of AI-isms that always count as problems. All of the skill's examples are original.
- Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), which WikiProject AI Cleanup maintains. The skill paraphrases its patterns and copies no text from it.
- Russell, Rajendhran, Pham, Iyyer and Wieting, [StoryScope: Investigating idiosyncrasies in AI fiction](https://arxiv.org/abs/2604.03136) (COLM 2026). The study compared 10,272 human-written stories with stories that five models wrote from the same prompts, and it supplies the story-level patterns and the percentages quoted in Part 6 of the skill.

The word list for the rarity check, `scripts/common_words.txt`, comes from [wordfreq](https://github.com/rspeer/wordfreq) by Robyn Speer. It is shared under the [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/) license, and it is the only file in this repository under that license. wordfreq's sources include Google Books Ngrams, Wikipedia, OpenSubtitles and the SUBTLEX word lists by Marc Brysbaert and colleagues. The file's header lists them in full.

## Contributing

Issues and pull requests are welcome. Make every change on the `dev` branch, and open pull requests against `dev`. Changes go to `main` only after the tests pass on `dev`. A useful report includes a before-and-after pair: a draft, the skill's output, and what you expected instead. A new rule fits best when it comes with an example of the pattern and its plainer version.

If you change `scripts/titus_tools.py`, run the tests first:

```
python3 -m unittest discover -s tests
```

When a change moves a score or a pattern count, the tests print a diff of the old and new output, and `python3 tests/update_expected.py` saves the new output for your pull request. A bug report that names a fixture and a line, such as `tests/fixtures/resume/ai_resume.txt` line 15, is the quickest to fix. [tests/README.md](tests/README.md) explains the examples and how to add one.

## License

[MIT](LICENSE), © 2026 Titus Nyarko Nde. The word list in `skills/titus-humanizer/scripts/common_words.txt` is the exception. It keeps its Creative Commons Attribution-ShareAlike 4.0 license (see Sources).
