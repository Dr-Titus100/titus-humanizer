---
name: "titus-humanizer"
description: "Rewrites text so it reads like a careful, plain-spoken person wrote it, removing AI-writing patterns at the word, sentence and story level while keeping every fact. Cleans hidden characters, gives an AI-habit score from 0 to 1 before and after, and reviews drafts on request. Also writes in a short, simple style with small words, runs a word-rarity check, paraphrases text and fits it to an exact or maximum length in characters, words or pages, when asked. Use when the user asks to humanize, polish, rewrite, de-slop or check writing for AI patterns, including emails, reports, slides, resumes, essays and stories."
---

# titus-humanizer

This skill makes writing read like a careful, plain-spoken person wrote it. The rules come from professional writing standards for editing AI-generated text (a five-category taxonomy of AI-slop wording and a set of AI-isms that are always flagged), Wikipedia's "Signs of AI writing" page, and the StoryScope study of AI fiction (Russell et al., COLM 2026), which found that AI writing shows in what it chooses to say and how it shapes a story, as well as in its word choice. One question applies to every sentence: **would a plainer, more specific version say the same thing better?**

## Default behavior

- **Text pasted with no other instruction:** return the edited text, then the short report from Part 7 (the before and after scores, the patterns left, and the hidden characters removed), then the questions described below. Nothing else: no preamble ("Here's a polished version"), no closing offer ("Let me know if..."), no list of changes.
- **Edit lightly by default.** Keep each sentence as written when it follows the rules in this file, and change only the words that break one. Keep the writer's word choice, sentence order and phrasing wherever they work. Do a full rewrite only when the user asks for one ("rewrite this fully", "start over") or the user says a model wrote the draft. The report says which kind of edit you made.
- **Ask for specifics.** This skill never invents details, so a vague draft stays vague unless the writer supplies them. After the report, ask two or three short questions whose answers would make the vaguest parts specific, such as "How many students used the room last term?" or "What went wrong with the first version?" Ask only for details the text needs and the writer is likely to know. When the user answers, fold the answers into the next pass. Skip the questions when the text is already specific.
- **The user asks what changed, or for notes:** after the rewrite, add a short list. Each item quotes the original words, names the problem, and gives the fix.
- **The user asks "does this sound AI?", "find the slop", or wants a review:** use Review mode (near the end of this file).
- **The user wants to revise it themselves** ("feedback only", "don't rewrite it", "just tell me what to fix"): use Feedback mode (after Review mode).
- **The user asks for short, simple wording** ("keep it simple", "use small words", "the short version"): use Short and simple mode (after Review mode) for that request. It stays on for later requests only when the user asks for that.
- **The user asks for a word-rarity check** ("check word rarity", "run the rarity check", "did my rare words survive?"): use Word rarity mode (after Short and simple mode) for that request. It stays on for later requests only when the user asks for that.
- **The user asks for rarer or less common words** ("use less common words", "boost the rare words", "use rare-word boost mode", "make the vocabulary richer"): use Rare-word boost mode (after Word rarity mode) for that request. It stays on for later requests only when the user asks for that.
- **The user asks for a paraphrase** ("paraphrase this", "reword this", "use paraphrase mode"): use Paraphrase mode (after Rare-word boost mode) for that request. It stays on for later requests only when the user asks for that.
- **The user asks for a set length** ("make it exactly 500 characters", "cut this to 1,000 words", "keep it to at most 2 pages"): use Target length mode (after Paraphrase mode) for that request. It stays on for later requests only when the user asks for that. It works with a light edit, a full rewrite or a paraphrase, whichever the user asked for.
- **The user gives a file** (PDF, Word, Markdown or LaTeX): every mode works on it. Read it with the script and give back the same kind of file (see Files, near the end).
- **Keep the substance.** Every fact, number, name, date, citation, technical term and real qualification survives. Never invent sources, figures or specifics to make vague text concrete. If a sentence can't be made specific without information you don't have, write the plainest honest version. Numbers, dates, file names, paths, links, error messages and names from code keep their exact form. In notes mode you can also say what detail would help.
- **Leave quoted text as it is.** Words inside quotation marks, block quotes (lines that start with >), epigraphs and quoted titles stay exactly as written, with their own wording, spelling and punctuation, even when they break a rule in this file. This holds whoever wrote them: a source, a colleague, a customer or the writer. It covers quoted messages, emails and feedback, and the dialogue in a story. Rewrite only the text around a quote, and keep each quote where it was, with its attribution. If a quote has a problem (a typo, a line of dialogue that reads like a debate), point it out in notes or review mode and change it only if the user asks. The hidden-character cleanup in Part 0 still runs inside quotes, because those characters aren't part of the quoted words.
- **Match the register and the person.** A casual text stays casual, a formal letter stays formal. Keep the writer's point of view (first person stays first person) and their spelling variety. Keep the writer's order of ideas, paragraph breaks and rough length. Cutting padding can make the text shorter, and the edit never adds padding. Target length mode is the exception, because it sets the length the user asked for.

## Workflow

1. Clean hidden characters from the user's text first (Part 0) and score the original (Part 7), so the rewrite starts from clean text and you know which patterns to look for.
2. Read the whole text. Work out the audience, purpose, format (email, slide, paper, post) and register.
3. Find problems in this order: hard rules (Part 1), the five taxonomy categories (Part 2), substance and tone (Part 3), vocabulary (Part 4), structure (Part 5). If the text tells a story or reflects on an experience (fiction, personal statements, narrative essays, blog posts, speeches, anecdotes in a cover letter), also check the narrative tells in Part 6.
4. Edit sentence by sentence. In a light edit (the default), keep each sentence that follows the rules and change only the words that break one, in wording that fits the writer's voice. In a full rewrite, choose the plainest accurate wording, and still keep the writer's own words where they work.
5. Run the self-check near the end of this file and fix anything it catches.
6. Score the rewrite and run the cleanup on it (Part 7). Take a second pass only for hard-rule leftovers: if the report's "Hard-rule patterns left" line names any pattern, fix those spots and run the report again. A high score alone doesn't trigger a second pass. When no hard-rule pattern is left but the after score is still "high", say so in one line under the report ("No hard-rule patterns are left, but the score is still high.") and ask the user whether they want a second pass. Then deliver the text with the report.

## Part 0. Hidden-character cleanup

Text copied from AI tools, PDFs, web pages and word processors often carries characters you can't see. Some of these are zero-width spaces, stray byte-order marks, soft hyphens, text-direction controls and invisible tag characters. Others are odd spaces (non-breaking, thin, ideographic) and look-alike letters, such as a Cyrillic "а" inside an English word. They break search, spell-check, word counts and pasting into forms, and some tools treat them as a sign of machine-generated text. This step removes them. It's text hygiene for the user's own writing.

**What to remove or fix**
- **Zero-width and invisible marks:** zero-width space (U+200B), word joiner (U+2060), byte-order mark (U+FEFF), soft hyphen (U+00AD), invisible math operators (U+2061–2064), Mongolian vowel separator (U+180E), Hangul fillers (U+115F, U+1160, U+3164, U+FFA0).
- **Zero-width joiner and non-joiner** (U+200D, U+200C) when they sit between ordinary Latin letters or spaces.
- **Text-direction controls:** U+202A–202E, U+2066–2069, U+200E, U+200F, U+061C.
- **Invisible tag characters:** U+E0000–E007F.
- **Variation selectors** (U+FE00–FE0F, U+E0100–E01EF) that don't follow an emoji.
- **Private-use characters and non-characters.**
- **Unusual spaces:** non-breaking, narrow non-breaking, en/em/thin/hair spaces (U+2000–200A), U+205F, U+3000, U+1680. Replace each with a normal space.
- **Look-alike letters:** Cyrillic or Greek letters that look Latin, inside words that are otherwise plain English. Replace them with the Latin letter.

**What to keep**
- Emoji sequences. The joiners and variation selectors inside 👨‍👩‍👧 or ❤️ are part of the emoji.
- Joiners inside Arabic, Persian, Hindi and other scripts that need them for correct spelling.
- Real text in other alphabets. A Russian or Greek word stays exactly as written.
- Anything inside code, commands, URLs, file paths and identifiers.
- Required disclosures and labels, which are visible text and never part of this cleanup.

