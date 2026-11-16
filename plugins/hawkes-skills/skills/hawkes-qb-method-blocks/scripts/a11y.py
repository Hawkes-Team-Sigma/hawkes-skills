"""Screen-reader labelling for generated method-block / technology cards.

Source: the NVDA accessibility review of BEG 3.1.CQ6 (Aug 2026), superseded for
markup shape by the official "Question Builder Accessibility Support" document
(2026-08-13). Canonical rules:
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md` §0.

WHY THIS IS PER-SYMBOL AND NOT ONE SPOKEN FORM PER FORMULA
----------------------------------------------------------
The house rule for HAND-AUTHORED content is one spoken twin on the whole
formula. Generated cards cannot use that shape: their formula strings carry
`{z}` / `{ans}` placeholders that resolve to `@Expression[N]` refs, and QB
substitutes those at render time. A whole-formula label would carry the raw
`@Expression[7]` into an attribute, and attribute-level substitution is not
guaranteed -- a screen reader would then announce "at Expression 7".

So here we label only the STATIC glyphs and leave the DYNAMIC values in normal
text flow, where digits are announced correctly on their own. This fixes the
symbols the review flagged (x-bar, cell ranges, `/`, `*`, parentheses) without
putting a single ref inside an attribute.

MARKUP SHAPE (changed 2026-08-13)
---------------------------------
Everything emitted is the official twin-span pair:

    <span aria-hidden="true">glyph</span><span class="sr-only">spoken</span>

The glyph leaves the accessibility tree; the spoken form is REAL TEXT in the
document, which every reader speaks in every reading mode. `role="img"` +
`aria-label` -- what this module emitted until 2026-08-13 -- is retired: it
announces the element as a picture, and long labels are unreliably spoken.
Existing questions were migrated by
`hawkes-beg-authoring-rules/scripts/a11y_sronly_convert.py`.
"""
import re

# --- spoken forms -----------------------------------------------------------
OPEN_PAREN = "open parenthesis"
CLOSE_PAREN = "close parenthesis"

# Static single glyphs. Order matters only in that none of these appear inside
# the replacement markup we generate (all replacements are ASCII-safe).
GLYPHS = [
    ("*", "times"),
    ("^", "to the power of"),
    ("(", OPEN_PAREN),
    (")", CLOSE_PAREN),
]

# HTML entities used in the card text that read badly or not at all.
ENTITIES = [
    ("&rsaquo;", "then"),          # menu path separator: Calc > Probability
    ("&middot;", "-"),             # header separator; spoken as a pause
    ("&infin;", "infinity"),
    ("&minus;", "minus"),
    ("&asymp;", "approximately equal to"),
    ("&le;", "less than or equal to"),
    ("&ge;", "greater than or equal to"),
    ("&radic;", "the square root of"),
    ("&sigma;", "sigma"),
    ("&mu;", "mu"),
]

# --- dotted software function names -----------------------------------------
# A screen reader voices the separator as "period": NORM.S.DIST is announced
# "NORM period S period DIST". No MathML markup fixes it -- measured against
# speech-rule-engine (5.0.0-rc.4, mathspeak AND clearspeak): the split form
# <mi>NORM</mi><mo>.</mo><mi>S</mi>, the merged <mi>NORM.S.DIST</mi> and
# <mtext>NORM.S.DIST</mtext> all say "period", and intent= is not implemented.
#
# So a dotted name NEVER goes through the Expression Builder. It takes a spoken
# twin, here, and only the ARGUMENTS stay in the Builder (§3: never put a
# per-iteration value in a twin).
#
# This is distinct from a RUN-TOGETHER name (poissoncdf -> "Poisson"), which is
# fixed by splitting the identifier in the Builder. Elite files the two
# separately; collapsing them is the most repeated mistake in this area.
# (Elite finding on 6.3.CQ4 and 6.3.CQ5, 2026-08-21.)
#
# Longest first: the replace is ordered, so NORM.S.DIST is consumed before any
# shorter key could bite into it.
DOTTED_FN = [
    # Elite, 3.2.RD1, 2026-09-25: "stdev is not being read properly. It should
    # be read as either 'standard deviation' or 'S T dev'." Same spoken form as
    # Desmos stdev / stdevp (SKILL.md, run-together names).
    ("STDEV.S",     "S T dev dot S"),
    ("STDEV.P",     "S T dev dot P"),
    ("NORM.S.DIST", "NORM dot S dot DIST"),
    ("NORM.S.INV",  "NORM dot S dot INV"),
    ("CDF.POISSON", "CDF dot POISSON"),
    ("IDF.POISSON", "IDF dot POISSON"),
    ("CDF.NORMAL",  "CDF dot NORMAL"),
    ("IDF.NORMAL",  "IDF dot NORMAL"),
    ("CDF.BINOM",   "CDF dot BINOM"),
    ("IDF.BINOM",   "IDF dot BINOM"),
    ("NORM.DIST",   "NORM dot DIST"),
    ("NORM.INV",    "NORM dot INV"),
    ("lower.tail",  "lower dot tail"),
    ("upper.tail",  "upper dot tail"),
    # Elite, 6.4, 2026-11-16: "inverse C D F", letters spelled out.
    (".inversecdf", " dot inverse C D F"),
    (".cdf",        " dot CDF"),
    (".pdf",        " dot PDF"),
]


