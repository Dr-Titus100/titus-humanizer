"""titus-humanizer tools: hidden-character cleanup and an AI-habit score from 0 to 1.

Usage:
  python3 titus_tools.py clean INPUT > CLEANED          (cleanup counts go to stderr)
  python3 titus_tools.py score INPUT                    (score report for one text)
  python3 titus_tools.py report ORIGINAL REWRITE        (before/after report)
  python3 titus_tools.py rarity INPUT [REWRITE]         (word-rarity check, needs common_words.txt)
  python3 titus_tools.py length INPUT [TARGET UNIT] [--max] [--words-per-page N]
INPUT can be .txt, .md, .tex, .docx (or .doc, .odt, .rtf with LibreOffice) or .pdf. For a page
target, Word, LaTeX and PDF files use their real page count when a tool here can lay them out.
                                                        (length check, UNIT is chars, chars-no-spaces,
                                                         words or pages)

Standard library only. The score counts the writing habits this skill edits out.
titus-humanizer is a humanizer skill. It isn't an AI detector.
"""
import difflib, math, os, re, shutil, subprocess, sys, tempfile, unicodedata, zipfile, zlib
import xml.etree.ElementTree as ET
from collections import Counter

# ---------------------------------------------------------------- cleanup

ZERO_WIDTH = {0x200B: "zero-width space", 0x2060: "word joiner", 0xFEFF: "byte-order mark",
              0x00AD: "soft hyphen", 0x180E: "Mongolian vowel separator",
              0x2061: "invisible operator", 0x2062: "invisible operator",
              0x2063: "invisible operator", 0x2064: "invisible operator",
              0x115F: "Hangul filler", 0x1160: "Hangul filler", 0x3164: "Hangul filler", 0xFFA0: "Hangul filler"}
JOINERS = {0x200C: "zero-width non-joiner", 0x200D: "zero-width joiner"}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0x200E, 0x200F, 0x061C}
SPACES = {0x00A0, 0x202F, 0x205F, 0x3000, 0x1680} | set(range(0x2000, 0x200B))
HOMOGLYPHS = {"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
              "х": "x", "і": "i", "ј": "j", "ѕ": "s", "А": "A", "В": "B",
              "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P",
              "С": "C", "Т": "T", "Х": "X", "ο": "o", "α": "a", "Ο": "O"}
SCRIPT_RANGES = [(0x0600, 0x06FF), (0x0750, 0x077F), (0x0900, 0x0DFF), (0x0F00, 0x0FFF), (0x1780, 0x17FF)]
COMPLEX_SCRIPTS = re.compile("[" + "".join(f"{chr(a)}-{chr(b)}" for a, b in SCRIPT_RANGES) + "]")


def _is_emoji(ch):
    return bool(ch) and (unicodedata.category(ch) == "So" or 0x1F000 <= ord(ch) <= 0x1FAFF)


# Code blocks, inline code and URLs pass through untouched.
PROTECTED = re.compile(r"`{3}.*?`{3}|`[^`\n]*`|\b(?:https?|ftp)://\S+|\bwww\.\S+", re.S)
REMOVED = "\x00"   # marks where a character was removed, so spacing is fixed only there


def _in_flag_tags(chars, i):
    """True when chars[i] is a tag character inside a flag sequence such as England's (U+1F3F4 + tags + U+E007F)."""
    j = i
    while j > 0 and 0xE0020 <= ord(chars[j - 1]) <= 0xE007E:
        j -= 1
    if j == 0 or ord(chars[j - 1]) != 0x1F3F4:
        return False
    k = i
    while k < len(chars) and 0xE0020 <= ord(chars[k]) <= 0xE007E:
        k += 1
    return k < len(chars) and ord(chars[k]) == 0xE007F


def _clean_prose(text, found):
    out = []
    chars = list(text)
    for i, ch in enumerate(chars):
        cp = ord(ch)
        prev = chars[i - 1] if i else ""
        nxt = chars[i + 1] if i + 1 < len(chars) else ""
        if cp in ZERO_WIDTH:
            found[ZERO_WIDTH[cp]] += 1
            out.append(REMOVED)
        elif cp in JOINERS:
            keep = _is_emoji(prev) or _is_emoji(nxt) or COMPLEX_SCRIPTS.match(prev or " ") or COMPLEX_SCRIPTS.match(nxt or " ")
            if keep:
                out.append(ch)
            else:
                found[JOINERS[cp]] += 1
                out.append(REMOVED)
        elif cp in BIDI:
            found["text-direction control"] += 1
            out.append(REMOVED)
        elif 0xE0000 <= cp <= 0xE007F:
            if _in_flag_tags(chars, i) or (cp == 0xE007F and i and 0xE0020 <= ord(prev) <= 0xE007E and _in_flag_tags(chars, i - 1)):
                out.append(ch)
            else:
                found["invisible tag character"] += 1
                out.append(REMOVED)
        elif 0xFE00 <= cp <= 0xFE0F or 0xE0100 <= cp <= 0xE01EF:
            if _is_emoji(prev):
                out.append(ch)
            else:
                found["variation selector"] += 1
                out.append(REMOVED)
        elif 0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0x10FFFD or 0xFDD0 <= cp <= 0xFDEF or (cp & 0xFFFE) == 0xFFFE:
            found["private-use or non-character"] += 1
            out.append(REMOVED)
        elif cp in SPACES:
            found["unusual space"] += 1
            out.append(" ")
        else:
            out.append(ch)
    text = "".join(out)
    # Where a removal left two spaces side by side ("word \u200b word"), keep one. Other space runs stay as they are.
    text = re.sub(r" *\x00[ \x00]*", lambda m: " " if " " in m.group(0) else "", text)

    def fix_word(m):
        w = m.group(0)
        latin = sum(c.isascii() and c.isalpha() for c in w)
        fake = sum(c in HOMOGLYPHS for c in w)
        if fake and latin and latin + fake == sum(c.isalpha() for c in w):
            found["look-alike letter"] += fake
            return "".join(HOMOGLYPHS.get(c, c) for c in w)
        return w

    return re.sub(r"\w+", fix_word, text)


def clean(text):
    found = Counter()
    parts, last = [], 0
    for m in PROTECTED.finditer(text):
        parts.append(_clean_prose(text[last:m.start()], found))
        parts.append(m.group(0))
        last = m.end()
    parts.append(_clean_prose(text[last:], found))
    return "".join(parts), found


def describe_found(found):
    if not found:
        return "none"
    parts = []
    for name, n in found.most_common():
        parts.append(f"{n} {name}{'' if n == 1 else 's'}")
    return ", ".join(parts)

# ---------------------------------------------------------------- scoring

MIN_WORDS = 30          # below this, no score
FULL_WORDS = 100        # below this, the score is dampened

