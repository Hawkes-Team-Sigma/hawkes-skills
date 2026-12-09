#!/usr/bin/env python3
"""NOTHING BUT PROSE may survive in a Technology Instructions card.

WHY THIS EXISTS, AND WHY IT IS SHAPED THE OPPOSITE WAY ROUND
------------------------------------------------------------
Every other maths check in this repo names a BAD SHAPE and looks for it. Each
one therefore catches exactly the shape whoever wrote it had in front of them,
and nothing else. On 2026-09-20 the author found the same defect on screen four
separate times, in files the validator had just called clean:

    P(X = 1) as text            the rule was anchored on a literal "P(" and the
                                >= and <= forms are written as HTML entities, so
                                two thirds of them never matched
    E(X) as text                the rule was anchored on a literal "P", so the
                                expected value could not match it at all
    =1-BINOM.DIST(x,n,p,TRUE)   the function name was text and only the
                                arguments were built; the mixed-pipeline check
                                sees an expression reference inside the span and
                                calls the whole thing built
    1 - pbinom(x,n,p)           same, in R, SPSS and Desmos

Four patches to four patterns would have left a fifth shape for the author to
find. So this check is inverted: it does not look for maths. It REMOVES
everything that is allowed to be there and asserts that what remains is prose.

WHAT IS ALLOWED TO REMAIN, and nothing else:

  * anything already built -- <math>, @Expression[N], @Variable.NAME[COL]
  * the nine tool names and the card furniture
  * control names and screen labels, which must read the way the screen reads
    (JMP's "P(Success)", Rguroo's "Mean (lambda)", "No. of Trials")
  * positions -- row 3, column B, cell B4, q1, L1, C2, Value 1
  * keystrokes -- 2nd, ENTER, DISTR, TI-84

Whatever is left and still looks like mathematics is reported. A new shape
nobody has thought of is caught by default, which is the whole point: the
previous checks reported clean forever on shapes they were not written for.

    python tech_card_prose.py <file.json> [...]        exit 1 on a finding
"""
import html
import json
import re
import sys

MASK = [
    # Inline MathML is BUILT, so it masks to the same token as an expression
    # reference. Blanking it instead hid every relation that sits beside it:
    # "for x = <math><mn>0</mn></math>" left "for x =" with nothing after
    # the equals, so the relation pattern could not match. Found on screen,
    # 2026-09-20, in a chapter this guard had just called clean.
    (re.compile(r'<math.*?</math>', re.S), ' \x01 '),
    (re.compile(r'@Expression\[\d+\]'), ' \x01 '),
    (re.compile(r'@Variable\.[A-Za-z0-9_]+\[[A-Z]+\]'), ' \x01 '),
    # A twin's visual half (aria-hidden) followed straight by its spoken half is built: a reader hears
    # the sr-only text, not the code. Masked BEFORE the sr-only half goes, or "mass <- c(" + data + ")"
    # reads as a bare function call (8.3.RD1, 2026-11-23, once sr-only spans lost their inline style).
    (re.compile(r'<span aria-hidden="true">(?:(?!</span>).)*</span>(?=\s*<span class="sr-only")', re.S), ' \x01 '),
    (re.compile(r'<span class="sr-only"[^>]*>.*?</span>', re.S), ' '),
    # The standard-normal / binomial LOOKUP table in a Table tab is a reference
    # grid of baked numerals -- the same exception residual_maths_audit.py
    # makes. Its last cell sits against the @Variable after </table>, which
    # read as "a number against maths" (6.3.CQ3-CQ7, RD1, RD2, 2026-10-14).
    (re.compile(r'<table class="(?:qbx-)?zt".*?</table>', re.S), ' '),
    # the t-table excerpt (qbx-tt) is the same kind of lookup grid; residual_maths_audit.py already
    # exempts it. Its last cell sat against the TI-84 card header (8.2.RD1/RD2, 2026-12-07)
    (re.compile(r'<table class="qbx-tt".*?</table>', re.S), ' '),
    (re.compile(r'<style.*?</style>', re.S), ' '),
    (re.compile(r'<[^>]+>'), ' '),
]