def say_dotted(text):
    """Give every dotted function name in `text` its spoken twin.

    Runs LAST in `label_symbols()`, deliberately: the arithmetic passes match on
    plain characters either side of an operator, and wrapping a name in a span
    first would hide the ` - ` in `1 - CDF.NORMAL(...)` behind a `<` and lose
    the minus label. By the time this runs the names are still untouched plain
    text, so an ordered replace is safe. No spoken label contains a `.`, so this
    cannot bite into a twin emitted by an earlier pass.
    """
    for name, spoken_form in DOTTED_FN:
        if name in text:
            text = text.replace(name, say(name, spoken_form))
    return text


CELL_RANGE = re.compile(r"\b([A-Z]{1,3}\d+):([A-Z]{1,3}\d+)\b")
# x-bar / p-hat written as a letter plus a combining mark, or as an entity.
COMBINING = re.compile(r"([A-Za-z])(?:̄|&#772;|&macr;)")
COMBINING_HAT = re.compile(r"([A-Za-z])(?:̂|&#770;)")
# " - " as arithmetic (not a hyphen inside an identifier like lower.tail)
ARITH_MINUS = re.compile(r"(?<=[\w\)\}])\s-\s(?=[\w\({])")
# A leading "=" (Excel formulas)
LEADING_EQ = re.compile(r"^\s*=")
# Division between operands; leaves URLs and menu paths alone.
ARITH_SLASH = re.compile(r"(?<=[\w\)\}])\s*/\s*(?=[\w\({])")


def say(glyph, label):
    """One glyph plus its spoken twin: the eye sees `glyph`, the reader says
    `label`. Official pattern -- see the MARKUP SHAPE note at the top."""
    return ('<span aria-hidden="true">%s</span>'
            '<span class="sr-only">%s</span>') % (glyph, label)


def label_symbols(text, arithmetic=True):
    """Label the screen-reader-hostile glyphs in a formula/command string.

    `text` must be PLAIN content -- no HTML tags and no attributes, or the
    replacements would corrupt them. Placeholders like `{z}` pass through
    untouched, so `.format()` can still run afterwards.

    arithmetic=False skips `-` and `/` handling, for strings where those are
    punctuation rather than operators (menu paths, file paths).
    """
    if "<" in text or "aria-label" in text or "sr-only" in text:
        raise ValueError("label_symbols() takes plain text, not markup: %r" % text[:60])

    out = CELL_RANGE.sub(
        lambda m: say("%s:%s" % (m.group(1), m.group(2)),
                      "%s to %s" % (m.group(1), m.group(2))), text)
    out = COMBINING.sub(lambda m: say(m.group(0), "%s bar" % m.group(1)), out)
    out = COMBINING_HAT.sub(lambda m: say(m.group(0), "%s hat" % m.group(1)), out)

    if arithmetic:
        out = LEADING_EQ.sub(lambda m: say("=", "equals"), out)
        out = ARITH_MINUS.sub(lambda m: " %s " % say("-", "minus"), out)
        out = ARITH_SLASH.sub(lambda m: say("/", "divided by"), out)

    for glyph, label in GLYPHS:
        out = out.replace(glyph, say(glyph, label))
    for ent, label in ENTITIES:
        if ent in ("&middot;",):     # cosmetic separators: leave as-is
            continue
        out = out.replace(ent, say(ent, label))
    return say_dotted(out)           # LAST -- see say_dotted() for why