# (label, regex, weight). Weights are per hit. Patterns follow the skill's own parts.
PATTERNS = [
    # Part 1 hard rules
    ("em dash", r"—", 1.0),
    ("dash used as a break", r"(?<=\S)[ \t]+[–-][ \t]+(?=\S)", 0.6),
    ("semicolon", r";(?=\s)", 0.8),
    ("arrow, bar or inline dot", r"(?<=\S)[ \t]+(?:→|->|=>|⇒|\||•|·|●|▪)[ \t]+(?=\S)", 0.8),
    ("reject-then-assert", r"\b(?:is|are|was|were|it'?s|this is|that'?s)\s*(?:n't|not)\s+(?:just|only|merely|simply|about)?\b[^.!?]{0,70}?[,.—]\s*(?:it'?s|it is|they'?re|but|this is)\b", 1.0),
    ("not only / not just ... but", r"\bnot\s+(?:only|just|merely)\b[^.!?]{1,80}\bbut\b", 1.0),
    ("rather than contrast", r"\brather\s+than\b", 0.4),
    ("slogan fragment", r"(?:^|[.!?]\s+)(?:One|No|Every)\s+\w+\.\s+(?:One|No|Every)\s+\w+\.", 1.2),
    ("illustrative hedging", r"\b(?:illustrative|for reference only|for discussion only|directional(?:ly)?|placeholder (?:data|values?))\b", 0.9),
    ("chatbot residue", r"\b(?:certainly!|great question|i hope this helps|let me know if|happy to help|as an ai\b|here(?:'s| is) (?:a|an|the) (?:polished|revised|rewritten)|below is (?:a|an|the))", 1.5),
    # Part 3 substance and tone
    ("passive voice", r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(?:\w+ed|built|done|made|given|taken|seen|known|shown|written|held|kept|led|set|found)\b", 0.35),
    ("inflated significance", r"\b(?:pivotal (?:moment|role)|a testament to|stands? as a|plays? a (?:vital|crucial|key|pivotal) role|evolving landscape|indelible mark|deeply rooted|marks? a (?:shift|turning point|new era)|setting the stage|broader (?:trend|movement|shift))\b", 1.0),
    ("vague authority", r"\b(?:experts (?:say|argue|note|agree|believe)|observers (?:note|say)|research (?:shows|suggests|consistently)|studies (?:show|suggest)|several sources|industry reports|critics (?:say|argue))\b", 0.8),
    ("tacked-on -ing clause", r",\s+(?:highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|showcasing|contributing to|fostering|cementing|solidifying|paving the way)\b", 0.9),
    ("copula avoidance", r"\b(?:serves? as|stands? as|functions? as|boasts?)\b", 0.6),
    ("synthetic balance", r"\bwhile\b[^.!?]{3,60}\b(?:offers?|provides?|brings?)\b[^.!?]{3,60}\balso (?:presents?|poses?|brings?|comes with)\b", 0.9),
    ("canned ending", r"(?:^|[.!?]\s+)(?:in conclusion|in summary|overall|ultimately|to sum up|all in all|at the end of the day)\b", 0.8),
    ("over-hedging", r"\b(?:may potentially|could possibly|might possibly|it may be worth considering)\b", 0.8),
    ("explanation tail", r",\s+which\s+(?:suggests|means|shows|indicates|implies|highlights|signals|reflects)\b", 0.7),
    ("offer closing", r"\b(?:i(?:'m| am) (?:happy|glad) to (?:walk|share|send|go over|answer|talk)|happy to walk you through|i can (?:walk you through|send you|share the|go over)|feel free to (?:reach out|get in touch|contact)|(?:don't|do not) hesitate to|plans? to act on)\b", 1.0),
    ("bureaucratic filler", r"\b(?:at this point in time|in order to|due to the fact that|the process of|each and every|first and foremost)\b", 0.6),
    # Part 4 vocabulary
    ("AI vocabulary", r"\b(?:delve[sd]?|tapestry|testament|pivotal|crucial|underscor(?:e|es|ed|ing)|showcas(?:e|es|ed|ing)|foster(?:s|ed|ing)?|intricate|interplay|landscape|realm|navigat(?:e|es|ing) (?:the|a)|embark(?:s|ed|ing)?|meticulous(?:ly)?|vibrant|enduring|garner(?:s|ed)?|bolster(?:s|ed)?|resonat(?:e|es|ed)|robust|seamless(?:ly)?|holistic|synerg(?:y|ies|istic)|multifaceted|transformative|groundbreaking|game[- ]changer|paradigm shift|nestled|leverag(?:e|es|ed|ing)|harness(?:es|ed|ing)?|unlock(?:s|ed|ing)?|elevat(?:e|es|ed)|empower(?:s|ed|ing)?|utiliz(?:e|es|ed|ing)|facilitat(?:e|es|ed)|commence[sd]?)\b", 0.6),
    ("stock opener", r"\b(?:in today's (?:(?:fast-paced|digital|ever-changing|modern|rapidly changing)\s+){1,2}(?:world|landscape|era|age)|when it comes to|it'?s (?:important|worth) (?:to note|noting)|it is important to (?:note|remember))\b", 0.9),
    ("sentence-initial connector", r"(?:^|[.!?]\s+)(?:Additionally|Moreover|Furthermore|Notably)\b", 0.6),
    # Part 5 formatting
    ("bold-label bullet", r"(?m)^\s*[-*•]\s+\*\*[^*]{1,40}:\*\*", 0.6),
    # Part 6 narrative tells
    ("stated lesson", r"\b(?:(?:she|he|they|i|we) (?:finally |now |at last )?(?:realized|understood|learned) (?:that|now|at last)|and so (?:she|he|they|i) learned|the lesson was)\b", 0.8),
    ("emotion as body sensation", r"\b(?:(?:chest|throat|stomach|jaw) (?:tightened|clenched|dropped|knotted|closed)|heart (?:pounded|hammered|raced|sank)|breath (?:caught|hitched)|(?:a )?(?:chill|shiver|ice) (?:ran|crawled|crept) (?:down|up) (?:her|his|their|my) spine|cold sweat)\b", 0.8),
    ("setting as mirror", r"\b(?:mirroring (?:the|her|his|their|my)|as if the (?:sky|weather|world|room|storm) (?:knew|understood|mourned|felt)|(?:the|a) storm (?:inside|within) (?:her|him|them|me))\b", 0.9),
    ("decorative smell", r"\b(?:smelled of|scent of|aroma of|the smell of)\b", 0.4),
    ("bare feeling line", r"(?m)(?:^|[.!?][\"'\u201d\u2019]?\s+)(?:he|she|they|i|we|you)\s+(?:was|were|am|is|are|felt|feel)\s+(?:so\s+|very\s+)?(?:nervous|afraid|scared|terrified|sad|angry|anxious|worried|happy|lonely|furious|ashamed|relieved|excited|heartbroken|numb)\.", 0.6),
    ("tidy inner resolution", r"\b(?:made peace with|for the first time in (?:years|a long time|forever)|(?:finally|at last) (?:felt|understood|accepted))\b", 0.8),
]
COMPILED = [(label, re.compile(rx, re.IGNORECASE), w) for label, rx, w in PATTERNS]
MONTH = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
RANGE_END = re.compile(r"(?:\d+(?:[./]\d+)*|" + MONTH + r"|spring|summer|fall|autumn|winter|q[1-4]|h[12]|fy\d{2,4}|present|current|now|today|ongoing)$", re.IGNORECASE)


def _is_range(body, m):
    """True when a spaced dash sits between dates, years or numbers, as in 'Jul 2020 – Jun 2021'."""
    left = re.search(r"(\S+)\s*$", body[:m.start()])
    right = re.match(r"\s*(\S+)", body[m.end():])
    if not left or not right:
        return False
    lw = left.group(1).strip(",;:().")
    rw = right.group(1).strip(",;:().")
    return bool(RANGE_END.match(lw)) and bool(RANGE_END.match(rw))


# Words that read as AI vocabulary in most prose but are exact terms in technical writing, or literal
# in the sentence. The script skips the word when the next word (or the word before it) shows that use.
TECHNICAL_AFTER = {
    "robust": r"standard|errors?|regression|estimat\w*|statistics?|covariance|variance|inference|optimi[sz]ation|control|to\b|against",
    "landscape": r"mode|orientation|format|architect\w*|painting|photo\w*|design",
    "harness": r"wiring|cable",
    "elevated": r"levels?|blood|risk|temperatures?|pressure|enzymes?|readings?",
}
TECHNICAL_BEFORE = {
    "landscape": r"fitness|energy|potential|desert|mountain|rural|alpine|coastal|natural|painted|winter|open|flat|rolling",
    "harness": r"test|safety|climbing|dog|wiring",
}


def _keep_vocabulary(body, m):
    """False when an AI-vocabulary word is a technical term or literal in this sentence."""
    word = m.group(0).lower()
    stem = next((k for k in set(TECHNICAL_AFTER) | set(TECHNICAL_BEFORE) if word.startswith(k)), None)
    if stem is None:
        return True
    after = re.match(r"[\s-]*(\w+)", body[m.end():])
    before = re.search(r"(\w+)[\s-]*$", body[:m.start()])
    if TECHNICAL_AFTER.get(stem) and after and re.fullmatch(TECHNICAL_AFTER[stem], after.group(1), re.I):
        return False
    if TECHNICAL_BEFORE.get(stem) and before and re.fullmatch(TECHNICAL_BEFORE[stem], before.group(1), re.I):
        return False
    return True


# Past participles that usually describe a state after "is" or "was" ("I was pleased", "the lab is
# located"), so the passive-voice pattern skips them.
STATE_WORDS = set("""pleased interested excited tired worried concerned married divorced engaged retired surprised
satisfied involved located based related qualified scared bored confused disappointed embarrassed exhausted
frustrated delighted amazed annoyed convinced prepared supposed experienced skilled talented dedicated
committed closed done""".split())


def _keep_passive(body, m):
    return m.group(0).split()[-1].lower() not in STATE_WORDS


# Matches that a filter rejects are not counted (for example, date ranges on a resume).
FILTERS = {"dash used as a break": lambda body, m: not _is_range(body, m),
           "AI vocabulary": _keep_vocabulary,
           "passive voice": _keep_passive}

# Patterns that also match ordinary uses, so the output asks the user to read each hit in its sentence.
CHECK_IN_CONTEXT = {"AI vocabulary", "passive voice"}


def _shown(label):
    return f"{label} (check in context)" if label in CHECK_IN_CONTEXT else label

# Words keep their apostrophes, straight or curly, so "don't" and "don’t" each count as one word.
WORD_RE = re.compile(r"[A-Za-z0-9À-ɏ'\u2019]+")


# Quoted text is left as written, so it isn't scored. A quotation needs an opening and a closing
# mark in the same paragraph. The opening mark comes after a space, a bracket, a dash, another
# quote mark or the start of a line. The closing mark comes before a space, punctuation, a bracket,
# a dash, another quote mark or the end of a line. That keeps apostrophes ("don't", "students'")
# and inch marks (a 12" tablet) in the score. Block-quote lines starting with ">" are skipped too.
_OPEN_AFTER = r"(?<![^\s(\[{\u2014\u2013\"'\u201c\u2018])"
_CLOSE_BEFORE = r"(?=[\s.,;:!?)\]}\u2014\u2013\"'\u201d\u2019]|$)"
_INSIDE = r"(?=\S)(?:(?!\n\s*\n).)*?(?<=\S)"
# One pattern for both kinds, so the outer quote wins when one sits inside the other.
QUOTED = re.compile(_OPEN_AFTER + r"(?:[\"\u201c]" + _INSIDE + r"[\"\u201d]|['\u2018]" + _INSIDE + r"['\u2019])"
                    + _CLOSE_BEFORE, re.S | re.M)
BLOCK_QUOTE = re.compile(r"^[ \t]*>.*$", re.M)


def _strip_code(text):
    """Remove code, quoted text, links and file paths before scoring."""
    text = re.sub(r"`{3}.*?`{3}", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    # When a quote ends a sentence, leave a period in its place so the script still finds the next sentence.
    def blank(m):
        return " . " if re.search(r"[.!?]\W*$", m.group(0)) else " "
    for rx in (BLOCK_QUOTE, QUOTED):
        text = rx.sub(blank, text)
    return _blank_links_and_paths(text)


def _quotation_spans(text):
    """(start, end) of every quotation and block-quote line, in reading order."""
    spans = [m.span() for m in BLOCK_QUOTE.finditer(text)]
    blanked = BLOCK_QUOTE.sub(lambda m: " " * len(m.group(0)), text)
    spans += [m.span() for m in QUOTED.finditer(blanked)]
    return sorted(spans)


def quotations(text):
    """Every quotation and block-quote line the script skips, in reading order. A quote nested
    inside another one comes back as part of the outer quote."""
    return [text[a:b] for a, b in _quotation_spans(text)]


# Items the rewrite must carry over exactly. The report checks each one from the original against the
# same kind of item found in the rewrite, so a link that gains or loses characters counts as changed.
KEPT_CODE = re.compile(r"`{3}.*?`{3}|`[^`\n]+`", re.S)
# A link stops at a space, a quote mark, a backtick or a dash, so in "guide)—robust" the dash and
# the next word stay in the text.
_LINK_CHAR = r"[^\s<>\"'`\u2014\u2013\u201c\u201d\u2018\u2019]"
KEPT_LINK = re.compile(r"\b(?:https?|ftp)://" + _LINK_CHAR + r"+|\bwww\." + _LINK_CHAR + "+")
# A Unix or home path (~/notes/plan.md, /etc/hosts, ./run.sh) or a Windows path (C:\\data\\run.csv).
KEPT_PATH = re.compile(r"(?<![\w/:.])(?:~|\.{1,2})?/(?:[\w.\-]+/)*[\w.\-]+|\b[A-Za-z]:\\(?:[\w.\-]+\\)*[\w.\-]+")
_TRAILING = ".,;:!?)]}"
KEPT_KINDS = ("quotation", "code snippet", "file path", "link", "emoji")


def _is_regional(ch):
    return 0x1F1E6 <= ord(ch) <= 0x1F1FF


def _trim_link(link):
    """Drop the sentence punctuation that follows a link. A closing bracket stays when the link
    opened one, as in https://en.wikipedia.org/wiki/Function_(mathematics)."""
    while link and link[-1] in _TRAILING:
        close = link[-1]
        opener = {")": "(", "]": "[", "}": "{"}.get(close)
        if opener and link.count(opener) >= link.count(close):
            break
        link = link[:-1]
    return link


def _emoji_runs(text):
    """Each emoji, with its joiners, variation selectors and skin tones, as one item."""
    runs, i, chars = [], 0, list(text)
    while i < len(chars):
        if not _is_emoji(chars[i]):
            i += 1
            continue
        # A flag is two regional-indicator letters, such as U+1F1FA U+1F1F8 for the US flag.
        if _is_regional(chars[i]) and i + 1 < len(chars) and _is_regional(chars[i + 1]):
            runs.append(chars[i] + chars[i + 1])
            i += 2
            continue
        j = i + 1
        while j < len(chars):
            cp = ord(chars[j])
            if cp in (0x200D, 0xFE0F) or 0x1F3FB <= cp <= 0x1F3FF or (0xE0020 <= cp <= 0xE007F):
                j += 1
            elif ord(chars[j - 1]) == 0x200D and _is_emoji(chars[j]):
                j += 1
            else:
                break
        runs.append("".join(chars[i:j]))
        i = j
    return runs


def _is_path(item):
    # A path needs at least two parts or a file extension, so "and/or" and "/s" don't count.
    return item.count("/") + item.count("\\") >= 2 or bool(re.search(r"\.\w+$", item))


def _blank_links_and_paths(text):
    """Blank out links and file paths with spaces of the same length. Punctuation that ends the
    sentence after one stays, so the script still finds the sentence break."""
    def link(m):
        item = _trim_link(m.group(0))
        return " " * len(item) + m.group(0)[len(item):]
    def path(m):
        item = m.group(0).rstrip(_TRAILING)
        return " " * len(item) + m.group(0)[len(item):] if _is_path(item) else m.group(0)
    return KEPT_PATH.sub(path, KEPT_LINK.sub(link, text))


def kept_items(text):
    """The quotations, code snippets, file paths, links and emoji in a text, by kind. The script
    counts each piece of text once. A link inside code counts as code, and code inside a quotation
    counts as part of the quotation."""
    found = {kind: [] for kind in KEPT_KINDS}
    blank = lambda m: " " * len(m.group(0))
    # The script finds quotations with code blanked out, so a backtick or quote mark inside code
    # can't end one early. It compares each quotation with its code in place, so swapping the code
    # inside a quote changes it.
    code = [m.span() for m in KEPT_CODE.finditer(text)]
    quotes = _quotation_spans(KEPT_CODE.sub(blank, text))
    found["quotation"] = [text[a:b] for a, b in quotes]
    found["code snippet"] = [text[a:b] for a, b in code if not any(qa <= a and b <= qb for qa, qb in quotes)]
    rest = list(text)
    for a, b in code + quotes:
        rest[a:b] = " " * (b - a)
    rest = "".join(rest)
    for m in KEPT_LINK.finditer(rest):
        found["link"].append(_trim_link(m.group(0)))
    rest = KEPT_LINK.sub(blank, rest)
    for m in KEPT_PATH.finditer(rest):
        item = m.group(0).rstrip(_TRAILING)
        if _is_path(item):
            found["file path"].append(item)
    found["emoji"] = _emoji_runs(rest)
    return found


def _kept_line(original, rewrite):
    """Report lines saying which quotations, code snippets, file paths, links and emoji came through
    unchanged, and which changed."""
    before, after = kept_items(original), kept_items(rewrite)
    kept, changed = [], []
    for kind in KEPT_KINDS:
        items = before[kind]
        if not items:
            continue
        pool = list(after[kind])
        ok = 0
        for item in items:
            if item in pool:
                pool.remove(item)
                ok += 1
        n = len(items)
        if ok == n:
            kept.append(_count(n, kind))
        else:
            changed.append(f"{n - ok} of {_count(n, kind)}")
    lines = []
    if kept:
        lines.append(f"Left as-is: {_join(kept)}")
    if changed:
        lines.append(f"Changed in the rewrite: {_join(changed)}. Restore them from the original.")
    return lines


def _skipped_line(text):
    """The score report's line naming the quotations, code snippets, file paths, links and emoji
    that a rewrite keeps as written and the score leaves out."""
    found = kept_items(text)
    parts = [_count(len(found[kind]), kind) for kind in KEPT_KINDS if found[kind]]
    return f"Left as-is and not scored: {_join(parts)}" if parts else None


def _count(n, kind):
    return f"{n} {kind if n == 1 or kind == 'emoji' else kind + 's'}"


def _join(parts):
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


LIST_LINE = re.compile(r"^\s*(?:[-*•▪●]|\d+[.)]|#+)\s")
ENDS_SENTENCE = re.compile(r"[.!?:][\"'”’)\]]*$")


def _continues(prev, line):
    """True when line carries on the sentence from prev after a soft wrap: prev has no end
    punctuation and isn't a heading, line isn't a bullet, and either line starts in lower case
    or prev is long enough to be part of a sentence."""
    return bool(prev and line and not LIST_LINE.match(line) and not ENDS_SENTENCE.search(prev)
                and not prev.startswith("#")
                and (line[0].islower() or line[0].isdigit() or len(WORD_RE.findall(prev)) >= 8))


def is_list_layout(text):
    """True for resumes, slides and other text laid out as short lines: at least four lines, and at
    least 60% of the words sit on bullets or on lines that end without punctuation and don't wrap
    onto the next line. Counting words keeps an email's greeting and sign-off from making it look
    like a list."""
    lines = [l.strip() for l in text.splitlines()]
    if sum(bool(WORD_RE.search(l)) for l in lines) < 4:
        return False
    total = listy = 0
    for k, l in enumerate(lines):
        n = len(WORD_RE.findall(l))
        if not n:
            continue
        total += n
        nxt = lines[k + 1] if k + 1 < len(lines) else ""
        if LIST_LINE.match(l) or not (ENDS_SENTENCE.search(l) or _continues(l, nxt)):
            listy += n
    return listy / total >= 0.6


def _sentences(text, layout=None):
    """Split text into sentences. A sentence ends at end punctuation, a blank line, a bullet or a
    heading. In prose, a line break inside a sentence (a soft wrap) doesn't end it. In a list
    layout, each line is its own item."""
    if layout is None:
        layout = is_list_layout(text)
    units = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            units.append("")
        elif units and not layout and _continues(units[-1], line):
            units[-1] += " " + line
        else:
            units.append(line)
    chunks = []
    for unit in units:
        chunks += re.split(r"(?<=[.!?])\s+", unit)
    return [c for c in (s.strip() for s in chunks) if WORD_RE.search(c)]


def rhythm_check(sents):
    """The Part 5 rhythm check. Returns a list of problems, each a short description.

    In each stretch of about 100 words there should be a sentence under 6 words and one over 25.
    No three sentences in a row should be about the same length (within two words)."""
    lengths = [len(WORD_RE.findall(s)) for s in sents]
    problems = []
    stretches, cur = [], []
    for n in lengths:
        cur.append(n)
        if sum(cur) >= 100:
            stretches.append(cur)
            cur = []
    if cur and sum(cur) >= 60:
        stretches.append(cur)
    elif cur and stretches:
        stretches[-1] += cur
    where = lambda k: "" if len(stretches) == 1 else f" in {k} of {len(stretches)} stretches of about 100 words"
    no_short = sum(1 for st in stretches if min(st) >= 6)
    no_long = sum(1 for st in stretches if max(st) <= 25)
    if no_short:
        problems.append("no sentence under 6 words" + where(no_short))
    if no_long:
        problems.append("no sentence over 25 words" + where(no_long))
    runs, i = 0, 0
    while i + 2 < len(lengths):
        trio = lengths[i:i + 3]
        if max(trio) - min(trio) <= 2:
            runs += 1
            i += 3
        else:
            i += 1
    if runs:
        problems.append(f"{runs} {'run' if runs == 1 else 'runs'} of three sentences of about the same length")
    return problems


def kept_share(original, rewrite):
    """The share of the original's words that the rewrite kept, in order, from 0 to 1."""
    a = [w.lower() for w in WORD_RE.findall(original)]
    b = [w.lower() for w in WORD_RE.findall(rewrite)]
    if not a:
        return None
    blocks = difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()
    return sum(blk.size for blk in blocks) / len(a)


def _mattr(words, window=50):
    if not words:
        return 0.0
    if len(words) <= window:
        return len(set(words)) / len(words)
    counts = Counter(words[:window])
    total = len(counts) / window
    for i in range(1, len(words) - window + 1):
        old, new = words[i - 1], words[i + window - 1]
        counts[old] -= 1
        if counts[old] == 0:
            del counts[old]
        counts[new] += 1
        total += len(counts) / window
    return total / (len(words) - window + 1)


def score(text):
    body = _strip_code(text)
    words = [w.lower() for w in WORD_RE.findall(body)]
    n = len(words)
    layout = is_list_layout(body)
    sents = _sentences(body, layout)
    hits = []
    weighted = 0.0
    for label, rx, w in COMPILED:
        keep = FILTERS.get(label, lambda b, m: True)
        found = [m.group(0) for m in rx.finditer(body) if keep(body, m)]
        if found:
            hits.append((label, len(found), found[0].strip()))
            weighted += w * len(found)
    result = {"words": n, "sentences": len(sents), "patterns": hits, "list_layout": layout,
              "rhythm": None if layout else rhythm_check(sents)}
    if n < MIN_WORDS:
        result.update(status="too short to score", score=None, tier="not scored")
        return result

    density = weighted / (n / 100.0)
    pattern_part = min(1.0, density / 4.0)

    # Resumes and slides are lists of short lines, so sentence rhythm doesn't apply to them.
    lengths = [len(WORD_RE.findall(s)) for s in sents]
    cv, rhythm_part, opener_part = None, None, 0.0
    if len(lengths) >= 3:
        if not layout:
            mean = sum(lengths) / len(lengths)
            sd = math.sqrt(sum((x - mean) ** 2 for x in lengths) / (len(lengths) - 1))
            cv = sd / mean if mean else 0.0
            band = sum(8 <= x <= 20 for x in lengths) / len(lengths)
            rhythm_part = max(0.0, min(1.0, (0.6 - cv) / 0.4))
            if band >= 0.85 and len(lengths) >= 5:
                rhythm_part = max(rhythm_part, 0.7)
        firsts = Counter(WORD_RE.findall(s)[0].lower() for s in sents if WORD_RE.findall(s))
        opener_part = min(1.0, max(0.0, (firsts.most_common(1)[0][1] / len(sents) - 0.2) / 0.3))

    mattr = _mattr(words)
    diversity_part = 0.6 if 0.68 <= mattr <= 0.78 else 0.15

    if rhythm_part is None:
        raw = (pattern_part * 0.6 + opener_part * 0.1 + diversity_part * 0.1) / 0.8
    else:
        raw = pattern_part * 0.55 + rhythm_part * 0.25 + opener_part * 0.1 + diversity_part * 0.1
    raw = max(raw, pattern_part * 0.8)
    damp = 1.0 if n >= FULL_WORDS else 0.6 + 0.4 * (n - MIN_WORDS) / (FULL_WORDS - MIN_WORDS)
    s = round(max(0.0, min(1.0, raw * damp)), 2)
    tier = "high" if s >= 0.6 else "medium" if s >= 0.35 else "low"
    result.update(status="scored", score=s, tier=tier, density=round(density, 2),
                  sentence_cv=None if cv is None else round(cv, 2), mattr=round(mattr, 2),
                  dampened=damp < 1.0)
    return result


# ---------------------------------------------------------------- word rarity

COMMON_WORDS_FILE = "common_words.txt"
COMMON_LIST_SIZE = 5000
# Rare-word boost mode treats a share under LOW_SHARE as low, for texts of at least BOOST_MIN_WORDS words.
# Plain human prose in the tests sits from about 2% to 14%, so 8% marks the plain end of that range.
LOW_SHARE = 0.08
BOOST_TARGET = 0.10
BOOST_MIN_WORDS = 100
_SENTENCE_START = re.compile(r"(?:\A|[.!?][\"'\u201d\u2019)\]]*|\n)\s*(?:[-*\u2022]\s+)?$")


def load_common_words(path=None):
    """The common-word list that sits next to this script, as a set. Lines starting with # are notes."""
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), COMMON_WORDS_FILE)
    with open(path, encoding="utf-8") as f:
        return {w.strip().lower() for w in f if w.strip() and not w.startswith("#")}