# Screen labels and positions. These must read the way the tool's screen reads,
# so they are prose here even though they contain a digit or a bracket.
ALLOW = [
    re.compile(r'\bP\(Success\)'),                       # JMP field
    re.compile(r'\(lambda\)|lambda='),                   # Rguroo label; R argument
    re.compile(r'\bTI-8[34]\b|\b1-Var Stats\b|\b2nd\b'),  # keystrokes and tool names
    # Minitab/JMP menu items: "Stat > Basic Statistics > 1-Sample Z" (8.1.RD2, TB17-24, 2026-12-05);
    # Minitab writes "1 Proportion" and "1 Variance" with a space (8.4 and 8.5 templates, 2026-12-07)
    re.compile(r'\b[12][- ](?:Sample|Proportions?|Variances?)\b'),
    re.compile(r'\b(?:row|column|col|cell|step|part|chapter|lesson|Table|Value)\s+\w+',
               re.I),
    re.compile(r'\b[A-L]\d{1,3}\b'),                     # A1, B4, C2, L1
    re.compile(r'\bq[12]\b'),                            # JMP bound names
    # A single-letter VARIABLE followed by an English gloss -- "x (successes)",
    # "n (trials)", "p (success prob)". Correct as it stands: the letter is a
    # variable and the bracket holds words, not maths. 43 of these in chapter 5.
    re.compile(r'<?var>?[A-Za-z]</?var>?\s*\([a-z][a-z .]+\)'),
    re.compile(r'\b[A-Za-z]\s*\([a-z][a-z .]+\)'),
    # A screen label that names its own symbol -- Hawkes writes "Number of
    # trials (n)", "Probability of success (p)", "Value (x)". These must read
    # the way the screen reads.
    re.compile(r'\b(?:Number of|Probability of|Mean|Value|Size|Draws)[a-z ]*\(\s*\w+\s*\)',
               re.I),
]

# What still counts as mathematics once everything above is gone.
SUSPECT = [
    # A NUMERAL IN A SENTENCE IS NOT A FINDING. "Subtracting the cumulative
    # probability from 1 gives ..." is how the bank writes it in all 76 places
    # it occurs, and "press 1 - 2nd (-)" is a keystroke. A bare number is
    # reported only where it sits against maths -- beside an operator or beside
    # something already built. Reporting every numeral buried the real findings
    # under 28 false ones the first time this ran.
    # A function CALL has no space before its bracket: "c(", "dbinom(",
    # "PDF.BINOM(". An English phrase does: "Multiply by ( ... )", "Event count
    # in population (M)". Requiring the brackets to touch the name is what
    # separates the two, and it also leaves the house accessibility twin alone
    # -- inline MathML beside a spoken twin, whose brackets are prose around
    # maths that is already built.
    ('a function of something',
     re.compile(r'\b[A-Za-z][A-Za-z.]{0,12}\(\s*[^)\s][^)]{0,40}\)')),
    ('a typed formula',
     re.compile(r'=\s*[A-Za-z][A-Za-z.]{2,}\s*\(')),
    ('a number against maths',
     re.compile(r'(?:\x01|[-+*/=<>^])\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*(?:\x01|[-+*/=<>^])')),
]


# Checked on the text BEFORE the ALLOW list runs, because ALLOW removes the cell names and screen
# labels these two checks are about. A spoken twin (aria-hidden + sr-only) is masked first, so the
# house forms pass.
SCREEN = [
    # A screen label with a relation sign and no spoken twin: JMP "X > q", "q1 < X <= q2",
    # "Prob > |t|", "Prob>ChiSq". A reader says "X q" or "X greater q". JMP's Probability Options
    # (X > q, X <= q, q1 < X <= q2, X <= q1 OR X > q2) are ONE math expression (Elite 2026-11-20,
    # restated 7.2.RD1/RD2/TB32 2026-12-09), so they never reach this text check; other labels
    # (Prob > |t|) take the spoken twin (authoring rules 7d). A menu path between two words
    # ("Stat > Basic Statistics") is left alone.
    ('a relation sign in a screen label with no spoken twin',
     re.compile(r'(?<![A-Za-z])(?:[A-Za-z]|q[12]|Prob|\|[A-Za-z]\|)\s*(?:<=|>=|[<>≤≥])\s*'
                r'(?:[A-Za-z]|q[12]|0|\|[A-Za-z]\||[A-Z][a-z]*Sq)(?![A-Za-z])')),
    # Text the student types into a cell, written as plain prose: "In A2 type pop. mean (mu) and ...".
    # It goes in code formatting with a spoken twin so it reads as what to type (Elite 7.2.RD1,
    # 2026-12-08; Hala 'Yes, apply all'). A described entry ("type the data values") is not literal.
    ('typed cell text that is not in code formatting',
     re.compile(r'\b[Ii]n [A-L]\d{1,3},? type (?!the\b|a\b|each\b|your\b)([a-z][^\x01;]{0,40}?)'
                r'(?= and in [A-L]\d|\s*;|\s*\.\s|$)')),
]