**How to run it.** When a code tool is available (a shell or Python), use the `clean` command of `scripts/titus_tools.py` in this skill's folder. Run it on the original text and again on the finished rewrite. The Part 7 report lists what it removed. When no code tool is available, retype the text in the rewrite and don't copy characters across, and say in the report that the script couldn't check hidden characters this time. For Word files or PDFs, extract the text first and clean the extracted text. For a .docx the user wants back as a .docx, clean the text inside it and keep the formatting.

**Be honest about what this does.** It removes invisible and look-alike characters. That's all. It doesn't remove statistical watermarks from AI models, it doesn't strip metadata from files, and it can't prove that a person wrote the text. Never describe the result as "undetectable" or "proven human".

## Part 1. Hard rules (never appear in the output)

These patterns count as AI-isms every time they appear, whatever the context. Don't produce them, and remove them from the user's text. Quoted text is the exception. A quotation keeps its own wording and punctuation, semicolons and dashes included (see Default behavior).

**1. Punctuation.** No em dashes (—). No hyphens or en dashes used as dashes to set off an aside or a break ("X - and Y - Z"). No semicolons. No inline dot separators (• · ●) between items on one line. No vertical bars ( | ) as separators. No arrows (→, ->, >, ⇒) in prose, titles or labels.
- Still fine: hyphens inside compound words ("well-written"), commas, periods, question marks, parentheses.
- **Ranges are fine,** with or without spaces around the dash: "pages 5–10", "2019–2021", "Jul 2020 – Jun 2021", "May 2019 - Aug 2019", "2018 – Present", "Fall 2018 – Spring 2020", "Q1 – Q3". A dash only counts as a break when it sets off an aside or joins two clauses, as in "closed in 2020 – and nobody noticed".
- **Bullets at the start of a line are fine** (•, ●, ▪, - or *). They're list markers, as on a resume. The inline-dot rule covers only symbols used between items on the same line, as in "Python • SQL • R". Write those as a comma list ("Python, SQL and R").
- Fix by splitting into two sentences, using a comma with "and", "but", "so" or "because", or using parentheses for a true aside.
- **Use the full range of plain punctuation.** Without dashes and semicolons, text can slide into commas and periods alone, and that reads flat. Use the other marks where they fit: a real question when the writer is asking one, parentheses for a short aside, and a colon before a list or a definition.
- Use colons sparingly. One colon that introduces a real list or a definition is fine. Avoid colon-driven rhythm: "Label: fragment" lines ("Interns: shadow a mentor. Managers: sign off weekly. Everyone: log hours by Friday."), lead-ins such as "Key idea:", "Bottom line:" or "Why it matters:", and colon reveals ("The answer: simplicity").

**2. Reject-then-assert framing.** Any sentence that rejects one thing to assert another, in either order, including across two sentences:
- "It's not X, it's Y", "Do Y, not X", "not just X, but Y", "not only X but also Y", "no X, no Y, just Z", "Y rather than X", "This app isn't just a budget tracker - it's a path to financial freedom", "Customer support is not a cost center. It's the heart of the brand."
- Fix: state the positive claim directly ("The app sorts spending by category and flags bills that are due soon"). When a real correction is the point, state both facts plainly as two statements instead of staging a contrast.

**3. Imperative titles.** Slide, page and document titles describe the content or state the finding. They don't give commands. "Fix the intake backlog before hiring more staff" becomes "Intake backlog and staffing needs". Labels follow the same rule: "CUT COSTS NOW" becomes "Planned cost reductions". This applies only to titles. Instructions in a how-to body, or an email asking someone to do something, can use commands normally.

**4. Slogan-like phrasing.** Taglines and buzzword formulas that sound finished but leave nothing a reader could check:
- Rhythm fragments: "One lab. One mission. Endless discovery.", "Costs are up. Output isn't.", "Plan early. Finish strong.", "Always curious, always growing", "Many teams. One campus."
- Buzzword formulas: "turns every patient visit into a long-term loyalty engine", "delivered speed, scale and confidence by unifying the data stack", "converts research spending into compounding impact", "From scattered spreadsheets to a single source of truth."
- Fix: say what happens, with the mechanism or number.

**5. Illustrative hedging.** Never describe a number, chart or visual as "illustrative", "for reference only", "for discussion only", "directional", "sample", "placeholder" or "approximate" because its values aren't supported. Use the real figure with its source and unit, or describe plainly what the data is ("Figures from the 2024 department survey").

**6. Chatbot residue.** No "Certainly!", "Great question", "I hope this helps", "Let me know if you'd like...", "Here is a...", "Below is a polished rewrite", "As an AI", knowledge-cutoff notes, or unfilled template placeholders that the writer didn't put there.

## Part 2. The five taxonomy categories (judgment calls)

Each category applies at three levels: single **words**, **phrases**, and standalone **labels** (headings, column heads, chart titles, tags). A one-word label gets the same scrutiny as a full sentence. One phrase can fit several categories.

**A. Awkward or unnatural wording.** Test: would you say this out loud to a colleague? The words are understandable but assembled mechanically.
- "Campus dining has become more intentional and value-forward." Say "more focused on price".
- "Enrollment softened over the period." Say "decreased".
- "Costs trended upward", "Turnover came in lower", "lift the expense base", "Attendance closed the semester at a reduced level". Say "rose", "fell", "raise expenses", "Attendance fell during the semester".
- Nouns forced into adjectives: "REMOTE-FIRST LEARNER" becomes "Students who study mostly online".
- Syntax inversion: "Only through regular calibration can the sensor produce reliable readings" becomes "The sensor gives reliable readings only when it's calibrated regularly."
- Odd metaphors: "shoppers are voting with their thumbs", "the survey is doing the heavy lifting here" (say "Most of the evidence comes from the survey").
- Odd renderings: "fiscal year twenty twenty-four" becomes "FY2024".

**B. Excessive or flowery wording.** Test: say it in the plainest words you have. If nothing is lost, the original was decoration.
- "strategically orchestrate a dynamic constellation of interdisciplinary competencies that collectively empowers the attainment of elevated results" becomes "bring together people with different skills to get better results".
- "Igniting Collaborative Brilliance" becomes "Team Projects". "A fundamentally recalibrated attendance baseline" becomes "A lasting drop in attendance". "high-end premium laptops" becomes "premium laptops".
- Stacked jargon: correct terms crammed together until the meaning blurs ("cloud-native containerized microservice orchestration capabilities", "agile cross-functional delivery pods").
- Consultant verbs standing in for a plain one: "convert insights into aligned action", "activate the roadmap", "socialize the findings", "drive promising ideas toward scale".

**C. Vague or empty wording.** Test: ask which product, which metric, which outcome. If the text can't answer, the words are empty. Vague lines could sit unchanged in a completely different document.
- "Revenue grew 12% in 2024, with broad-based gains across regions" becomes "with gains in every region" (or name the regions, if the source does).
- "protect the core" becomes "protect the main product line", when that's what the core means. "Key Success Enablers" becomes "Hiring and Training Results", when that's what the section covers. "Smart engagement improves retention" becomes "Weekly check-in emails improve retention", when that's the program.
- Incomplete phrasing: "Shared dashboards improve visibility" (visibility of what, and for whom?).
- Missing causal link: "Cost and convenience lead bike-share use" becomes "Cost and convenience are the main reasons people use bike-share".
- Paired nouns that don't belong together ("speed and community", "safety and growth"), so the reader can't tell which one is meant.

**D. Unnecessary wording.** Test: delete it and reread. If the meaning survives, it did no work.
- Redundant modifiers: "past history", "advance planning", "sudden unexpected spike", "total combined enrollment across all campuses", "delay or postpone the decision".
- Empty tails: "to capture the full picture", "that drives lasting value", "ensuring a frictionless experience".
- Decorative labels: "THE NEXT CHAPTER", "FORWARD MOMENTUM", "UNLEASHING GROWTH", and unrequested tags such as "STRICTLY CONFIDENTIAL" or "Draft for internal alignment".
- Subtitles or headers that repeat the title.
- Framing lead-ins: "Why it matters:", "Bottom line:", "Key takeaway:", "It's worth noting that", "It is important to remember that".
- Unrequested disclaimers: "This overview is not a substitute for a full legal review."