def _rarity_words(text):
    """The words the rarity check counts, lower-cased, in order. It skips quoted text, code, links and
    paths (as the score does), words with digits, and names: a word that is capitalized every time it
    appears and at least once in the middle of a sentence. A possessive 's is dropped."""
    body = _strip_code(text).replace("’", "'")
    # A title such as "Dr." doesn't end a sentence, so the name after it counts as mid-sentence.
    body = re.sub(r"\b(Dr|Mr|Mrs|Ms|Prof|St|Mt|Jr|Sr)\.", r"\1 ", body)
    tokens = []
    for m in re.finditer(r"[A-Za-z0-9\u00c0-\u024f]+(?:'[A-Za-z]+)?", body):
        w = m.group(0)
        if any(ch.isdigit() for ch in w):
            continue
        if w.lower().endswith("'s"):
            w = w[:-2]
        starts = bool(_SENTENCE_START.search(body[:m.start()]))
        tokens.append((w, starts))
    capital, mid = Counter(), set()
    for w, starts in tokens:
        if w[0].isupper() and w != "I":
            capital[w.lower()] += 1
            if not starts:
                mid.add(w.lower())
    total = Counter(w.lower() for w, _ in tokens)
    names = {w for w in mid if capital[w] == total[w]}
    return [w.lower() for w, _ in tokens if w.lower() not in names]