# Checked on the RAW field (before the spoken twin is masked): JMP's Probability Options label is ONE
# math expression (Elite 2026-11-20; restated 7.2.RD1/RD2/TB32 2026-12-09), so "Probability Options</b>
# choose <b>..." in bold -- with or without a spoken twin -- is the 2026-12-08 form that split "X >" and "q"
# onto two lines. Right: "under <b>Probability Options</b> choose @Expression[n]".
RAW = [
    ('JMP Probability Options label not coded as one math expression',
     re.compile(r'Probability Options</b>\s*choose\s*<b>(?:<span aria-hidden="true">)?([^<]{1,30})')),
]


def masked(field: str) -> str:
    t = field[field.find('Technology Instructions'):]
    for pat, rep in MASK:
        t = pat.sub(rep, t)
    return re.sub(r'\s+', ' ', html.unescape(t))


def visible(field: str) -> str:
    t = masked(field)
    for pat in ALLOW:
        t = pat.sub(' ', t)
    return re.sub(r'\s+', ' ', t)


def check_screen_labels(data, out):
    """The SCREEN checks on a question dict; appends one line per finding (used by settled_rules.py)."""
    for si, step in enumerate(data.get('steps') or []):
        for key, val in step.items():
            if not isinstance(val, str) or 'Technology Instructions' not in val:
                continue
            raw = masked(val)
            for what, pat in SCREEN:
                for m in pat.finditer(raw):
                    out.append(f'steps[{si}].{key}: {what}: {m.group(0).strip()!r}')
            for what, pat in RAW:
                for m in pat.finditer(val):
                    out.append(f'steps[{si}].{key}: {what}: {m.group(1).strip()!r}')


class NotAQuestion(Exception):
    pass


def check(path):
    data = json.load(open(path, encoding='utf-8'))
    if not isinstance(data, dict):
        # A raw SCRAPE (a one-element array with a url field) saved into the
        # questions folder. It is not a writer question and has no fields to
        # check -- but it used to raise here, and a crash in the middle of a
        # run means every file after it is never looked at. Chapter 4 read
        # "clean" that way while 55 findings sat behind the crash.
        raise NotAQuestion(path)
    found = []
    for si, step in enumerate(data.get('steps') or []):
        for key, val in step.items():
            if not isinstance(val, str) or 'Technology Instructions' not in val:
                continue
            text = visible(val)
            for what, pat in SUSPECT:
                for m in pat.finditer(text):
                    found.append((f'steps[{si}].{key}', what, m.group(0).strip(),
                                  text[max(0, m.start() - 45):m.end() + 25].strip()))
            raw = masked(val)
            for what, pat in SCREEN:
                for m in pat.finditer(raw):
                    found.append((f'steps[{si}].{key}', what, m.group(0).strip(),
                                  raw[max(0, m.start() - 45):m.end() + 25].strip()))
            for what, pat in RAW:
                for m in pat.finditer(val):
                    found.append((f'steps[{si}].{key}', what, m.group(1).strip(),
                                  val[max(0, m.start() - 20):m.end() + 25].strip()))
    return found


def main(paths):
    bad = 0
    skipped = 0
    for p in paths:
        try:
            rows = check(p)
        except NotAQuestion:
            print(f'SKIP  {p.rsplit(chr(47), 1)[-1]} -- a raw scrape, not a writer question')
            skipped += 1
            continue
        name = p.rsplit('/', 1)[-1]
        if not rows:
            print(f'OK    {name}')
            continue
        bad += 1
        print(f'FOUND {name}: {len(rows)}')
        for label, what, hit, ctx in rows:
            print(f'   {label}: {what} left as text -- {hit!r}')
            print(f'      ...{ctx}...')
    if skipped:
        print(f'({skipped} file(s) skipped -- see above; they are NOT checked)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