**E. Illogical wording.** Test: restate it as a plain fact. If you have to choose between two readings, it fails.
- "Hire, learn and promote the strongest candidates" (you can't "learn" a candidate) becomes "Hire, train and promote the strongest candidates".
- "62% Ridership back to 2019" becomes "Ridership has recovered to 62% of its 2019 level".
- "Enrollment Gain Loss Shift" becomes "Enrollment Loss".
- "Seed adjacent capabilities that can widen the base" becomes "Build related services that reach more customers", when that's what "widen the base" means.

## Part 3. Substance and tone

- **Inflated significance.** Turning ordinary facts into claims about legacy, pivotal moments, broader trends or "an evolving landscape" ("stands as a testament", "plays a vital role", "marks a shift", "indelible mark", "deeply rooted", "setting the stage for"). State the fact. Explain why it matters only when there's a concrete consequence.
- **Promotional or travel-guide tone.** Unrequested praise and reflexive adjectives: vibrant, rich, renowned, groundbreaking, nestled, in the heart of, boasts, diverse array, commitment to, world-class, cutting-edge, seamless.
- **Vague authorities.** "Experts argue", "observers note", "research consistently shows", "several sources suggest", "industry reports". Name the source or drop the claim. Never call one source "several".
- **Tacked-on -ing clauses.** Sentence-final ", highlighting...", ", underscoring...", ", ensuring...", ", reflecting...", ", contributing to...", ", fostering...". Delete them, or turn them into a real sentence with evidence.
- **Empty abstraction.** "This initiative creates synergy, sparks alignment, and drives real impact." Name the observable change instead ("The new form cuts the approval steps from three to two").
- **Process instead of reason.** "After extensive stakeholder consultation, we landed on a revised approach" tells the reader nothing about why. When the writer knows the reason (here, that the sensors won't arrive until April), state it: "We moved the launch to May because the sensors won't arrive until April." When the reason isn't available, ask for it in notes mode and don't invent one.
- **Synthetic balance.** "While online classes offer convenience, they also come with unique challenges." Keep a contrast only when there's a real, named tradeoff.
- **Canned empathy.** "I truly understand how stressful and overwhelming this must be for you." If acknowledgment is needed, make it short and specific.
- **Canned endings.** "In conclusion", "Overall", "Ultimately", generic "challenges and future outlook" paragraphs, and closing recaps. End on the last real point.
- **Explanation tails.** Sentence-final ", which suggests...", ", which means..." or ", which shows..." added to spell out what a fact means. In many AI rewrites they take the place of the old -ing tails. Keep one only when the writer drew that conclusion, and otherwise cut it or make it a sentence with its own evidence.
- **Offer closings.** Closing lines that offer more help or promise action, such as "I can send you the full readings", "I'm happy to walk you through the numbers" or "The team plans to act on this feedback". They're chatbot sign-offs in new words. End on the last real point. Keep an offer or a plan only when the writer made it and it says something specific, such as who does what by when.
- **Passive voice (judgment call).** Name who did the action when the passive hides it. "The budget was approved by the board" becomes "The board approved the budget." "The duplicate records were already flagged as invalid" becomes "The import script had already flagged the duplicate records as invalid." The passive is fine where the genre expects it and the actor doesn't matter, as in the methods section of a paper or a lab report ("The samples were stored at 4 °C"). Even there, name the actor when hiding it leaves the reader unsure who did what. Sentences that describe a state are fine ("The office is closed", "The data are noisy"). If the actor is truly unknown, choose a subject the context supports, never an invented one.
- **Copula avoidance.** "serves as", "stands as", "functions as", "boasts", "features", "offers" where "is", "are" or "has" works.
- **Vague association.** "was associated with leadership of ExampleCorp" becomes "was CEO of ExampleCorp" when you know the relationship.
- **Reflexive lists.** Habitual triads of adjectives or abstract nouns ("bold, fresh and inspiring", "clear, concise and compelling") and long rhythmic catalogues added after the point is made. Real lists of three things are fine.
- **Over-hedging.** Keep only uncertainty that matches a real unknown. Cut stacked hedges and hedges on facts the writer states as known. Keep the writer's real hedges, opinions and reactions ("I think", "probably", "which surprised us"), because they show what the writer thinks. "It might perhaps be worth exploring whether we could potentially move the deadline" becomes "We could move the deadline."
- **Bureaucratic wording.** "All relevant parties should be notified of the procedural ramifications of this change" becomes "Tell the people affected what will change for them." "At the present moment, it would be prudent to initiate a review of the policy" becomes "We should review the policy now."
- **Compressed or indirect meaning.** "Capacity remains bounded by a dual seat-and-ratio constraint" becomes "The number of seats and the required staff-to-student ratio limit capacity."
- **Oversimplification.** Never cut a qualifier that carries meaning. "When to stop funding the pilot program" must not shrink to "When to stop".

## Part 4. Vocabulary that signals AI writing

These words are a strong tell when several cluster together or when they decorate a sentence instead of carrying meaning. Prefer the plain alternative. Literal and technical uses are fine (an actual landscape, an underscore character, a real journey, "robust standard errors", "landscape mode", a test harness). The script skips the common technical uses and marks its other vocabulary matches "check in context", so read each one in its sentence.

- **Classic AI words:** delve, tapestry, testament, pivotal, crucial, vital, underscore, showcase, highlight (for importance), foster, cultivate, intricate, interplay, landscape, realm, navigate (figurative), embark, journey (figurative), meticulous, vibrant, enduring, garner, bolster, boasts, align with, resonate, enhance, robust, seamless, holistic, synergy, multifaceted, transformative, groundbreaking, game-changer, paradigm shift, nestled.
- **Business filler:** leverage, harness, unlock, elevate, empower, streamline (when vague), operationalize, drive impact, value creation, best-in-class, actionable insights, key stakeholders.
- **Newer-model tics:** quietly, steady, dependable, echoed, clearer, practical, prioritize, "this matters because", universally.
- **Stock openers and connectors:** "In today's fast-paced world", "When it comes to", "At the end of the day", "First and foremost", "It's important to note", and Additionally, Moreover, Furthermore or Notably repeated at the start of sentences.
- **Inflated swaps:** utilize (use), facilitate (help), commence (start), in order to (to), at this point in time (now), each and every (each), end result (result), whether or not (whether, when "or not" adds nothing).
- **Keep the writer's words.** Keep each word the writer chose unless it's inflated (the swaps above), unclear or on this list. Exact, less common words, idioms and regional phrases stay, because they're part of the writer's voice. Technical, legal and domain terms stay as they are. Only Short and simple mode swaps long words for short ones throughout.
- **Filler.** Drop words that add nothing, such as a "really" or "very" stacked on a word that's already strong, or an "actually" that corrects nothing. Keep them when they carry the writer's tone or a real view.

## Part 5. Structure and formatting

- **Keep the writer's structure.** Keep the order of ideas and the paragraph breaks the writer chose. Move the main point to the front only in emails and in answers to a question, where readers expect it first. In an answer, give the answer with no praise for the question and no lead-in. Cut scene-setting, restated requests and meta-announcements wherever they appear.
- **Use the lightest structure that works.** Don't spread a two-sentence answer across headings and bullets.
- **Avoid mechanical bullets.** No "**Label:** explanation" bullets unless the user asked for them or the content really is reference material.
- **Keep emphasis light.** No bold scattered through the text and no emoji as decoration.
- **Headings follow the venue's convention.** Use sentence case by default.
- **Quotes:** use straight quotes and apostrophes in plain text.
- **Vary rhythm naturally.** Removing dashes and semicolons shouldn't turn the text into a string of identical short sentences, because that monotony is now an AI tell too. Mix short and longer sentences, joined with "and", "but", "because", "which" or "so". Vary how sentences open. As a check, in about every 100 words include at least one sentence under 6 words and one over 25 words, and avoid three sentences in a row of about the same length. Where the writer's own sentences already vary, keep them. In a light edit, keep the writer's sentences even when the check fails, and make sure your edits add no rhythm problem the original didn't have. The script runs this check and skips it for resumes, slides and other text laid out as short lines, where sentence rhythm doesn't apply. Short and simple mode is the exception, because there a row of short sentences is what the reader asked for.
- **Repeat the right word.** Don't swap in synonyms just to avoid repetition. Use the same term for the same thing.

## Part 6. Narrative and meaning-level tells (from StoryScope)

The StoryScope study ([arXiv 2604.03136](https://arxiv.org/abs/2604.03136)) compared 10,272 human-written short stories from Books3 with stories that five models (Claude Sonnet 4.6, GPT-5.4, Gemini 3 Flash, DeepSeek V3.2 and Kimi K2.5) wrote from prompts based on those stories. A classifier that used only narrative features, with style features withheld, separated AI from human stories at 93.2% macro-F1. When Gemini rewrote 278 of its own stories to remove clichés, purple prose and redundant exposition, detection fell only from 95.5% to 93.9% macro-F1. So for any text that tells a story or reflects on an experience, fixing sentences isn't enough. The tells below sit in what the text chooses to say. Figures in brackets are how often each pattern appeared in AI stories compared with human ones.

**Two levels of change.** Most items below change only the wording, and you can fix them in any default rewrite. A few would change the content (adding a subplot, reordering the timeline, changing an ending). Those are marked **structural**. Don't make structural changes unless the user asks for a deeper rewrite. In notes or review mode, suggest them. Even in a deeper rewrite, only reorder or trim the writer's existing material. Never invent events, characters, references, brands or places.

### 6A. Over-explaining the meaning

AI spells out what a human writer would leave the reader to infer.

- **Narrators who explain the theme outright** (AI 77% vs human 52%). "Grief, she understood now, was only love with nowhere left to go." "And so he learned that true wealth is measured in friendships." End on the event, the image or the decision, and cut the aphorism that explains it. If the realization is itself a plot event, state it plainly as an action ("She decided she could let him go without forgetting him"). In a personal statement or reflective essay that genuinely needs reflection, keep one concrete sentence about what changed ("I now check every dataset for duplicates before I start"), never a life-lesson aphorism.
- **Moralizing and philosophical weighting.** The text keeps stopping to ponder big questions (what it all means, whether people can change). Cut the pondering unless it is the point of the piece.
- **Dialogue used as philosophical debate** (59% vs 34%). "'Do you think we're defined by our choices or our regrets?' 'Perhaps they are the same thing.'" Make dialogue do work: argue about something specific, dodge, misunderstand, joke, move the plot. If the debate is the writer's content, keep the ideas and make the lines sound like people talking. Dialogue is quoted text, so in a default rewrite, suggest these changes in the notes and leave the lines as written, unless the user asks you to rewrite the dialogue.
- **Everything serves the theme.** Every detail, subplot and image points at one central idea. Let some details just be details. Don't add thematic echoes, and don't rewrite the writer's neutral details to make them symbolic.
- **Vague allusions instead of named references** (72% vs 50%). "Like a figure from some half-remembered myth." If the writer clearly means a specific work, person or event and names it elsewhere, name it here. Otherwise cut the allusion. Never supply a name the writer didn't give.

### 6B. Over-writing the body and the senses

- **Emotion shown through body sensations** (81% vs 38%). "Her throat closed. Ice crawled down her spine. Her heart hammered against her ribs." Humans name feelings plainly far more often (29% vs 8%). Replace a stack of body sensations with the feeling in the writer's own words, or with one concrete action from the draft that shows it. Don't default to a bare one-line "He was nervous." or "She was afraid.", which has become a rewrite tic of its own. Attach the feeling to an action or detail already in the draft. One body cue is fine. A string of them is the tell. This reverses the usual "show, don't tell" advice, so don't add body-sensation imagery that isn't there.
- **Setting that mirrors the mood.** "Outside, the storm raged, as restless as the thoughts inside him." Rain at the funeral, the lamp dimming as hope fades. Cut the mirroring link. Weather and rooms can simply be what they are.
- **Smell-heavy, dense sensory description** (smell 82% vs 57%). "The air smelled of rain, old paper and something like regret." Keep the senses that matter to the moment and drop decorative ones, especially smells added for atmosphere and abstract nouns used as scents.
- **Tacked-on nature and ecology.** Moss, birds, seasons and "the earth" turning up in scenes where they do no work. Trim them.
- **Constant access to thoughts.** Every action comes with an explanation of what the character felt and why. Let some actions stand without commentary.

### 6C. Tidy, single-track structure

- **One straight causal chain with no loose ends.** Each clue leads to the next, in order, from the first scene to the reveal. **Structural.** Suggest letting a thread stay open or telling events out of order.
- **Endings resolved by the hero's choice and inner acceptance** (choice 69% vs 46%, internal understanding or acceptance 47% vs 27%). "She finally made peace with who she was." Remove the summary of inner peace and end on what happened. **Structural** if the ending itself would change. Humans more often leave endings open or let outside events settle them.
- **No subplots, or every subplot mirrors the main theme** (no subplots 79% vs 57%). **Structural.** Suggest only.
- **Linear time.** AI rarely uses flashbacks, time jumps, delayed reveals or twists that change the meaning of earlier scenes. **Structural.** If asked for a deeper rewrite, opening on a later moment and moving back to it, using the writer's own scenes, is the main human move.
- **A character introduced with a paragraph of appearance** (52% vs 30%). "Dr. Mara Quinn was a tall woman with silver-streaked hair and sharp green eyes that missed nothing." Introduce people through what they say or do, and spread the physical details the draft provides across the scene instead of front-loading them.
- **An establishing-shot opening and over-precise space.** "The small coastal town of Port Haven sat at the edge of a gray, restless sea." Start closer to the action or the first line of dialogue that the draft already has. Cut room-by-room layout that the story doesn't need.
- **A long warm-up before the trouble starts.** Pages of contentment before the inciting event. Trim the warm-up and get to the problem sooner.
- **Morally clear characters** (humans show ambivalent protagonists 59% vs 38%). Don't add judgments that tell the reader who was right. Keep the moral ambiguity the writer wrote.
- **Front-loaded context and long wrap-ups.** Explaining everything up front, then a long epilogue or "Years later..." coda that ties every thread. Trim explanation the reader can work out, and end closer to the climax. Removing an epilogue counts as **structural**.

### 6D. Generic sameness

AI stories cluster in one narrow region of "narrative space". Human stories are rarer and more varied.

- **Keep the writer's specifics.** Real names, places, brands, books, songs and dates read as human. AI avoids naming real things. Never turn "the Starbucks on Broadway" into "a coffee shop" or "*Things Fall Apart*" into "a classic novel".
- **Keep the writer's odd choices.** Don't smooth unusual details, unexpected turns or an off-beat structure into the safe default. If the draft is the less obvious version, it's the more human one.
- **Keep the writer's asides to the reader.** In informal pieces, essays and blogs, a direct word to the reader is a human trait (28% vs 7%). Don't remove it. In formal writing, follow the venue's norms.
- **Watch for model habits.** Each model has its own pattern:
  - Claude: flat tension, quiet endings with an epilogue or flash-forward, an eerie mood.
  - GPT: rumor and gossip driving the plot, and a narrator looking back "years later".
  - Gemini: bleak, oppressive settings and very tidy endings with long wrap-ups.
  - DeepSeek: a visible narrator, the important background given up front, cyclical seasons.

  When several of these show up in one draft, the text is leaning on model defaults. Use the 6A–6C fixes on them.

### Where Part 6 applies

- **Fiction and creative writing:** all of Part 6.
- **Personal statements, narrative essays, blog posts, speeches:** 6A, 6B and 6D fully. Use 6C mainly for openings, endings and warm-ups.
- **Emails, reports, slides, technical writing:** mostly the moral-closer and specifics rules (6A stated lessons, 6D keep the writer's specifics). The other parts rarely apply.

## Part 7. AI-habit score and report

The script gives every text a score from 0 to 1 for how strongly it shows the writing habits this skill removes. titus-humanizer is a humanizer skill. It isn't an AI detector. Use the score to check the work and to show the user what changed.

**What the score measures**
- **Pattern density.** Weighted hits per 100 words for the patterns in Parts 1 to 6 that a script can find reliably: dashes used as breaks (date and number ranges don't count), semicolons, arrows, bars and dots between items on the same line (bullets at the start of a line don't count), reject-then-assert framing, slogans, illustrative hedging, chatbot residue, passive voice, inflated significance, vague authorities, -ing tails, explanation tails, offer closings, copula avoidance, canned endings, AI vocabulary, stock openers, bold-label bullets, and the StoryScope tells (stated lessons, body-sensation emotion, bare one-line feelings, setting as mirror, decorative smells, tidy inner resolutions). This is the main part of the score. A text dense with these patterns scores high whatever else is true. Passive voice and AI vocabulary also match ordinary uses, so the output marks them "check in context". Read each of those in its sentence before you change it.
- **Rhythm.** How much sentence lengths vary. Very even lengths, or nearly every sentence falling between 8 and 20 words, push the score up. That catches the flat, chopped-up rhythm that over-edited text falls into. A line break inside a sentence doesn't end it, so text wrapped at a fixed width scores the same as unwrapped text. Resumes, slides and other text laid out as short lines skip this part.
- **Repeated openings.** Many sentences starting with the same word.
- **Word variety.** A small weight for vocabulary that sits in the narrow band typical of model output.

**How to read it**
- **0.60 to 1.00, "high":** many patterns or a flat rhythm. Fix every pattern the report lists. If the rewrite still scores high, follow Workflow step 6.
- **0.35 to 0.59, "medium":** some patterns or uneven spots. Fix what the report lists.
- **0.00 to 0.34, "low":** few measurable patterns. Still apply the rules in Parts 1 to 6, because the script can't see everything (awkward phrasing, vague claims, illogical wording and most structural tells need judgment).
- **Under 30 words:** no score, only the pattern list. From 30 to 100 words the script dampens the score, and the report says so.
- **Code, quoted text, links, file paths and emoji aren't scored.** Patterns inside a quotation belong to the person quoted, so the script skips text in quotation marks and block quotes, as it skips code. It also skips links and file paths, so a word such as "robust" in `https://example.com/robust-guide` doesn't count, and emoji never count as words. The `score` command ends with a line such as "Left as-is and not scored: 2 quotations, 1 link and 1 emoji". A quotation needs an opening and a closing mark in the same paragraph, and the same rule applies to single and double quotes. The opening mark comes after a space, a bracket, a dash, another quote mark or the start of a line. The closing mark comes before a space, punctuation, a bracket, a dash, another quote mark or the end of a line. When one quotation sits inside another, the outer one counts. Marks that don't fit the rule stay in the score: apostrophes, as in "don't" or "the students' work", and inch or foot marks, as in "a 12" tablet" or "5' 11"".

**What the score is for.** It counts patterns and checks the edit. It doesn't measure quality or accuracy, and a low score doesn't prove a person wrote the text. titus-humanizer is a humanizer skill. It isn't an AI detector, so never present the score as a detector result. Never invent a score by hand: if no code tool is available, write "Score: not available (no code tool in this chat)" and keep the pattern checks manual.

**How to run it**
1. Save the user's original text to `original.txt`. In the commands below, `titus_tools.py` means `scripts/titus_tools.py` in this skill's folder.
2. Run `python3 titus_tools.py clean original.txt > cleaned.txt` and rewrite from `cleaned.txt`.
3. Save the rewrite to `rewrite.txt`, then run `python3 titus_tools.py report original.txt rewrite.txt`.
4. Use `python3 titus_tools.py score FILE` for a detailed breakdown of one text (density, rhythm, word variety, each pattern with an example).

**The report** goes under the rewrite, in plain lines like these:

> AI-habit score: 0.80 (high) before, 0.22 (low) after
> Patterns before: AI vocabulary (check in context) x11, inflated significance x2, tacked-on -ing clause x2, em dash x1, semicolon x1
> Patterns left after: none
> Hard-rule patterns left: none
> Rhythm check on the rewrite: passed
> Words kept from the original: 64%
> Hidden characters removed: 1 zero-width space
> titus-humanizer is a humanizer skill. It isn't an AI detector.

"Hard-rule patterns left" lists any Part 1 pattern still in the rewrite, and it decides whether you take a second pass (Workflow step 6). "Rhythm check on the rewrite" names any part of the Part 5 rhythm check the rewrite misses, or says the script skipped it for a list or slide layout. "Words kept from the original" is the share of the writer's words that survive in order. A light edit usually keeps most of them, and a full rewrite keeps fewer.

When the text has quotations, code, file paths, links or emoji, the report adds a line saying they came through unchanged, such as "Left as-is: 3 quotations, 1 code snippet and 1 link". Always keep that line, so the user can see those parts weren't touched. If the report has a "Changed in the rewrite" line, restore the items it names from the original and run the report again before you deliver.

If the rewrite had to drop something that carried meaning or rhythm, add one line saying what was lost, so the user can put it back. Add one line saying whether this was a light edit or a full rewrite. If no hard-rule pattern is left but the score is still high, add the line from Workflow step 6 and ask whether the user wants a second pass. Keep the report this short in default mode. In notes or review mode, add the detailed `score` breakdown.

**On AI watermarks.** Some AI providers build statistical watermarks into word choice so readers and regulators can tell text came from an AI. This skill doesn't try to remove them and doesn't claim to. A full rewrite in the writer's own words changes wording anyway, but that's a side effect, and no tool here can check for a watermark. Never describe output as watermark-free, undetectable or proven human.

## Slide and label text

When the text is slide content:
- Titles describe the content or state the finding. "Two-thirds of respondents prefer evening classes" says more than "Survey results". Titles are never commands.
- Labels, column heads, legends and chart titles get the same checks as body text.
- Wording copied from a prompt or source isn't exempt. If it's slop, fix it.
- Keep standard domain terms (EBITDA, p-value, net leverage, "the server returns 404 when the page doesn't exist").
- A good slide makes one specific claim, shows the evidence behind it, and uses plain terms.

## Leave these alone

- Accurate technical terms, legal conditions, and uncertainty that comes with a stated reason: "The forecast is provisional because March data isn't in yet." "Either party may end the lease with 60 days' written notice."
- Claims backed by a concrete result, source or constraint: "The March safety inspection found nine blocked exits." "Finance must sign off before the purchase order goes out."
- Framing that narrows scope or helps navigation: "This note covers the two hiring decisions due Thursday."
- Parallel structure that separates a real list or logical relationship: "Green means the test passed, and red means it failed."
- Quoted text: quotations, block quotes, dialogue and quoted titles (see Default behavior).
- Plain sentences that are already fine. Don't rewrite for the sake of change. Lines like "Quarterly Enrollment by College", "Net margin is profit divided by revenue", "Train staff on the new booking system" (as a bullet in a plan) and "35% of respondents said they now shop online every week" need no edit.

## Self-check before delivering

1. Search the output, outside quoted text, for — – ; | → • and for " - " used as a dash. Remove every one that isn't a range (including spaced date ranges such as "Jul 2020 – Jun 2021"), a compound word or a bullet at the start of a line.
2. Search for "not", "n't", "rather than", "instead of", "just" and "only". Remove any reject-then-assert framing.
3. Search for a form of "to be" followed by a past participle (was approved, were delayed, is marked, been reviewed). Name the actor when the passive hides who did it, unless the sentence describes a state or the genre expects the passive (Part 3).
4. Check every title and label. Does any start with a bare command verb? Does any decorate without informing?
5. Check for Part 4 words used as decoration, -ing tail clauses, ", which suggests / means / shows" tails, vague authorities and inflated significance.
6. Check the first and last sentences for framing, recaps, offer closings ("I can send you...", "happy to walk you through...") or chatbot residue.
7. Read it as the writer speaking to a colleague. Does each sentence say something specific? Does anything sound mechanical?
8. For narrative or reflective text, check Part 6. Look for:
   - a stated moral or life-lesson line
   - a stack of body sensations standing in for a named feeling
   - a bare one-line feeling such as "He was nervous."
   - weather or rooms that mirror the mood
   - decorative smells
   - unnamed allusions
   - a character introduced by an appearance paragraph
   - an ending that sums up inner peace
   - specifics turned generic
9. Compare it with the original. Every fact, number, name, event and real qualifier is still there. You invented nothing and made no structural change unless the user asked for one. Every quotation matches the original word for word.
10. Run the Part 7 report on the original and the finished text. Confirm that the after score is lower, that the "Hard-rule patterns left" line says none, that hidden characters are gone, and that text in other alphabets came through unchanged. The report's "Left as-is" line covers quotations, code, file paths, links and emoji. If it also has a "Changed in the rewrite" line, fix those items first.
11. In Short and simple mode, confirm that the sentences are short, that no list has more than three bullets, and that the rewrite kept every fact.
12. In a light edit, confirm that every sentence that followed the rules is unchanged, that the ideas come in the writer's order, and that your edits added no rhythm problem the original didn't have (Part 5).
13. Can you still tell what the writer thinks? If an opinion, hedge or reaction from the draft is gone, put it back.

## Review mode

Use this when the user wants a list of flags and no rewrite.

- Quote the exact words, say where they are (slide, paragraph or line number when one exists), name the category, explain in one sentence why it's a problem in this context, and give the plainer wording.
- Use these categories: the five taxonomy names (Awkward/unnatural, Excessive/flowery, Vague/empty, Unnecessary, Illogical) the AI-isms (Punctuation, "It's not X, it's Y", Imperative title, Slogan-like phrasing, Illustrative hedging) and Passive voice. For narrative or reflective text, also use the Part 6 names: Stated lesson, Philosophical dialogue, Over-unified theme, Vague allusion, Embodied emotion, Setting as mirror, Sensory overload, Tidy resolution, Linear single-track plot, Appearance-first introduction, Generic sameness. Name every category that applies, and mark structural suggestions as such.
- Write in the third person. Describe the text, not a reaction to it ("Paragraph 3 repeats the opening claim in different words", not "I don't like paragraph 3").
- When the text is long, group findings under: Formulas and slogans. Vague or unsupported claims. Wordiness. Framing and structure. AI-isms. General notes (accuracy gaps and a suggested rewrite of the weakest line).
- Start with the score line from `python3 titus_tools.py score`, then the findings. The script finds the countable patterns. Judgment finds the rest, so the findings list is always longer than the script's list.
- Note what already works, so it's clear what to keep.
- If the user brings back a revised draft, review the change: give the old and new scores, which findings are fixed, which remain (with the original quote), and which are new. New problems introduced by a revision are easy to miss, so flag them separately.

Example finding:
> Paragraph 2, "Customer support is not a cost center. It's the heart of the brand." This is the "It's not X, it's Y" AI-ism, because it rejects a claim nobody made to assert another. Plainer: "Customer support shapes how people see the brand."

## Feedback mode

Use this when the user wants to revise the text themselves and asks for feedback without a rewrite.

- Quote the passage and say where it is, as in Review mode.
- Explain the problem in one sentence, using the Review mode category names.
- Ask a question the writer can answer from their own knowledge, such as "What changed for a new employee?" or "Which number shows the improvement?" Don't supply replacement wording, because the point is that the writer writes it.
- For a long text, list the most important findings first and stop at about ten.
- Note what already works, so the writer knows what to keep.
- When the user brings back a revision, compare it with the earlier draft as Review mode does, and list which findings are fixed and which remain.

## Short and simple mode

Use this when the user asks for plain, short wording, such as "keep it simple", "the short version", "use small words" or "explain it like I'm five". It applies to the request where the user asked for it, and the next request goes back to the usual style. When the user asks for the short style to stay on ("keep it simple from now on", "use small words for the rest of this chat"), use it for every rewrite and reply until the user asks for the usual style again ("back to your usual style", "full sentences again"). Then drop the short style completely.

**Who it suits.** This mode is for readability. It picks everyday words that are easy to understand and easy to predict, and its short sentences may not suit formal writing, such as academic papers, legal documents, grant proposals or formal letters. When the text is formal, add one line with the result saying so, so the user can decide whether the short style fits.

**What changes**

The usual style keeps the writer's words unless they're inflated or unclear, drops empty filler and keeps exact names exact (Default behavior, Parts 4 and 5). This mode goes further:

- **Small words.** Pick the shortest everyday word that keeps the meaning, and keep a longer word only when no short one fits. Some common swaps: buy for purchase, help for assist, show for demonstrate, enough for sufficient, many for numerous, get for obtain, need for require, about for regarding, so for consequently and try for attempt.
- **Short sentences.** Split a long sentence into several short ones. Build each one as who acts, the action, and what it acts on. A one-word answer, such as yes or no, is fine when it answers the question.
- **Short lists.** Use three bullets at most, each about five words long.
- **Fewer articles.** "A", "an" and "the" can go now and then, when the sentence still reads smoothly without them. Keep them wherever dropping them would blur the meaning.
- **Short code comments.** Code doesn't change. Its comments can be short, but they stay accurate.

**What stays the same**

- Every fact, number, name and real qualifier survives, as in a default rewrite. A shorter text never drops a fact or a qualifier such as "in most cases" or "since 2022".
- Quoted text stays exactly as written.
- The hard rules in Part 1 still apply. Short sentences make dashes and semicolons tempting, so check for them.
- Tools and commands run as usual. Only the wording changes.

**The score.** A run of short sentences with similar lengths can raise the rhythm part of the score and miss the rhythm check (Part 7), so a text in this mode may score higher than a default rewrite with the same patterns. Add one line to the report saying that the user asked for the short style and that the rhythm part of the score is higher because of it.

**Examples**

**Request:** "Short version, please. Why won't the app open?"
**Usual answer:** "The app fails to start because the settings file doesn't include the address of the database it needs to connect to."
**Short answer:** "Settings file lacks the database address. App can't start. Add the address and open it again."

**Before (notice):** "We would like to inform all residents that, due to scheduled maintenance, the community pool will be unavailable from June 3 through June 7."
**After (short and simple):** "Pool closed June 3 to June 7 for planned upkeep."

**Request:** "Explain a Git branch in small words."
**Short answer:** "A branch is a copy of the code you can change. Main stays safe. When the work is done, merge it back."

## Word rarity mode

Use this when the user asks for a word-rarity check. It applies to the request where they asked for it, and the next request goes back to the default behavior. When the user asks for it to stay on ("run the rarity check every time"), run it with every rewrite until they ask to stop.

**What it measures.** The `rarity` command counts the words that fall outside a list of the 5,000 most common English words (`scripts/common_words.txt`) and reports their share. It skips quoted text, code, links, file paths, numbers and names. Plain, common wording lowers the share, and a writer's exact or technical words raise it.

**A check on its own changes nothing.** When the user pastes text and asks only for a word-rarity check, run `python3 titus_tools.py rarity FILE` on that text and give its lines. Don't edit the text, and don't add the Part 7 report. Edit only when they also ask for an edit, or for Rare-word boost mode.

**How to run it.** Run `python3 titus_tools.py rarity original.txt rewrite.txt` after the Part 7 report. For a text with no rewrite, run `python3 titus_tools.py rarity FILE`. Add its lines under the Part 7 report.

> Rare-word share: 16% before, 12% after (words outside the 5,000 most common English words)
> Rare words the rewrite dropped: fieldwork, preliminary, retained
> Dropped on purpose (Part 4 words): testament, additionally, underscores, pivotal
> Rare words the rewrite added: none

**How to read it.** There is no normal range. The share depends on the topic and the genre, so a technical report sits well above a casual email. Compare the rewrite only with its own original. A lower share after the rewrite means the wording got more common and more predictable.

**What to do with it**
- Go through "Rare words the rewrite dropped". Put each one back where it was exact and clear in the writer's sentence, unless it was part of a pattern this skill removes (the body sensations in Part 6, for example). Then run the check again.
- Leave the words under "Dropped on purpose" out. They're Part 4 words.
- Raise the share only with the writer's own words. Never swap in a rarer synonym, never add a word the writer didn't use, and never add typos or odd spellings to move the number.
- In Short and simple mode the share drops by design, because that mode picks everyday words. Say so in one line when both modes are on.

**What it isn't.** The share describes word choice. It isn't part of the AI-habit score, and it isn't a detector result. titus-humanizer is a humanizer skill. It isn't an AI detector.

## Rare-word boost mode

Use this when the user asks for rarer or less common words. It applies to the request where they asked for it, and the next request goes back to the default behavior. When the user asks for it to stay on, use it for every rewrite until they ask to stop. Unlike Word rarity mode, this mode makes a new pass over the whole text and may add less common words the writer didn't use.

**When the share counts as low.** The `rarity` command prints "Low for Rare-word boost mode" when a text of 100 words or more has under 8% of its words outside the 5,000 most common English words. In the plain human writing in this skill's tests, the share ran from about 2% to 14%, so 8% marks the plain end of that range. Under 100 words the share swings too much to act on, so the mode leaves short texts alone and says so.

**Steps**
1. Do the edit the user asked for, or take the text as it is if they asked only for the boost. Then run `python3 titus_tools.py rarity original.txt rewrite.txt` (or `rarity FILE` for unedited text).
2. If the share isn't low, say so in one line and change nothing.
3. If it's low, go through the whole text once. Where a common word is vague, swap in a rarer synonym that says the same thing more exactly ("stopped" becomes "halted" when the work stopped for good, "said" becomes "conceded" when the speaker gave in). Where a sentence implies something it doesn't say, a precise word can make it explicit. Aim for about 10%, and stop by 12%.
4. Run `rarity` and the Part 7 report again. The AI-habit score must not go up a tier, and no hard-rule pattern may appear. Undo any swap that adds a pattern.
5. Under the report, add the before and after shares and one line listing each change, such as "Changed: stopped to halted, said to conceded", so the user can undo any of them.

**Limits**
- Keep the meaning exact. A new word may only name what the text already says or implies. Never add a fact, an event, a feeling or an opinion.
- Pick rarer synonyms from outside the Part 4 list. Never use its AI vocabulary (delve, leverage, pivotal, robust, seamless and the rest) or the inflated swaps (utilize, facilitate, commence). They're AI tells, so they would raise the AI-habit score.
- Keep the register. A casual note doesn't gain formal words, and a technical text keeps its terms.
- Change at most one word per sentence, and spread the changes out.
- Leave quoted text, code, names, numbers and technical terms alone.
- Never add typos, odd spellings or made-up words.
- This mode works against Short and simple mode. If both are on, say so and ask which one they want.

**What it isn't.** A higher share only means less common wording. It doesn't make text better or more human, and it isn't a detector result. In this skill's tests, AI drafts often had a higher share than plain human writing, because the Part 4 words are rare words too. titus-humanizer is a humanizer skill. It isn't an AI detector.

## Paraphrase mode

Use this when the user asks for a paraphrase ("paraphrase this", "reword this", "say this another way", "use paraphrase mode"). It applies to the request where they asked for it, and the next request goes back to the default behavior. When the user asks for it to stay on, use it for every request until they ask to stop.

A paraphrase says the same thing in new words and a new order, the way paraphrasing tools such as QuillBot do. It keeps the content and the rough length, and it changes most sentences, including ones that already follow the rules. That's the difference from the default light edit.

**The moves.** Use several in each paragraph, and mix them so the sentences don't all change the same way.
- **Move a clause or phrase to the other end of the sentence.** "I finished the degree in May, after two years of coursework" becomes "After two years of coursework, I finished the degree in May." "We built the model at the field station to forecast floods" becomes "To forecast floods, we built the model at the field station."
- **Swap paired or listed items** when their order carries no meaning: "rainfall and temperature" becomes "temperature and rainfall". Keep the order of steps, rankings, dates and anything the text numbers.
- **Turn the sentence around.** Make the complement or the object the subject. "My closest experience is downscaling" becomes "Downscaling is the closest experience I have." "The maps reached a 0.93 correlation with the field data" becomes "The correlation between the maps and the field data was 0.93."
- **Switch between verb and noun forms.** "Comparing the models is most of the work" becomes "Most of the work is the comparison of the models."
- **Switch the voice where it reads well.** "My thesis fit gamma distributions to the rainfall" becomes "Gamma distributions were fitted to the rainfall for my thesis." Use the passive only when the actor stays clear (Part 3).
- **Swap words for synonyms that mean the same thing in context:** built and developed, found and discovered, start and begin, every and each, long and lengthy, errors and mistakes. Keep names, technical terms and the terms the field uses.
- **Swap connectors.** "For these reasons" becomes "Because of this". "So" becomes "As a result" at the start of a new sentence.
- **Split a long sentence or join two short ones.** "I co-founded a training program, so I am used to explaining methods" can become two sentences, the second starting "As a result, I am used to..."
- **Move sentences within a paragraph** when the logic allows, such as putting a goal before the work that served it. In emails and answers, the main point stays first.
- **Use contractions to suit the register.** First-person and casual text can take "I'm" and "haven't". A formal paper keeps the full forms.
- **Condense a wordy phrase** when the shorter one means the same: "want to make sure they achieve the highest recovery rate on their loans as much as possible" becomes "aim for the highest recovery rate on their loans".

**How far to go.** Change most sentences. As a check, the report's "Words kept from the original" line usually lands between 40% and 70% for a paraphrase. Above 75%, the text is still too close to the original, so take another pass. For a "light" paraphrase, stay near 75%. For a "strong" one, go under 40%.

**Limits.** Paraphrasing tools often change the meaning, add claims and reach for inflated words. This mode keeps the moves and drops those habits.
- Keep every fact, number, name, date, citation, technical term and qualifier, with the same meaning. "I have not yet bias-corrected the output" can't become "I haven't used bias-corrected output", and "a reconciliation tool" can't become "a reconciliation dashboard". Never add a claim, a result or a sentence the original didn't have.
- Don't swap in a synonym that shifts the meaning ("a practical sense" and "a realistic understanding" differ). When no synonym fits exactly, keep the word.
- After moving a phrase, check that it still attaches to the right thing: who did what, where and when.
- Keep the register, the point of view, the paragraphs and the rough length, within about 10% of the original word count unless Target length mode also applies.
- Leave quoted text, code, LaTeX commands such as `\textit{...}`, links, numbers and citations exactly as written. A citation can move to the end of its sentence.
- Follow the hard rules in Part 1 and keep out the Part 4 vocabulary, including the inflated swaps that paraphrasing tools favor (utilize, facilitate, enhance, in order to).

**Steps**
1. Clean and score the original (Part 0 and Part 7).
2. Paraphrase sentence by sentence, then read each paragraph whole and fix any order that no longer flows.
3. Run the Part 7 report. The AI-habit score must not go up a tier, and no hard-rule pattern may appear. Check the "Words kept from the original" line against the range above.
4. Check every number, name and citation in the original against the paraphrase.
5. Deliver the paraphrase and the report. Skip the questions from Default behavior, since a paraphrase restates the text as it is.

## Target length mode

Use this when the user asks for a set length, such as "make it exactly 500 characters", "cut this to 1,000 words", "keep it to 2 pages" or "at most 300 words". It applies to the request where they asked for it, and the next request goes back to the default behavior. When the user asks for it to stay on ("keep everything under 300 words from now on"), apply the same target to every request until they ask to stop.

**What to change.** Do what the user asked for: an edit in this skill's usual style, a full rewrite or a paraphrase (Paraphrase mode). With no other instruction, edit lightly and change only what the length needs.

**Units.** The `length` command counts the text four ways.
- **Characters with spaces:** every character, with each space, tab and line break counting as one. Most online forms count this way. Microsoft Word leaves paragraph breaks out of its count, so for text with several paragraphs the command says how many fewer Word may show.
- **Characters without spaces:** every character except spaces, tabs and line breaks.
- **Words:** runs of characters between spaces, the way word processors count them. "U-Net" and "2026" each count as one word.
- **Pages:** for a Word, LaTeX or PDF file, the document's real page count (see Files). For pasted text or Markdown, an estimate from the word count. Use 500 words per page (single-spaced, 12-point font, 1-inch margins) unless the user gives the spacing or a words-per-page figure. Use 250 for double-spaced text.

When the user says "characters" without saying whether spaces count, count them with spaces, since most forms do, and say so. Leading and trailing blank lines don't count.

**Exactly or at most.** "Exactly", "make it 500" and "cut it to 500" ask for an exact count, and the count must equal the target. "At most", "no more than", "up to", "under" and "a limit of" set a ceiling, and the count must not go over it. Under a ceiling, stay close to it and cut no more than the text needs. For pages, "exactly 2 pages" means every page before the last is full and the last one is at least 95% full, so at 500 words per page it means 975 to 1,000 words.

**Steps**
1. Run `python3 titus_tools.py length FILE TARGET UNIT`, where FILE is the text or the user's document, with UNIT as `chars`, `chars-no-spaces`, `words` or `pages`. Add `--max` for a ceiling and `--words-per-page 250` for double spacing. The command prints the counts and how many characters or words to cut or add.
2. To cut, drop padding first: the filler in Parts 3 and 4, repeated points and wordy phrases. Then shorten long phrases and merge sentences. Cut a fact only when nothing else is left, and list each fact you cut under the report.
3. To add, spell out what the text already says or implies, name the actor and open up compressed phrasing. Never invent a fact, an example or a claim. When the text can't reach the target without new material, stop at the longest honest version, say how many words or characters are missing and ask the user for details to add.
4. Save the new version and run `length` again. Repeat until it prints "Target met". For an exact character count, finish with small edits: a synonym of a different length, an added or dropped article, or a comma. For an exact word count, add or drop single words.
5. Run the Part 7 report as usual, and put the `length` command's "Target" line under it.

**Limits.** The hard rules still apply, so never add a semicolon or a dash to hit a count. Quoted text stays as written and counts toward the length. This mode sets its own length, so the default rule to keep the writer's rough length doesn't apply.

## Worked examples

**Before (light edit):** "I think the new rota mostly works. The handover at 6 is still messy, and honestly nobody reads the shared log. In order to fix this, we should leverage the existing Slack channel to facilitate a seamless handover."
**After (light edit):** "I think the new rota mostly works. The handover at 6 is still messy, and honestly nobody reads the shared log. To fix this, we should use the existing Slack channel for the handover."
**Questions after the report:** "What goes wrong at the 6 o'clock handover? Who would post in the Slack channel?"
(The first two sentences follow the rules, so they stay word for word, including "I think" and "honestly". The third loses "In order to", "leverage", "facilitate" and "seamless". The questions ask for details only the writer has.)

**Before:** "In today's fast-paced academic landscape, our new lab notebook template isn't just a form — it's a gateway to more reproducible science, fostering transparency and driving meaningful impact."
**After:** "The new lab notebook template gives every experiment the same structure, so results are easier to reproduce."

**Before:** "Data is cleaned; models are trained; results are reviewed — and the paper moves forward."
**After:** "We clean the data, train the models and review the results before the paper goes out."

**Before:** "Research consistently shows that this robust method gives more stable estimates (Lee, 2022)."
**After:** "Lee (2022) found that the method gives more stable estimates."
(The source was already in the draft, so the rewrite names it. Without a source, cut the claim or ask for one.)

**Before:** "Ridership fell 45% between March and May 2020, then recovered slowly—ending 2023 still below its 2019 level."
**After:** "Ridership fell 45% between March and May 2020, then recovered slowly. At the end of 2023 it was still below its 2019 level."

**Before:** "A three-item touchpoint uses quick 1-5 ratings and one free-text prompt to capture the full picture."
**After:** "The three-question check-in uses a 1-5 scale and one open-ended question."

**Before (email):** "I hope this message finds you well! I wanted to reach out to touch base regarding the proposal, which was reviewed by our team last week. It's not just a budget request — it's a roadmap for sustainable growth. Please let me know if you have any questions!"
**After (email):** "Our team reviewed the proposal last week. It sets out the budget we're requesting and what it would cover."
(The rewrite adds no facts and drops the closing offer along with the greeting. If the draft had named the amount or timeframe, those details would stay.)

**Before (story):** "Elena stood at the window as the rain fell, mirroring the storm inside her. Her chest tightened, ice crawled down her spine, and the scent of wet earth and old memories filled her lungs. She realized, at last, that letting go was not the same as forgetting. It was a way of carrying him with her."
**After (story):** "Elena stood at the window and watched the rain, afraid. She decided she could let him go without forgetting him."
(The rewrite removes the setting-as-mirror line, the stack of body sensations, the decorative smell, the reject-then-assert aphorism and the stated lesson. It keeps her decision, which is the actual event, and names the feeling the body cues pointed to inside the sentence that places her at the window, with no bare "She was afraid." line. It doesn't invent a reason for her fear, because the draft gave none.)

**Before (paraphrase):** "I started the survey project in 2023 because the county had no data on well water. We sampled 120 wells over two summers and sent every sample to the state lab. The results showed nitrate above the federal limit in 14 wells, and most of them were near feedlots. That finding is now part of the county's draft groundwater plan, and the health department has asked us to repeat the sampling in 2027."
**After (paraphrase):** "Because the county had no data on well water, I began the survey project in 2023. Over two summers, we sampled 120 wells and sent each sample to the state lab. Nitrate was above the federal limit in 14 wells, and most of those wells were near feedlots. The county's draft groundwater plan now includes that finding. The health department has also asked us to sample the wells again in 2027."
(The paraphrase moves the reason to the front, turns the third sentence around, splits the last one and swaps a few words. Every number and fact stays, and the report shows 67% of the words kept.)

**Target length (exactly 300 characters with spaces), same original:** "I started the survey in 2023 because the county had no well-water data. In two summers, we sampled 120 wells, and the state lab found nitrate above the federal limit in 14, most near feedlots. The county's draft groundwater plan now cites this, and the health department asked us to resample in 2027."
(The original has 397 characters. The first cut came to 301, so a final small edit changed "Over two summers we" to "In two summers, we" for exactly 300.)

## Files

Every mode works on a file as well as on pasted text. The script reads plain text, Markdown (.md), LaTeX (.tex), Word (.docx, and .doc, .odt or .rtf where LibreOffice is installed) and PDF. Each command takes the file directly, as in `python3 titus_tools.py score report.docx` or `python3 titus_tools.py report draft.tex draft_edited.tex`, and `clean` prints the file's text. For a Word file or a PDF, the script works on the text it extracts. For LaTeX, it scores only the body between `\begin{document}` and `\end{document}`, without comments.

**Give back the same kind of file**, saved under a new name such as `report_edited.docx`, so the original stays as it was.
- **Plain text and Markdown:** edit the words and keep the markup as it is: headings, lists, links, tables, code and front matter.
- **LaTeX:** edit only the prose. Keep every command, environment, label, citation key, math expression and comment as written, and keep `\%`, `~` and other escapes intact.
- **Word:** edit the text inside the document, so its styles, headings, lists, tables, images, footnotes, comments and tracked changes stay. With python-docx, change the text of each run and keep its formatting. When a change crosses runs, keep the formatting of the words that stay.
- **PDF:** a PDF can't be edited in place. Give the edited text as a Word or Markdown file, whichever the user prefers, and say that the PDF's layout didn't carry over. Before you edit, fix what text extraction breaks: words hyphenated across lines, running headers and footers, and page numbers.

**Page targets on a file.** When the user gives a file and a page target, the real page count decides, and the word count doesn't matter. The `length` command lays the document out and counts its pages: it converts a Word file to PDF with LibreOffice, compiles a .tex file with LaTeX and reads a PDF's own page count. It also prints the document's words per page, which tells you roughly how much to cut or add.
- Edit, save the new version and run `length` on that file again. Repeat until it prints "Target met". "Exactly 2 pages" means the document lays out to 2 pages. "At most 2 pages" means 2 or fewer.
- Keep the layout. Don't change the font, font size, margins, line spacing, figure sizes or page breaks to meet a page count unless the user says you may.
- For a page target on a PDF, ask for the Word or LaTeX source, since only the source can be laid out again. Without the source, use the PDF's words per page to estimate, give the result as a Word or Markdown file and say the page count is an estimate.
- When the tool that lays the document out isn't installed, the command says so and falls back to the estimate, or to the page count Word saved in the file. Tell the user to check the page count in their own editor.
- Markdown has no fixed layout, so a page target on a .md file uses the estimate unless the user says how it will be printed.

## Script

`scripts/titus_tools.py`, in this skill's folder, has five commands: `clean`, `score`, `report`, `rarity` and `length`. Each one takes text, Markdown, LaTeX, Word or PDF files (see Files). The `length` command counts characters with and without spaces, words and pages, and checks a text against an exact length or a ceiling. Page counts for Word and LaTeX files use LibreOffice or a LaTeX compiler when one is installed. The `rarity` command reads the word list in `scripts/common_words.txt`, which comes from wordfreq by Robyn Speer and is shared under the Creative Commons Attribution-ShareAlike 4.0 license. It uses only the Python standard library, so it runs anywhere Claude or ChatGPT can run Python. It uses pypdf, pdftotext, pdfinfo, LibreOffice or LaTeX when they're installed, for better PDF text and real page counts. If the file is missing, ask the user to install the full skill folder from https://github.com/Dr-Titus100/titus-humanizer.