_CONNECTORS = {"additionally", "moreover", "furthermore", "notably"}


def is_part4_word(word):
    """True for a word the skill removes on purpose: Part 4 AI vocabulary or a stock connector."""
    rx = dict((label, r) for label, r, _ in COMPILED)["AI vocabulary"]
    return word in _CONNECTORS or bool(rx.fullmatch(word))


def rarity(text, common):
    """Share of counted words outside the common-word list, and the rare words themselves."""
    words = _rarity_words(text)
    rare = [w for w in words if w not in common]
    share = len(rare) / len(words) if words else None
    return {"words": len(words), "rare": rare, "share": share}


def _share_line(r):
    return "not available (no words to count)" if r["share"] is None else f"{round(r['share'] * 100)}%"


def _word_list(words, limit=15):
    shown = list(dict.fromkeys(words))[:limit]
    more = len(set(words)) - len(shown)
    return ", ".join(shown) + (f" and {more} more" if more > 0 else "") if shown else "none"


def is_low_share(r):
    """True when Rare-word boost mode would treat the share as low."""
    return r["share"] is not None and r["words"] >= BOOST_MIN_WORDS and r["share"] < LOW_SHARE


def _low_line(r):
    if not is_low_share(r):
        return None
    return (f"Low for Rare-word boost mode: under {round(LOW_SHARE * 100)}%. "
            f"The mode aims for about {round(BOOST_TARGET * 100)}%.")