def label_prose(text):
    """Label glyphs in step PROSE (already contains <b>/<code> markup).

    Only touches things that cannot appear inside a tag or attribute: the menu
    separator and cell ranges. Safe to run over a fully built step string.
    """
    parts = re.split(r"(<[^>]*>)", text)      # keep tags intact
    labelled = False                          # inside an already-labelled span?
    for i, part in enumerate(parts):
        if part.startswith("<"):
            # aria-hidden counts too: a decorative glyph must stay silent, not
            # get relabelled by the prose pass. `sr-only` counts as well -- its
            # text is ALREADY the spoken form, so relabelling it would nest a
            # twin inside a twin.
            if ("aria-label" in part or "aria-hidden" in part
                    or "sr-only" in part):
                labelled = True
            elif part.startswith("</"):
                labelled = False
            continue
        if labelled or not part:
            continue                          # never nest a label inside a label
        part = part.replace("&rsaquo;", say("&rsaquo;", "then"))
        part = CELL_RANGE.sub(
            lambda m: say("%s:%s" % (m.group(1), m.group(2)),
                          "%s to %s" % (m.group(1), m.group(2))), part)
        parts[i] = part
    return "".join(parts)


def svg_label(mu=None, sd=None, region=None, extra=None):
    """Accessible name for a normal-curve figure. Never name the answer area."""
    bits = ["Normal curve"]
    if mu is not None and sd is not None:
        bits.append("with mean %s and standard deviation %s" % (mu, sd))
    elif mu is not None:
        bits.append("with mean %s" % mu)
    if region:
        bits.append("; %s" % region)
    if extra:
        bits.append("; %s" % extra)
    return " ".join(bits).replace(" ;", ";").strip() + "."


# --- verification -----------------------------------------------------------
# A twin pair: the hidden visual half is dropped, the sr-only half is spoken.
# The legacy aria-label form is still recognised so `spoken()` can read back a
# card built before 2026-08-13.
TWIN_PAIR = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>.*?</span>\s*'
    r'<span[^>]*class="sr-only"[^>]*>(.*?)</span>', re.S)
LEGACY_TAG = re.compile(r'<span[^>]*aria-label="([^"]*)"[^>]*>.*?</span>', re.S)


def spoken(html):
    """Approximate what a screen reader announces for `html`.

    Twin pairs are replaced by their sr-only half; remaining tags are stripped.
    Use it in QA to read a card back before delivery -- it is an approximation,
    not a substitute for testing with NVDA.
    """
    out = TWIN_PAIR.sub(lambda m: " %s " % m.group(1), html)
    out = LEGACY_TAG.sub(lambda m: " %s " % m.group(1), out)
    out = re.sub(r"<[^>]+>", " ", out)
    out = (out.replace("&nbsp;", " ").replace("&mdash;", " - ")
              .replace("&middot;", " ").replace("&rsaquo;", " ")
              .replace("&infin;", "infinity").replace("&minus;", "minus"))
    return re.sub(r"\s+", " ", out).strip()


def spoken_unlabelled(html):
    """What a reader announces for the SAME content with NO labels -- the
    default-verbosity behaviour the 3.1.CQ6 review documented. For before/after
    demonstrations only."""
    out = re.sub(r"<[^>]+>", " ", SPOKEN_TAG.sub(lambda m: m.group(0), html))
    out = re.sub(r"<[^>]+>", " ", out)
    out = (out.replace("&nbsp;", " ").replace("&mdash;", " - ")
              .replace("&middot;", " ").replace("&rsaquo;", " ")
              .replace("&infin;", "infinity").replace("&minus;", "minus"))
    out = (out.replace("*", " star ").replace("/", " slash ")
              .replace("(", " ").replace(")", " ")
              .replace(":", " colon ").replace("^", " caret "))
    out = COMBINING.sub(lambda m: m.group(1), out)     # the bar is simply silent
    return re.sub(r"\s+", " ", out).strip()