def rarity_report(original, rewrite=None, common=None):
    """The rarity command's output for one text, or for an original and its rewrite."""
    common = common if common is not None else load_common_words()
    before = rarity(clean(original)[0], common)
    lines = []
    if rewrite is None:
        lines.append(f"Rare-word share: {_share_line(before)} of {before['words']} words "
                     f"are outside the {COMMON_LIST_SIZE:,} most common English words")
        lines.append(f"Rare words: {_word_list(before['rare'])}")
        low = _low_line(before)
        if low:
            lines.append(low)
    else:
        after = rarity(clean(rewrite)[0], common)
        lines.append(f"Rare-word share: {_share_line(before)} before, {_share_line(after)} after "
                     f"(words outside the {COMMON_LIST_SIZE:,} most common English words)")
        kept = set(after["rare"])
        dropped = [w for w in before["rare"] if w not in kept]
        added = [w for w in after["rare"] if w not in set(before["rare"])]
        lines.append(f"Rare words the rewrite dropped: {_word_list([w for w in dropped if not is_part4_word(w)])}")
        part4 = [w for w in dropped if is_part4_word(w)]
        if part4:
            lines.append(f"Dropped on purpose (Part 4 words): {_word_list(part4)}")
        lines.append(f"Rare words the rewrite added: {_word_list(added)}")
        low = _low_line(after)
        if low:
            lines.append(low)
    lines.append("There is no normal range. The share depends on the topic and the genre, so compare a rewrite "
                 "with its own original.")
    lines.append(NOT_A_DETECTOR)
    return "\n".join(lines)


# ---------------------------------------------------------------- documents

# Every command takes plain text, Markdown, LaTeX, Word or PDF files. Word and PDF text is extracted,
# and LaTeX is scored on its body without the preamble or comments. Page counts come from the
# document itself where a tool can lay it out: LibreOffice for Word, a LaTeX compiler for .tex,
# and the file for a PDF. Everything below works with the standard library alone and uses
# pypdf, pdfinfo, pdftotext, LibreOffice or LaTeX only when they are installed.
WORD_EXTS = {".docx", ".doc", ".odt", ".rtf"}
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOOL_TIMEOUT = 180


def _pypdf():
    try:
        import pypdf
        return pypdf
    except ImportError:
        return None


def _run(cmd, cwd=None):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=TOOL_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return None


def _soffice():
    return shutil.which("soffice") or shutil.which("libreoffice")


def _convert_with_libreoffice(path, fmt, outdir):
    """Convert a document with LibreOffice and return the new file's path, or None."""
    office = _soffice()
    if not office:
        return None
    _run([office, "--headless", "--convert-to", fmt, "--outdir", outdir, os.path.abspath(path)])
    out = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + "." + fmt.split(":")[0])
    return out if os.path.exists(out) else None


def docx_text(path):
    """The text of a .docx file, one line per paragraph, from its XML."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    lines = []
    for para in root.iter(W_NS + "p"):
        parts = []
        for el in para.iter():
            if el.tag == W_NS + "t":
                parts.append(el.text or "")
            elif el.tag == W_NS + "tab":
                parts.append("\t")
            elif el.tag in (W_NS + "br", W_NS + "cr"):
                parts.append("\n")
        lines.append("".join(parts))
    return "\n".join(lines)


PDF_ESCAPES = {b"n": b"\n", b"t": b"\t", b"r": b"", b"b": b"", b"f": b""}


def _pdf_literal(block, i):
    """Read the literal string that opens at block[i], with nested brackets and escapes. Returns (text, end)."""
    depth, j, buf = 1, i + 1, bytearray()
    while j < len(block):
        ch = block[j:j + 1]
        if ch == b"\\":
            octal = re.match(rb"[0-7]{1,3}", block[j + 1:j + 4])
            if octal:
                buf.append(int(octal.group(0), 8) & 0xFF)
                j += 1 + octal.end()
                continue
            buf += PDF_ESCAPES.get(block[j + 1:j + 2], block[j + 1:j + 2])
            j += 2
            continue
        depth += {b"(": 1, b")": -1}.get(ch, 0)
        if not depth:
            break
        buf += ch
        j += 1
    return buf.decode("latin-1"), j + 1


def _pdf_text_block(block):
    """Lines of text from one BT ... ET block: the strings shown with Tj, TJ, ' and "."""
    lines, line, pending, i = [], [], [], 0
    while i < len(block):
        if block[i:i + 1] == b"(":
            text, i = _pdf_literal(block, i)
            pending.append(text)
            continue
        op = re.match(rb"[A-Za-z'\"*]+", block[i:])
        if not op:
            i += 1
            continue
        name = op.group(0)
        if name in (b"'", b'"', b"T*", b"Td", b"TD", b"Tm") and line:
            lines.append("".join(line))
            line = []
        if name in (b"Tj", b"TJ", b"'", b'"'):
            line.append("".join(pending))
        pending = []
        i += op.end()
    if line:
        lines.append("".join(line))
    return lines


def _pdf_strings(data):
    """Best-effort text from a PDF with the standard library. It reads plain and Flate-compressed
    content streams and their literal strings. Fonts that store glyph numbers need pypdf or pdftotext."""
    out = []
    for m in re.finditer(rb"<<(.*?)>>\s*stream\r?\n(.*?)\r?\nendstream", data, re.S):
        body = m.group(2)
        if b"/FlateDecode" in m.group(1):
            try:
                body = zlib.decompress(body)
            except zlib.error:
                continue
        for block in re.findall(rb"\bBT\b(.*?)\bET\b", body, re.S):
            out += [line for line in _pdf_text_block(block) if line.strip()]
    return "\n".join(out)


def pdf_text(path):
    pypdf = _pypdf()
    if pypdf:
        try:
            return "\n".join(page.extract_text() or "" for page in pypdf.PdfReader(path).pages)
        except Exception:
            pass
    tool = shutil.which("pdftotext")
    if tool:
        res = _run([tool, "-enc", "UTF-8", path, "-"])
        if res and res.returncode == 0:
            return res.stdout.decode("utf-8", "replace")
    with open(path, "rb") as f:
        return _pdf_strings(f.read())


def pdf_pages(path):
    """The number of pages in a PDF and how it was counted."""
    pypdf = _pypdf()
    if pypdf:
        try:
            return len(pypdf.PdfReader(path).pages), "counted in the PDF"
        except Exception:
            pass
    tool = shutil.which("pdfinfo")
    if tool:
        res = _run([tool, path])
        m = res and re.search(rb"^Pages:\s+(\d+)", res.stdout, re.M)
        if m:
            return int(m.group(1)), "counted in the PDF"
    with open(path, "rb") as f:
        pages = _pdf_tree_count(f.read())
    return (pages, "counted in the PDF") if pages else (None, "")


def _pdf_tree_count(data):
    """The /Count of the current page tree, with the standard library. A later definition of an object
    replaces an earlier one, as in a PDF saved with incremental updates. Returns None when the tree
    can't be read, for example when its objects sit inside compressed object streams."""
    objects = {}
    for m in re.finditer(rb"(?<![0-9])(\d+)\s+\d+\s+obj\b(.*?)\bendobj", data, re.S):
        objects[int(m.group(1))] = m.group(2)
    roots = re.findall(rb"/Root\s+(\d+)\s+\d+\s+R", data)
    catalog = objects.get(int(roots[-1])) if roots else None
    ref = catalog and re.search(rb"/Pages\s+(\d+)\s+\d+\s+R", catalog)
    tree = ref and objects.get(int(ref.group(1)))
    count = tree and re.search(rb"/Count\s+(\d+)", tree)
    return int(count.group(1)) if count else None


def tex_body(text):
    """A LaTeX file's prose: the document body with comments removed."""
    m = re.search(r"\\begin\{document\}(.*?)(?:\\end\{document\}|\Z)", text, re.S)
    body = m.group(1) if m else text
    return re.sub(r"(?<!\\)%.*", "", body)


def _tex_pages(path):
    """Compile a .tex file in a temporary folder and count the PDF's pages."""
    path = os.path.abspath(path)
    name = os.path.splitext(os.path.basename(path))[0]
    with tempfile.TemporaryDirectory() as out:
        if shutil.which("latexmk"):
            _run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", f"-outdir={out}", path],
                 cwd=os.path.dirname(path))
        else:
            engine = next((e for e in ("pdflatex", "xelatex", "lualatex") if shutil.which(e)), None)
            if not engine:
                return None, ""
            for _ in range(2):
                _run([engine, "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={out}", path],
                     cwd=os.path.dirname(path))
        pdf = os.path.join(out, name + ".pdf")
        if not os.path.exists(pdf):
            return None, ""
        pages, _ = pdf_pages(pdf)
        return pages, "compiled with LaTeX"


def _word_saved_pages(path):
    try:
        with zipfile.ZipFile(path) as z:
            m = re.search(rb"<Pages>(\d+)</Pages>", z.read("docProps/app.xml"))
    except (KeyError, zipfile.BadZipFile, OSError):
        return None
    return int(m.group(1)) if m else None


def count_pages(path):
    """The real page count of a document, and how it was found. (None, "") when it can't be found here."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return pdf_pages(path)
    if ext == ".tex":
        return _tex_pages(path)
    if ext in WORD_EXTS:
        with tempfile.TemporaryDirectory() as out:
            pdf = _convert_with_libreoffice(path, "pdf", out)
            if pdf:
                pages, _ = pdf_pages(pdf)
                if pages:
                    return pages, "laid out with LibreOffice"
        saved = _word_saved_pages(path) if ext == ".docx" else None
        if saved:
            return saved, "as Word last saved it, which may be out of date after edits"
    return None, ""


def read_document(path):
    """The text of any file the skill takes. "-" reads standard input."""
    if path == "-":
        return sys.stdin.read()
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return docx_text(path)
    if ext in WORD_EXTS:
        with tempfile.TemporaryDirectory() as out:
            docx = _convert_with_libreoffice(path, "docx", out)
            if not docx:
                raise ValueError(f"Reading a {ext} file needs LibreOffice. Save it as .docx and try again.")
            return docx_text(docx)
    if ext == ".pdf":
        text = pdf_text(path)
        if not text.strip():
            raise ValueError("No text could be read from this PDF here. If it is a scan, paste the text. "
                             "Otherwise install pypdf (pip install pypdf) or pdftotext and try again.")
        return text
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return tex_body(text) if ext == ".tex" else text


# ---------------------------------------------------------------- length

# A full page of single-spaced 12-point text with 1-inch margins holds about 500 words.
# Double spacing halves that. Page counts are estimates, so the output names the figure it used.
WORDS_PER_PAGE = 500
EXACT_PAGE_SHARE = 0.95   # "exactly N pages" means the last page is at least 95% full
LENGTH_UNITS = {"chars": "characters with spaces", "chars-no-spaces": "characters without spaces",
                "words": "words", "pages": "pages"}


def measure(text, words_per_page=WORDS_PER_PAGE):
    """Count characters (with and without spaces), words and pages.

    Leading and trailing blank space doesn't count. Inside the text, every space, tab and
    line break counts as one character in the "with spaces" count. Words are runs of
    characters between spaces, the way word processors and `wc -w` count them.
    """
    body = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    words = len(body.split())
    return {"chars": len(body), "chars-no-spaces": len(re.sub(r"\s", "", body)), "words": words,
            "pages": words / words_per_page, "line_breaks": body.count("\n"),
            "words_per_page": words_per_page}


def target_range(unit, target, at_most=False, words_per_page=WORDS_PER_PAGE):
    """The lowest and highest count that meets the target, in the unit the count uses."""
    if unit == "pages":
        top = int(target * words_per_page)
        # Every page before the last is full, and the last one is at least 95% full.
        return (0 if at_most else top - int(words_per_page * (1 - EXACT_PAGE_SHARE))), top
    return (0 if at_most else int(target)), int(target)


def _unit_name(unit, n):
    name = LENGTH_UNITS[unit]
    return name.replace("characters", "character").replace("words", "word").replace("pages", "page") if n == 1 else name


def _num(n):
    return f"{int(n):,}" if float(n).is_integer() else f"{n:,.1f}"


def length_report(text, unit=None, target=None, at_most=False, words_per_page=WORDS_PER_PAGE, pages=None, how=""):
    """Check a text against a target. With pages (a document's real page count), a page target uses it."""
    m = measure(text, words_per_page)
    lines = [f"Length: {m['words']:,} words, {m['chars']:,} characters with spaces, "
             f"{m['chars-no-spaces']:,} without spaces, about {m['pages']:.1f} pages "
             f"at {words_per_page} words per page"]
    if pages:
        lines.append(f"Pages in the document: {pages} ({how}), about {round(m['words'] / pages):,} words per page")
    if unit is None:
        return "\n".join(lines)
    if unit == "pages" and pages:
        return "\n".join(lines + [_real_page_line(pages, target, at_most, m["words"])])
    lo, hi = target_range(unit, target, at_most, words_per_page)
    count_unit = "words" if unit == "pages" else unit
    have, name = m[count_unit], LENGTH_UNITS[count_unit]
    goal = f"{'at most' if at_most else 'exactly'} {_num(target)} {_unit_name(unit, target)}"
    if unit == "pages":
        goal += f" at {words_per_page} words per page, which is " + (
            f"{hi:,} words or fewer" if at_most else f"{lo:,} to {hi:,} words")
    if lo <= have <= hi:
        lines.append(f"Target: {goal}. Target met with {have:,} {name}.")
    elif have > hi:
        lines.append(f"Target: {goal}. Now {have:,} {name}, so cut {have - hi:,}.")
    else:
        lines.append(f"Target: {goal}. Now {have:,} {name}, so add {lo - have:,}.")
    if count_unit == "chars" and m["line_breaks"]:
        lines.append(f"Line breaks count as one character each. Microsoft Word leaves paragraph breaks out, "
                     f"so it may show up to {m['line_breaks']:,} fewer characters with spaces.")
    if unit == "pages":
        lines.append("Pages are an estimate from the word count. Check the page count in your own editor, "
                     "since font, spacing and margins change it.")
    return "\n".join(lines)


def _real_page_line(pages, target, at_most, words):
    goal = f"{'at most' if at_most else 'exactly'} {_num(target)} {_unit_name('pages', target)}, counted in the document"
    limit = math.floor(target) if at_most else math.ceil(target)
    if (pages <= limit) if at_most else (pages == limit):
        return f"Target: {goal}. Target met with {pages} {_unit_name('pages', pages)}."
    per_page = words / pages
    if pages > limit:
        return (f"Target: {goal}. Now {pages} {_unit_name('pages', pages)}, so cut {pages - limit} "
                f"(about {round((pages - limit) * per_page):,} words at this document's density).")
    return f"Target: {goal}. Now {pages} {_unit_name('pages', pages)}, so add {limit - pages} (about {round((limit - pages) * per_page):,} words)."


def parse_length_args(args):
    """Read [TARGET UNIT] [--max] [--words-per-page N] from the command line."""
    at_most, wpp, rest = False, WORDS_PER_PAGE, []
    i = 0
    while i < len(args):
        if args[i] == "--max":
            at_most = True
        elif args[i] == "--words-per-page" and i + 1 < len(args):
            wpp = int(args[i + 1])
            i += 1
        else:
            rest.append(args[i])
        i += 1
    if not rest:
        return None, None, at_most, wpp
    if len(rest) != 2 or rest[1] not in LENGTH_UNITS:
        raise ValueError("Give the target as a number and a unit: " + ", ".join(LENGTH_UNITS) + ".")
    target = float(rest[0].replace(",", ""))
    if target <= 0 or wpp <= 0:
        raise ValueError("The target and the words per page must be above 0.")
    return rest[1], target, at_most, wpp


# The Part 1 hard rules run from the top of PATTERNS to "chatbot residue".
HARD_RULES = [label for label, _, _ in PATTERNS[:[p[0] for p in PATTERNS].index("chatbot residue") + 1]]
NOT_A_DETECTOR = "titus-humanizer is a humanizer skill. It isn't an AI detector."


def _score_line(r):
    if r["score"] is None:
        return f"not scored ({r['words']} words, needs at least {MIN_WORDS})"
    return f"{r['score']:.2f} ({r['tier']})"


def _pattern_line(r, limit=6):
    if not r["patterns"]:
        return "none"
    items = sorted(r["patterns"], key=lambda h: -h[1])[:limit]
    return ", ".join(f"{_shown(label)} x{count}" for label, count, _ in items)


def _hard_rule_line(r):
    left = [f"{label} x{count}" for label, count, _ in r["patterns"] if label in HARD_RULES]
    return f"Hard-rule patterns left: {', '.join(left) if left else 'none'}"


def _rhythm_line(r):
    if r["rhythm"] is None:
        return "skipped (list or slide layout)"
    return "passed" if not r["rhythm"] else _join(r["rhythm"])


def report(original, rewrite):
    clean_orig, found_orig = clean(original)
    clean_new, found_new = clean(rewrite)
    before, after = score(clean_orig), score(clean_new)
    share = kept_share(_strip_code(clean_orig), _strip_code(clean_new))
    lines = [
        f"AI-habit score: {_score_line(before)} before, {_score_line(after)} after",
        f"Patterns before: {_pattern_line(before)}",
        f"Patterns left after: {_pattern_line(after)}",
        _hard_rule_line(after),
        f"Rhythm check on the rewrite: {_rhythm_line(after)}",
    ]
    if share is not None:
        lines.append(f"Words kept from the original: {round(share * 100)}%")
    lines.append(f"Hidden characters removed: {describe_found(found_orig)}")
    lines += _kept_line(clean_orig, clean_new)
    if found_new:
        lines.append(f"Hidden characters removed from the rewrite: {describe_found(found_new)}")
    if before.get("dampened") or after.get("dampened"):
        lines.append("Note: the text is short, so the script dampened the score and it is less reliable.")
    lines.append(NOT_A_DETECTOR)
    return "\n".join(lines), clean_new


def _read(path):
    try:
        return read_document(path)
    except (ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as e:
        sys.exit(f"Can't read {path}: {e}")


def main(argv):
    if len(argv) < 3 or argv[1] not in ("clean", "score", "report", "rarity", "length"):
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == "clean":
        cleaned, found = clean(_read(argv[2]))
        sys.stdout.write(cleaned)
        sys.stderr.write(f"Hidden characters removed: {describe_found(found)}\n")
    elif cmd == "score":
        cleaned, found = clean(_read(argv[2]))
        r = score(cleaned)
        print(f"AI-habit score: {_score_line(r)}")
        print(f"Words: {r['words']}, sentences: {r['sentences']}")
        if r["score"] is not None:
            print(f"Pattern density: {r['density']} per 100 words, sentence-length variation: {r['sentence_cv']}, word variety: {r['mattr']}")
        for label, count, sample in sorted(r["patterns"], key=lambda h: -h[1]):
            print(f"  {_shown(label)} x{count}, e.g. \"{sample[:60]}\"")
        print(_hard_rule_line(r))
        print(f"Rhythm check: {_rhythm_line(r)}")
        print(f"Hidden characters found: {describe_found(found)}")
        skipped = _skipped_line(cleaned)
        if skipped:
            print(skipped)
        print(NOT_A_DETECTOR)
    elif cmd == "rarity":
        try:
            common = load_common_words()
        except OSError:
            sys.exit(f"The rarity check needs {COMMON_WORDS_FILE} in the same folder as this script.")
        rewrite = _read(argv[3]) if len(argv) > 3 else None
        print(rarity_report(_read(argv[2]), rewrite, common))
    elif cmd == "length":
        try:
            unit, target, at_most, wpp = parse_length_args(argv[3:])
        except ValueError as e:
            sys.exit(str(e))
        pages, how = (None, "")
        if argv[2] != "-" and os.path.splitext(argv[2])[1].lower() in WORD_EXTS | {".pdf", ".tex"}:
            pages, how = count_pages(argv[2])
        print(length_report(_read(argv[2]), unit, target, at_most, wpp, pages, how))
        ext = os.path.splitext(argv[2])[1].lower()
        if not pages and unit == "pages" and ext in WORD_EXTS | {".tex"}:
            tool = "a LaTeX compiler" if ext == ".tex" else "LibreOffice"
            print(f"The real page count needs {tool}, which isn't installed here, so the target uses the estimate.")
    else:
        text, _ = report(_read(argv[2]), _read(argv[3]))
        print(text)


if __name__ == "__main__":
    try:
        main(sys.argv)
        sys.stdout.flush()
    except BrokenPipeError:
        # The reader stopped early, as "| head" does. Point stdout at devnull so Python's own
        # flush at exit doesn't raise a second error.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(1)
