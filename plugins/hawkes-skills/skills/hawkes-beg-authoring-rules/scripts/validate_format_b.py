#!/usr/bin/env python3
"""Pre-flight validator for a Format B writer-input JSON.

Catches the failure modes that cost the most time:
  - array instead of single object (Format A confusion)
  - missing required top-level fields
  - non-UUID id-typed fields (-> 400 Bad Request)
  - wrong/absent _writerMode
  - non-empty iterations[] (Format B should ship empty)
  - tutor-header STANDARD violations (see check_tutor_standard) -> these are the
    rule that kept getting missed by hand; they are now hard ERRORS.
  - free-response steps left on the default 'Auto' text-box size
  - accessibility / markup standards from the 3.1.CQ6 NVDA review (Aug 2026):
    fixed table widths, a summary that duplicates the caption, a Copy Data button
    in a tutor field or not right-aligned, &bull; pseudo-lists, unlabeled <code>
    formulas, the generic "numeric answer for the question shown" restatement,
    and a GEE header missing its trailing <br />&nbsp;.
    See references/ACCESSIBILITY_MARKUP_STANDARDS.md.

Exit code 0 = clean (warnings allowed), 1 = errors found.

Usage:
    python validate_format_b.py question.json
"""
import html as _html
import json
import os
import re
import sys

# Tolerance checks live in their own module (tolerance_check.py, same folder) --
# they need per-iteration arithmetic over the variable columns, which is a
# different shape from the string checks here. Added 2026-08-27 after 6.3.TB5
# shipped Tolerance "0.0005" on a four-decimal step and NOTHING flagged it: the
# registry had 33 rules and none mentioned Tolerance, this file mentioned it
# once in a comment, and tech_answers.py has no json.load() at all.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from tolerance_check import check_tolerance
except ImportError:                                    # pragma: no cover
    def check_tolerance(data, errors, warnings, notes=None):       # noqa: ARG001
        warnings.append("tolerance_check.py not found — tolerance, distractor "
                        "collision and full-precision checks were SKIPPED")

# §1a's "copy the setup as is" half, which check_header_field() deliberately
# does NOT test (it checks informational completeness, not a verbatim copy).
# 6.3.TB5 shipped a setup split into two paragraphs in all nine tutor fields
# and passed, because every @Expression reference was still present.
try:
    from tutor_shape_check import check_tutor_shape
except ImportError:                                    # pragma: no cover
    def check_tutor_shape(data, errors, warnings):     # noqa: ARG001
        warnings.append("tutor_shape_check.py not found — the §1a Header shape "
                        "check was SKIPPED")

# Arithmetic on the values a tutor calculation shows (2026-10-19, DIS 4e 16.1.12).
try:
    from solution_arith_check import check_question as _arith_lines
except ImportError:                                    # pragma: no cover
    _arith_lines = None

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I
)
REQUIRED = [
    "questionId", "name", "folder", "difficulty", "scenario", "answerType",
    "questionStatement", "_writerMode", "variables", "iterations",
    "expressions", "visuals", "steps",
]

# The Header/Content DIVIDER Hawkes renders: two <br> with a newline between
# them. The first one in a tutor field splits Header (above) from Body (below).
# The HQ Writer and the bulk upload split at <br />\n<br />\n: the second break must END the line.
# "<br />\n<br />&nbsp;" is no divider and the Header goes blank (BEG4 4.1.CQ1_elite Solution, 2026-11-23).
DIVIDER = re.compile(r"<br\s*/?>\s*\n\s*<br\s*/?>[ \t]*\n")
# A paragraph break with NO newline. Valid inside body content, but if it is the
# ONLY separator in a tutor field there is no divider and the Header goes blank.
PARA_NObr = re.compile(r"<br\s*/?>[^\S\n]*<br\s*/?>(?!\s*\n)")
# Visual markup: a graph (SVG), a data table, or an image.
VISUAL = re.compile(r"<svg\b|<table\b|<img\b", re.I)
# A centered data display that renders a table/data via an expression or variable ref
# (e.g. <div style="text-align:center">@Expression[39]</div>). Counts as a visual.
DATA_DIV = re.compile(r'<div[^>]*text-align:\s*center[^>]*>\s*@(?:Expression|Variable)', re.I)

ASKED = "You were asked to"
REDIRECT_TAIL = "try again."

# -- §5b expression spacing -------------------------------------------------
# A centred expression div: the body is nothing but an @Expression/@Variable ref.
# Widget, table and figure divs are deliberately excluded.
# 2026-08-11: this pattern used to demand the exact string
# '<div style="text-align:center">'. Real files write
# '<div style="text-align:center;margin:8px 0;">', so it matched NOTHING and the
# whole of §5b was silently dead -- which is how the doubled-<br /> defect the QB
# editors flagged got through review. Match the style ATTRIBUTE, not one spelling
# of it, and tolerate the backslash-escaped quotes seen in raw JSON text.
EXPR_DIV = re.compile(
    r'<div[^>]*text-align:\s*center[^>]*>\s*'
    r'(?:@Expression\[\d+\]|@Variable\.\w+\[\w+\])\s*</div>')
# Something that already supplies the gap, on either side of the div.
BREAK_AHEAD = re.compile(r'\A\s*(?:<br\s*/?>|</?(?:p|div|ol|ul|table|h\d)\b)')
BREAK_BEHIND = re.compile(r'(?:<br\s*/?>|</(?:p|div|ol|ul|table|h\d)>)\s*\Z')
# --- §5b div spacing, corrected by QB editors 2026-08-11 -------------------
# The house form around a <div> is <br />&nbsp; in FRONT and a SINGLE <br />
# BEHIND. A <div> is block-level and already breaks the line, so a second <br />
# stacked on it opens a two-line gap. Two <br /> stays correct for ordinary
# lines with no div involved -- that is SEP_PARA and is unchanged.
NBSP_BEHIND = re.compile(r'<br\s*/?>\s*(?:&nbsp;|&#160;| )\s*\Z')
# Two breaks used as SPACING -- adjacent with NO newline between them.
# `[^\S\n]` (whitespace that is not a newline) is exactly what separates this
# from the Header/Body DIVIDER, which is '<br />\n<br />\n' WITH the newlines.
# Using \s* here matched the divider too, so a centred expression sitting at the
# end of a tutor Header looked like a spacing defect (15 false hits in
# 6.3.TB5) -- and "fixing" one would have destroyed the Header/Body split, the
# one thing in a tutor field that must not move.
DOUBLE_BEHIND = re.compile(r'<br\s*/?>[^\S\n]*<br\s*/?>[^\S\n]*\Z')
DOUBLE_AHEAD = re.compile(r'\A[^\S\n]*<br\s*/?>[^\S\n]*<br\s*/?>(?![^\S\n]*\n)')
SINGLE_AHEAD = re.compile(r'\A\s*<br\s*/?>')
# The divider, so the "no break at all" branch does not fire on it either.
DIVIDER_AHEAD = re.compile(r'\A\s*<br\s*/?>\s*\n\s*<br\s*/?>')
# --- §5c / §3 / §3a / §3b, added 2026-08-11 (all WARNING level) -----------
# <em> around exactly one character: a variable or a symbol wearing the wrong tag.
EM_SINGLE = re.compile(r'<em>\s*(?:[A-Za-z]|&[a-zA-Z]+;|&#x?[0-9A-Fa-f]+;)\s*</em>')

# §3, added 2026-08-13. A lone statistics letter with NO tag at all: "z-score",
# "x-value", "p-hat". EM_SINGLE catches the wrong tag; this catches no tag.
# Bound to the suffix on purpose -- a general single-letter check would fire on
# every "a" and "I" in ordinary prose and be switched off within a day. The
# lookbehind keeps it off "<var>z</var>-score" and off attribute values.
BARE_STAT_LETTER = re.compile(
    r'(?<![>\w-])([A-Za-z])-(score|scores|value|values|bar|hat)\b')
# \frac in display position. The house rule is \dfrac for a display fraction and
# \frac ONLY inside an exponent, so an exponent context is exempted below.
FRAC_DISPLAY = re.compile(r'\\frac\s*\{')
# "for the following" that runs straight into a colon, a tag or the end of the
# sentence instead of naming what follows.
FOLLOWING_NO_NOUN = re.compile(r'for the following\s*(?::|<|\.|&nbsp;|$)', re.I)

# ---------------------------------------------------------------------------
# SME review of BEG 4e 6.2.CQ2 / 6.2.CQ3 (Elite, 2026-08-13). Each of these was
# corrected by hand because no check existed. All WARNING while the back
# catalogue is cleaned up.
# ---------------------------------------------------------------------------

# Sub/superscript written as HTML instead of built in the Expression Builder.
# ORDINALS ARE EXEMPT and stay plain text with <sup> -- that is the standing
# house rule (copy_all item 18), and the ordinal exemption already exists
# further down for the Expression Builder check. Keep the two consistent.
SUBSUP_HTML = re.compile(
    r'<(su[pb])\b[^>]*>\s*(?!(?:st|nd|rd|th)\s*</su)([^<]{1,24})</\1>', re.I)
ORDINAL_SUP = re.compile(r'<sup>\s*(?:st|nd|rd|th)\s*</sup>', re.I)

# Plain-text maths in a prefix/suffix box. A prefix is rendered as-is, so an
# equation typed there never goes through MathML and is read glyph by glyph.
# A bare word or unit ("cm", "students") is fine -- an operator or a variable
# with an equals sign is not.
PREFIX_MATH = re.compile(r'(?:[=<>]|\\?[a-zA-Z]\s*=|[+*/^]|&[lg]e;|&plusmn;)')

# §11c-ii div spacing: <br /><nbsp> before an opening <div>, exactly one <br />
# after the close. Written up on 2026-08-11, never checked.
DIV_OPEN_NO_LEAD = re.compile(r'(?<!&nbsp;)(?<!&nbsp; )\s*<div\b', re.I)
DIV_LEAD_OK      = re.compile(r'<br\s*/?>\s*&nbsp;\s*<div\b', re.I)
# `[^\S\n]*` (whitespace that is not a newline), NOT `\s*` -- same distinction
# DOUBLE_BEHIND draws just above. SEP_PARA is two breaks with no newline between
# them; the Header/Body DIVIDER is '<br />\n<br />\n' WITH them. Written with
# `\s*` on 2026-08-11 and never called, so the bug stayed invisible: switching it
# on flagged 7 files whose </div> is simply the last thing in a tutor Header, and
# "fixing" one would have moved the Header/Body split.
DIV_CLOSE_EXTRA  = re.compile(r'</div>[^\S\n]*<br\s*/?>[^\S\n]*<br\s*/?>', re.I)
P_BEFORE_DIV     = re.compile(r'</p>\s*(?:<br\s*/?>\s*|&nbsp;\s*)*<div\b', re.I)

# A single <br /> between two runs of prose. House form is two.
SINGLE_BR_PARA = re.compile(
    r'[a-z0-9\)\]\.]\s*<br\s*/?>\s*(?!<br|&nbsp;|</|<div|<table|<ol|<ul)[A-Z]')

# A GEE that lists points with <br /> instead of <ol><li>.
GEE_BR_LIST = re.compile(r'(<br\s*/?>\s*[^<>\n]{12,}){3,}', re.I)

# A GEE header whose &nbsp; spacer is preceded by TWO breaks instead of one.
# Anchored on the &nbsp; so it cannot match ordinary prose spacing.
GEE_DOUBLE_BREAK = re.compile(r'<br\s*/?>\s*<br\s*/?>\s*&nbsp;\s*<br\s*/?>', re.I)

# The Solution closing by restating an answer it has already given.
ANSWER_RESTATED = re.compile(
    r'(?:therefore|thus|so)\s*,?\s*the\s+(?:correct\s+)?answer\s+is\b', re.I)

# --- the NOTE channel (added 2026-09-01) ----------------------------------
# A third severity below WARN, for a rule that is a JUDGMENT CALL rather than a
# defect. ratchet.py counts only lines beginning "WARN", so a NOTE is advisory
# by construction: it prints, it never blocks a commit, and it never enters a
# file's baseline.
#
# WHY: the closing-statement rule reached the bank as a WARN and two reviewers
# then gave opposite instructions on it -- Elite cut the closer from 6.2.CQ2
# (2026-08-13), the 6.4.RD5 reviewer asked for it (2026-09-01). Both are
# defensible: a closer that merely repeats the sentence above it is padding, a
# Solution that trails off without naming the answer is unfinished. Which one a
# given Solution is depends on how the preceding sentence reads, and no regex
# settles that. Enforcing either reading breaks questions the other reviewer
# approved, so the check reports and the author decides.
NOTES = []

# A Tutor Header that has turned into a solution step.
#
# NARROW ON PURPOSE. An early version matched "calculat\w+" and flagged 171
# files -- because "You were asked to CALCULATE the mean" is the standard
# opening, and the verb there is the QUESTION's, not a solution step. Only
# process markers count, and only after the opening sentence.
HEADER_IS_WORKING = re.compile(
    r'\b(?:first,|next,|then,|begin by|start by|substitut(?:e|ing)\b|'
    r'standardiz(?:e|ing)\b|we (?:calculate|compute|find|get|have)\b|'
    r'plug(?:ging)?\s+in\b|using the formula\b)', re.I)
# The opening restatement, which legitimately carries the question's own verb.
HEADER_OPENER = re.compile(r'^.*?for the following[^.]*\.', re.S | re.I)
EXPONENT_CTX = re.compile(r'\^\s*\{?\s*\\frac|\\(?:sup|text\{)[^}]*\\frac')
# A Greek entity loose in prose (not already inside <var>, MathML or an attribute).
GREEK_ENTITY = re.compile(
    r'&(?:alpha|beta|gamma|delta|epsilon|zeta|eta|theta|iota|kappa|lambda|mu|nu|'
    r'xi|pi|rho|sigma|tau|phi|chi|psi|omega|Gamma|Delta|Theta|Lambda|Xi|Pi|'
    r'Sigma|Phi|Psi|Omega);|&#x3[0-9A-Fa-f]{2};')
# Run-together calculator function names a screen reader truncates to the first
# word it recognises: "poissoncdf" is announced "Poisson".
RUNON_FUNC = re.compile(
    r'\b(?:poisson|normal|binom|geomet|hyper|t|F|invT|invNorm)(?:cdf|pdf)\b'
    r'|\binvNorm\b|\bnormalcdf\b', re.I)
# A rounding instruction, reused from ROUND_INSTR's vocabulary but matched loosely
# so "rounded to the nearest hundredth" counts as a repeat too.
ROUND_ANY = re.compile(
    r'round(?:ed|ing)?\b[^.<]{0,60}?(?:(?:\d+|one|two|three|four|five|six)\s+decimal place|nearest\s+\w+)', re.I)
# 2026-09-25: a precision is required. "Rounding to the wrong number of decimal
# places" is a GEE misconception, not a repeated instruction (3.1.CQ7), and it
# does not go stale when the accuracy changes.
# Both placements of the sentence: PLAIN in the Solution, LINKED in the Hint.
TECH_SENTENCE = re.compile(r'<p>You may also use (?:technology|<a\b)')
# §7: the retired axis label -- an italic x sitting at the RIGHT END of the axis
# line. Its coordinate depends on the viewBox (460, 520 and 580 wide all occur),
# so this is a geometry test, not a fixed x band: an earlier hardcoded "4xx"
# pattern silently missed 6.1's RD1/RD2, whose labels sit at x=540 and x=530.
ITALIC_X = re.compile(r'<text x="([\d.]+)"[^>]*font-style="italic"[^>]*>\s*x\s*</text>')
H_LINE = re.compile(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"')


def has_axis_label(svg):
    """True when an italic x sits within 20px of the axis line's right end.

    An italic x anywhere else on the axis is a CUTOFF TICK, which is the one
    use §7 still allows -- so distance from the axis end is what separates them.
    """
    ends = [float(c) for a, b, c, d in H_LINE.findall(svg) if abs(float(b) - float(d)) < 0.5]
    if not ends:
        return False
    right = max(ends)
    return any(abs(float(x) - right) <= 20 for x in ITALIC_X.findall(svg))
_SVG_TEXT = re.compile(r'<text\b([^>]*)>([^<]*)</text>')


def bell_curve_unlabelled(svg):
    """A bell curve with nothing at the axis end: no qbx-axislabel and no italic
    x (the cut-off-tick and "x = ..." title carve-outs, §7). A worded title
    below the tick row does NOT count (Hala, 2026-10-01: the axis end of
    3.2.CQ8 was still empty). "bell" must be a whole word: the old pattern
    matched aria-labelledby and flagged every figure."""
    if not re.search(r"\bbell|\bnormal (?:curve|distribution)", svg, re.I):
        return False
    if "qbx-axislabel" in svg or 'font-style="italic"' in svg:
        return False
    ticks = [t for _a, t in _SVG_TEXT.findall(svg)
             if re.fullmatch(r"[\u2212\-]?[\d.,]+", t.strip())]
    return bool(ticks)


# §7: an unknown cutoff must be an italic x, never a question mark.
QMARK_TICK = re.compile(r'<text\b[^>]*>\s*\?\s*</text>')
# The italic citation at the bottom of a stem. Belongs there and nowhere else.
SOURCE_LINE = re.compile(r'<em>\s*Source\s*:', re.I)
# §4b: platform classes stay untouched. Used to exempt native QGraph markup
# from the spacing rules, and to flag it being wrapped in a styling div.
QML_MARKUP = re.compile(r'qml_[a-z_]+')
QML_IN_DIV = re.compile(
    r'<div[^>]*style="[^"]*(?:text-align|width|margin|padding)[^"]*"[^>]*>\s*'
    r'(?:@Variable\.\w+\[\w+\]|<p class="qml_)', re.I)


def check_uuid(errors, label, val):
    if not (isinstance(val, str) and UUID_RE.match(val)):
        errors.append(f"bad UUID: {label} = {val!r}")


# A full stop that is NOT the end of a sentence. "the U.S. Census Bureau" and
# "Dr. Chen" both stop the naive scan one clause early.
_ABBREV = re.compile(r"(?:U\.S|U\.K|Dr|Mr|Mrs|Ms|St|Jr|Sr|etc|e\.g|i\.e|vs|Inc|"
                     r"No|Fig|approx|a\.m|p\.m|Ph\.D|[A-Z])\.$")
# A stop, optionally inside a closing quote, followed by space / markup / end.
_SENT_END = re.compile(r"[.!?](?:&rdquo;|&rsquo;|[”’\"'])?(?=\s|<|$)")


def _opening_sentence(hdr):
    """Index just past the header's FIRST real sentence, or None.

    Used by the tutor-header prose check. Skips abbreviation periods and keeps
    a closing quote with the sentence it belongs to.
    """
    for m in _SENT_END.finditer(hdr):
        plain = re.sub(r"<[^>]+>", "", hdr[:m.end()]).rstrip()
        if _ABBREV.search(plain):
            continue
        return m.end()
    return None


def tutor_header(value):
    """Return the Header region (text before the first divider)."""
    return DIVIDER.split(value, maxsplit=1)[0]


def visual_ref_set(data):
    """Refs like @Variable.VAR[E] for any variable column holding a graph/table/img."""
    refs = set()
    for v in data.get("variables", []) or []:
        if not isinstance(v, dict):
            continue
        name = v.get("name")
        cols = set()
        for row in v.get("set") or []:
            if isinstance(row, list):
                for ci, cell in enumerate(row):
                    if isinstance(cell, str) and VISUAL.search(cell):
                        cols.add(ci)
        for ci in cols:
            refs.add(f"@Variable.{name}[{chr(ord('A') + ci)}]")
    return refs


_COPY_BTN = re.compile(
    r'<div[^>]*>\s*<button[^>]*>\s*Copy\s*Data\s*</button>\s*</div>(?:\s*<br\s*/?>)?',
    re.I | re.S)
_CLIP_ATTR = re.compile(r'\s*data-clipboard-(?:source|target|transpose)="[^"]*"', re.I)


def copy_data_twins(data):
    """ref -> set of refs holding the SAME content minus the Copy Data button.

    §7 says the tutor repeats the <table> but NOT the button, so a question whose
    table is baked into a variable column authors TWO columns: the stem points at
    the one with the button, the tutor at its button-free twin. The header
    completeness scan compares @Variable tokens as literal strings, so obeying §7
    made it report the stem's column as a "missing given" -- a false positive on
    every correctly-fixed file (3.3.TB6, 3.3.TB8, 3.3.TB5,7,9; 2026-09-08).
    """
    def norm(cell):
        if not isinstance(cell, str):
            return None
        return re.sub(r"\s+", " ", _CLIP_ATTR.sub("", _COPY_BTN.sub("", cell))).strip()

    twins = {}
    for v in data.get("variables", []) or []:
        if not isinstance(v, dict):
            continue
        name = v.get("name")
        rows = [r for r in (v.get("set") or []) if isinstance(r, list)]
        if not rows:
            continue
        width = max(len(r) for r in rows)
        cols = {}
        for ci in range(width):
            sig = tuple(norm(r[ci]) if ci < len(r) else None for r in rows)
            if not any(x for x in sig):
                continue
            cols.setdefault(sig, []).append(ci)
        for sig, idxs in cols.items():
            if len(idxs) < 2:
                continue
            refs = {f"@Variable.{name}[{chr(ord('A') + ci)}]" for ci in idxs}
            for r in refs:
                twins.setdefault(r, set()).update(refs - {r})
    return twins


_VAR_TOKEN = re.compile(r'@Variable\.(\w+)\[(\w+)\]')
_MATH_WRAP = re.compile(r'(?is)^\s*<math\b[^>]*>\s*|\s*</math\s*>\s*$')


def _var_cells(data):
    """(name, COL) -> list of that column's cells, one per iteration row."""
    cells = {}
    for v in data.get("variables", []) or []:
        if not isinstance(v, dict):
            continue
        name = v.get("name")
        rows = [r for r in (v.get("set") or []) if isinstance(r, list)]
        if not rows:
            continue
        for ci in range(max(len(r) for r in rows)):
            col = chr(ord("A") + ci) if ci < 26 else None
            if col is None:
                continue
            cells[(name, col)] = [
                r[ci] if ci < len(r) and isinstance(r[ci], str) else ""
                for r in rows]
    return cells


def header_given_reaches(data):
    """(head, ref) -> True when `ref`'s VALUE is on the tutor screen already.

    §1a is informational completeness, and this scan tested it by comparing
    tokens as literal strings. That misses the commonest correct shape: the
    given is a row of the data table, the header reproduces that table by
    referencing its variable column, and the stem names the same number through
    the Expression Builder. The token never matches, so a header that carries
    EVERY given reported five of them missing (2026-09-08, 3.3.RD2 -- the mean
    250, the SD 50, the district score var[C] and the percentile var[D] all sit
    in var[J]'s <td> cells, which the header prints verbatim).

    So expand the header: substitute each @Variable.NAME[COL] it contains with
    that column's cell, resolve the wanted @Expression[N] to its built MathML
    with the same substitution, and ask whether the built form is THERE.

    Deliberately narrow:
      * the comparison is the expression's own MathML, not its digits, so a
        number that merely happens to appear in the table does not count;
      * it must hold in EVERY iteration row, so a value that coincides in one
        iteration and not the rest is still reported;
      * only columns the header actually references are expanded.
    """
    cells = _var_cells(data)
    nrows = max((len(v) for v in cells.values()), default=0)
    forms = {}
    for e in data.get("expressions", []) or []:
        if isinstance(e, dict) and isinstance(e.get("index"), int):
            forms[e["index"]] = _MATH_WRAP.sub("", e.get("mathml") or "")

    def sub_row(text, i):
        return _VAR_TOKEN.sub(
            lambda m: (cells.get((m.group(1), m.group(2))) or [""] * nrows)[i]
            if (m.group(1), m.group(2)) in cells else m.group(0),
            text)

    def reaches(head, ref):
        if not nrows:
            return False
        m = re.fullmatch(r'@Expression\[(\d+)\]', ref)
        if not m:
            return False                       # @Variable refs: twins own those
        built = forms.get(int(m.group(1)))
        if not built or not built.strip():
            return False
        for i in range(nrows):
            want = re.sub(r"\s+", " ", sub_row(built, i)).strip()
            have = re.sub(r"\s+", " ", sub_row(head, i))
            if not want or want not in have:
                return False
        return True

    return reaches


def prev_answer_var_refs(data):
    """si -> the variable refs a step's ShowPreviousStepAnswer puts on screen.

    When a step sets ShowPreviousStepAnswer the platform prints the earlier
    step's answer above the tutor, so a given the stem restates as that answer
    is not missing from the Header -- it is supplied. 3.3.RD2 step 1 restates
    part 1's z-score as @Expression[1] ("z = var[E]"), and var[E] IS step 0's
    correct answer (2026-09-08).

    Deliberately narrow: only the CORRECT answers of STRICTLY EARLIER steps,
    only when the step itself declares ShowPreviousStepAnswer.
    """
    out = {}
    seen = set()
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        meta = step.get("metadata") or {}
        flag = meta.get("ShowPreviousStepAnswer", step.get("ShowPreviousStepAnswer"))
        out[si] = set(seen) if str(flag).lower() == "true" else set()
        for a in step.get("answers") or []:
            if not isinstance(a, dict) or not a.get("isCorrect"):
                continue
            for tb in a.get("textBoxes") or []:
                if not isinstance(tb, dict):
                    continue
                for part in (tb.get("value"), tb.get("prefix"), tb.get("suffix")):
                    if not isinstance(part, str):
                        continue
                    for nm, col in re.findall(r'\\?variable\[(\w+)\]\[(\w+)\]',
                                              part):
                        seen.add("@Variable.%s[%s]" % (nm, col))
                    seen.update(_VAR_TOKEN.findall(part) and
                                ["@Variable.%s[%s]" % t
                                 for t in _VAR_TOKEN.findall(part)])
    # A sign column + magnitude column split from a shown answer column (the
    # MIXED_SIGN form, Elite 6.2.CQ4 2026-11-12) prints the same value, so it
    # is shown too: 3.3.RD2_v4 Part 2's "z = sign magnitude" (2026-11-12).
    derived = {}
    for v in data.get("variables") or []:
        if not (isinstance(v, dict) and v.get("type") == "Set" and v.get("set")):
            continue
        rows = [r for r in v["set"] if isinstance(r, list)]
        if not rows:
            continue
        width = min(len(r) for r in rows)
        cols = [[str(r[i]).strip() for r in rows] for i in range(width)]
        for i, c in enumerate(cols):
            mag = [x.lstrip("-−") for x in c]
            sgn = ["−" if x.startswith(("-", "−")) else "" for x in c]
            if mag == c:
                continue
            key = "@Variable.%s[%s]" % (v.get("name"), _col_name(i))
            for j, c2 in enumerate(cols):
                if j != i and (c2 == mag or c2 == sgn):
                    derived.setdefault(key, set()).add(
                        "@Variable.%s[%s]" % (v.get("name"), _col_name(j)))
    for si in out:
        for k in list(out[si]):
            out[si] |= derived.get(k, set())
    return out


def check_tutor_standard(data, errors, warnings):
    """Enforce the Hawkes tutor STANDARD:

    GEE / Hint / Solution / SBS header  ->  first paragraph (the Header) must
        start with "You were asked to ..." AND, if the question shows a graph
        or table, that graph/table must appear in the Header (not only the body).
    Per-distractor EE  ->  must NOT carry the "You were asked to" header, must
        NOT repeat the graph/table, and should close with "... try again."
    """
    vrefs = visual_ref_set(data)
    _twins = copy_data_twins(data)
    _reaches = header_given_reaches(data)
    _prev_ans = prev_answer_var_refs(data)
    _expr_vars = {}
    for _e in data.get("expressions", []) or []:
        if isinstance(_e, dict) and isinstance(_e.get("index"), int):
            _expr_vars[_e["index"]] = {
                "@Variable.%s[%s]" % t
                for t in _VAR_TOKEN.findall(_e.get("mathml") or "")}

    def has_visual(text):
        return bool(VISUAL.search(text)) or bool(DATA_DIV.search(text)) or any(r in text for r in vrefs)

    # A per-distractor EE may centre a FORMULA on its own line (Elite 4.6.RD1, 2026-11-05: "the formula
    # or rule that gives the correct answer, centred on its own line"). Only a centred expression that is
    # a data display (no relation in it) counts as repeating the graph/table. Before 2026-11-20 every
    # centred @Expression counted, so a multiple-choice EE could not follow the centring rule at all
    # (6.4.RD1-RD3, CQ2, CQ3: WARN inline vs ERROR centred).
    _expr_val = {e["index"]: (e.get("value") or "") for e in (data.get("expressions") or [])
                 if isinstance(e, dict) and isinstance(e.get("index"), int)}
    _CENTRED_EXPR = re.compile(r'<div[^>]*text-align:\s*center[^>]*>\s*@Expression\[(\d+)\]\s*</div>', re.I)

    def ee_has_visual(text):
        if VISUAL.search(text) or any(r in text for r in vrefs):
            return True
        if not DATA_DIV.search(text):
            return False
        for m in DATA_DIV.finditer(text):
            frag = text[m.start():m.start() + 200]
            cm = _CENTRED_EXPR.match(frag)
            if not cm:
                return True
            v = _expr_val.get(int(cm.group(1)), "")
            if not re.search(r"=|\\(?:approx|le|ge|lt|gt|neq|leq|geq)\b|[<>]", v):
                return True
        return False

    _hdr_stmt = {"cur": "", "si": None}

    def check_header_field(label, value, stmt_has_visual):
        _stmt_for_header = _hdr_stmt["cur"]
        if not (isinstance(value, str) and value.strip()):
            return
        if not DIVIDER.search(value):
            errors.append(f"{label}: no Header/Body divider "
                          f"('<br />\\n<br />\\n') — Header will be blank")
        # RULE sep-para (added 2026-08-19). The divider is used ONCE per tutor
        # field; every other paragraph break is SEP_PARA '<br /><br />'. This
        # had no check at all despite being documented in four places, which is
        # why a sweep promoted 726 SEP_PARA breaks into dividers and nothing
        # failed. A second divider renders an extra rule and, if it lands above
        # the intended split, moves the Header.
        extra = len(DIVIDER.findall(value)) - 1
        if extra > 0:
            errors.append(f"{label}: {extra} extra Header/Body divider(s) — "
                          f"SEP is used ONCE per tutor field; a paragraph break "
                          f"in the body is SEP_PARA '<br /><br />' (§5)")
        head = tutor_header(value)
        if not head.lstrip().startswith(ASKED):
            errors.append(f"{label}: Header must start with '{ASKED} ...'")
        # RULE tutor-header-self-sufficient (author ruling, 2026-08-19).
        # On the tutor screen the student can NO LONGER SEE THE QUESTION, so the
        # Header has to stand on its own. It may paraphrase -- what it may not do
        # is LOSE anything: every given the stem states, the figure, and the task.
        # So the test is informational completeness, not a verbatim copy.
        # 6.2.RD1 failed it by dropping the whole MIT/ChatGPT scenario and
        # keeping only the numbers; 6.3.CQ3 passes while rewording, because the
        # mean, SD, interval and figure are all still there.
        if _stmt_for_header:
            # A reference inside the ROUNDING INSTRUCTION or the SOURCE LINE is
            # not a "given" the Header owes the student. §1 rule 6 says the
            # rounding instruction must NOT be repeated in a tutor field, and §8
            # says the source appears once in the stem and never in a tutor — so
            # a Header that omits them is obeying two other rules, not losing
            # information. Counting them fired on 6.3.TB5, 6.4.RD1/RD2 and
            # 6.4.RD5/RD6 the moment their numbers went through the Expression
            # Builder, which is the opposite of the intended incentive.
            # (2026-08-25.)
            _scan = re.sub(r'(?is)Round(?:ed)?\s+your\s+answer.*?(?:\.|$)', ' ',
                           _stmt_for_header)
            _scan = re.sub(r'(?is)<small>.*?</small>|<em>\s*Source:.*?</em>', ' ',
                           _scan)
            want = set(re.findall(r"@(?:Expression\[\d+\]|Variable\.\w+\[\w+\])",
                                  _scan))
            # 2026-09-08: a given can reach the Header by VALUE rather than
            # by token -- printed in the data table the Header reproduces, or
            # printed by ShowPreviousStepAnswer. See header_given_reaches /
            # prev_answer_var_refs for why each is narrow.
            _shown = _prev_ans.get(_hdr_stmt["si"], set())
            def _col_cells(ref, _data=data):
                _pm = re.fullmatch(r"@Variable\.(\w+)\[([A-Z]+)\]", ref)
                if not _pm:
                    return None
                for _v in _data.get("variables") or []:
                    if _v.get("name") == _pm.group(1):
                        _ci = 0
                        for _ch in _pm.group(2):
                            _ci = _ci * 26 + ord(_ch) - 64
                        return [str(r[_ci - 1]) if _ci - 1 < len(r) else "" for r in (_v.get("set") or [])]
                return None
            # a column whose every cell is a whole source line is the source, not a given
            # (Hala, 2026-12-22, BEG 4e 1.3.RD3)
            want = {w for w in want
                    if not (any(_col_cells(w) or []) and all(_SOURCE_CELL.match(c) for c in _col_cells(w) if c))}
            def _same_figure_copy(w, _head):
                _a = _col_cells(w)
                if not _a or not all("<img" in c or "<svg" in c for c in _a):
                    return False
                _norm = lambda c: re.sub(r'\b(id|aria-describedby)="[^"]*"', "", c)
                for _t in set(re.findall(r"@Variable\.\w+\[\w+\]", _head)):
                    _b = _col_cells(_t)
                    if _t != w and _b and len(_b) == len(_a) and all(_norm(x) == _norm(y) for x, y in zip(_a, _b)):
                        return True
                return False
            def _supplied(w, _head=head, _shown=_shown):
                if w in _head:
                    return True
                if any(t in _head for t in _twins.get(w, ())):
                    return True
                if _reaches(_head, w):
                    return True
                # a tutor copy of a figure column: the same cells except the description id, so a
                # screen reader on the tutor screen reads its own description (BEG 3e 2.3.8, 2026-11-19)
                if _same_figure_copy(w, _head):
                    return True
                _m = re.fullmatch(r"@Expression\[(\d+)\]", w)
                # A built statement that STARTS with the asked-about expression
                # carries it: "P(E) = 0.5" in the opener supplies "P(E)" (4.1.RD1
                # Part 2, 2026-09-25, where the Part 1 result moved into the opener).
                if _m:
                    _xv = {str(_e.get("index")): (_e.get("value") or "").replace(" ", "")
                           for _e in data.get("expressions") or []}
                    _want_v = _xv.get(_m.group(1), "")
                    if _want_v and any(
                            _xv.get(_i, "").startswith(_want_v + "=")
                            for _i in re.findall(r"@Expression\[(\d+)\]", _head)):
                        return True
                if _m and _shown:
                    _uses = _expr_vars.get(int(_m.group(1)))
                    if _uses and _uses <= _shown:
                        return True
                return False
            # A pronoun column (him / her / they) is grammar, not a given: the
            # opener names the person instead (3.2.TB39/TB42, 2026-09-25).
            _PRON = {"he", "she", "him", "her", "his", "hers", "they", "them",
                     "their", "theirs"}
            def _is_pronoun_ref(w, _data=data):
                _pm = re.fullmatch(r"@Variable\.(\w+)\[([A-Z]+)\]", w)
                if not _pm:
                    return False
                for _v in _data.get("variables") or []:
                    if _v.get("name") != _pm.group(1):
                        continue
                    _ci = 0
                    for _ch in _pm.group(2):
                        _ci = _ci * 26 + ord(_ch) - 64
                    _ci -= 1
                    _cells = [r[_ci] for r in (_v.get("set") or []) if _ci < len(r)]
                    return bool(_cells) and all(
                        str(c).strip().lower() in _PRON for c in _cells)
                return False
            missing = sorted(w for w in want
                             if not _supplied(w) and not _is_pronoun_ref(w))
            if missing:
                warnings.append(
                    f"{label}: Header is missing {len(missing)} given(s) the "
                    f"question states — {', '.join(missing[:4])}"
                    f"{' …' if len(missing) > 4 else ''}. The tutor screen hides "
                    f"the question, so the Header must carry ALL of it "
                    f"(TUTOR_HEADER_STANDARD §1a)")
        if stmt_has_visual and not has_visual(head):
            errors.append(f"{label}: the graph/table must be IN the Header "
                          f"(after '{ASKED} ...'), not only in the body")
        # TUTOR_HEADER_STANDARD rule 1: the connector is "for the following"
        # AND a noun follows it -- "for the following information.",
        # "... data.", "... sample." A bare "for the following:" leaves the
        # sentence hanging and reads as a dangling colon. Specified since the
        # standard was written, never checked, so ~60 survive in the bank.
        m = FOLLOWING_NO_NOUN.search(head)
        if m:
            warnings.append(f"{label}: 'for the following' with no noun after "
                            f"it ({m.group(0).strip()[:40]!r}) — the standard is "
                            f"'for the following <information/data/sample>.' "
                            f"(TUTOR_HEADER_STANDARD rule 1)")
        # ... and an opener with NO connector at all ("You were asked to find the
        # cutoff value." then the setup). Elite added ", for the following
        # information." by hand to 7 Chapter 6 questions; our JSON never had it, so
        # every sync reverted them (ch6 audit, 2026-11-09).
        _first = re.split(r'<br\s*/?>', head, maxsplit=1)[0]
        if _first.lstrip().startswith(ASKED) and "for the following" not in _first:
            warnings.append(f"{label}: tutor opener has no connector -- end the first "
                            f"sentence ', for the following information.' "
                            f"(TUTOR_HEADER_STANDARD rule 1; Elite, Chapter 6, 2026-11-09)")
        # The Header restates the question and names what must be found. It is
        # NOT the first step of the solution: the moment it says "First,
        # standardize…" the student is being given working before they have
        # been reminded what was asked. (Elite, 2026-08-13.)
        plain_head = _strip_tags(head)
        # Skip the "You were asked to <verb> … for the following <noun>."
        # opener; its verb belongs to the question.
        body_of_head = HEADER_OPENER.sub('', plain_head, count=1)
        m = HEADER_IS_WORKING.search(body_of_head)
        # A working-word the header INHERITED from the stem is not the header
        # writing out a solution step -- §1a/§15a require the setup to be
        # copied verbatim, so the word is the scenario's own verb and obeying
        # the copy rule is what triggered this. 3.3.TB39's scenario is literally
        # "<name> is standardizing the <stat> of the <n> <units>", and all three
        # tutor fields were reported for repeating it (2026-09-08).
        #
        # Deliberately narrow: the EXACT matched phrase must appear in the
        # statement, so a header that adds "First, standardize ..." to a stem
        # that only says "standardizing" still fires.
        if m and _stmt_for_header:
            if m.group(0).lower() in _strip_tags(_stmt_for_header).lower():
                m = None
        if m:
            warnings.append(f"{label}: the Tutor Header reads like a solution "
                            f"step ({m.group(0)!r}) — the Header carries only "
                            f"the question's information and what must be "
                            f"found, never the calculation "
                            f"(TUTOR_HEADER_STANDARD)")

    def check_gee_filler(label, value, stmt_has_visual):
        """A MULTIPLE-CHOICE step's GEE never triggers -- the student always
        lands on the chosen distractor's own EE -- so its BODY is a single
        safety-net sentence rather than a full explanation.

        The HEADER still applies. The writer splits a tutor field on the FIRST
        '<br />\n<br />\n'; with no divider the split yields parts.length == 1
        and Header is left EMPTY (see the writer, patchPayload* -> writeScopeField).
        A bare one-liner therefore ships a question whose GEE header is blank.
        Shape: <You were asked to ... full statement><br />&nbsp;<SEP><one sentence>."""
        if not (isinstance(value, str) and value.strip()):
            return
        check_header_field(label, value, stmt_has_visual)
        body = DIVIDER.split(value, 1)
        body = body[1] if len(body) > 1 else ""
        if len(re.sub(r"<[^>]+>", "", body).strip()) > 200:
            warnings.append(f"{label}: a multiple-choice GEE body should be one "
                            f"safety-net sentence -- it never triggers")

    def check_ee_field(label, value):
        if not (isinstance(value, str) and value.strip()):
            return
        if value.lstrip().startswith(ASKED):
            errors.append(f"{label}: per-distractor EE must NOT use the "
                          f"'{ASKED}' header")
        if ee_has_visual(value):
            errors.append(f"{label}: per-distractor EE must not repeat the "
                          f"graph/table")
        # The closing sentence is often baked into the variable column, so the
        # field itself is just "@Variable.VAR[H]". The tail cannot be judged from
        # here -- warning anyway produced 10 false positives across 6.1.
        if re.search(r"@Variable\.\w+\[\w+\]\s*$", value.rstrip()):
            pass
        elif not value.rstrip().endswith(REDIRECT_TAIL):
            warnings.append(f"{label}: EE should end with '... {REDIRECT_TAIL}'")

    # In multiStepMixed the shared scenario/graph lives in questionHeader (shown
    # above every step's tutor panel), so a step's tutor header must still carry it.
    qh_visual = has_visual(data.get("questionHeader", "") or "")
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        stmt = step.get("questionStatement", "") or ""
        sv = has_visual(stmt) or qh_visual
        # the stem this step's tutor Header must carry in full (§1a)
        _hdr_stmt["cur"] = stmt or (data.get("questionHeader") or "")
        # 2026-09-16 (2.2.TB7). In a multi-step question a statement that is ONE
        # variable reference is the step's ask, not a given: §1a puts the ask in
        # the paraphrase and the setup comes from questionHeader. Counting the
        # token as a missing given told the author to put back the very repeat
        # the reviewer had asked to remove.
        if data.get("_writerMode") == "multiStepMixed" and _variable_ask_token(data, stmt):
            _hdr_stmt["cur"] = data.get("questionHeader") or ""
        _hdr_stmt["si"] = si

        for f in ("hint", "solution"):
            check_header_field(f"steps[{si}].{f}", step.get(f), sv)

        # explainError = GEE. Shape depends on the step's answer type.
        # A select-all (Checkbox) step with no per-answer EEs is the exception:
        # the student can pick any mix of choices, so the General Error
        # Explanation IS what they see and carries a full body (Elite,
        # 2.4.TB27, 2026-09-17).
        _ans = step.get("answers") or []
        _select_all_gee = (sum(1 for a in _ans if a.get("isCorrect")) > 1 and
                           not any((a.get("explainError") or "").strip() for a in _ans))
        if step.get("answerType") == "multipleChoice" and not _select_all_gee:
            check_gee_filler(f"steps[{si}].explainError",
                             step.get("explainError"), sv)
        if (step.get("answerType") == "multipleChoice"
                and sum(1 for a in _ans if a.get("isCorrect")) > 1):
            if any((a.get("explainError") or "").strip() for a in _ans):
                warnings.append(f"steps[{si}]: a select-all step uses ONE General "
                                f"Error Explanation -- leave every per-answer EE "
                                f"empty (EE_GEE_SBS_RULES, Elite 2.4.TB27)")
            _g = DIVIDER.split(step.get("explainError") or "", 1)
            _gb = re.sub(r"<[^>]+>", "", _g[1] if len(_g) > 1 else "").strip()
            if len(_gb) < 120:
                warnings.append(f"steps[{si}].explainError: a select-all step's "
                                f"General Error Explanation needs a full body "
                                f"listing the common mistakes, not the "
                                f"one-sentence safety net")
        else:
            check_header_field(f"steps[{si}].explainError",
                               step.get("explainError"), sv)

        if step.get("stepByStepHeader"):
            # Shared SBS header: carries the scenario/graph above every sub-step.
            sbh = step["stepByStepHeader"]
            # Look in the WHOLE field, not just before the divider. Unlike a
            # GEE/hint/solution -- where the writer shows the Header on its own
            # and a figure stranded in the Body is invisible -- the SBS header
            # is displayed entire above every sub-step. Requiring the figure
            # before the divider failed 6.2.CQ2, whose header reads "You were
            # asked to ... for the following information." | "Scores on X are
            # normally distributed with ..." + figure. The figure follows the
            # words that introduce it, which is correct.
            if sv and not has_visual(sbh):
                errors.append(f"steps[{si}].stepByStepHeader: graph/table must "
                              f"appear in the SBS header")

        for ssi, ss in enumerate(step.get("stepByStep", []) or []):
            if not isinstance(ss, dict):
                continue
            for f in ("hint", "solution"):
                check_header_field(f"steps[{si}].stepByStep[{ssi}].{f}",
                                   ss.get(f), sv)
            if ss.get("answerType") == "multipleChoice":
                check_gee_filler(f"steps[{si}].stepByStep[{ssi}].explainError",
                                 ss.get("explainError"), sv)
            else:
                check_header_field(f"steps[{si}].stepByStep[{ssi}].explainError",
                                   ss.get("explainError"), sv)
            if ss.get("answerType") == "multipleChoice":
                for ai, a in enumerate(ss.get("answers", []) or []):
                    if isinstance(a, dict) and not a.get("isCorrect"):
                        check_ee_field(
                            f"steps[{si}].stepByStep[{ssi}].answers[{ai}].EE",
                            a.get("explainError", ""))

        if step.get("answerType") == "multipleChoice":
            for ai, a in enumerate(step.get("answers", []) or []):
                if isinstance(a, dict) and not a.get("isCorrect"):
                    check_ee_field(f"steps[{si}].answers[{ai}].EE",
                                   a.get("explainError", ""))


def _iter_text_fields(data):
    """Yield (label, text) for every authored HTML field, plus variable cells."""
    for k in ("questionStatement", "questionHeader"):
        if isinstance(data.get(k), str):
            yield k, data[k]
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        for k in ("questionStatement", "questionTemplate", "hint", "solution",
                  "explainError", "stepByStepHeader"):
            if isinstance(step.get(k), str):
                yield f"steps[{si}].{k}", step[k]
        for bi, sbs in enumerate(step.get("stepByStep", []) or []):
            if not isinstance(sbs, dict):
                continue
            for k in ("instruction", "hint", "solution", "explainError"):
                if isinstance(sbs.get(k), str):
                    yield f"steps[{si}].stepByStep[{bi}].{k}", sbs[k]
        for ai, a in enumerate(step.get("answers", []) or []):
            if isinstance(a, dict) and isinstance(a.get("explainError"), str):
                yield f"steps[{si}].answers[{ai}].EE", a["explainError"]
    for vi, v in enumerate(data.get("variables", []) or []):
        for ri, row in enumerate((v or {}).get("set", []) or []):
            for ci, cell in enumerate(row or []):
                # Tables AND figures. The bell curves are baked into variable
                # columns and injected with @Variable.VAR[X]; before Aug 2026
                # this only yielded "<table" cells, so every graph in the bank
                # skipped the §7 and accessibility checks entirely — 104 unnamed
                # SVGs in lesson 6.4 alone went unreported.
                # Same trap, third shape: the per-iteration table highlight is a
                # bare <style> + announcement with no <table> and no <svg> in the
                # cell at all, so §4a would have gone blind on exactly the column
                # it polices.
                # BOTH class families and the bare highlight <style>: matching
                # only "qbx-zthl" repeated the very mistake the note above
                # describes -- Chapter 6 uses the LEGACY unprefixed "zthl", so
                # 23 files with 51 highlighted cells stayed invisible to §4a.
                # Same trap, FOURTH shape (2026-08-21): once the announcement
                # moved into the <caption>, it split out of the <style> cell
                # into its own column -- a bare visually-hidden <span> with no
                # <table>, no <svg>, no class and no nth-child. §4a then read the
                # style column as "highlighted, never announced" and reported a
                # correctly-fixed question as broken, once per iteration. The
                # sr-only clip-path is the signature of a spoken text node in a
                # variable column, which is exactly what we need to see.
                if isinstance(cell, str) and ("<table" in cell or "<svg" in cell
                                              or re.search(r'\bzthl\b', cell)
                                              or "nth-child" in cell
                                              or "clip-path" in cell):
                    yield f"variables[{vi}].set[{ri}][{chr(65+ci)}]", cell


# Any table, however it is classed. DT_BLOCK below requires class="data-table",
# which a hand-built lookup excerpt does not carry -- 5.3.TB7-10's Table F block
# is <table style="border-collapse:..."> and so escaped every §4 table check.
ANY_TABLE = re.compile(r'<table\b[^>]*>.*?</table>', re.S | re.I)
DT_BLOCK = re.compile(r'<table[^>]*class="[^"]*data-table[^"]*"[^>]*>.*?</table>',
                      re.S)
# A REFERENCE table -- the standard normal / t / chi-square lookup a student
# reads FROM, not question data they compute WITH. Its cells are published
# constants, so the Expression-Builder rule does not apply: putting a z-table's
# 10 cumulative probabilities through the builder would be meaningless. Newer
# questions render these as class="zt" (which DT_BLOCK never matched); older
# ones use class="data-table", which is why 6.2.CQ2 reported 16 false errors.
# NOTE 2026-09-03: the opening tag must allow ATTRIBUTES. A bare "<caption>" did
# not match 5.3.TB7-10's <caption style="font-size:11px;...">Table F excerpt—
# Poisson …</caption>, so its Table F block counted as a DATA table. Combined
# with DT_BLOCK requiring class="data-table" (which a hand-built excerpt does not
# carry) that table was invisible to every §4 and §0a check at once.
# EXTENDED 2026-09-09. The caption is not the only tell: 5.3.TH4's Poisson
# cumulative table is <table class="zt"> with NO caption at all, so it read as a
# DATA table and check_table_cell_expressions errored on its P(X <= x) header --
# a false positive on a table whose cells are published constants. The code
# comment above already noted that newer questions use class="zt"; the pattern
# never actually looked for it.
REFERENCE_TABLE = re.compile(
    r'<table\b[^>]*class="[^"]*\bzt\b[^"]*"'
    r"|<caption\b[^>]*>[^<]*\b(?:standard normal|z-table|t-distribution|t table|"
    r"chi-square|critical value|cumulative binomial|binomial probabilit|"
    r"table [a-z]\b|poisson)\b", re.I)
RAW_TD_NUM = re.compile(r'<td>\s*[\d][\d,\.]*\s*</td>')
# A <td> holding MATHEMATICAL content that is not Expression-Builder MathML.
# RAW_TD_NUM only caught bare numbers, so an inequality cell like
# "<td>1.5 &lt; x &le; 2</td>" slipped through -- 6.1.CQ8 had 60 of them while
# its probability column was already wrapped. A range is numbers, operators and
# a variable: §2 applies to it exactly as much as to a bare number.
# NOTE the character class deliberately excludes a bare '<' and '>'. They were in
# it originally, which made the regex match the '<' of a nested TAG: a cell like
# <td><img alt="\u2026histogram\u2026" src="https://\u20264491122aec\u2026"> matched because '<' hit
# the class and the URL supplied the digit. Every 2.2.CQ2 illustration cell was
# reported as "a mathematical expression as plain text" (2026-08-12). In HTML a
# real less-than inside cell text is always encoded, so the entities below are
# the only correct spelling; a literal '<' is markup, never maths.
RAW_TD_MATH = re.compile(
    r'<td>(?![^<]*<math)([^<]*(?:&lt;|&gt;|&le;|&ge;|&plusmn;|[=\u2264\u2265])'
    r'[^<]*\d[^<]*|[^<]*\d[^<]*(?:&lt;|&gt;|&le;|&ge;|[=\u2264\u2265])[^<]*)</td>')
BTN_BELOW_DIVIDER = re.compile(
    r'</table>\s*(?:<br\s*/?>\s*)+(?:<(?:p|div)[^>]*>\s*)?'
    r'<button[^>]*data-clipboard-target')
# The house wrapper: <div style="text-align:right"> (inline, not a utility class —
# it survives the Bootstrap text-right -> text-end rename). A class is accepted too.
BTN_RIGHT = re.compile(
    r'<div[^>]*(?:style="[^"]*text-align\s*:\s*right|class="[^"]*text-(?:right|end))'
    r'[^>]*>\s*<button[^>]*data-clipboard-target', re.I)
TABLE_WIDTH = re.compile(r'(?:style="[^"]*(?<![\w-])width\s*:|(?<![\w-])width\s*=)',
                         re.I)
CAPTION_TXT = re.compile(r'<caption[^>]*>(.*?)</caption>', re.S)
SUMMARY_TXT = re.compile(r'summary="([^"]*)"')
BULLET_LIST = re.compile(r'&bull;|\u2022')
SVG_TAG = re.compile(r'<svg\b[^>]*>', re.I)
# The editor's "Text Box Size" dropdown. "Auto" is the default and must not ship.
TEXTBOX_SIZES = ("Small", "Medium", "Large")


def check_textbox_size(data, errors):
    """Every free-response step sets metadata.TextBoxSize to a real size.

    The control is per STEP (one dropdown above Answer 1 governs every box in the
    step), so this is a step-level check. 3.1.CQ6 review, Aug 2026.
    """
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        # step answerType wins; fall back to the top-level one when absent
        atype = step.get("answerType") or data.get("answerType") or ""
        if str(atype).lower() not in ("freeresponse", "fr"):
            continue
        size = (step.get("metadata") or {}).get("TextBoxSize")
        if size is None:
            errors.append(f"steps[{si}]: FR step has no metadata.TextBoxSize — "
                          f"set it to {'/'.join(TEXTBOX_SIZES)} from the longest "
                          f"accepted answer across iterations")
        elif size == "Auto":
            errors.append(f"steps[{si}]: metadata.TextBoxSize is 'Auto' — the "
                          f"default must not ship; size the box to the expected "
                          f"answer ({'/'.join(TEXTBOX_SIZES)})")
        elif size not in TEXTBOX_SIZES:
            errors.append(f"steps[{si}]: metadata.TextBoxSize = {size!r} is not a "
                          f"dropdown value (Auto/{'/'.join(TEXTBOX_SIZES)})")


# The two fields that carry the answer-order lock in WRITER INPUT. Both are
# lower-camel and both are authored; see SKILL.md 4e. `AnswerOrder` is NOT one
# of them -- it appears in no QB record anywhere (0 hits across the bank and a
# live scrape, 2026-09-04) and the metadata key of that name does not exist.
STEP_LOCK = "allAnswersAreLocked"      # sibling of metadata; the EDIT SCREEN reads it
ANSWER_LOCK = "orderLocked"            # on each answer;      the PREVIEW reads it

# PascalCase spellings are QB's internal model names. They are what the docs and
# the editor show, and they are wrong in writer input -- authoring one of these
# writes a field the writer never reads.
ORDER_FIELDS = ("AnswerOrder", "AllAnswersAreLocked", "OrderLocked")
ORDER_FIELDS_FOLDED = {f.lower() for f in ORDER_FIELDS}


def _order_fields(obj):
    """(actual_key, value) for every answer-order field, whatever its casing."""
    if not isinstance(obj, dict):
        return
    for k, v in obj.items():
        if k.lower() in ORDER_FIELDS_FOLDED:
            yield k, v


def _iter_steps(data):
    """(label, step) for every step and SBS sub-step in the question."""
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        yield f"steps[{si}]", step
        for bi, sub in enumerate(step.get("stepByStep", []) or []):
            if isinstance(sub, dict):
                yield f"steps[{si}].stepByStep[{bi}]", sub


def _has_label(answer):
    """True when the answer carries a visible prefix label ("Spring mean =").

    The label is what makes two answers two QUANTITIES instead of two accepted
    spellings of one. Markup and entities are stripped before the test so an
    empty <span> does not read as a label.
    """
    import re as _re
    raw = answer.get("prefix") or ""
    text = _re.sub(r"<[^>]+>", " ", str(raw))
    text = _re.sub(r"&[a-zA-Z#0-9]+;", " ", text)
    return bool(text.strip())


def labelled_ok(answers):
    """Indexes of full-credit answers carrying a visible label."""
    return [i for i, a in enumerate(answers)
            if (a.get("credit") == 100 or a.get("isCorrect") is True)
            and _has_label(a) and "text" not in a and "_template" not in a]


def check_answer_order_lock(data, errors, warnings, notes=None):
    """Multi-box answers: the boxes must not be independently swappable.

    ANATOMY #11 (3.1.RD1 review, Aug 2026). When several boxes together form ONE
    answer (mean AND median, lower AND upper), a student who swaps them must not
    score. The house shape is `frPattern: "multipleAnswers"` with a per-answer
    `textBoxes[]` array. Separate top-level answers, one per quantity, are
    independently swappable and DO score on a swap.

    THE LOCK IS AUTHORED, NOT DERIVED (corrected 2026-09-04, confirmed working
    on 3.2.RD1). Two lower-camel fields, both required, both true:

        steps[i].allAnswersAreLocked = true      <- sibling of metadata
        steps[i].answers[j].orderLocked = true   <- on each multi-box answer

    The edit screen reads the step field and the preview reads the answer field,
    so setting only one shows Locked on one screen and Not Locked on the other
    (6.2.CQ2, 2026-08-14). Neither goes inside `metadata`, and `AnswerOrder`
    does not exist. Still read Answer Order off the Free Response Answers panel
    after a HARD REFRESH -- authoring it is necessary, not proof. See SKILL.md 4e.
    """
    notes = notes if notes is not None else []
    for label, step in _iter_steps(data):
        answers = [a for a in (step.get("answers") or []) if isinstance(a, dict)]

        # (a) WITHDRAWN 2026-09-04 -- this fired on a shape that is actually fine.
        #     It errored when frPattern was 'multipleTextBoxes' and no answer
        #     carried textBoxes[], on the premise that the boxes stay separate
        #     top-level answers and a swap scores. They do not: that frPattern is
        #     exactly the writer's COLLAPSE branch, which folds N answers into one
        #     FreeResponseAnswer with N TextBoxes and sets the lock. Measured on
        #     3.2.CQ1: two authored answers came back from QB as 1 answer, 2 boxes,
        #     allAnswersAreLocked + orderLocked true. It flagged 3.2.CQ1_elite and
        #     3.3.CQ1_elite, both correct in QB.
        #
        #     The swappable shape the rule cares about is caught by (b) below,
        #     which checks the LOCK on whatever answers actually carry >1 box --
        #     regardless of which frPattern produced them.

        # (b) BOTH lock fields are AUTHORED in the JSON, lower-camel, both true.
        #     Established by commit 9f64343 (2026-08-14, "the house rules the
        #     reviewer kept fixing by hand"): "both lock fields set". It added
        #       "allAnswersAreLocked": true   on the step
        #       "orderLocked": true           on the multi-box answer
        #     to 6.2.CQ2 -- which is the ONE question in the bank that comes back
        #     Locked. 3.2.RD1's payload shows OrderLocked:false precisely because
        #     its JSON carries neither field. SKILL.md 4e.
        multi = [i for i, a in enumerate(answers)
                 if len(a.get("textBoxes") or []) > 1]
        if multi:
            # Both fields, on MAIN steps and SBS sub-steps alike. Settled by a
            # controlled A/B on 3.2.CQ1's MAIN step (2026-09-04): toggling Answer
            # Order in the editor and saving flipped exactly two things in the
            # payload -- Steps[0].AllAnswersAreLocked false->true and every
            # answer's OrderLocked false->true. Nothing else moved. SKILL.md 4e.
            if step.get(STEP_LOCK) is not True:
                errors.append(
                    f"{label}: {len(multi)} answer(s) carry more than one textBox, "
                    f"but the step does not set \"{STEP_LOCK}\": true. The EDIT "
                    f"SCREEN reads this field. Add it as a sibling of metadata "
                    f"(SKILL.md 4e)")
            missing = [i for i in multi if answers[i].get(ANSWER_LOCK) is not True]
            if missing:
                errors.append(
                    f"{label}: answers{missing} carry more than one textBox but do "
                    f"not set \"{ANSWER_LOCK}\": true. The PREVIEW reads the "
                    f"per-answer field — with only the step field set the edit "
                    f"screen says Locked and the preview says Not Locked, and a "
                    f"student who swaps the values between boxes still scores "
                    f"(SKILL.md 4e)")

        # (b1) LABELLED ANSWERS ARE THE SAME DEFECT IN A DIFFERENT SHAPE
        #      (2026-09-20, 5.4.RD2 and 22 Thread steps).
        #
        #      Check (b) only sees answers carrying textBoxes[]. A step can ask
        #      for two values without that shape at all: several full-credit
        #      answers, each with its own `prefix` label --
        #
        #          answers[0] prefix "Spring mean ="     value 106.0  credit 100
        #          answers[1] prefix "Summer mean ="     value 5.9    credit 100
        #
        #      Those are two DIFFERENT quantities, so a student who types them
        #      the other way round must not score. The panel reported
        #      "Answer Order: Not Locked" on exactly this shape while (b) passed.
        #
        #      WHAT IS **NOT** THIS CASE, and must never be locked -- both were
        #      got wrong by a looser test on the day this rule was written:
        #        * several full-credit answers with NO label: those are
        #          ALTERNATIVE values for ONE box (5.4.RD1 step 1 accepts 220 or
        #          221). Locking them is meaningless.
        #        * answers carrying `text` / `_template`: multiple CHOICE.
        #          Locking stops the options shuffling (5.4.RD2 step 3).
        #      The label is what distinguishes "two quantities" from "one
        #      quantity, two spellings".
        labelled = [i for i, a in enumerate(answers)
                    if (a.get("credit") == 100 or a.get("isCorrect") is True)
                    and _has_label(a)
                    and "text" not in a and "_template" not in a]
        if not multi and len(labelled) > 1:
            if step.get(STEP_LOCK) is not True:
                errors.append(
                    f"{label}: {len(labelled)} full-credit answers carry a label "
                    f"(two or more DIFFERENT quantities in one step), but the step "
                    f"does not set \"{STEP_LOCK}\": true. A student who types them "
                    f"in the other order still scores (SKILL.md 4e)")
            missing = [i for i in labelled if answers[i].get(ANSWER_LOCK) is not True]
            if missing:
                errors.append(
                    f"{label}: labelled answers{missing} do not set "
                    f"\"{ANSWER_LOCK}\": true. The PREVIEW reads the per-answer "
                    f"field, so without it the panel says Not Locked however the "
                    f"edit screen reads (SKILL.md 4e)")

        # (b0) WHEN THE RECORD IS CORRECT, SAY SO.
        #      A validator that is silent on success is useless at the exact
        #      moment it is needed: the panel reads "Not Locked", the file is
        #      already right, and the next move is to edit the file anyway. That
        #      happened on 2026-09-20 -- 21 shipped questions were restructured
        #      to chase a lock that was never a JSON problem, and reverted.
        #      Floor is HQ Writer v2.11.50. Each release fixed one half and
        #      left the twin: v2.11.48 the SBS builders, v2.11.49 the MAIN-step
        #      textBoxes[] branches, v2.11.50 the MAIN-step COLLAPSE branches --
        #      the default shape, and the one 5.4.RD2 needed (SKILL.md 4d, 4e).
        locked_group = [i for i in (multi or labelled_ok(answers))
                        if answers[i].get(ANSWER_LOCK) is True]
        if locked_group and step.get(STEP_LOCK) is True:
            notes.append(
                f"{label}: answer-order lock is correctly recorded on "
                f"{len(locked_group)} answer(s). If the panel still reads "
                f"\"Not Locked\", the JSON is NOT the problem. The writer version "
                f"floor is v2.11.50 — the COLLAPSE shape (labelled answers, no "
                f"textBoxes[]) cannot lock below it, whatever the JSON says. "
                f"Confirm v2.11.50, hard refresh, then scrape the uploaded copy "
                f"and read what OrderLocked landed as. Do NOT restructure the "
                f"answers: multipleTextBoxes without textBoxes[] is the writer's "
                f"collapse branch and is correct (SKILL.md 4e)")

        # (b2) PascalCase is QB's model spelling; writer input is lower-camel
        for ai, ans in enumerate(answers):
            for field, _v in _order_fields(ans):
                if field in ORDER_FIELDS:
                    errors.append(
                        f"{label}.answers[{ai}]: {field} is the QB MODEL spelling. "
                        f"Writer input is lower-camel — use \"{ANSWER_LOCK}\"")
        for holder, where in ((step, ""), (step.get("metadata") or {}, ".metadata")):
            for field, _v in _order_fields(holder):
                if field in ORDER_FIELDS:
                    errors.append(
                        f"{label}{where}: {field} is the QB MODEL spelling. Writer "
                        f"input is lower-camel — use \"{STEP_LOCK}\" as a sibling "
                        f"of metadata")
                elif where == ".metadata":
                    errors.append(
                        f"{label}: \"{field}\" is inside metadata. The lock is a "
                        f"SIBLING of metadata, not a key in it (SKILL.md 4e)")

        # (c) boxes render flush unless every box but the last is spaced
        for ai, ans in enumerate(answers):
            boxes = ans.get("textBoxes")
            if not isinstance(boxes, list) or len(boxes) < 2:
                continue
            for bi, box in enumerate(boxes[:-1]):
                if not isinstance(box, dict):
                    continue
                # One &nbsp; after a comma or semicolon (";&nbsp;"), the way the
                # answer would be typed in a sentence; two when nothing else
                # separates the boxes ("&nbsp;&nbsp;", also after a unit such as
                # %). A comma or semicolon followed by two is older work and fine.
                suf = box.get("suffix") or ""
                if "&nbsp;" not in suf:
                    warnings.append(
                        f"{label}.answers[{ai}].textBoxes[{bi}]: locked multi-box "
                        f"answer whose non-final box has no '&nbsp;' suffix "
                        f"— the boxes render flush against each other. Use "
                        f"';&nbsp;' or ',&nbsp;' after punctuation, "
                        f"'&nbsp;&nbsp;' otherwise (ANATOMY #11)")
                elif ("&nbsp;&nbsp;" not in suf
                      and not re.search(r"[,;]\s*&nbsp;", suf)):
                    warnings.append(
                        f"{label}.answers[{ai}].textBoxes[{bi}]: suffix "
                        f"{suf!r} has one '&nbsp;' and no comma or semicolon "
                        f"— boxes with nothing between them need two, "
                        f"'&nbsp;&nbsp;' (ANATOMY #11)")


# "Round your answer to two decimal places, if necessary." -> 2
ROUND_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
               "seven": 7, "eight": 8, "nine": 9, "ten": 10}
ROUND_INSTR = re.compile(
    r"round(?:ed|ing)?[^.<]{0,40}?to\s+(?:the\s+nearest\s+)?"
    r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+decimal\s+place",
    re.I)


def check_decimal_accuracy(data, errors):
    """The stem's rounding instruction IS metadata.DecimalAccuracy.

    When a question tells the student "Round your answer to two decimal places",
    grading at any other precision marks a correct answer wrong — the student did
    exactly what was asked. The instruction outranks the recommend_dp() table.
    (QB editors, 2026-08-05; see hawkes-qb-tech-answers/references/TOLERANCE_DECIMALS.md)
    """
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        atype = step.get("answerType") or data.get("answerType") or ""
        if str(atype).lower() not in ("freeresponse", "fr"):
            continue
        # look in the step's own statement, then the shared question statement
        # The shared questionStatement is Part 1's text on a multi-part question,
        # so it only speaks for a step that has no statement of its own; reading
        # it for every step flagged a Part 3 with no rounding instruction as
        # "says round to 3 decimal places" (DIS 4e 16.1.12, 2026-10-19).
        own = " ".join(str(step.get(k) or "") for k in
                       ("questionStatement", "questionTemplate"))
        blob = own if own.strip() else str(data.get("questionStatement") or "")
        m = ROUND_INSTR.search(_strip_tags(blob))
        if not m:
            continue
        tok = m.group(1).lower()
        want = ROUND_WORDS.get(tok, tok if not tok.isdigit() else int(tok))
        got = (step.get("metadata") or {}).get("DecimalAccuracy")
        if got is None:
            # The precision can also be carried per answer. Only report it
            # missing when NEITHER level sets it -- otherwise the writer default
            # (DecimalAccuracy "6", Tolerance "0") is what actually grades.
            per_ans = [a.get("decimalAccuracy") for a in step.get("answers", []) or []
                       if isinstance(a, dict) and str(a.get("credit")) == "100"]
            if per_ans and all(x is not None for x in per_ans):
                bad = [x for x in per_ans if str(x).strip() != str(want)]
                if bad:
                    errors.append(f"steps[{si}]: the question says round to {want} "
                                  f"decimal places but the correct answer's "
                                  f"decimalAccuracy is {bad[0]!r}")
                continue
            errors.append(f"steps[{si}]: the question says round to {want} decimal "
                          f"places but metadata.DecimalAccuracy is unset — set it "
                          f'to "{want}"')
        elif str(got).strip() != str(want):
            errors.append(f"steps[{si}]: the question says round to {want} decimal "
                          f"places but metadata.DecimalAccuracy is {got!r} — grading "
                          f"at a precision the student was not told about. Set it to "
                          f'"{want}" and re-check distractor collisions at that '
                          f"precision")
# A formula/command the student reads or retypes: <code>, or the styled <span>s the
# generators actually emit (class="mono"/"kbd", monospace font-family).
#
# A formula is EXEMPT when it carries its spoken twin -- i.e. it sits inside an
# `aria-hidden="true"` wrapper (whose sibling `sr-only` span holds the words).
# Until 2026-08-13 the exemption was `aria-label`, which is now retired and is
# itself an ERROR (see ARIA_LABEL_IN_CONTENT below).
#
# The negative lookahead below only sees `aria-hidden` written ON the <code>
# (or span) itself -- but the house shape from ACCESSIBILITY 3 puts it on a
# WRAPPING span:
#
#   <span aria-hidden="true"><code>=SUBTOTAL(102,A2:A53)</code></span>
#   <span class="sr-only">equals SUBTOTAL, open parenthesis, ...</span>
#
# so the documented correct form was reported as an unlabeled formula. Found
# 2026-09-23 on 3.3.TB8, whose Excel command moved OUT of the Expression
# Builder on Elite's ruling that a cell range must be spoken "A2 to A53"
# (SKILL.md 2, the variable-or-not table) -- and the corrected question came
# back with a warning telling the author to put it back. CODE_TWIN spans are
# skipped below, for the hostile-symbol warning AND for the mixed-pipeline
# count: a twinned command is neither unlabeled nor a loose literal.
CODE_TWIN = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>.*?</span>\s*'
    r'<span[^>]*class="[^"]*\bsr-only\b[^"]*"[^>]*>.*?</span>', re.S | re.I)
CODE_BLOCK = re.compile(
    r'<code(?![^>]*aria-hidden)[^>]*>(.*?)</code>'
    r'|<span(?![^>]*aria-hidden)[^>]*(?:class="[^"]*\b(?:mono|kbd)\b|'
    r'font-family:\s*(?:Consolas|monospace))[^>]*>(.*?)</span>', re.S | re.I)

# The retired pattern. `aria-labelledby` is NOT matched -- that is the approved
# SVG shape (4b). `aria-label` on an interactive control would also be fine, but
# question and tutor fields contain no controls, so any hit here is content.
ARIA_LABEL_IN_CONTENT = re.compile(r'aria-label\s*=', re.I)

# The approved twin, used to tell a correctly-paired glyph from a bare
# aria-hidden wrapper that silently drops content from the reader.
SRONLY_TWIN = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>.*?</span>\s*'
    r'<span[^>]*class="sr-only"[^>]*>.*?</span>', re.S | re.I)
LONE_HIDDEN = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>(?:(?!</span>).)*</span>'
    r'(?!\s*<span[^>]*class="sr-only")', re.S | re.I)
# Symbols a screen reader mangles or drops. '/' and '(' only count inside something
# that already looks like a formula (a call, an assignment, or arithmetic), so menu
# paths and file paths don't trip the check.
# 1a (corrected 2026-08-12): QB does NOT strip role/aria-* -- it stores them
# verbatim (3.2.CQ1_elite holds 128 role="img" + 128 aria-label). The reason to
# prefer the Expression Builder is sufficiency, not survival: Elite tested
# 5.2.CQ9 WITH 24 aria-labels and reported the highlighted value still was not
# announced (2026-08-06), then approved Expression Builder + <mark>
# (2026-08-09). So ARIA here is a NOTE, never an error.
# Plain-text maths in a tutor field. 1a: every mathematical string goes through
# the Expression Builder. The data-table <td> rule caught raw numbers in tables
# but nothing looked at tutor PROSE, so "P(X = x)" and sigma = sqrt(np(1-p))
# validated clean while the student heard "P X x".
HALF_BUILT = re.compile(
    r'(?:<var>[A-Za-z]</var>|(?<![\w>])[a-zA-Z])\s*=\s*'
    r'(?:<span[^>]*>\s*)?<math')

PROSE_MATH = [
    (re.compile(r'P\s*\((?:<var>[A-Za-z]+</var>|@\w[\w.\[\]]*|-?\d)[^)]{0,40}\)'),
     'a probability expression'),
    # ANY single-letter function of a variable, not only P. The line above was
    # anchored on a literal "P", so "<var>E</var>(<var>X</var>)" -- the expected
    # value -- passed at 0 errors and shipped in 5.1.CQ2's General Error
    # Explanation and two of 5.1.RD3's step-by-step instructions, where it
    # renders cramped beside the same thing built properly, "E (X)". Reported by
    # the author, 2026-09-20, in a file this checker had just called clean.
    # The paren must hold a VARIABLE, a reference or a number: "<var>x</var>
    # (travelers)" is a variable with an English gloss after it, which is
    # correct and must not fire -- 43 of those are in chapter 5 alone.
    # A space and ONE reference alone in the brackets is the letter's value as a gloss, not a function: "the area to
    # the left of <var>t</var> (@Expression[63])" (technology cards once their <i> letters became <var>, W1, 9.2
    # walk 2026-12-11). E(X) has no space and a variable inside, and still fires.
    (re.compile(r'<var>[A-Za-z]</var>(?!\s+\(\s*@\w[\w.\[\]]*\s*\))\s*\('
                r'\s*(?:<var>[A-Za-z]+</var>|@\w[\w.\[\]]*|-?\d)[^)]{0,40}\)'),
     'a function of a variable, such as E(X),'),
    (re.compile(r'<var>[A-Za-z]+</var>\s*=\s*(?:<var>|@\w|-?\d)'), 'an equation'),
    (re.compile(r'&radic;|&sum;|&int;|&plusmn;'), 'a maths operator'),
]

# Bare parens around TALL content must auto-size (\left( \right)). Around short
# inline content it is a note, not a fail -- judge by what they wrap.
TALL_IN_PARENS = re.compile(r'\\left|\\right')
TALL_CONTENT   = re.compile(r'\\dfrac|\\frac|\\bar|\\hat|\\sum|\\int|\\sqrt|\^')
# A reference must contain only an index or a column letter. Markup inside one is
# what QB rejects outright: "is not a valid expression reference".
BAD_REF = re.compile(r'@(?:Expression|Variable\.\w+)\[(?![\dA-Z]+\])')
# A reference CUT IN HALF by injected markup. BAD_REF above cannot see this: it
# needs "@Variable.NAME[" to be intact, and a spacing pass that inserts a break
# at a character offset lands BEFORE the name -- so there is no "[" to anchor on
# and the pattern never fires.
#
#   ...a randomly selected score on @Variable.<br /><br />var[Q] is between...
#
# The student is shown a literal "@Variable." and the value never substitutes.
# 41 of these were found across 13 Chapter 6 files on 2026-08-25, every one of
# them in a file the validator was passing at 0 errors. Same class as §8b: a
# check that matches nothing reports clean forever.
#
# Deliberately narrow: the tail must look like a real column/index reference, so
# ordinary prose containing "@Variable." followed by a tag cannot trip it.
SPLIT_REF = re.compile(r'@(?:Variable\.|Expression)(?:\s*<[^>]+>\s*)+'
                       r'(?:\w+\[[\dA-Z]+\]|\[\d+\])')
# The OTHER half of the same failure: a pass that consumed part of the tag it
# matched and wrote back a truncated copy, leaving a fragment in the prose.
# §5b already documents "<div s<br />"; this is the same defect with a <math>
# opening tag, and it also swallowed the sentence in front of it:
#
#   ...from the rest. Round your answer to the nearest <math xmlns="http://www.w3.org/…
#   ...from the rest.w3.org/1998/Math/MathML"><mn>10</mn></math> points.
#
# The student loses the rounding instruction and is shown a namespace URL.
# Found in 6.4.RD1 and 6.4.RD2 on 2026-08-25, dating from the 2026-08-21
# "hdrsep" pass. Invisible to every other check.
TAG_FRAGMENT = re.compile(r'(?<!<math xmlns="http://www)\.w3\.org/1998/Math/MathML"\s*>'
                          r'|<(?:div|span|table|svg|math)\s+[a-z]*<br')
DANGLING = re.compile(r'@Expression\[(\d+)\]')

# A variable reference that was TYPESET instead of inserted as a chip. The LaTeX
# form spells the reference out in \text{} runs; the MathML form spells it out in
# <mi> elements. A real reference is \variable[NAME][COL] / <mtext>@Variable...
REF_AS_TEXT_LATEX = re.compile(r'\\text\{Variable\}|\\text\{@?Variable\.')
REF_AS_TEXT_MML = re.compile(r'<mi>\s*Variable\s*</mi>')
# Sentence punctuation captured inside a numeric element (<mn>2,</mn>).
MN_PUNCT = re.compile(r'<mn>\s*[\d.]+\s*[,;:]\s*</mn>')
# Bold that swallows a reference (§11f). Bold on a control name is correct; bold
# on the VALUE next to it is not, and both usually sit in the same run.
BOLD_MATH = re.compile(
    r'<(b|strong)>((?:(?!</\1>).)*?(?:@Expression\[\d+\]|@Variable\.\w+\[\w+\])'
    r'(?:(?!</\1>).)*)</\1>', re.S)


def _col_letter(i):
    """0 -> A, 25 -> Z, 26 -> AA (the Format B column-letter scheme)."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

# `aria-describedby` on an <img> is QB's OWN long-description feature -- the
# attribute points at a sibling <div id="descriptionImageDescriptionN"> that the
# editor generates. It is NOT authored ARIA and it is NOT stripped: a live scrape
# of 2.2.CQ2 carries it, which is proof QB stores it. Flagging it told the author
# to remove the platform's own image description (2026-08-12). The rule still
# applies to authored role/aria-* on text and maths -- which QB also STORES
# (corrected 2026-08-12); they are reported because ARIA alone did not achieve
# the announcement Elite asked for, not because they are discarded.
# ARIA that is NOT part of the official pattern. As of 2026-08-13 the house
# shape is aria-hidden + class="sr-only" (and aria-labelledby + role="img" on an
# <svg>), so those must NOT be flagged -- warning about correct markup is how a
# check earns a reputation for noise and stops being read. What remains worth a
# nudge is ARIA used as a substitute for the Expression Builder on maths.
ARIA_ATTR = re.compile(
    r'\brole="(?!img")[^"]*"'
    r'|\b(?!aria-describedby=|aria-hidden=|aria-labelledby=)aria-[a-z-]+="[^"]*"',
    re.I)
EXPR_REF  = re.compile(r'@Expression\[\d+\]')
# A call or an assignment: what counts as 'a formula' for the mixed check.
FORMULA_SHAPE = re.compile(r'\w\s*\(|=')

SR_SYMBOLS = re.compile(
    r'\u0304|\u0302'                      # combining bar / hat  (x-bar, p-hat)
    r'|[A-Z]{1,3}\d+:[A-Z]{1,3}\d+'        # cell range A1:A4
    r'|\*|\^'                              # times, power
    r'|\w\s*\([^)]'                        # function call -> parens must be voiced
    r'|\d\s*/\s*\d')                      # numeric division
BANNED_RESTATEMENTS = (
    "provide a numeric answer for the question shown",
    "provide a numeric answer for the question above",
    "answer the question shown",
)
TUTOR_LABELS = ("hint", "solution", "explainError", "stepByStep", ".EE")

# §4a — a lookup table whose cell is highlighted by colour alone: the scoped
# normal-table wrapper, the per-iteration highlight <style>, or a cell carrying
# an inline highlight background.
# BOTH class families — the CSS-policy `qbx-zthl` and the legacy `zthl` that 20
# of the 23 shipped Chapter 6 questions still use. Matching only the prefixed
# name would have declared the entire legacy bank clean.
HL_WRAPPER = re.compile(r'class="[^"]*\bzthl\b', re.I)
HL_STYLE = re.compile(r'\.(?:qbx-)?zthl[^{]*\{[^}]*background', re.I)
HL_CELL = re.compile(r'<t[dh][^>]*style="[^"]*background:\s*#(?:fff3b0|fff2a6)', re.I)
# The announcement, not the word. Bare /highlight/ produces false clears: the
# TI-84 step "highlight Paste and press ENTER" reads as an announcement and
# cleared 5.2.CQ10, which announces nothing. Require the shape the rule asks
# for. Note the imperative "highlight" never matches -- only "highlighted".
#
# Widened 2026-08-14 for the two shapes the SME review introduced:
#   "Row 4 of the table above is highlighted, column 1 x is 2, ..."
#   "All of the values in the table above are highlighted, and all of them ..."
# The old "In the table above, the highlighted row is z = 2.0 ..." still passes,
# as does the deprecated mark_cell() prefix "highlighted:".
HL_SPOKEN = re.compile(
    r'highlighted\s*:'
    r'|\bhighlighted\b[^.]{0,80}?\b(?:row|column|cell|values?)\b'
    r'|\b(?:row|column|cell|values?)\b[^.]{0,80}?\bis highlighted\b'
    r'|\bare highlighted\b',
    re.I)

# §4a, 2026-08-26: the announcement lives in a LEADING sr-only <thead> row --
# after the <caption>, before the header row (Elite, 6.3.RD1). NO direction word
# is correct there. "below" belonged to the pre-2026-08-14 placement and "above"
# to the 2026-08-14 / 2026-08-25 after-</table> one; both are stale. The
# after-</table> position is now itself a finding: Elite named it "the bottom of
# the table".
HL_STALE_DIR = re.compile(r'in the table (?:above|below)|the table (?:above|below) is', re.I)

# The 2026-08-26 delivery shape: <thead> opening with an sr-only, full-width
# <td> that holds the per-iteration announcement reference. Matched positively,
# because the highlight <style> column legitimately still follows </table> and a
# tail-based test would flag every question.
# 2026-08-30, Elite: the announcement lives INSIDE the <caption>, appended after
# the structure sentence -- "Instead of keeping the highlighted-value information
# outside the table, we can include it in the table caption itself." This
# REVERSES their 2026-08-25 "not in the caption itself"; it is the answer to the
# Row 1 problem, because a <caption> is announced on entering the table, before
# Row 1, and is not counted as a row. Fifth position; see ACCESSIBILITY §4a.
# 2026-09-18: a STATIC question (real data, no iterations) writes the
# announcement into the caption as literal text, not as a @Variable reference,
# so a variable-only test reported every one of them as missing the very
# sentence it was carrying -- 7.2.RD1, 7.2.RD2 and 7.3.RD1 all shipped or built
# with the announcement in place and the warning still firing. The RULE is
# unchanged (the announcement lives inside the <caption>, after the structure
# sentence); only its DETECTION widens: a caption satisfies it when it holds
# either the iteration reference or the word the announcement is built on.
HL_ANNOUNCE_ROW = re.compile(
    r'<caption[^>]*>(?:(?!</caption>).)*'
    r'(?:@Variable\.\w+\[\w+\]|highlight)'
    r'(?:(?!</caption>).)*</caption>',
    re.I | re.S)
# and a leftover <thead> announcement row is now itself the defect
HL_STALE_ROW = re.compile(
    r'<thead>\s*<tr>\s*<td[^>]*colspan="\d+"[^>]*>\s*@Variable\.\w+\[\w+\]\s*</td>\s*</tr>',
    re.I | re.S)

# Run-together function names are split into two adjacent <mi> tokens so the
# voice says "poisson cdf" rather than dropping the tail (see
# A11Y_dotted_function_names_2026-08-12.md). The split must fall before the
# pdf/cdf/dist/Norm tail -- 5.3 shipped "poissond|ist", which speaks
# "poissond ist" and is worse than the defect it was meant to fix.
RUNTOG_NAMES = ("poissonpdf", "poissoncdf", "poissondist", "normalcdf",
                "normaldist", "binomcdf", "binompdf", "binomialdist",
                "geometcdf", "invNorm", "tcdf")
RUNTOG_TAILS = ("pdf", "cdf", "dist", "Norm")
ADJACENT_MI = re.compile(r'<mi>([A-Za-z]+)</mi>\s*<mi>([A-Za-z]+)</mi>')
# §3 dotted function name: <mi>POISSON</mi><mo>.</mo><mi>DIST</mi>. SRE says
# "period" for this and for every other MathML spelling of the dot, so it is a
# twin case, not a Builder case. Also catches the mid-string form
# poissondist(x)<mo>.</mo>pdf(y) via the closing paren before the dot.
# Match on the DOT itself plus the name after it. Anchoring on an <mi> before the
# dot missed the mid-string form poissondist(x).pdf(y), where the token before the
# dot is the call's closing paren, not an identifier -- 1 of the 3 dotted
# expressions per 5.3 file went unreported the first time this was written.
DOTTED_MI = re.compile(r'<mo>\.</mo>\s*<mi>([A-Za-z]+)</mi>')
# The identifier(s) immediately BEFORE the dot, for the message only.
DOTTED_LEAD = re.compile(r'<mi>([A-Za-z]+)</mi>(?:\s*<mo[^>]*>\)</mo>)?\s*<mo>\.</mo>')
TECH_WIDGET = re.compile(r'\.mp-|class="[^"]*\b(?:qbx-)?(?:mp|pan)-', re.I)

# §0a, 2026-08-30 (BINDING). MathJax generates its OWN speech string and hangs it
# on <mjx-speech aria-label="number minus 2 period 5, math" role="img"> -- the
# exact aria-label-on-role=img shape §0 retired. So hand-written <math> inside a
# lookup-table cell speaks "minus ... period", and inside a highlight
# announcement it is announced twice. Captured from the live DOM of 6.4.CQ4.
# The fix is the §0 twin, never a different MathML form: <mn>-3.4</mn>, the
# <mo>&#x2212;</mo><mn>3.4</mn> lift and braces were all tried and all fail.
# SCOPE -- RESOLVED 2026-09-03. The apparent contradiction with §4 ("each numeric
# <td> holds the expression MathML") is a LOOKUP vs DATA table distinction that
# was never written down, so the code split it by TAG instead: <th> banned, <td>
# required. That split satisfies neither document and is what let 5.3.TB7-10 /
# 11-12 / 13-14 / 15-16 be "fixed" the wrong way.
#
#   LOOKUP table  -- the student reads a published constant FROM it (standard
#                    normal, t, chi-square, Table F Poisson excerpt). Cells are
#                    reference data. §0a applies: NO <math> in <th> OR <td>;
#                    a negative label takes the §0 twin.
#   DATA table    -- question data the student computes WITH (populations,
#                    measured probabilities). §4 applies: every numeric <td>
#                    holds Expression Builder MathML.
#
# REFERENCE_TABLE is what tells them apart, so the ban now covers <td> as well
# and is gated on that flag -- which is why it no longer fires on 6.1.CQ8's
# legitimate probability cells.
MATH_IN_CELL = re.compile(r'<t[hd]\b[^>]*>\s*(?:<[^>]+>\s*)*<math\b', re.I)
MATH_IN_ANNOUNCE = re.compile(
    r'(?:highlighted\s+(?:row|column|cell|values?)|(?:row|column|cell)\s+is\s+highlighted)'
    r'[^<]{0,120}<math\b', re.I)
# A bare U+2212 alone in a row header is silent at NVDA's default punctuation
# level -- the spoken half of the twin is what carries it.
BARE_MINUS_TH = re.compile(r'<th\b[^>]*>\s*(?:&#8722;|&minus;|−)[\d.]+\s*</th>', re.I)

# §"a real MINUS SIGN", CORRECTED 2026-08-30 (Elite, 6.4.CQ5). A sign stored
# INSIDE the number token is spelled out by MathJax's speech string -- 6.4.CQ5
# was U+2212 + <mn> + braced, the state every rule called correct, and Elite
# still heard "minus 1 period 5 5". Only the lift (<mo>&#x2212;</mo><mn>N</mn>)
# reads "negative". So: a column that is negative in EVERY iteration and is
# referenced from an expression must be lifted. A mixed-sign column takes a
# SIGN COLUMN (Elite 6.2.CQ4, 2026-11-12): <mo>@Variable.V[S]</mo><mn>@Variable.V[M]</mn>
# with S = U+2212 or empty -- check_elite_2026_11_12 (MIXED_SIGN) flags it.
_NUMERIC = re.compile(r'^[-−]?\d+(\.\d+)?$')
_LIFT = '<mo>&#x2212;</mo>'


def _col_name(i):
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# §5c: "The operator is the tell: if an =, <, > or - is sitting in prose between
# two expression references, it belongs inside one expression with them."
# Documented since 2026-08-14 with nothing enforcing it, which is how
# "1 &minus; @Expression[27] = @Expression[5]" shipped in a technology card --
# a literal 1, a prose minus, two refs and a prose equals, in place of one
# expression. Reported by the author 2026-08-30 against a lesson this validator
# had just called clean.
_OP = r'(?:&minus;|&#8722;|−|=|&gt;|&lt;|&plusmn;|&times;)'
OP_IN_PROSE = re.compile(
    r'(?:@Expression\[\d+\]|(?<![\w.])\d+(?:\.\d+)?)\s*(?:<[^>]+>\s*)*'
    + _OP + r'\s*(?:<[^>]+>\s*)*@Expression\[\d+\]')


# --------------------------------------------------------------------------
# Four rules that were WRITTEN DOWN and enforced by nothing. All three of the
# first ones reached Team Elite on the 6.4 review (2026-08-30/31) while the
# rule sat on the page -- registry failure #3, "a warning that never blocks
# anything is a log line, not a rule", in its purest form: there was not even
# a warning.
# --------------------------------------------------------------------------

# §7: "Say what is shaded exactly ONCE." The doc even names the cause -- a
# generator appending a shading summary to a description that already opened
# with one. 30 descriptions shipped that way in 6.4.CQ2/CQ3/RD1.
SHADE_CLAUSE = re.compile(r'\b(?:the )?area[^.]{0,60}\bis shaded\b', re.I)

# §2: currency is \unit{$}\invistimes INSIDE the expression, never a $ typed
# in prose ahead of the reference. 32 occurrences in 6.4.CQ2.
BARE_DOLLAR = re.compile(r'\$\s*@Expression\[\d+\]')
# an Excel absolute row reference typed in code (=SUM(A$2:A$@Expression[n])) is not a currency sign
EXCEL_ABS_ROW = re.compile(r'[A-Z]\$@Expression\[\d+\]')


def bare_dollar(text):
    for m in BARE_DOLLAR.finditer(text):
        before = text[:m.start()]
        in_code = before.rfind('<code') > before.rfind('</code>')
        if in_code and EXCEL_ABS_ROW.match(text, m.start() - 1):
            continue
        return m
    return None

# §Units: an ABBREVIATED unit goes through \unitapplication\unit{}; typed after
# a reference it is prose, spoken as a word and caught by the spellchecker.
# Full-form units (years, students) legitimately stay plain text.
ABBREV_UNIT = re.compile(
    r'@Expression\[\d+\]\s*(?:&nbsp;|\s)*'
    # 'in' is excluded deliberately: it is the English preposition far more
    # often than inches ("find X in the table", "the SD in the denominator"),
    # and it produced 2 false positives out of 3 hits on the first sweep.
    r'(ms|mg|kg|cm|mm|km|mL|dL|oz|lb|mmHg|mEq|bpm|kcal)\b')

# §Units, added 2026-09-01 (6.4.RD5, Elite). The DEGREE symbol had no check at
# all: ABBREV_UNIT lists letter-abbreviations only, so a temperature typed as
# '@Expression[0]&deg;F' passed every run at 0 errors while the rule ("Degrees:
# ^\unit{°}; \unitapplication\unit{℉} / \unit{℃}") sat in hawkes-qb-authoring
# the whole time. The SME rebuilt all 12 of them in QB by hand. Bound to a
# preceding reference for the same reason ABBREV_UNIT is -- a bare &deg; also
# occurs inside SVG tick labels and variable cells, where it is legitimate.
# 57 expression-adjacent occurrences across the bank when this was written.
DEGREE_UNIT = re.compile(
    r'@(?:Expression\[\d+\]|Variable\.\w+\[\w+\])\s*(?:&nbsp;|\s)*'
    r'(&deg;[CF]?|°[CF]?|℉|℃)')

# ACCESSIBILITY: R/Python names split after the LEADING letter (Elite, 6.4.CQ6).
RSTYLE = ("qnorm", "pnorm", "dnorm", "rnorm", "dbinom", "pbinom", "qbinom",
          "rbinom", "ppois", "dpois", "qpois", "dgeom", "pgeom", "dhyper", "phyper", "qhyper")


def check_written_but_unenforced(q, warnings):
    """Four rules that were documented and enforced by NOTHING.

    All four reached Team Elite on the 6.4 review (2026-08-30/31) while the
    rule sat on the page. Note the shape of the calls below: the registry finds
    a check by parsing `warnings.append(` for its literal message, so a helper
    that wraps the append is invisible to it and the rule reports NONE forever
    -- which is exactly the false reassurance the registry exists to prevent.
    Keep the appends inline.
    """
    seen = set()
    texts = []

    def collect(o, where):
        if isinstance(o, dict):
            for k, v in o.items():
                collect(v, k if isinstance(v, str) else "%s.%s" % (where, k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                collect(v, "%s[%d]" % (where, i))
        elif isinstance(o, str):
            texts.append((where, o))
    collect(q, "")

    for where, text in texts:
        if "sr-only" in text and text.count("is shaded") > 1 \
                and len(SHADE_CLAUSE.findall(re.sub(r"<[^>]+>", "", text))) > 1 \
                and ("shade", where) not in seen:
            seen.add(("shade", where))
            warnings.append(
                f"{where}: a figure description says what is shaded more than "
                f"once — the listener hears the same fact twice and waits for a "
                f"third. One shading clause per description (§7).")
        m = bare_dollar(text)
        if m and ("dollar", where) not in seen:
            seen.add(("dollar", where))
            warnings.append(
                f"{where}: '{m.group(0)}' — the currency symbol is split between "
                f"text and math. Build it into the expression as "
                f"\\unit{{$}}\\invistimes (§2).")
        m = ABBREV_UNIT.search(text)
        if m and ("unit", where) not in seen:
            seen.add(("unit", where))
            warnings.append(
                f"{where}: the unit '{m.group(1)}' is typed after the expression, "
                f"so it reads as prose rather than a unit. Build it in: "
                f"\\unitapplication\\unit{{{m.group(1)}}} (§Units).")
        m = DEGREE_UNIT.search(text)
        if m and ("degree", where) not in seen:
            seen.add(("degree", where))
            warnings.append(
                f"{where}: the degree unit '{m.group(1)}' is typed after the "
                f"expression, so it reads as prose rather than a unit. Build it "
                f"in: \\unitapplication\\unit{{℉}} (§Units).")

    for e in q.get("expressions") or []:
        val = e.get("value") or ""
        for nm in RSTYLE:
            # The MathML is what the reader speaks: 5.3.RD2 had \text{p}\text{pois} in the TeX
            # and <mi>ppois</mi> in the MathML (Elite, 5.3.RD2/RD3 and 5.4.CQ7, 2026-11-09).
            mml = e.get("mathml") or ""
            if (("\\text{%s}" % nm) in val or ("\\mmlToken{mi}{%s}" % nm) in val
                    or re.search(r"<m(?:i|text)>%s</m(?:i|text)>" % nm, mml)):
                if ("rstyle", e.get("index"), nm) in seen:
                    continue
                seen.add(("rstyle", e.get("index"), nm))
                warnings.append(
                    f"expressions[{e.get('index')}]: '{nm}' is unsplit — a reader "
                    f"announces the leading letter and drops the rest. Split it "
                    f"after the first letter (Elite, 6.4.CQ6, 2026-08-30).")

    # §3, added 2026-09-01 (6.4.RD5, Elite). BARE_STAT_LETTER has existed since
    # 2026-08-13, but _iter_text_fields yields answers[i].explainError and NOT
    # answers[i].text -- so the ANSWER CHOICES were the one student-facing field
    # the check never saw. "The z-score still needs to be converted" validated
    # clean while the identical phrase in the solution was flagged. 28 answer
    # choices across 17 files when this was written.
    for si, step in enumerate(q.get("steps") or []):
        if not isinstance(step, dict):
            continue
        for ai, a in enumerate(step.get("answers") or []):
            if not isinstance(a, dict):
                continue
            m = BARE_STAT_LETTER.search(a.get("text") or "")
            if m:
                warnings.append(
                    f"steps[{si}].answers[{ai}].text: '{m.group(0)}' — the "
                    f"variable carries no tag. Single-character variables are "
                    f"<var>{m.group(1)}</var> in every field, answer choices "
                    f"included (§3).")


def check_residual_maths(q, warnings):
    """THE shape-independent Expression Builder check (2026-08-30).

    Every other Builder check keys on a SHAPE -- bold around a ref, a literal
    argument list, MathML in a cell, an operator in prose. Each one catches the
    case that just bit us and misses the next shape; that is why Builder misses
    kept recurring. SKILL.md already named the fix and nobody had built it:

        "Audit by what is LEFT, not by what matched. Strip everything
         legitimately marked up and assert that no maths remains in the
         residue. That residual test is shape-independent."

    So: strip expressions, variable refs, MathML, SVG, style blocks, the
    standard-normal lookup grid and citation lines, then report any number or
    operator still standing in prose.

    WARNING, and ratcheted. Measured across the 450-file bank the day it was
    written: 2,318 hits in 146 files (32%). Shipping it as an ERROR would fail
    a third of the bank on day one, and "a gate that fails everything gets
    switched off". Under the ratchet the existing debt blocks nobody and cannot
    grow. Full detail and the tuning history: scripts/residual_maths_audit.py.
    """
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import residual_maths_audit as rma
    except Exception:
        return                      # audit script absent: silent, like the other optional checks
    for si, step in enumerate(q.get("steps") or []):
        if not isinstance(step, dict):
            continue
        for k, v in step.items():
            if not isinstance(v, str) or k not in rma.FIELDS:
                continue
            residue = rma.EXEMPT.sub(" ", rma.strip(v))
            toks = [m.group(0) for m in rma.MATHS.finditer(residue)]
            if toks:
                warnings.append(
                    "steps[%d].%s: %d number(s)/operator(s) remain in prose "
                    "after stripping every built form — e.g. %s. Anything "
                    "mathematical goes through the Expression Builder (§2); "
                    "run residual_maths_audit.py for the full list."
                    % (si, k, len(toks), ", ".join(repr(t) for t in toks[:4])))


_ASK_VERB = re.compile(r'^(determine|estimate|calculate|find|compute|identify|use|'
                       r'select|choose|state|explain|decide|which|what|is|how|why)\b', re.I)
_NONAMING = re.compile(r'you were asked to (choose|select|answer the following|'
                       r'solve the following)|for the question (shown|above)', re.I)
_SEP_RE = re.compile(r'<br\s*/?>\s*\n\s*<br\s*/?>\s*\n')


def _plain(s):
    s = re.sub(r'<svg.*?</svg>', '', s, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def _key(s):
    return re.sub(r'[^a-z0-9]+', ' ', _plain(s).lower()).strip()


# --------------------------------------------------------------------------
# Added 2026-09-09 (reviewer notes on 2.1.RD1 / 2.1.RD2). Every defect below
# sat in a question that passed this gate with 0 errors.
# --------------------------------------------------------------------------
DATA_TABLE_MATH_CELL = re.compile(
    r'<t[hd]\b[^>]*>\s*(?:<(?!math)[^>]+>\s*)*<math\b', re.I)
PLAINTEXT_INTERVAL = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>\s*\d[\d,.]*\s*'
    r'(?:&ndash;|&mdash;|–|—|-)\s*\d[\d,.]*\s*</span>', re.I)
BARE_UNIT_SUFFIX = re.compile(r'^(?:&nbsp;|\s)*(%|\$|&deg;|°)(?:&nbsp;|\s)*$')
# The affix box is PLAIN TEXT -- a typed \percent renders as seven characters.
LATEX_IN_AFFIX = re.compile(r'\\[a-zA-Z]+')
COPY_BTN = re.compile(r'<button[^>]*data-clipboard-target[^>]*>\s*Copy Data\s*</button>', re.I)
BTN_RIGHT_LEAD = re.compile(r'text-align\s*:\s*right|text-(?:right|end)', re.I)
STEM_LABELS = ("questionStatement", "questionHeader", "questionTemplate")


def check_table_cell_expressions(q, errors):
    """Every numeric cell of a DATA table is an @Expression reference.

    Scoped to authored fields: a table BAKED into a variable column is one HTML
    string substituted whole, so its cells hold the RENDERED MathML (538 cells
    in 40 files) and that is not this defect.
    """
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        for tb in ANY_TABLE.findall(text):
            if REFERENCE_TABLE.search(tb):
                continue
            n = len(DATA_TABLE_MATH_CELL.findall(tb))
            if n:
                errors.append(
                    f"{label}: {n} hand-written <math> in a DATA-table cell — an "
                    f"authored cell is an Expression Builder reference, "
                    f"<td>@Expression[N]</td>, in a STATIC question too "
                    f"(EXPRESSION_BUILDER_RULE, corrected 2026-09-09)")
                break


# A DATE range is a label, not a quantity -- exception 4. "May 10&ndash;16, 2026"
# is not two bounds to build; routing it through the Builder makes the speech
# worse, exactly as it does for a year. Added 2026-09-09 after the check fired
# on all nine of 3.2.RD1's caption and prose date ranges.
_MONTHS = (r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
           r"jul(?:y)?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?")
DATE_CONTEXT = re.compile(r"(?:%s)\s*(?:&nbsp;|\s)*$" % _MONTHS, re.I)
DATE_TRAIL = re.compile(r"^\s*(?:</span>)?\s*,?\s*(?:&nbsp;|\s)*(?:19|20)\d{2}\b", re.I)


def _is_date_range(text, start, end):
    """True when the interval sits in a date label -- a month before it, or a
    year straight after."""
    before = re.sub(r'<[^>]+>', '', text[max(0, start - 40):start])
    after = text[end:end + 40]
    return bool(DATE_CONTEXT.search(before) or DATE_TRAIL.search(
        re.sub(r'<span[^>]*>[^<]*</span>', '', after)))


def check_interval_bounds_built(q, errors):
    """An interval is two expression references and a text dash."""
    seen = set()
    for label, text in _iter_text_fields(q):
        for tb in ANY_TABLE.findall(text):
            if REFERENCE_TABLE.search(tb):
                continue
            _hit = PLAINTEXT_INTERVAL.search(tb)
            if _hit and not _is_date_range(tb, _hit.start(), _hit.end()) \
                    and label not in seen:
                seen.add(label)
                errors.append(
                    f"{label}: an interval bound is plain text inside a data table — "
                    f"the dash is a §0 twin, the two BOUNDS go through the Builder: "
                    f'@Expression[a]<span aria-hidden="true">&ndash;</span>'
                    f'<span class="sr-only">to</span>@Expression[b]')
    for vi, v in enumerate(q.get("variables") or []):
        for row in ((v or {}).get("set") or []):
            for ci, cell in enumerate(row or []):
                key = "variables[%d][%s]" % (vi, _col_name(ci))
                _h = PLAINTEXT_INTERVAL.search(cell) if isinstance(cell, str) else None
                if (_h and key not in seen
                        and not _is_date_range(cell, _h.start(), _h.end())):
                    seen.add(key)
                    errors.append(
                        f"{key}: an interval bound is plain text in a variable cell — "
                        f"a variable column holds BARE NUMBERS, so a class is two "
                        f"columns referenced as two expressions with a text dash")


def check_unit_suffix_built(q, errors):
    """A UNIT in an answer-box affix goes through the Expression Builder."""
    for si, step in enumerate(q.get("steps") or []):
        if not isinstance(step, dict):
            continue
        for ai, a in enumerate(step.get("answers") or []):
            if not isinstance(a, dict):
                continue
            for k in ("prefix", "suffix"):
                v = a.get(k)
                if isinstance(v, str) and BARE_UNIT_SUFFIX.match(v):
                    errors.append(
                        f"steps[{si}].answers[{ai}].{k}: the unit {v.strip()} is plain "
                        f"text in an answer-box affix — the field holds a REFERENCE, "
                        f"@Expression[N], and the expression carries \\percent or "
                        f"\\unit{{$}}")
                if isinstance(v, str) and LATEX_IN_AFFIX.search(v):
                    errors.append(
                        f"steps[{si}].answers[{ai}].{k}: raw LaTeX in an answer-box "
                        f"affix — the box is a PLAIN TEXT field and renders the literal "
                        f"characters. Build an expression and reference it: "
                        f"@Expression[N] (shape: 12.3.RD1 suffix, value \\unit{{mpg}})")


def check_copy_data_right(q, errors):
    """EACH Copy Data button is right-aligned.

    The old check looked only at the two TOP-LEVEL keys (a nativeSynthesis stem
    lives in steps[0].questionStatement), searched the WHOLE field so one wrapped
    button excused its unwrapped neighbours, and warned rather than blocked.
    22 questions carried a left-aligned button unreported.
    """
    # NO label gate. 12.1.CQ1 and 21 others bake the table AND its button into a
    # variable column, so gating on stem labels found 0 of 10 buttons in that
    # file -- the §8b trap again: a check that matches nothing reports clean.
    # Placement (never in a tutor) is a separate check; this one is alignment,
    # which applies wherever the button ends up.
    for label, text in _iter_text_fields(q):
        for m in COPY_BTN.finditer(text):
            if not BTN_RIGHT_LEAD.search(text[max(0, m.start() - 80):m.start()]):
                errors.append(
                    f"{label}: a Copy Data button is not right-aligned — wrap EACH "
                    f'button in <div style="text-align:right"> directly after its '
                    f"</table>, then a single <br /> (check re-scoped 2026-09-09)")


_TRAILING_JUNK = re.compile(
    r'(?:\s|&nbsp;|&rdquo;|&ldquo;|&quot;|&rsquo;|<br\s*/?>|'
    r'</?[a-zA-Z][^>]*>|["”’\'])+$')


def _resolve_refs(text, q):
    """Substitute refs so the LAST CHARACTER is the real one."""
    text = re.sub(r'@Expression\[\d+\]', 'X', text)
    cells = {}
    for v in q.get("variables") or []:
        name = (v or {}).get("name")
        rows = (v or {}).get("set") or []
        if not name or not rows:
            continue
        for ci, cell in enumerate(rows[0] or []):
            cells["%s[%s]" % (name, _col_name(ci))] = (
                cell if isinstance(cell, str) else str(cell))
    return re.sub(r'@Variable\.([A-Za-z0-9_]+\[[A-Z]+\])',
                  lambda m: cells.get(m.group(1), 'X'), text)


def check_solution_full_stop(q, warnings):
    """A Solution ends with a full stop. NOT the solution-closer question."""
    for si, step in enumerate(q.get("steps") or []):
        if not isinstance(step, dict):
            continue
        sol = (step.get("solution") or "").strip()
        if not sol:
            continue
        core = _TRAILING_JUNK.sub('', _resolve_refs(sol, q)).strip()
        if core and core[-1] not in '.!?:':
            warnings.append(
                f"steps[{si}].solution: does not end with a full stop — it ends "
                f"{core[-30:]!r}. A Solution closes with '.', never a bare value "
                f"or an unpunctuated quote")


def check_prose_mathml(q, warnings):
    """No hand-written <math> in an authored field.

    Added 2026-09-04 after 3.1.RD1 and 3.2.RD1 shipped 15 inline <math> blocks
    written straight into solution prose. A single-character variable is <var>;
    a sub/sup or x-bar is an aria-hidden/sr-only twin; an equation is an
    expression. Raw MathML in a field is none of those and no check saw it.
    """
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        # A figure drawn in the field carries its numbers as <math> in a
        # <foreignObject> (figure-numbers-math, 2026-12-03): that is the
        # figure's house form, not prose. 2.2.TB7's figures sit in the stem.
        text = re.sub(r'<foreignObject\b.*?</foreignObject\s*>', '', text,
                      flags=re.S | re.I)
        for _ in re.finditer(r'<math[ >]', text):
            warnings.append(
                f"{label}: hand-written <math> in prose — an equation belongs in "
                f"the Expression Builder, a single-character variable in <var>, "
                f"a sub/sup or x-bar in an aria-hidden/sr-only twin (§2/§3; "
                f"3.1.RD1 + 3.2.RD1, 2026-09-04)")


_FORMULA_TWIN = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>((?:(?!</span>).)*)</span>\s*'
    r'(?=<span[^>]*class="[^"]*\bsr-only\b)', re.S | re.I)
_FORMULA_OPS = re.compile('[−+=×÷/·⋅≈≤≥<>]')


def check_formula_twin(q, errors):
    """A maths formula is an expression, never an HTML twin -- in prose, a table header
    or an answer choice.

    The twin is for ONE sub/superscript or x-bar (s squared, n sub 1, z sub alpha/2),
    technology commands in <code>, Roman numerals and ranges. A visible half that holds
    a variable and an operator OUTSIDE any sub/sup ("(O - E)^2/E", "P(X = x)") is a
    formula typed as HTML. TH8 10.6 shipped one in its table header and a solution,
    2026-11-09; the residual-maths warning listed it, but its first examples were
    exempt caption numbers and it was waved through. So this one blocks.

    Exempt: a book lookup-table excerpt (qbx-tthl, "Excerpt from the table", up to its
    </table>; author, 2026-11-06) and text the student types into a tool ("In A5 type
    P(x-bar > ...").
    """
    fields = list(_iter_text_fields(q))
    for si, step in enumerate(q.get("steps", []) or []):
        for ai, a in enumerate((step or {}).get("answers", []) or []):
            if isinstance(a, dict) and isinstance(a.get("text"), str):
                fields.append((f"steps[{si}].answers[{ai}].text", a["text"]))
    seen = set()
    for label, text in fields:
        for m in _FORMULA_TWIN.finditer(text):
            vis = m.group(1)
            if re.search(r'<code\b', vis, re.I) or not re.search(r'<(?:var|sup|sub)\b', vis, re.I):
                continue
            outer = re.sub(r'<(su[bp])\b[^>]*>.*?</\1>', ' ', vis, flags=re.S | re.I)
            if not _FORMULA_OPS.search(_html.unescape(re.sub(r'<[^>]+>', '', outer))):
                continue
            pre = text[:m.start()]
            if re.search(r'\btype\s*$', pre, re.I):
                continue
            if any(i >= 0 and '</table>' not in pre[i:]
                   for i in (pre.rfind('qbx-tthl'), pre.rfind('Excerpt from the table'))):
                continue
            shown = _html.unescape(re.sub(r'<[^>]+>', '', vis)).strip()
            key = (re.sub(r'\[\d+\]', '[*]', label), shown)
            if key in seen:
                continue
            seen.add(key)
            errors.append(
                f"{label}: formula typed as HTML -- {shown!r} is an aria-hidden/sr-only "
                f"twin of a formula. A formula goes through the Expression Builder, in a "
                f"table header too; the twin is only for one sub/superscript, x-bar, a "
                f"<code> command or a Roman numeral (TH8 10.6, 2026-11-09)")


_SVG_BLOCK = re.compile(r'<svg\b.*?</svg>', re.S | re.I)
_SPACED_DASH = re.compile(r'(?:&nbsp;|\s)(?:&mdash;|&ndash;|\u2014|\u2013)|'
                          r'(?:&mdash;|&ndash;|\u2014|\u2013)(?:&nbsp;|\s)')


def check_dash_spacing(q, warnings):
    """An en or em dash is set CLOSED UP -- no space on either side.

    Added 2026-09-11 (author, during the Ch 2 2.2 Elite round). The house form is
    `once&mdash;which`, never `once &mdash; which`, and it holds everywhere a dash
    appears in prose: a Solution body, a tutor header, an EE, a per-iteration
    variable cell. Range dashes between class limits were already closed up, so
    this only ever fires on a parenthetical dash.

    SVG text is skipped: a label baked into a figure is the documented §2/§7
    exemption and its spacing is a drawing decision, not prose.

    Measured when it was written: 7 hits in 2.2.TB5, 24 in 2.4.TB27, 4 in
    2.4.TB26, 2 in 2.2.RD2, 1 in 2.2.TB4 -- 38 across a chapter that was
    otherwise reporting 0 errors, because nothing had ever looked.
    """
    seen = set()

    def _scan(label, text):
        prose = _SVG_BLOCK.sub('', text)
        hits = _SPACED_DASH.findall(prose)
        if not hits or label in seen:
            return
        seen.add(label)
        n = len(hits)
        warnings.append(
            f"{label}: {n} spaced en/em dash{'es' if n > 1 else ''} — dashes are "
            f"set closed up, `once&mdash;which` not `once &mdash; which` "
            f"(author, 2026-09-11)")

    for label, text in _iter_text_fields(q):
        _scan(label, text)
    # _iter_text_fields yields only the variable cells that carry a table, an SVG
    # or a highlight <style> -- a PROSE column (a per-iteration solution body, an
    # EE) is invisible to it. The first draft of this check inherited that blind
    # spot and reported 0 on 2.4.TB27's 24 dashes and 2.2.TB5's 7, every one of
    # them in a prose column. Walk the cells directly.
    for vi, v in enumerate(q.get("variables", []) or []):
        for ri, row in enumerate((v or {}).get("set", []) or []):
            for ci, cell in enumerate(row or []):
                if isinstance(cell, str):
                    _scan(f"variables[{vi}].set[*][{_col_name(ci)}]", cell)


def _col_index(col):
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch.upper()) - 64)
    return n - 1


def _variable_ask_token(q, stem):
    """The @Variable token when a step statement is nothing but that token AND
    its cells read as questions (end in '?' or open with an ask verb)."""
    m = re.fullmatch(r'\s*(@Variable\.(\w+)\[(\w+)\])\s*', _plain(stem))
    if not m:
        return None
    tok, name, col = m.groups()
    for v in q.get("variables", []) or []:
        if isinstance(v, dict) and v.get("name") == name:
            ci = _col_index(col)
            cells = [r[ci] for r in (v.get("set") or [])
                     if isinstance(r, list) and ci < len(r) and isinstance(r[ci], str)]
            if cells and all(_plain(c).rstrip().endswith("?") or _ASK_VERB.match(_plain(c))
                             for c in cells):
                return tok
    return None


def check_ask_not_repeated(q, warnings):
    """§1a: the ask appears ONCE, in the opening paraphrase.

    Added 2026-09-04. tutor_shape_check.py compared the copied setup against
    `questionHeader`, so on a single-step question -- where there is no
    questionHeader -- it could not see the repeat at all. This compares the
    STEM's own ask sentences against the text below the paraphrase, which is
    what actually found the 6 files a pattern-based sweep had missed.
    """
    for si, step in enumerate(q.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        stem = step.get("questionStatement") or ""
        sents = [x.strip() for x in re.split(r'(?<=[.?])\s+', _plain(stem))
                 if len(x.strip()) > 18]
        asks = [s for s in sents if s.rstrip().endswith("?") or _ASK_VERB.match(s)]
        # 2026-09-16 (2.2.TB7). A step whose whole statement is ONE variable
        # reference carries its ask in the variable cells, so the sentence test
        # above sees a 16-character token and finds no ask -- and the repeat went
        # to review. Treat the token as the ask when its cells read as questions.
        # Multi-step only: in a single-step question the one variable usually
        # holds the WHOLE stem -- scenario and givens as well as the ask -- and
        # the header must carry it (6.3.CQ1_elite is that shape).
        var_ask = (_variable_ask_token(q, stem)
                   if q.get("_writerMode") == "multiStepMixed" else None)
        if not asks and not var_ask:
            continue
        for k in ("hint", "solution", "explainError"):
            v = step.get(k) or ""
            if not v or not _SEP_RE.search(v):
                continue
            head = _SEP_RE.split(v, 1)[0]
            parts = re.split(r'<br\s*/?>\s*<br\s*/?>', head, 1)
            if len(parts) < 2 or "You were asked" not in head:
                continue
            if _NONAMING.search(_plain(parts[0])):
                continue          # opener names no task; the ask cannot be dropped
            if var_ask and var_ask in parts[1]:
                warnings.append(
                    f"steps[{si}].{k}: the ask is repeated below a paraphrase "
                    f"that already names it — §1a, the ask appears ONCE. "
                    f"“{var_ask}” is the step's whole question")
                continue
            below = _key(parts[1])
            for a in asks:
                if _key(a) and _key(a) in below:
                    warnings.append(
                        f"steps[{si}].{k}: the ask is repeated below a paraphrase "
                        f"that already names it — §1a, the ask appears ONCE. "
                        f"“{_plain(a)[:60]}”")
                    break


def check_list_break_spacing(q, warnings):
    """A list already carries its own bottom margin.

    Added 2026-09-04 (author ruling): '</ul><br /><br />' renders as a SECOND
    blank line. One blank line between paragraphs, not two.
    """
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        # SEP (the Header/Body divider) is '<br />\n<br />\n' and legitimately
        # follows a list; SEP_PARA is '<br /><br />' with no newline. Match only
        # the latter, or this fires on every header whose givens end in a list.
        n = len(re.findall(r'</(?:ul|ol)>\s*(?:<br\s*/?>){2,}', text))
        # \s* added 2026-10-05: 4.1.CQ7/RD1/RD2 wrote '</ol>\n<br /><br />' and
        # the newline let it past. Elite flagged all three. The divider SEP
        # still never matches: its two breaks are separated by a newline.
        for _ in range(n):
            warnings.append(
                f"{label}: '</ul><br /><br />' — the list's own bottom margin is "
                f"the paragraph gap, so this renders as a second blank line. "
                f"One blank line between paragraphs, not two (2026-09-04)")


def check_operator_in_prose(q, warnings):
    seen = set()
    def scan(text, where):
        for m in OP_IN_PROSE.finditer(text or ""):
            frag = re.sub(r'<[^>]+>', '', m.group(0)).strip()
            key = (where, frag[:60])
            if key in seen:
                continue
            seen.add(key)
            warnings.append(
                "%s: an operator sits in prose between expression references — "
                "\"%s\". A relation is ONE mathematical object: build it as a "
                "single expression, or a reader announces two fragments with a "
                "stray operator between them (§5c)." % (where, frag[:70]))
    for si, step in enumerate(q.get("steps") or []):
        if not isinstance(step, dict):
            continue
        for k, v in step.items():
            if isinstance(v, str):
                scan(v, "steps[%d].%s" % (si, k))
    for var in q.get("variables") or []:
        for row in var.get("set") or []:
            for cell in row:
                if isinstance(cell, str):
                    scan(cell, "variables[%s].set" % var.get("name"))


def check_expression_variable_chip(q, errors):
    """An expression's LaTeX references a variable as \\variable[NAME][COL].

    Added 2026-10-05 (Elite, 4.1.CQ7, 4.1.RD1, 4.1.RD2): a hand-typed
    '@Variable.var[F]' in an expression's `value` is not a Variable Manager
    chip, so the Expression Builder shows the words and the Variable Manager
    does not open on it. check_value_mathml_refs_agree() skipped it because it
    only compares when the value HAS a \\variable reference. The mathml side
    keeps <mn>@Variable.NAME[COL]</mn> (EXPRESSION_BUILDER_RULE.md); only the
    LaTeX value is wrong.
    """
    for e in q.get("expressions") or []:
        val = e.get("value") or ""
        hits = re.findall(r'@Variable\.\w+\[\w+\]', val)
        if hits:
            errors.append(
                "expressions[%s]: value types the variable as text (%s), not "
                "the Variable Manager chip \\variable[NAME][COL] -- select it "
                "through the Variable Manager (Elite, 4.1.CQ7, 2026-10-05)"
                % (e.get("index"), ", ".join(sorted(set(hits)))))


def check_rounding_instruction(q, warnings):
    """'Round your answer to N decimal places.' -- never 'Express your answer
    as a decimal.' (Elite, 4.1.CQ7, 4.1.RD1, 4.1.RD2, 2026-10-05). The house
    wording states the precision the DecimalAccuracy setting enforces.
    The 2.1 'Round up' rule still applies where the Solution rounds up."""
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        if re.search(r'Express your answer as a decimal', text, re.I):
            warnings.append(
                f"{label}: 'Express your answer as a decimal' -- use the rounding "
                f"instruction 'Round your answer to N decimal places.' "
                f"(Elite, 4.1.CQ7, 2026-10-05)")


def check_outcome_sequence_spoken(q, warnings):
    """An outcome made of several results (HHH, HHT) is read letter by letter,
    'H H H', to match the figure -- not 'heads, heads, heads', which runs the
    outcomes together so the listener cannot tell where one ends
    (Elite, 4.1.CQ6, 2026-10-05)."""
    seen = set()
    for label, text in _iter_text_fields(q):
        for m in re.finditer(r'<span class="sr-only">([^<]*)</span>', text):
            if re.search(r'\b(?:heads|tails),\s*(?:heads|tails),\s*(?:heads|tails)\b',
                         m.group(1), re.I):
                key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
                if key in seen:
                    continue
                seen.add(key)
                warnings.append(
                    f"{label}: screen-reader text spells an outcome sequence as "
                    f"words ('heads, heads, tails') -- read each outcome letter "
                    f"by letter, 'H H T' (Elite, 4.1.CQ6, 2026-10-05)")


def check_prefix_equals(q, warnings):
    """A free-response answer box whose prefix names the quantity reads
    "P(E or F) =", with the equal sign (Elite, 4.2.CQ3/CQ4, 2026-10-06).
    Without it the box reads as a label, not as the quantity equal to the
    value typed after it."""
    ex = {str(e.get("index")): (e.get("value") or "") for e in (q.get("expressions") or [])}
    for si, st in enumerate(q.get("steps") or []):
        if st.get("answerType") != "freeResponse":
            continue
        for a in (st.get("answers") or [])[:1]:
            pre = (a.get("prefix") or "").strip()
            m = re.fullmatch(r'@Expression\[(\d+)\]', pre)
            if not m:
                continue
            v = ex.get(m.group(1), "").strip()
            if v and not v.endswith("="):
                warnings.append(f"steps[{si}].answers: answer-box prefix '{v}' has no equal sign "
                                f"-- write it as '{v}=' (Elite, 4.2.CQ4, 2026-10-06)")


def check_figure_box_width(q, errors):
    """A titled figure box is a shrink-to-fit `display:inline-block` span with
    a max-width. When the SVG inside it is `width:100%` and the box itself sets
    no width, each waits on the other and the browser sizes the box to its
    title bar: the student portal drew the 4.1.CQ6 tree at about 190 px, so
    16-unit labels showed at 6-7 px and Elite reported them unreadable twice
    after the font had been enlarged (2026-11-03, 2026-11-04). Fix: add
    `width:100%;` to the box, beside its max-width, as the 4.2 figures do."""
    cells = _var_cells(q)
    def svg_full_width(chunk):
        if re.search(r'<svg\b[^>]*style="[^"]*(?<![-\w])width:\s*100%', chunk):
            return True
        for name, col in re.findall(r'@Variable\.(\w+)\[([A-Z])\]', chunk):
            if any(re.search(r'<svg\b[^>]*style="[^"]*(?<![-\w])width:\s*100%', c)
                   for c in cells.get((name, col), [])):
                return True
        return False
    seen = set()
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        for m in re.finditer(r'<span style="([^"]*display:\s*inline-block[^"]*)">', text):
            style = m.group(1)
            if "max-width" not in style or re.search(r'(?<![-\w])width:', style):
                continue
            if svg_full_width(text[m.end():m.end() + 1500]):
                key = re.sub(r'\[\d+\]', '[*]', label)
                if key in seen:
                    continue
                seen.add(key)
                errors.append(
                    f"{label}: a figure box (inline-block with max-width) holds a "
                    f"width:100% SVG but sets no width of its own, so the portal "
                    f"shrinks the figure to the title bar and its labels become "
                    f"unreadable -- add 'width:100%;' to the box style "
                    f"(Elite, 4.1.CQ6, 2026-11-04)")


_FR_LATEX = re.compile(r'\\(?!variable\b|percent\b)[A-Za-z]+|[\^_]')


def check_fr_answer_mathml(q, errors):
    """A free-response answer whose value is LaTeX with structure (a fraction,
    a power, a root: anything beyond one variable chip, a number or \\percent)
    must carry its MathML in textBoxes[].mathml, with frPattern
    "multipleAnswers". The writer builds MathML only for a bare chip or number;
    for \\dfrac{...}{...} it sends none and the save fails with 400
    "question.Steps[0].StepByStep.Steps[0].MathML: Answer[0] Text Box[0]
    MathML is required." (4.3.CQ1_elite, 2026-11-04, scraped and never saved
    before). Copy 4.5.TB35's shape: {"value": L, "textBoxes": [{"value": L,
    "mathml": "<math ...><mfrac><mn>@Variable.N[C]</mn>...</math>"}]}."""
    for si, st in enumerate(q.get("steps") or []):
        subs = [(f"steps[{si}]", st)] + [
            (f"steps[{si}].stepByStep[{bi}]", sb)
            for bi, sb in enumerate(st.get("stepByStep") or []) if isinstance(sb, dict)]
        for where, s in subs:
            if s.get("answerType") != "freeResponse":
                continue
            for ai, a in enumerate(s.get("answers") or []):
                boxes = a.get("textBoxes") or [{"value": a.get("value", "")}]
                for ti, tb in enumerate(boxes):
                    v = str(tb.get("value") or "")
                    if v and _FR_LATEX.search(v) and not tb.get("mathml"):
                        errors.append(
                            f"{where}.answers[{ai}] text box {ti}: answer '{v[:50]}' is "
                            f"LaTeX with structure but has no MathML -- the save fails "
                            f"with 400 'Answer Text Box MathML is required'; add "
                            f"textBoxes with its mathml, as 4.5.TB35 "
                            f"(4.3.CQ1, 2026-11-04)")


def check_complement_markup(q, warnings):
    """The complement is A^{\\complement} (A∁), which the student portal reads
    "A complement". The retired form, <msup intent="complement:postfix(...)">
    over a letter c, is read "A to the c-th power" there; 4.4.TB3 kept it when
    the rest of 4.4 was switched and came back from Elite (2026-11-04)."""
    blob = json.dumps(q, ensure_ascii=False)
    n = blob.count('complement:postfix')
    if n:
        warnings.append(
            f"{n} complement(s) still use the retired complement:postfix intent "
            f"markup, read 'A to the c-th power' in the student portal -- write "
            f"A^{{\\complement}} (MathML mi mathvariant normal, &#x2201;), "
            f"as 4.4.TB1 to TB10 do (Elite, 4.4.TB3, 2026-11-04)")


# ---- Elite's 2026-11-05 notes, as checks (Chapter 5 sweep found each again) ----
_CENTERED = re.compile(r'<div[^>]*(?:text-align\s*:\s*center|class="text-center")[^>]*>.*?</div>', re.S | re.I)
_TECH_WIDGET = re.compile(r'<style\b.*?</style>.*?(?=<br />\s*Therefore|$)', re.S)   # the whole card
# Not prose: technology steps and GEE lists (<ol>), tables, keystrokes, the quoted closer.
_NOT_PROSE = re.compile(r'<ol\b.*?</ol>|<table\b.*?</table>|<kbd\b.*?</kbd>|<span class="kbd">.*?</span>'
                        r'|<span class="mono">.*?</span>|&ldquo;.*?&rdquo;|<div class="[^"]*(?:pan|qbx)[^"]*".*?</div>',
                        re.S | re.I)
_CALC = re.compile(r'\\d?frac|\\sqrt|\\sum|\\times|\\cdot|\\div|=\s*1\s*-\s*\S')


def _is_calc(v):
    """A formula or calculation, not notation: 'P(X = 0) = 0.27' is a value
    statement, '(n = 6, p = 0.3)' a list, '=1-' an Excel keystroke."""
    if re.fullmatch(r'\s*=\s*1\s*-\s*', v):
        return False
    if re.fullmatch(r'\s*\w+\s*=\s*\d?frac\{[^{}]*\}\{[^{}]*\}\s*', v):
        return False                                  # p = 1/4 is a value
    bare = re.sub(r'\\left\s*\(.*?\\right\s*\)', '()', v)
    return bool(_CALC.search(v)) or (bare.count("=") >= 2 and "," not in bare and ":" not in bare)


def _col_values(q, ref):
    """Values of a variable column, from '@Variable.V[C]' or '\\variable[V][C]'."""
    m = re.search(r'(?:@Variable\.(\w+)\[([A-Z]+)\]|\\variable\[(\w+)\]\[([A-Z]+)\])', ref)
    if not m:
        return []
    name, col = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
    ci = ord(col) - 65 if len(col) == 1 else 26 * (ord(col[0]) - 64) + ord(col[1]) - 65
    for v in q.get("variables") or []:
        if v.get("name") == name:
            return [str(r[ci]) for r in v.get("set") or [] if ci < len(r)]
    return []


def check_tutor_formula_inline(q, warnings):
    """A formula or calculation in a Hint or Solution goes on its own centered
    line with the substitution and result, not inside the sentence (Elite,
    5.1.RD1 and 5.1.RD3, 2026-11-05). Notation such as P(X = x) or n = 10 may
    stay in the sentence; only a formula or a calculation is flagged."""
    exprs = {e.get("index"): (e.get("value") or "")
             for e in (q.get("expressions") or []) if isinstance(e, dict)}
    for label, st in _iter_steps(q):
        for fld in ("hint", "solution"):
            t = st.get(fld) or ""
            outside = _CENTERED.sub(" ", _NOT_PROSE.sub(" ", _TECH_WIDGET.sub(" ", t)))
            # a labelled list item ('Point estimate: ...', 'Margin of error: ...') is the confidence-interval
            # Solution's own form (hawkes-qb-tech-answers CI rule 3), not a formula in a sentence; the more
            # specific rule wins (9.2 walk R2, Hala 2026-12-11)
            outside = re.sub(r"<li>\s*[A-Z][^<:@]{0,40}:\s*@Expression\[\d+\][^<]*</li>", " ", outside)
            for k in re.findall(r"@Expression\[(\d+)\]", outside):
                if _is_calc(exprs.get(int(k), "")):
                    warnings.append(
                        f"{label}.{fld}: formula @Expression[{k}] sits inside the sentence -- put the "
                        f"formula, substitution and result on their own centered lines "
                        f"(Elite, 5.1.RD1/RD3, 2026-11-05)")
                    break


def check_var_equals_plain(q, warnings):
    """'X =' that defines a random variable is Math ('X=' in the Expression
    Builder); 'the number of ...' stays plain text (Elite, 5.1.CQ3, 2026-11-05)."""
    for label, txt in _iter_text_fields(q):
        if re.search(r'(?<!\()<var>[A-Z]</var>\s*=\s(?!<var>)', txt or ""):   # not P(X = x)
            warnings.append(f"{label}: '<var>X</var> =' written as text -- build 'X=' in the "
                            f"Expression Builder (Elite, 5.1.CQ3, 2026-11-05)")


def check_article_before_vowel(q, warnings):
    """'a @Variable' becomes 'a applicant' in a version whose value starts with
    a vowel sound (Elite, 5.1.CQ3 rows 11-12, 2026-11-05)."""
    blob = json.dumps(q.get("steps") or [], ensure_ascii=False)
    seen = set()
    for m in re.finditer(r'\b[Aa] (@Variable\.\w+\[[A-Z]+\])', blob):
        ref = m.group(1)
        if ref in seen:
            continue
        seen.add(ref)
        bad = sorted({v for v in _col_values(q, ref)
                      if re.match(r'[aeiouAEIOU]', v) and not re.match(r'(?i)(uni|use|usu|eu|one|once)', v)})
        if bad:
            warnings.append(f"'a {ref}' reads 'a {bad[0]}' in some versions -- reword or change the "
                            f"values so the article fits every version (Elite, 5.1.CQ3, 2026-11-05)")


def check_factor_dots(q, warnings):
    """Numbers multiplied side by side (15 0.3^2 0.7^4, e^{-2.5}2.5^3) read as one
    long number; put \\cdot between the factors (Elite, 5.2.CQ3, 2026-11-05)."""
    V = r'\\variable\[\w+\]\[[A-Z]+\]'
    pat = re.compile(r'(?:%s|\d|\})\s*%s\s*\^' % (V, V))
    for e in q.get("expressions") or []:
        v = (e.get("value") or "") if isinstance(e, dict) else ""
        if pat.search(v):
            warnings.append(f"expressions[{e.get('index')}]: factors written side by side with no "
                            f"\\cdot -- the substituted numbers read as one number "
                            f"(Elite, 5.2.CQ3, 2026-11-05)")


def check_equals_on_rounded(q, warnings):
    """A calculation that ends in a rounded value uses approx, not = (Elite,
    5.2.CQ3, 2026-11-05: 15 0.3^2 0.7^4 = 0.3241, exact 0.324135). Flags a
    calculation whose last value is a column with 4 or more decimals in every
    version; an exact value may keep '=' (use a per-version sign column)."""
    steps_blob = json.dumps(q.get("steps") or [])
    for e in q.get("expressions") or []:
        if not isinstance(e, dict) or "@Expression[%s]" % e.get("index") not in steps_blob:
            continue
        v = e.get("value") or ""
        m = re.search(r'(=)\s*(\\variable\[\w+\]\[[A-Z]+\])\s*\}?\s*$', v)
        if m and _is_calc(v[:m.start()] + "=") and re.search(r'\\d?frac|\^|\\cdot|\\times|C_|\\sqrt', v):
            vals = _col_values(q, m.group(2))
            if vals and all(re.fullmatch(r'-?\d*\.\d{4,}', x) for x in vals) and not _ends_exact(q, v):
                # exact in every version (2 x 0.336302 = 0.672604, BEG4 7.3.TB12, 2026-11-18) keeps '='
                warnings.append(f"expressions[{e.get('index')}]: the calculation ends '= {m.group(2)}', a "
                                f"4-decimal value -- if it is rounded, write approx "
                                f"(Elite, 5.2.CQ3, 2026-11-05)")


def check_math_in_card_title(q, errors):
    """Math in a technology card's dark title bar renders dark on dark and
    cannot be seen (Elite, 5.2.CQ3 screenshot, 2026-11-05). Title it in words."""
    for label, st in _iter_steps(q):
        for fld in ("hint", "solution"):
            if re.search(r'<div style="background:#[0-9a-fA-F]{6};color:#fff[^>]*>[^<]*@Expression',
                         st.get(fld) or ""):
                errors.append(f"{label}.{fld}: an expression in the technology card's title bar is "
                              f"invisible on the dark background -- use words, e.g. 'Find the "
                              f"Probability with Technology' (Elite, 5.2.CQ3, 2026-11-05)")


def check_sbs_fr_settings(q, warnings):
    """Each Step-By-Step free-response step needs its own textBoxSize and
    settings, with 'Accurate To' (DecimalAccuracy) matching the answer's
    decimals; with none the box shows Auto (Elite, 5.1.RD3, 2026-11-05)."""
    for si, st in enumerate(q.get("steps") or []):
        for bi, sb in enumerate(st.get("stepByStep") or []):
            if not isinstance(sb, dict) or sb.get("answerType") != "freeResponse":
                continue
            md = sb.get("metadata") or {}
            lbl = f"steps[{si}].stepByStep[{bi}]"
            if not sb.get("textBoxSize") or not md:
                warnings.append(f"{lbl}: free-response sub-step with no textBoxSize/settings -- the "
                                f"box shows Auto; size it to the answer and set Accurate To "
                                f"(Elite, 5.1.RD3, 2026-11-05)")
                continue
            acc = md.get("DecimalAccuracy")
            if acc is None:
                continue
            for a in sb.get("answers") or []:
                if not (isinstance(a, dict) and a.get("isCorrect")):
                    continue
                val = str(a.get("value") or "")
                vals = _col_values(q, val) if "variable" in val else [val]
                decs = {len(x.split(".")[1]) if "." in x else 0 for x in vals
                        if re.fullmatch(r'-?\d+(\.\d+)?', x)}
                if decs and str(max(decs)) != str(acc):
                    warnings.append(f"{lbl}: Accurate To is {acc} but the answer has {max(decs)} "
                                    f"decimal place(s) (Elite, 5.1.RD3, 2026-11-05)")


# ---- Elite's 2026-11-09 notes, as checks (Chapter 5, second round) ----
_TUTOR_FLDS = ("hint", "solution", "explainError")
_CMP_WORDS = re.compile(r'\b(?:is|are|was|lies)\s+(?:(?:far|much|well|still|only)\s+)?'
                        r'(?:below|above|less than|greater than|more than|higher than|lower than|'
                        r'smaller than|larger than|bigger than|'
                        r'(?:higher|lower|greater|smaller|larger)(?=[.,;]))', re.I)


def _expr_map(q):
    return {e.get("index"): e for e in (q.get("expressions") or []) if isinstance(e, dict)}


def _norm_tex(v):
    v = re.sub(r'\\unit\{\$\}\\invistimes\s*', '', v or "")
    v = re.sub(r'\\percent|\\%|\s|\{,\}', '', v)
    return v.rstrip('}')


def _header_end(text):
    """End of the tutor header: the first Header/Body divider, or -1."""
    return text.find("<br />\n<br />\n")


def check_table_spacing(q, warnings):
    """A table sits like a centred <div>: '<br />&nbsp;' before <table> and a
    single '<br />' after </table> (Elite, 5.1.RD1, 5.1.CQ3 and 5.2.RD1,
    2026-11-09). In a tutor field whose header ENDS with the table, the
    '<br /><br />' after it is the Header/Body divider and stays."""
    for label, txt in _iter_text_fields(q):
        if not txt or "<table" not in txt or label.startswith("variables"):
            continue
        t = _TECH_WIDGET.sub(lambda m: " " * len(m.group(0)), txt)       # keep positions
        div = _header_end(t) if any(label.endswith(f) for f in _TUTOR_FLDS) else -1
        for m in re.finditer(r'<table\b', t):
            # widget tables carry a qbx- CLASS; a Copy Data table's
            # aria-labelledby="qbx-...-title" is not one (2026-11-12)
            if re.search(r'class="[^"]*qbx', t[m.start():m.start() + 120]):
                continue
            pre = t[:m.start()].rstrip()
            # a Copy Data table's title paragraph is part of the table block
            # (Hala, 2026-11-12): the spacer goes before the title
            pre = re.sub(r'<p id="qbx-[^"]*-title"[^>]*>.*?</p>\s*$', '', pre, flags=re.S).rstrip()
            # '<br />', a line break, '&nbsp;' is the same spacer (BEG4 Ch2 walk T-4)
            pre = re.sub(r"<br\s*/?>\s*&nbsp;$", "<br />&nbsp;", pre)
            if pre and not pre.endswith("<br />&nbsp;") and not re.search(r'<div[^>]*>\s*$', pre):
                warnings.append(f"{label}: no '<br />&nbsp;' before <table> -- a table is spaced like a "
                                f"centred <div> (Elite, 5.2.RD1, 2026-11-09)")
                break
        for m in re.finditer(r'</table>\s*<br\s*/?>\s*(?:&nbsp;\s*)?<br\s*/?>', t):
            # the table ends the tutor header: the run after it holds the Header/Body divider
            # (hint/solution '<br />\n<br />\n'; the GEE header ending '<br />&nbsp;<br />\n<br />\n')
            if div >= 0 and m.start() <= div <= m.end():
                continue
            warnings.append(f"{label}: more than one <br /> after </table> -- use a single <br /> "
                            f"(Elite, 5.1.CQ3, 2026-11-09)")
            break


def check_times_between_factors(q, warnings):
    """Substituted values are multiplied with a dot, as the book writes them:
    50 . 0.2, not 50 x 0.2 (Elite, 5.2.CQ6, 2026-11-09). Scientific notation
    (\\times 10^) is exempt."""
    V = r'\\variable\[\w+\]\[[A-Z]+\]'
    pat = re.compile(r'(?:\d|%s|\\right\)|\))\s*\\times\s*(?!10\^)(?:\d|%s|\\left\(|\()' % (V, V))
    for e in q.get("expressions") or []:
        v = (e.get("value") or "") if isinstance(e, dict) else ""
        if pat.search(v):
            warnings.append(f"expressions[{e.get('index')}]: substituted values multiplied with "
                            f"\\times -- the book writes the product with a dot, \\cdot "
                            f"(Elite, 5.2.CQ6, 2026-11-09)")


def check_dfrac_display_size(q, warnings):
    """A \\dfrac must render at display size: its MathML needs displaystyle="true"
    (an <mstyle> wrapper or a displaystyle <mtable>). Without it the GEE
    fractions showed small (Elite, 5.4.RD2, 2026-11-09)."""
    for e in q.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        v, mml = e.get("value") or "", e.get("mathml") or ""
        if "\\dfrac" in v and "<mfrac" in mml and 'displaystyle="true"' not in mml:
            warnings.append(f"expressions[{e.get('index')}]: \\dfrac without displaystyle in its MathML "
                            f"-- the fraction renders small; wrap the <mfrac> in <mstyle "
                            f"displaystyle=\"true\"> (Elite, 5.4.RD2, 2026-11-09)")


def check_one_calculation_split(q, warnings):
    """One continuous calculation is one expression (an \\eqalign), not two
    expressions stacked in one centred <div>: sigma^2 = ... then sigma = sqrt(sigma^2)
    (Elite, 5.4.RD2, 2026-11-09). Flagged only when the second expression uses
    the first one's left side, so two separate results (spring and summer) pass."""
    E = _expr_map(q)
    for label, txt in _iter_text_fields(q):
        for m in re.finditer(r'<div[^>]*text-align\s*:\s*center[^>]*>\s*@Expression\[(\d+)\]\s*(?:<br\s*/?>\s*)+'
                             r'@Expression\[(\d+)\]\s*</div>', txt or "", re.I):
            a, b = (E.get(int(i), {}).get("value") or "" for i in m.groups())
            a = re.sub(r'^\\eqalign\{', '', a)
            lhs = a.split("=")[0].replace("&", "").strip()
            rhs_b = "=".join(b.split("=")[1:])
            if len(lhs) >= 2 and lhs in rhs_b:
                warnings.append(f"{label}: @Expression[{m.group(1)}] and @Expression[{m.group(2)}] are one "
                                f"continuous calculation -- make them one expression with \\eqalign "
                                f"(Elite, 5.4.RD2, 2026-11-09)")


# --- Work a value out once (Elite 7.3.RD1 and 7.3.TB9, 2026-12-16; Hala 'yes' to the rule) ---------------------
# A Solution shows a result as formula -> numbers substituted -> value, where the value is found; everything after
# uses the value: a later display in the same Solution, or a later part ("From Part 1, sigma_p-hat ~ 0.058583").
_WO_NUM = r'(?:\d+\.\d+|\d+\{,\}\d+|\d{2,}|\\variable\[[A-Z]+\]\[[A-Z]+\])'
_WO_VALUE = re.compile(r'^\{?\s*(?:-|\\variable\[[A-Z]+\]\[[A-Z]+\])?\s*\{?\s*(?:\d+(?:\{,\}\d+)*(?:\.\d+)?|'
                       r'\\variable\[[A-Z]+\]\[[A-Z]+\])\s*\}?\s*(?:\\ldots)?\s*\}?$')


def _wo_norm(t):
    t = (t or "").replace("<br />", "")
    return re.sub(r'\\left|\\right|\s+|\\,|\\!|\\displaystyle', '', t)


def _wo_split_top(t, seps=('=', r'\approx')):
    """Split at = and \\approx outside braces."""
    out, depth, cur, i = [], 0, '', 0
    while i < len(t):
        c = t[i]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
        if depth == 0:
            hit = next((s for s in seps if t.startswith(s, i)), None)
            if hit:
                out.append(cur); cur = ''; i += len(hit); continue
        cur += c
        i += 1
    out.append(cur)
    return out


def _wo_chains(v):
    """Each calculation in an expression as its list of segments; \\eqalign rows that start with = or \\approx
    continue the row above."""
    v = _wo_norm(v)
    m = re.match(r'^\\eqalign\{(.*)\}$', v)
    rows = (m.group(1) if m else v).split('\\\\')
    chains = []
    for r in rows:
        r = r.replace('&', '')
        r = re.sub(r'^\\text\{[^{}]*:\s*\}', '', r)      # a row label ('Boomers, high: ')
        if not r:
            continue
        segs = _wo_split_top(r)
        # a sign column then the value (TB8 '\variable[V][AH]\variable[V][O]', = or ~ by version) ends a segment
        m2 = re.match(r'^(.+?)(\\variable\[[A-Z]+\]\[[A-Z]+\]\\variable\[[A-Z]+\]\[[A-Z]+\])$', segs[-1])
        if m2 and re.search(r'\\(?:sqrt|dfrac|frac)|[-+]', m2.group(1)):
            segs[-1:] = [m2.group(1), m2.group(2)[m2.group(2).index('\\variable', 1):]]
        if chains and segs[0] == '':
            chains[-1].extend(segs[1:])
        else:
            chains.append(segs)
    return chains


def _wo_symbolic(seg):
    s = re.sub(r'\\(?:text|mbox|mathrm|miitalic)\{[^{}]*\}', '', seg)
    s = re.sub(r'\\[A-Za-z]+', '', s)
    return bool(re.search(r'[A-Za-z]', s)) and not re.search(_WO_NUM, seg)


def _wo_computed(v):
    """Calculations of two or more numbers that this expression works out to a value: a whole segment that is
    followed by = or \\approx and a value."""
    out = set()
    for ch in _wo_chains(v):
        for i in range(len(ch) - 1):
            seg = ch[i].strip()
            # an exact fraction of two whole numbers is a value, not work (4.3.TH4 P(miss) = 56/77 used by
            # Part 2 as the exact probability, 2026-12-16)
            if re.fullmatch(r'\\d?frac\{\d+\}\{\d+\}', _wo_norm(seg)):
                continue
            if len(re.findall(_WO_NUM, seg)) >= 2 and re.search(r'\\(?:sqrt|dfrac|frac)|[-+]|\\times|\\cdot', seg) \
                    and any(_WO_VALUE.match(x.strip()) for x in ch[i + 1:]):
                out.add(seg)
    return out


def _wo_contains(v, seg):
    return seg in _wo_norm(v)


def check_one_correct_shown(q, out):
    """A free-response step marks ONE answer correct: the technology answer, first. Another accepted route keeps
    credit 100 with isCorrect false, or QB shows every one as 'the correct answer' (CLAUDE.md dual correct answers;
    BEG 4e 10.4.TH4 deploy read-back, 2026-12-16)."""
    for si, st in enumerate(q.get("steps") or []):
        if str(st.get("answerType", "")).lower() != "freeresponse":
            continue
        marked = [k for k, a in enumerate(st.get("answers") or []) if str(a.get("isCorrect")).lower() == "true"]
        if len(marked) > 1:
            out.append(f"steps[{si}]: {len(marked)} answers are marked correct (answers {marked}) -- keep isCorrect "
                       f"true on the technology answer only (first); every other accepted route stays at credit 100 with "
                       f"isCorrect false, or QB shows each one as the correct answer (dual correct answers rule, 2026-12-16)")


def check_work_once(q, errors):
    """Work a value out once (Elite 7.3.RD1 and 7.3.TB9, 2026-12-16).
    1 A result line shows the numbers substituted before its value: 'sigma = sqrt(p(1-p)/n) ~ 0.013257' with
      nothing substituted is flagged (a formula with symbols and operators, then the value).
    2 A calculation worked out to a value is not worked out again later: in a later display of the same Solution
      (sigma's square root again inside the z-score) or in a later part's Solution (TB9 Part 3 working out both
      sigmas again; 7.1.RD2 Part 2 dividing by 0.134/sqrt(36) again). The later place uses the value, with
      'From Part N, ...' across parts, at full precision when the calculation needs it.
    Only the Solution text before the tech block counts; Step-By-Step solutions are checked for 1 only (the main
    Solution repeats the Step-By-Step on purpose)."""
    E = _expr_map(q)

    def refs(text):
        return list(dict.fromkeys(int(i) for i in re.findall(r'@Expression\[(\d+)\]', (text or "").split("<style")[0])))

    for label, st in _iter_steps(q):
        for r in refs(st.get("solution")):
            for ch in _wo_chains((E.get(r) or {}).get("value")):
                if not re.search(_WO_NUM, "".join(ch)) and re.fullmatch(r'[01]', ch[-1].strip()):
                    continue                  # an identity worked in symbols (nCn = n!/n! = 1): nothing to substitute
                if len(ch) >= 3 and _WO_VALUE.match(ch[-1].strip()) and _wo_symbolic(ch[-2]) \
                        and re.search(r'\\(?:sqrt|dfrac|frac)|[-+]|\\times|\\cdot', ch[-2]):
                    errors.append(f"{label}.solution: @Expression[{r}] goes from the formula straight to the value "
                                  f"with nothing substituted -- show the numbers substituted where the value is "
                                  f"found (Elite 7.3.RD1, 2026-12-16)")
                    break
    found = []                      # (part, expr index, calculation)
    # The setup every tutor copies from the question header (tutor-header standard) repeats the given
    # displays on purpose: 5.4.CQ7's p = B/A and 6.2.CQ7's reported z-score are givens, not work (2026-12-16).
    setup = set(refs(q.get("questionHeader")))
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict):
            continue
        rs = [r for r in refs(st.get("solution")) if r not in setup]
        flagged = set()
        for r in rs:
            v = (E.get(r) or {}).get("value") or ""
            for part, r0, seg in found:
                if (r0 != r or part != si + 1) and _wo_contains(v, seg) and (part, r0, r) not in flagged:
                    flagged.add((part, r0, r))
                    where = "earlier in this Solution" if part == si + 1 else f"in Part {part}"
                    errors.append(f"steps[{si}].solution: @Expression[{r}] works out again a calculation already "
                                  f"worked out {where} (@Expression[{r0}]) -- use its value"
                                  + ("" if part == si + 1 else f", 'From Part {part}, ...'")
                                  + " (Elite 7.3.RD1, 7.3.TB9, 2026-12-16)")
            for seg in _wo_computed(v):
                if not any(s == seg for _, _, s in found):
                    found.append((si + 1, r, seg))
    # 3 A later part does not write an earlier part's formula again inside its own: once Part 1 found
    #   sigma_x-bar = sigma/sqrt(n), Part 2's z divides by sigma_x-bar, not by sigma/sqrt(n) (Hala, 7.1.RD2 and
    #   7.2.TB32, 2026-12-16). Only a formula nested inside a larger one counts; a later part may use the same
    #   formula on its own for a new calculation.
    defs = []                       # (part, expr index, symbol, formula)
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict):
            continue
        rs = [r for r in refs(st.get("solution")) if r not in setup]
        for r in rs:
            v = (E.get(r) or {}).get("value") or ""
            for part, r0, sym, f in defs:
                if part >= si + 1:
                    continue
                segs = [x for ch in _wo_chains(v) for x in [_wo_norm(y) for y in ch]
                        if not (ch and _wo_norm(ch[0]) == sym)]      # a row finding the same symbol again is new work
                for seg in segs:
                    if f in seg and seg != f:
                        errors.append(f"steps[{si}].solution: @Expression[{r}] writes again the formula Part {part} "
                                      f"used to find a value (@Expression[{r0}]) -- write its symbol and take the "
                                      f"value from Part {part}: 'Using the unrounded ... from Part {part}, ...' "
                                      f"(rule 19; Hala 7.1.RD2, 2026-12-16)")
                        break
        for r in rs:
            for ch in _wo_chains((E.get(r) or {}).get("value")):
                ch = [_wo_norm(x) for x in ch]
                if len(ch) >= 3 and _wo_symbolic(ch[1]) and re.search(r'\\(?:sqrt|dfrac|frac)', ch[1]) \
                        and len(ch[0]) < 30 and re.search(_WO_NUM, "".join(ch[2:])):
                    defs.append((si + 1, r, ch[0], ch[1]))

def check_fr_wrong_answers(q, warnings):
    """A free-response step carries incorrect answers with feedback, as a
    multiple-choice step does (house practice: three, from real mistakes). A
    multi-box step does it with textBoxes[] per answer, as 5.4.CQ2 (Elite,
    5.4.RD2, 2026-11-09)."""
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or st.get("answerType") != "freeResponse":
            continue
        ans = [a for a in st.get("answers") or [] if isinstance(a, dict)]
        if ans and not any(not a.get("isCorrect") for a in ans):
            warnings.append(f"steps[{si}]: free-response step with no incorrect answers -- add the "
                            f"common mistakes with feedback, three where real ones exist; a multi-box "
                            f"step uses textBoxes[] per answer (Elite, 5.4.RD2, 2026-11-09)")


def check_result_before_calculation(q, warnings):
    """The calculation comes first and the sentence stating its result follows:
    not 'the expected gain is $31.90.' and then the display that computes $31.90
    (Elite, 5.1.RD3, 2026-11-09)."""
    E = _expr_map(q)
    for label, st in _iter_steps(q):
        t = st.get("solution") or ""
        for m in re.finditer(r'@Expression\[(\d+)\]\s*[.:]?\s*(?:<br\s*/?>|&nbsp;|\s)*'
                             r'<div[^>]*text-align\s*:\s*center[^>]*>\s*@Expression\[(\d+)\]', t, re.I):
            res = _norm_tex(E.get(int(m.group(1)), {}).get("value"))
            calc = _norm_tex(E.get(int(m.group(2)), {}).get("value"))
            if res and calc != res and calc.endswith(res) and "=" in calc:
                warnings.append(f"{label}.solution: the result @Expression[{m.group(1)}] is stated before "
                                f"the display that calculates it -- show the calculation first, then "
                                f"the sentence (Elite, 5.1.RD3, 2026-11-09)")


def check_comparison_in_prose(q, warnings):
    """When the answer rests on comparing two values, the comparison is shown on
    its own centred line ($16.00 < $170) before the conclusion, not only in a
    sentence (Elite, 5.1.RD1 and 5.1.RD3, 2026-11-09)."""
    E = _expr_map(q)
    REF = r'@Expression\[\d+\]|@Variable\.\w+\[[A-Z]+\]'
    SIGNS = {"<", ">", "&lt;", "&gt;", "&#x2264;", "&#x2265;", "\u2264", "\u2265", "\\le", "\\ge", "\\lt", "\\gt"}

    def is_comparison(v):
        if re.search(r'<|>|\\[lg]eq?(?![a-z])|\\[lg]t(?![a-z])|\\neq', v):
            return True
        # the sign can be a per-version column: \variable[var][Q] holding < or >
        return any(set(_col_values(q, c)) and set(_col_values(q, c)) <= SIGNS
                   for c in re.findall(r'\\variable\[\w+\]\[[A-Z]+\]', v))

    for label, st in _iter_steps(q):
        t = st.get("solution") or ""
        if any(is_comparison(E.get(int(k), {}).get("value") or "")
               for d in _CENTERED.findall(t) for k in re.findall(r'@Expression\[(\d+)\]', d)):
            continue
        end = _header_end(t)
        body = t[end:] if end > 0 else t                      # the tutor header repeats the question
        prose = _CENTERED.sub(" ", _NOT_PROSE.sub(" ", _TECH_WIDGET.sub(" ", body)))
        for m in _CMP_WORDS.finditer(prose):
            before = re.split(r'[.;:](?:\s|<)', prose[max(0, m.start() - 90):m.start()])[-1]
            after = re.split(r'[.;:](?:\s|<)', prose[m.end():m.end() + 70])[0]
            bare = not re.search(r'than|below|above$', m.group(0))   # "... is higher." -- values came before
            if re.search(REF, before) and (bare or re.search(REF, after)):
                warnings.append(f"{label}.solution: comparison made only in the sentence ('{m.group(0)}') "
                                f"-- show it on its own centred line before the conclusion "
                                f"(Elite, 5.1.RD1/RD3, 2026-11-09)")
                break


def check_hint_technology_once(q, warnings):
    """A hint mentions technology once, as the link: 'Find it from a table or
    technology. ... You may also use technology.' says it twice (Elite,
    5.2.CQ11, 2026-11-09)."""
    for label, st in _iter_steps(q):
        h = st.get("hint") or ""
        if "technology-table" not in h:
            continue
        plain = re.sub(r'<a\b.*?</a>', ' ', h, flags=re.S | re.I)
        plain = re.sub(r'<style\b.*?</style>', ' ', plain, flags=re.S)
        if re.search(r'\btechnology\b', _strip_tags(plain), re.I):
            warnings.append(f"{label}.hint: 'technology' appears as plain text and as the link -- keep "
                            f"one mention, the link (Elite, 5.2.CQ11, 2026-11-09)")


def check_partly_iterative_table(q, warnings):
    """A table whose size changes by version is one variable column holding the
    whole table, not fixed headings plus a variable that adds the rest (Elite,
    5.2.RD1, 2026-11-09)."""
    for label, txt in _iter_text_fields(q):
        if label.startswith("variables"):
            continue
        if re.search(r'</th>\s*@Variable\.\w+\[[A-Z]+\]\s*</tr>', txt or ""):
            warnings.append(f"{label}: table headings are partly fixed and partly a variable -- bake "
                            f"the whole table into one variable column (Elite, 5.2.RD1, 2026-11-09)")


def check_table_above_in_header(q, warnings):
    """A tutor header that repeats the table cannot say 'the table above': in
    the tutor the table appears BELOW that sentence (Elite, 5.2.RD1, 2026-11-09)."""
    for label, st in _iter_steps(q):
        for fld in _TUTOR_FLDS:
            t = st.get(fld) or ""
            end = _header_end(t)
            head = t[:end] if end > 0 else t[:600]
            first = head.split("<br />")[0]
            if re.search(r'table above', first, re.I) and re.search(r'<table\b|@Variable\.\w+\[[A-Z]+\]\s*(?:<br|$)', head[len(first):]):
                warnings.append(f"{label}.{fld}: the tutor header says 'the table above' but shows the "
                                f"table below it -- say 'the table' or 'the distribution table' "
                                f"(Elite, 5.2.RD1, 2026-11-09)")


# ---- Chapter 6 audit of Elite's notes, 2026-11-09: rules that existed but nothing read ----
_RUNON_NAMES = ("normaldist", "binomialdist", "poissondist", "normalcdf", "normalpdf", "poissoncdf",
                "poissonpdf", "binomcdf", "binompdf", "invNorm", "invT", "geometcdf", "geometpdf")
_SPOKEN_ZONE = re.compile(r'<span aria-hidden="true">.*?</span>|<span class="sr-only"[^>]*>.*?</span>'
                          r'|<code\b.*?</code>|<style\b.*?</style>', re.S | re.I)


def _strings_with_labels(q):
    for label, txt in _iter_text_fields(q):
        if isinstance(txt, str):
            yield label, txt


def check_function_names_in_html(q, warnings):
    """A software name written as plain HTML is read wrong: a menu label such as
    <b>Cdf.Normal</b> is read 'Cdf period Normal', a card title 'Desmos . normaldist'
    is read 'normal'. Outside the Builder it takes the aria-hidden/sr-only twin
    ('Cdf dot Normal', 'normal dist'). The dotted and run-together checks read only
    MathML and <code>, so 10 Chapter 6 files kept both after our replies said they
    were fixed (Elite, 6.2.RD1, 6.3.CQ3-CQ5, TB5; audit 2026-11-09)."""
    seen = set()
    for label, txt in _strings_with_labels(q):
        plain = _SPOKEN_ZONE.sub(" ", txt)
        for m in re.finditer(r'<b>\s*([A-Za-z]+\.[A-Za-z]+(?:\.[A-Za-z]+)?)\s*</b>', plain):
            key = (label, m.group(1))
            if key not in seen:
                seen.add(key)
                warnings.append(f"{label}: '{m.group(1)}' as plain text -- a screen reader says "
                                f"'period'; twin it ('... dot ...') (Elite, 6.2.RD1, 2026-11-09)")
        for nm in _RUNON_NAMES:
            if re.search(r'(?:&middot;|·)\s*%s\s*<' % nm, plain):
                key = (label, nm)
                if key not in seen:
                    seen.add(key)
                    warnings.append(f"{label}: card title '{nm}' as plain text -- a screen reader "
                                    f"reads the first word only; twin it (Elite, 6.3.CQ3, 2026-11-09)")


def check_single_letter_in_table(q, warnings):
    """A single-letter variable in a table heading or caption is <var>, as in prose:
    <th>z</th> and '... to the left of z' were plain in 23 Chapter 6 files after Elite
    fixed them live (Elite, 6.2.CQ2/CQ10, 6.3.CQ3/CQ4, 6.5.CQ2; audit 2026-11-09)."""
    for label, txt in _strings_with_labels(q):
        if re.search(r'<th[^>]*>\s*[A-Za-z]\s*</th>', txt or "") or \
                re.search(r'(?:left of|the row) [a-z](?:</span>| =)', txt or ""):
            warnings.append(f"{label}: a single-letter variable in a table heading or caption is plain "
                            f"text -- wrap it in <var> (Elite, 6.2.CQ2, 2026-11-09)")


def check_solution_technology_once(q, warnings):
    """The Solution says 'technology' once, outside the technology card: 'Find it
    using a table or technology:' then later 'the table and technology give the same
    cutoff' says it twice (Elite, 6.4.CQ2/CQ3/RD2, 6.3.TB5; audit 2026-11-09)."""
    def drop_cards(t):
        """Remove each technology card (a balanced <div class="qbx…|mp-…">…</div>) and
        every <style>, keeping the prose before AND after the card."""
        t = re.sub(r'<style\b.*?</style>', ' ', t, flags=re.S | re.I)
        out, i = [], 0
        for m in re.finditer(r'<div class="[^"]*(?:qbx|mp-|pans|pan-)[^"]*"[^>]*>', t):
            if m.start() < i:
                continue                     # inside a card already dropped
            cards[0] += 1
            depth, j = 0, len(t)
            for tag in re.finditer(r'<(/?)div\b[^>]*>', t[m.start():]):
                depth += -1 if tag.group(1) else 1
                if depth == 0:
                    j = m.start() + tag.end()
                    break
            out.append(t[i:m.start()])
            i = j
        out.append(t[i:])
        return " ".join(out)

    for label, st in _iter_steps(q):
        cards = [0]
        t = _strip_tags(drop_cards(st.get("solution") or ""))
        # house-standard sentences that name technology and are not a repeat: the Hawkes
        # availability note inside the card, and the closing "Note: ... table and technology ..."
        t = re.sub(r'use another technology above', ' ', t)
        t = re.sub(r'Note:[^.]*\.', ' ', t)
        # B8's closing line names technology on purpose ("... using technology, which is more accurate, or ...")
        t = re.sub(r'Therefore,(?:(?!Therefore,).)*?which is more accurate(?:(?!Therefore,).)*', ' ', t, flags=re.S)
        # one line per card: a Solution with two cards (critical value, then the interval) introduces
        # each with its own "You may also use technology ..." (8.3.RD1, 2026-12-16)
        if len(re.findall(r'\btechnology\b', t, re.I)) > max(1, cards[0]):
            warnings.append(f"{label}.solution: 'technology' appears more than once outside the "
                            f"technology card -- say it once (Elite, 6.4.CQ2, 2026-11-09)")


def check_doubled_spacing(q, warnings):
    """Spacing that doubles up: '<br />&nbsp;<br />&nbsp;<div>' before a figure,
    '<br /><br /><style>' before a technology card, and an extra '<br /><br />' right
    after the tutor divider (Elite, 6.2.CQ2/RD1, 6.4.CQ3; audit 2026-11-09)."""
    for label, txt in _strings_with_labels(q):
        if re.search(r'<br\s*/>\s*&nbsp;\s*<br\s*/>\s*&nbsp;\s*<div', txt or ""):
            warnings.append(f"{label}: two '<br />&nbsp;' before a <div> -- use one (Elite, 6.2.RD1, 2026-11-09)")
        if re.search(r'<br\s*/>\s*<br\s*/>\s*<style', txt or ""):
            warnings.append(f"{label}: '<br /><br />' before a technology card's <style> -- the card "
                            f"brings its own '<br />&nbsp;' (Elite, 6.2.CQ2, 2026-11-09)")
        if re.search(r'<br />\n<br />\n<br />(?!\s*&nbsp;)', txt or ""):   # a figure div brings its own <br />&nbsp;
            warnings.append(f"{label}: an extra <br /> after the tutor divider -- the body starts right "
                            f"after '<br /><br />' (Elite, 6.4.CQ3, 2026-11-09)")


_UNIT_WORDS = ("milliseconds", "seconds", "minutes", "hours", "days", "weeks", "months", "years",
               "milligrams", "grams", "kilograms", "ounces", "pounds", "tons", "inches", "feet",
               "yards", "miles", "millimeters", "centimeters", "meters", "kilometers", "liters",
               "milliliters", "gallons", "calories", "degrees", "percent")


def _full_unit(u):
    """A unit written out ('minutes', 'beats per minute'), not an abbreviation ('mg/dL', 'mmHg', '\u2109')."""
    # 'thousand' alone is part of the number, not a unit name (3.2.CQ1_elite; Hala 2026-12-01 'Yes, save')
    if re.fullmatch(r'\s*(?:thousand|million|billion)\s*', str(u).replace('\xa0', ' ')):
        return False
    words = re.findall(r'[A-Za-z]+', re.sub(r'&\w+;', ' ', str(u)))
    return any((w.islower() and len(w) >= 5) or w in _SHORT_UNIT_WORDS or w[:1].isupper() and w[1:].islower() and len(w) >= 7
               for w in words)


_SHORT_UNIT_WORDS = ("day", "days", "hour", "week", "year", "foot", "feet", "inch", "mile", "gram", "yard", "ton", "tons")


def check_units_form(data, errors):
    """SETTLED (settled_rules.py, units-form): a full unit name is plain text after the number; only an
    abbreviation goes through \\unitapplication\\unit{}. Elite 6.2.CQ3 2026-08-19 ('When units are written in
    their full form, they can be written in plain text. When ... abbreviated ... \\unitapplication\\unit{}') and
    7.1.CQ4 2026-12-01 ('Do not use the full unit names in math expressions'). An expression used only as an
    answer box's prefix or suffix is the box's own affix and passes (Elite 2.1.RD2)."""
    cols = _set_columns(data)
    body = " ".join(t for _, t in _iter_text_fields(data) if isinstance(t, str))
    body += " ".join(str(a.get("text") or "") for s in data.get("steps") or [] if isinstance(s, dict)
                     for a in s.get("answers") or [] if isinstance(a, dict))
    affix = " ".join(str(a.get(k) or "") for s in data.get("steps") or [] if isinstance(s, dict)
                     for a in s.get("answers") or [] if isinstance(a, dict) for k in ("prefix", "suffix"))
    for e in data.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        ref = "@Expression[%s]" % e.get("index")
        if ref in affix and ref not in body:
            continue
        for u in re.findall(r'\\unit\{((?:[^{}]|\{[^{}]*\})*)\}', str(e.get("value") or "")):
            m = re.fullmatch(r'\\variable\[(\w+)\]\[([A-Z]+)\]', u)
            bad = sorted({str(c) for c in (cols.get((m.group(1), m.group(2)), []) if m else [u]) if _full_unit(c)})
            if bad:
                errors.append(f"expressions[{e.get('index')}]: a full unit name ({bad[0]!r}) inside \\unit{{}} -- write it "
                              f"as plain text after the number; only abbreviations are built (Elite 6.2.CQ3, 7.1.CQ4)")
                break
    for (name, col), cells in cols.items():
        hit = next((m.group(1) for c in cells for m in re.finditer(r'MathML-Unit"[^>]*>([^<@]+)<', str(c))
                    if _full_unit(m.group(1))), None)
        if hit:
            errors.append(f"variables[{name}][{col}]: a full unit name ({hit!r}) built as a math unit -- write it as "
                          f"plain text after the number (Elite 6.2.CQ3, 7.1.CQ4)")


def check_break_after_block_cell(data, errors):
    """A centred block inside a variable cell needs '<br />' after its </div> before the next sentence; the field
    checks did not read cells (Elite 7.1.CQ2 and 7.1.CQ3, 2026-12-01)."""
    for (name, col), cells in _set_columns(data).items():
        n = sum(1 for c in cells if re.search(r'text-align:center">(?:(?!</?div).)*</div>\s*[A-Z@]', str(c), re.S)
                and '<svg' not in str(c) and '<table' not in str(c))
        if n:
            errors.append(f"variables[{name}][{col}]: {n} centred block(s) with no '<br />' after </div> before the "
                          f"next sentence (Elite 7.1.CQ2, 2026-12-01)")


_TI_WORD = r'(normal|binom|poisson|geomet)'
_TI_ABBR = r'(cdf|pdf)'


def check_calculator_name_spoken(q, warnings):
    """A TI calculator command shows as the calculator writes it and is read word part, then
    the abbreviation letter by letter: \\minorm{normal}\\text{c}\\text{d}\\text{f}, "normal c d f";
    invNorm is \\minorm{inv}\\text{Norm} (Hala's ruling 2026-11-17 on Elite's 6.5.CQ2_compare
    note). This retires the one-name \\minorm{normalcdf} of 2026-11-09, which a screen reader
    says as one word, and the older split \\text{normal}\\text{cdf} ("normal cdf" as a word).
    The HTML twin of a card header speaks the same letters: "normal C D F".
    R names still split after the first letter (p norm, d binom)."""
    for e in q.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        v, mm = e.get("value") or "", e.get("mathml") or ""
        if re.search(r'\\minorm\{' + _TI_WORD + _TI_ABBR + r'\}|\\minorm\{inv(Norm|T)\}', v) or \
                re.search(r'\\(?:text|minorm)\{' + _TI_WORD + r'\}\s*\\(?:text|minorm)\{' + _TI_ABBR + r'\}', v) or \
                re.search(r'<mi[^>]*>' + _TI_WORD + _TI_ABBR + r'</mi>|<mi[^>]*>inv(Norm|T)</mi>', mm) or \
                re.search(r'<mi[^>]*>' + _TI_WORD + r'</mi>\s*<m(?:i|text)[^>]*>' + _TI_ABBR + r'</m(?:i|text)>', mm):
            warnings.append(f"expressions[{e.get('index')}]: calculator command read as a word -- write the "
                            f"word part in \\minorm{{}} and spell the abbreviation, e.g. "
                            f"\\minorm{{normal}}\\text{{c}}\\text{{d}}\\text{{f}} (\"normal c d f\"), "
                            f"\\minorm{{inv}}\\text{{Norm}} (Hala's ruling 2026-11-17, Elite 6.5.CQ2)")
    blob = json.dumps(q, ensure_ascii=False).replace('\\"', '"')
    for m in re.finditer(r'aria-hidden="true">' + _TI_WORD + _TI_ABBR + r'</span>\s*<span[^>]*sr-only[^>]*>([^<]*)<', blob):
        if not re.search(r'\b[CP] D F\b', m.group(3)):
            warnings.append(f"'{m.group(1)}{m.group(2)}' twin reads {m.group(3)!r} -- spell the abbreviation: "
                            f"\"{m.group(1)} {' '.join(m.group(2).upper())}\" (Hala's ruling 2026-11-17)")
            break


# ---- Elite's notes of 2026-11-10 and 2026-11-11 (Chapters 4-5), as checks ----
def _step_exprs(st, E):
    ids = set()
    for k in ("hint", "solution", "explainError"):
        ids.update(int(i) for i in re.findall(r"@Expression\[(\d+)\]", st.get(k) or ""))
    return [E[i] for i in sorted(ids) if i in E]


def check_ncr_spoken_one_way(q, warnings):
    """Combination notation is spoken one way in the whole item: "n choose r"
    (Elite, 4.6.RD1/RD2, 2026-11-10: "should use one structure throughout ... 'n
    choose r' is preferred"). The TI-84 command spoken "n C r" next to a formula
    spoken "choose" was the mix they flagged."""
    blob = json.dumps(q, ensure_ascii=False)
    if re.search(r'choose', blob) and re.search(r'(?:aria-label=\\"|sr-only[^>]*>)[^<"]*\bn C r\b', blob):
        warnings.append("combination notation is spoken two ways ('n C r' and 'choose') -- use 'n choose r' "
                        "throughout, the TI-84 command included (Elite, 4.6.RD1, 2026-11-10)")


def check_formula_in_var_tags(q, warnings):
    """'N - n' or 'N - k' written as <var>N</var> &minus; <var>n</var> is an expression, not two
    tagged letters: build it in the Expression Builder (Elite, 5.4.RD2, 2026-11-10)."""
    pat = re.compile(r'<var>[A-Za-z]</var>\s*(?:&minus;|&#x2212;|&#8722;|\u2212|-|\+|&plus;|&times;|&plusmn;)\s*<var>[A-Za-z]</var>')
    for label, txt in _strings_with_labels(q):
        t = re.sub(r'<code\b.*?</code>', ' ', txt or "", flags=re.S)
        m = pat.search(t)
        if m:
            warnings.append(f"{label}: '{_strip_tags(m.group(0))}' is an expression written as tagged letters "
                            f"-- build it in the Expression Builder (Elite, 5.4.RD2, 2026-11-10)")


def check_random_variable_stated(q, warnings):
    """Before a binomial formula is used, the Solution names the random variable and says it
    is binomial: "Let X be the number of sales closed in 10 calls. X is a binomial random
    variable ..." (Elite, 5.2.CQ6 2026-11-10, 5.2.TB25 2026-11-11)."""
    E = {e.get("index"): (e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)}
    stem = " ".join(str(q.get(k) or "") for k in ("questionHeader", "questionStatement"))
    binom = re.compile(r'\\mu\s*=\s*np|C_\{x\}\s*p\^\{x\}|np\\left\(1-p\\right\)|\{\}_\{n\}C_\{x\}')
    said = re.compile(r'<var>X</var>\s+(?:is|follows|can be modeled by|is modeled by)\s+(?:a\s+)?binomial')
    stated = bool(said.search(stem.replace("&nbsp;", " ")))
    for label, st in _iter_steps(q):
        sol = st.get("solution") or ""
        # "The mean of a binomial random variable is ..." names the rule, not X: it must say
        # that X IS one (5.2.CQ6 and TB25 both had only the rule sentence). Once an earlier
        # part has said it, a later part may build on it (Elite asked for it in Step 1 only).
        here = bool(said.search(sol.replace("&nbsp;", " ")))
        if not any(binom.search(E.get(int(i), "")) for i in re.findall(r"@Expression\[(\d+)\]", sol)):
            stated = stated or here
            continue
        if not (stated or here):
            warnings.append(f"{label}.solution: a binomial formula is used but the Solution never says X is a "
                            f"binomial random variable -- define X and state it before the formula "
                            f"(Elite, 5.2.CQ6/TB25, 2026-11-10/11)")
        stated = stated or here


def check_bare_P(q, warnings):
    """A probability line starts P(E) =, matching the classical formula, never a bare
    'P =' (Elite, 4.6.TB6 2026-11-10, 4.6.TB13 2026-11-11)."""
    vals = [(e.get("index"), e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)]
    if not any(re.search(r'P\\left\s*\(\s*E', v) for _, v in vals):
        return
    for i, v in vals:
        if re.match(r'\s*(?:\\eqalign\{)?\s*P\s*&?=', v):
            warnings.append(f"expressions[{i}]: the line starts with a bare 'P =' -- write P(E) =, as in the "
                            f"formula (Elite, 4.6.TB13, 2026-11-11)")


def check_count_without_substitution(q, warnings):
    """A combination is worked, not just stated: 'n(S) = 37C6 = 2,324,784' with no substitution
    was flagged (Elite, 4.6.TB13, 2026-11-11). Show the formula, the substitution and the
    cancelled factorials, as Part 1 does. A count carried over from an earlier part ("Part 1
    also found ...") is a restatement and is exempt (4.6.TB6, 2026-11-10)."""
    E = {e.get("index"): (e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)}
    pat = re.compile(r'C_\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}\s*=\s*(?:\\variable\[\w+\]\[\w+\]|[\d,{}.]+)\s*\}?\s*$')
    seen = set()
    for label, st in _iter_steps(q):
        s = st.get("solution") or ""
        for m in re.finditer(r"@Expression\[(\d+)\]", s):
            i = int(m.group(1))
            v = E.get(i, "")
            if i in seen or not (v.count("C_{") == 1 and "\\dfrac" not in v and "!" not in v and pat.search(v)):
                continue
            if re.search(r'Part \d', _strip_tags(s[max(0, m.start() - 220):m.start()])):
                continue
            seen.add(i)
            warnings.append(f"expressions[{i}]: a combination goes straight to its value -- show "
                            f"the formula and the substitution (Elite, 4.6.TB13, 2026-11-11)")


def check_long_expanded_sum(q, warnings):
    """The mean or variance of a distribution with many values is shown in a calculation
    table (x, P(X = x), x P(X = x), x^2 P(X = x), Total row), not as a long expanded sum
    (Elite, 5.1.RD2, 2026-11-11: "long to scroll through"). Only expressions in use count."""
    used = set(int(i) for i in re.findall(r"@Expression\[(\d+)\]", json.dumps(q.get("steps") or [])))
    for e in q.get("expressions") or []:
        v = (e.get("value") or "") if isinstance(e, dict) else ""
        if e.get("index") not in used:
            continue
        if "\\sum" in v and len(re.findall(r'\\right\)\s*(?:\^\{?2\}?)?\s*\\left\(', v)) >= 4:
            warnings.append(f"expressions[{e.get('index')}]: a sum written out term by term -- show it in a "
                            f"calculation table with a Total row instead (Elite, 5.1.RD2, 2026-11-11)")


def check_hint_gives_solution_formula(q, warnings):
    """The hint gives the textbook formula the Solution uses, centred, so the two follow one
    method: 5.1.RD2's hint had no formula for the mean, variance or SD (2026-11-10), 4.6.RD1's
    Step 3 hint did not name classical probability (2026-11-10), 4.6.TB13's never pointed to
    the n! rule the Solution used (2026-11-11).

    Calculation steps only (free response). A conceptual multiple-choice step may show a
    formula in its Solution to explain, while its hint rightly asks the student to reason;
    and a Discover question (DIS) leads to the rule instead of stating it."""
    E = {e.get("index"): (e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)}
    if re.search(r'\bDIS\d', str(q.get("name") or "")):
        return

    def is_formula(v):        # a general formula: letters and an '=', no per-version values
        return "=" in v and "\\variable" not in v and not re.search(r'\d{2,}|\d\.\d', v) and \
            re.search(r'\\dfrac|\\sum|\\sqrt|C_\{|!|np|\\mu', v)
    for label, st in _iter_steps(q):
        if st.get("answerType") != "freeResponse":
            continue
        h, s = st.get("hint") or "", st.get("solution") or ""
        if not h.strip():
            continue
        sol_f = {int(i) for i in re.findall(r"@Expression\[(\d+)\]", _CENTERED_TEXT(s)) if is_formula(E.get(int(i), ""))}
        hint_f = {int(i) for i in re.findall(r"@Expression\[(\d+)\]", h) if is_formula(E.get(int(i), ""))}
        if sol_f and not hint_f:
            warnings.append(f"{label}.hint: the Solution uses a formula (e.g. @Expression[{min(sol_f)}]) that the "
                            f"hint never gives -- put the textbook formula in the hint, centred, with what each "
                            f"letter stands for (Elite, 5.1.RD2/4.6.RD1, 2026-11-10)")


def _CENTERED_TEXT(t):
    return " ".join(_CENTERED.findall(t or ""))


# ---- Approved team content rules (2026-11-10), mechanical parts as checks (Chapter 7 audit, 2026-11-11) ----
def _rows_of(q):
    out = {}
    for v in q.get("variables") or []:
        if isinstance(v, dict) and v.get("set"):
            out[v.get("name")] = [r for r in v["set"] if isinstance(r, list)]
    return out


def _render_versions(text, q, limit=60):
    """The text as each version shows it: @Variable refs filled from each row, tags and
    expressions reduced to a short placeholder. One string if the item has no variables."""
    rows = _rows_of(q)
    refs = re.findall(r"@Variable\.(\w+)\[([A-Z]+)\]", text)
    names = {n for n, _ in refs if n in rows}
    if not names:
        return [text]
    n_rows = min(len(rows[n]) for n in names)
    out = []
    for i in range(min(n_rows, limit)):
        def fill(m):
            r = rows.get(m.group(1))
            ci = 0
            for ch in m.group(2):
                ci = ci * 26 + ord(ch) - 64
            ci -= 1
            return str(r[i][ci]) if r and i < len(r) and ci < len(r[i]) else ""
        out.append(re.sub(r"@Variable\.(\w+)\[([A-Z]+)\]", fill, text))
    return out


def _vis_len(t):
    t = re.sub(r"@Expression\[\d+\]", "xxx", t or "")
    t = re.sub(r"<math\b.*?</math>", "xxx", t, flags=re.S)
    return len(_html.unescape(re.sub(r"<[^>]+>", "", t)).strip())


def check_correct_option_longest(q, warnings):
    """D1: all choices about the same length; the correct answer is never the longest or most
    detailed. Flagged when the correct option is the longest by 30% and 15 characters over the
    next one in at least half the versions (Chapter 7 audit, 2026-11-11: 7.1.CQ1/CQ2/TB24,
    7.2.CQ1/RD2/TB31/TB32, 7.3.CQ1)."""
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or st.get("answerType") != "multipleChoice":
            continue
        ans = [a for a in st.get("answers") or [] if isinstance(a, dict) and isinstance(a.get("text"), str)]
        good = [a for a in ans if a.get("isCorrect")]
        bad = [a for a in ans if not a.get("isCorrect")]
        if len(good) != 1 or len(bad) < 2:
            continue
        g_versions = _render_versions(good[0]["text"], q)
        b_versions = [_render_versions(a["text"], q) for a in bad]
        n = min([len(g_versions)] + [len(b) for b in b_versions])
        hits = 0
        for i in range(n):
            gl = _vis_len(g_versions[i])
            bl = max(_vis_len(b[i]) for b in b_versions)
            if gl >= 1.3 * bl and gl - bl >= 15:
                hits += 1
        if n and hits * 2 >= n:
            warnings.append(f"steps[{si}]: the correct option is clearly the longest in {hits} of {n} version(s) -- "
                            f"balance the choices (approved rule D1)")


_C10_OK = re.compile(r"^\s*(?:<[^>]+>\s*)*(?:Remember|Recall|Keep in mind|Note that|You(?:&rsquo;|'|’)re on the right track)", re.I)


def check_wrong_choice_opener(q, warnings):
    """C10: a wrong-choice explanation starts with "Remember that ..." (or a close form) and
    ends with "You may want to check your work and try again." Flags the openers the Chapter 7
    audit found: "The answer you submitted is incorrect.", "It appears you ..." (7.1.CQ1-CQ3)."""
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or st.get("answerType") != "multipleChoice":
            continue
        for ai, a in enumerate(st.get("answers") or []):
            if not isinstance(a, dict) or a.get("isCorrect"):
                continue
            ee = (a.get("explainError") or "").strip()
            if not ee:
                continue
            ee = _render_versions(ee, q, limit=1)[0].strip()      # feedback held in a variable cell
            if not _C10_OK.match(ee):
                start = _strip_tags(ee)[:40]
                warnings.append(f"steps[{si}].answers[{ai}].EE: a wrong-choice explanation opens {start!r} -- start "
                                f"with 'Remember that ...' (approved rule C10)")


C10_MAX = 120


def _c10_visible(text, q):
    """The reminder as Learn draws it: sr-only twins dropped (not drawn), each @Expression as the
    visible text of its MathML, tags removed, entities as one character."""
    em = _expr_map(q)

    def ex(m):
        e = em.get(int(m.group(1))) or {}
        t = re.sub(r"<[^>]+>", "", e.get("mathml") or "")
        t = _html.unescape(t)
        return re.sub(r"[\s\u2061\u2062\u2063]+", "", t)
    t = re.sub(r'<span[^>]*class="[^"]*sr-only[^"]*"[^>]*>.*?</span>', "", text or "", flags=re.S)
    t = re.sub(r"@Expression\[(\d+)\]", ex, t)
    t = re.sub(r"<math\b.*?</math>", lambda m: re.sub(r"\s+", "", _html.unescape(re.sub(r"<[^>]+>", "", m.group(0)))), t, flags=re.S)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = _html.unescape(re.sub(r"<[^>]+>", "", t))
    t = t.replace("{,}", ",")          # a braced thousands comma draws as one comma (BEG4 Ch2 walk T-2)
    return re.sub(r"\s+", " ", t).strip()


def check_wrong_choice_length(q, errors):
    """C10 length (Hala 2026-12-05, BINDING): the "Remember that ..." sentence of a wrong-choice
    explanation is at most 120 rendered characters (the closer "You may want to check your work and
    try again." is not counted). Added after 8.1.CQ2_elite went live at 125: the merger counted it,
    cited the limit and still recommended it, and nothing checked. Checked in every version.
    Scope (BEG4 Ch5 walk CT1, Hala 2026-12-05 'Yes'): every step AND every Step-By-Step sub-step;
    multiple-choice wrong choices and free-response wrong answers (credit 0). Everything before the
    closer counts, a centred formula after the sentence included (W12). It looped over the main steps'
    multiple choice only, so 5.1.RD3 SBS 5 (147, 206) and the free-response feedback were never measured."""
    for label, st in _iter_steps(q):
        atype = st.get("answerType") or ("freeResponse" if "stepByStep" in label else None)
        if atype not in ("multipleChoice", "freeResponse"):
            continue
        for ai, a in enumerate(st.get("answers") or []):
            if not isinstance(a, dict) or a.get("isCorrect"):
                continue
            if atype == "freeResponse" and str(a.get("credit") or "0").strip() not in ("0", "0.0", ""):
                continue                      # a second accepted route (credit 100), not a wrong answer
            ee = (a.get("explainError") or "").strip()
            if not ee:
                continue
            worst = None
            # Expressions first, THEN each version's cells: a cell inside an expression's MathML
            # (<mn>@Variable.VAR[H]</mn>) was counted as 16 literal characters (9.1 CQ2 "95%" read as
            # 143 characters, Learn shows 115; 2026-12-05).
            for v in _render_versions(_c10_visible(ee, q), q):
                t = _c10_visible(v, q)          # a cell may carry its own inline <math> and tags
                t = re.split(r"\s*You may want to check your work", t)[0].strip()
                if len(t) > C10_MAX and (worst is None or len(t) > len(worst)):
                    worst = t
            if worst:
                errors.append(f"{label}.answers[{ai}].EE: the reminder is {len(worst)} rendered characters, over "
                              f"{C10_MAX} (rule C10 length): {worst[:60]!r}...")


def check_fr_required_settings(q, errors):
    """Every free-response step SETS DecimalAccuracy and ShowPreviousStepAnswer in its own metadata.
    make_bulk.js refuses a file without them (bulk upload does not apply QB's defaults: no DecimalAccuracy
    grades by whole numbers, no ShowPreviousStepAnswer shows the previous answer; 2026-11-05/06), and the
    validator and gate let them through (BEG4 Ch5 walk CT2, 5.2-T1 and 5.4-T1, Hala 2026-12-05 'Yes').
    Same test as make_bulk.js missingSettings: main steps, value missing, null or empty."""
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or str(st.get("answerType") or "").lower() != "freeresponse":
            continue
        md = st.get("metadata") or {}
        miss = [k for k in ("DecimalAccuracy", "ShowPreviousStepAnswer") if md.get(k) is None or md.get(k) == ""]
        if miss:
            errors.append(f"steps[{si}]: free-response step with {' and '.join(miss)} not set in its metadata -- "
                          f"make_bulk.js refuses the file; set both (ShowPreviousStepAnswer as a boolean) "
                          f"(bulk-upload-required-settings, 2026-11-06)")


_FR_GEE_BANNED = ("It appears you", "The answer you submitted is incorrect")


def check_fr_gee_banned_opener(q, errors):
    """ee-gee-wording (ERROR): a free-response general error explanation never carries
    "It appears you ..." or "The answer you submitted is incorrect." in its BODY. The
    header (before the first divider) restates the question and is not read. The
    select-all opener belongs to multiple-choice steps only, so it is never lifted here.
    Added 2026-12-05 (Hala, 9.2 walk): check_rubric.py enforced this, the validator did
    not, and 9.2.CQ3's free-response GEE opening "It appears you made a mistake in one
    of the following areas:" passed validation."""
    sep = "<br />\n<br />\n"
    for label, st in _iter_steps(q):
        if not isinstance(st, dict) or st.get("answerType", "freeResponse") != "freeResponse":
            continue
        gee = st.get("explainError") or ""
        if not gee.strip():
            continue
        body = gee.split(sep, 1)[1] if sep in gee else gee
        for txt in _render_versions(body, q, limit=1):
            plain = re.sub(r"\s+", " ", _strip_tags(txt).replace("&nbsp;", " "))
            hit = next((b for b in _FR_GEE_BANNED if b in plain), None)
            if hit:
                errors.append(f"{label}.explainError: free-response general error explanation opens with "
                              f"banned phrasing {hit!r} -- use the definition form or 'You may have made a "
                              f"mistake in one of the following:' + <ol> (ee-gee-wording)")
                break


def check_closing_line_both_answers(q, warnings):
    """B8: with two accepted answers (technology and the table), the Therefore line gives both
    and says which is more accurate: "... is 0.1356 using technology, which is more accurate, or
    0.1357 using the table." A version where the two values agree gives the one answer
    (Technology Answers guide, 2026-10-15/17; Chapter 7 audit: 6 questions in 7.3, 7.2.CQ3).
    Checked per version: the accepted values are read from each row."""
    rows = _rows_of(q)

    def cell(val, i):
        m = re.fullmatch(r"\s*\\variable\[(\w+)\]\[([A-Z]+)\]\s*", val)
        if not m or m.group(1) not in rows or i >= len(rows[m.group(1)]):
            return val
        ci = 0
        for ch in m.group(2):
            ci = ci * 26 + ord(ch) - 64
        r = rows[m.group(1)][i]
        return str(r[ci - 1]) if ci - 1 < len(r) else val

    n_rows = max([len(r) for r in rows.values()] or [1])
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or st.get("answerType") != "freeResponse":
            continue
        if st.get("frPattern") == "multipleTextBoxes":
            continue
        # "accepted" means full credit: a second accepted value is stored isCorrect false, credit 100
        ok = [str(a.get("value")) for a in st.get("answers") or []
              if isinstance(a, dict) and (a.get("isCorrect") or a.get("credit") == 100) and not a.get("textBoxes")]
        if len(set(ok)) < 2:
            continue
        sol = st.get("solution") or ""
        i = sol.rfind("Therefore")
        if i < 0:
            continue
        # the Therefore sentence itself; the "Note: The table and technology ..." after it does not count
        tails = _render_versions(re.split(r"Note:", sol[i:])[0], q)
        bad = 0
        for vi in range(min(n_rows, 60)):
            # The closing line names the technology answer (first, isCorrect) and the table
            # answer (second). A third accepted value (a tool that takes a rounded standard
            # deviation; 7.3.TB8/TB9/TB12) is accepted without being listed (Hala, 2026-11-11).
            if cell(ok[0], vi) == cell(ok[1], vi):
                continue                                  # technology and table agree in this version
            tail = _strip_tags(tails[vi] if vi < len(tails) else tails[0]).lower()
            if "more accurate" not in tail:
                bad += 1
        if bad:
            warnings.append(f"steps[{si}].solution: two answers are accepted but the Therefore line gives one in "
                            f"{bad} version(s) -- give both and say which is more accurate, e.g. '... using "
                            f"technology, which is more accurate, or ... using the table' (approved rule B8)")


def check_constant_column(q, warnings):
    """D7: the iteration table holds only what changes. A column with the same value in every
    version belongs in the question (Chapter 7 audit: 7.2.CQ1/CQ2/CQ3/CQ5). Figures, whole
    tables and empty columns are exempt; so are one-version (real-data) items."""
    used = json.dumps(q.get("steps") or []) + json.dumps(q.get("expressions") or []) + \
        str(q.get("questionHeader") or "") + str(q.get("questionStatement") or "")
    for v in q.get("variables") or []:
        if not isinstance(v, dict):
            continue
        rows = [r for r in (v.get("set") or []) if isinstance(r, list)]
        if len(rows) < 4:
            continue
        for i in range(max(len(r) for r in rows)):
            vals = {str(r[i]).strip() for r in rows if i < len(r)}
            if len(vals) != 1:
                continue
            only = vals.pop()
            if not only or _FIGURE_CELL.match(only) or _TABLE_CELL.match(only):
                continue
            ci = i + 1
            name = ""
            while ci:
                ci, rem = divmod(ci - 1, 26)
                name = chr(65 + rem) + name
            if ("[%s][%s]" % (v.get("name"), name) not in used) and ("%s[%s]" % (v.get("name"), name) not in used):
                continue
            warnings.append(f"variables {v.get('name')}[{name}]: the same value ({only[:30]!r}) in every version -- "
                            f"put it in the question; the table holds only what changes (approved rule D7)")


def check_bare_menu_arrow(q, warnings):
    """A menu arrow '>' in technology steps is silent to the screen reader;
    pair it with a spoken 'then' (aria-hidden arrow + sr-only 'then')
    (Elite, 5.2.CQ3 and CQ9, 2026-11-05)."""
    blob = json.dumps(q.get("steps") or [], ensure_ascii=False).replace('\\"', '"')
    n = len(re.findall(r'(?<!<span aria-hidden="true">)(?:&rsaquo;|\u203a)', blob))
    if n:
        warnings.append(f"{n} menu arrow(s) with no spoken 'then' -- write <span aria-hidden=\"true\">"
                        f"&rsaquo;</span><span class=\"sr-only\">then</span> (Elite, 5.2.CQ3/CQ9, "
                        f"2026-11-05)")


_R_HEADER_BARE = re.compile(r'R (?:&middot;|&#183;|\u00b7) ([dpqr](?:norm|binom|nbinom|pois|hyper|geom|t|chisq|f|unif|exp))\s*<')


def check_r_header_spoken(q, warnings):
    """An R card header names its function bare ("R &middot; dbinom") and the
    screen reader runs it together. The header takes the twin, read in parts:
    <span aria-hidden="true">dbinom</span><span class="sr-only">d binom</span>
    (ACCESSIBILITY_MARKUP_STANDARDS.md, 6.3.CQ4 2026-08-30; Elite, 5.2.CQ10,
    5.3.RD2/RD3, 5.4.CQ7, 2026-11-06)."""
    blob = json.dumps(q.get("steps") or [], ensure_ascii=False).replace('\\"', '"')
    names = sorted(set(_R_HEADER_BARE.findall(blob)))
    if names:
        warnings.append(f"R card header names {', '.join(names)} bare -- the screen reader runs the "
                        f"name together; write the twin read in parts (d binom, p pois) "
                        f"(Elite, 5.2.CQ10/5.3.RD2, 2026-11-06)")


_ONE_MINUS = re.compile(r"^=?\s*1\s*(?:-|\u2212|&minus;)\s*$")


def check_one_minus_split(q, warnings):
    """'1 - function(...)' in a technology card is ONE expression; an expression
    that holds only '1-' or '=1-' followed by the function name as HTML splits
    one formula into three objects (Elite, 5.2.CQ7/CQ8, 2026-11-06;
    EXPRESSION_BUILDER_RULE.md, 'A technology formula is ONE expression')."""
    exprs = {e.get("index"): (e.get("value") or "")
             for e in (q.get("expressions") or []) if isinstance(e, dict)}
    ones = {k for k, v in exprs.items() if _ONE_MINUS.match(v.strip())}
    if not ones:
        return
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str):
            continue
        for k in re.findall(r'@Expression\[(\d+)\]<span aria-hidden="true">', text):
            if int(k) in ones:
                warnings.append(f"{label}: @Expression[{k}] holds only the '1 -' of a technology formula -- "
                                f"write the whole formula as one expression with the name in an "
                                f"aria-label mrow (Elite, 5.2.CQ7/CQ8, 2026-11-06)")
                break


def check_fr_closer_names_quantity(q, warnings):
    """A free-response Solution names the quantity asked ('Therefore, the mean
    number of people who test positive is ...'); 'Therefore, the correct answer
    is' is the multiple-choice closer (ruling 2026-09-28; Elite asked again on
    5.2.CQ6/CQ7/CQ8, 2026-11-06)."""
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or st.get("answerType") != "freeResponse":
            continue
        if "Therefore, the correct answer is" in (st.get("solution") or ""):
            warnings.append(f"steps[{si}].solution: free-response Solution closes with the multiple-choice "
                            f"phrase -- name the quantity asked instead (Therefore, the mean ... is ...) "
                            f"(Elite, 2.1.RD2 2026-09-28; 5.2.CQ6, 2026-11-06)")


def check_gee_one_structure(q, warnings):
    """A free-response general error explanation uses ONE structure: the
    definition form (definition, formula centred, what each variable is) or the
    list form ("You may have made a mistake in one of the following:" + <ol>),
    never both. A list beside a centred formula or a "Remember that" reminder
    "mixes two structures" (Elite, 4.6.RD1/RD2/TB6/TB13, 5.1.RD2, 5.2.CQ7/CQ8/
    CQ11, 2026-11-10). This REPLACES check_gee_list_names_rule (2026-11-06),
    which asked for exactly that mixed shape. Only the BODY is read: the Header
    restates the question and may carry a centred figure or formula."""
    centred = re.compile(r'<div[^>]*text-align\s*:\s*center[^>]*>\s*@Expression\[\d+\]', re.I)
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or st.get("answerType") != "freeResponse":
            continue
        gee = st.get("explainError") or ""
        sep = gee.find("<br />\n<br />\n")
        body = gee[sep + len("<br />\n<br />\n"):] if sep >= 0 else gee
        if "<ol" not in body.lower():
            continue
        if centred.search(body) or re.search(r"\bRemember that\b", body):
            warnings.append(f"steps[{si}].explainError: general error explanation mixes a list of mistakes "
                            f"with a formula or 'Remember that' rule -- use one structure: for one formula, "
                            f"the definition, the formula centred and what each variable is, no list "
                            f"(Elite, 4.6.TB6, 2026-11-10)")


_PLACES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def _col_index(col):
    n = 0
    for ch in col:
        n = n * 26 + ord(ch) - 64
    return n - 1


def check_answer_decimals_stored(q, errors):
    """'Round your answer(s) to N decimal places' -> every answer and distractor is
    stored with exactly N places (10.00, 2.50, 0.40), 'if necessary' included
    (Elite, 5.2.CQ6, 2026-11-06). Covers variable columns in every version,
    literal answers, every box of a multi-box answer (textBoxes), and Step-By-Step
    sub-steps that carry their own rounding line.

    ERROR since 2026-12-04 (Hala 'Yes, both'): as a NOTE it never blocked a
    commit, and 7.1.CQ7 shipped a distractor 0.4 that Elite flagged a second time.
    No exception for a given the stem prints with fewer places (sigma = 0.4): the
    answer gets its own N-place column (CQ7 column Y), the stem keeps its column.
    Grading is NOT affected (Learn matched 0.7 to a stored 0.70 and 2.50 to a stored
    2.5, 2026-12-04); this is what Elite reads in the editor.
    2026-12-05 (BEG4 Ch3 walk T3, Hala 'Yes, all'): the plural stem 'Round your answers
    to N decimal places', multi-box answers and braced thousands (104{,}166.667) are read
    too; 3.2.CQ1_elite K/N ('54') and 3.2.RD1 Q/R (1.2381) were missed before."""
    sets = {}
    for v in q.get("variables") or []:
        if isinstance(v, dict) and v.get("name"):
            sets[v["name"]] = v.get("set") or []
    num = re.compile(r"-?\d+(?:\.\d+)?")

    def places(s):
        return len(s.split(".")[1]) if "." in s else 0

    for label, st in _iter_steps(q):
        if st.get("answerType", "freeResponse") != "freeResponse":
            continue
        # "rounded to one decimal place" too (BEG4 Ch2 walk T-7: 2.4.CQ1, 2.1.RD2 Part 1)
        m = re.search(r"[Rr]ound(?:ed)?(?: your answers?)? to (\w+) decimal places?", st.get("questionStatement") or "")
        n = _PLACES.get(m.group(1).lower()) if m else None
        if not n:
            continue
        for ai, a in enumerate(st.get("answers") or []):
            if not isinstance(a, dict):
                continue
            tbs = a.get("textBoxes")
            vals = [(tb.get("value") or "") for tb in tbs if isinstance(tb, dict)] if isinstance(tbs, list) and tbs else [a.get("value") or ""]
            for bi, raw in enumerate(vals):
                val = str(raw).strip()
                box = f" box {bi + 1}" if len(vals) > 1 else ""
                mm = re.fullmatch(r"\\variable\[(\w+)\]\[([A-Z]+)\]", val)
                bad = []
                if mm and mm.group(1) in sets:
                    ci = _col_index(mm.group(2))
                    for vi, row in enumerate(sets[mm.group(1)]):
                        cell = str(row[ci]).strip().replace("{,}", "") if ci < len(row) else ""
                        if num.fullmatch(cell) and places(cell) != n:
                            bad.append(f"v{vi + 1} {cell}")
                    where = f"column {mm.group(2)}"
                elif num.fullmatch(val.replace("{,}", "")):
                    if places(val) != n:
                        bad.append(val)
                    where = "literal"
                else:
                    continue
                if bad:
                    errors.append(
                        f"{label}.answers[{ai}]{box} ({where}): stored with other than the {n} decimal places "
                        f"the stem asks, e.g. {', '.join(bad[:3])}{' ...' if len(bad) > 3 else ''} "
                        f"({len(bad)} version(s)) -- write {n} places, trailing zeros included, distractors "
                        f"too, 'if necessary' or not. If the column also feeds the stem or Solution, add "
                        f"an N-place copy column for the answer (Elite, 5.2.CQ6; 7.1.CQ7 2026-12-04)")


def check_ee_formula_inline(q, warnings):
    """A formula in an error explanation goes on its own centered line, as in
    the Solution, not inside the sentence (Elite, 4.1.CQ7/RD1 2026-11-04,
    4.6.RD1 2026-11-05). A formula is an @Expression whose value has '=' or a
    fraction; a bare value (5, 0.2000) may stay in the sentence."""
    exprs = {e.get("index"): (e.get("value") or "")
             for e in (q.get("expressions") or []) if isinstance(e, dict)}
    centered = re.compile(r'<div[^>]*text-align\s*:\s*center[^>]*>.*?</div>', re.S | re.I)
    for label, st in _iter_steps(q):
        for ai, a in enumerate(st.get("answers") or []):
            ee = a.get("explainError") if isinstance(a, dict) else ""
            if not ee:
                continue
            outside = centered.sub(" ", ee)
            for k in re.findall(r"@Expression\[(\d+)\]", outside):
                v = exprs.get(int(k), "")
                if "=" in v or "\\frac" in v or "\\dfrac" in v:
                    warnings.append(
                        f"{label}.answers[{ai}].explainError: formula @Expression[{k}] "
                        f"sits inside the sentence -- put it on its own centered line "
                        f"(<br />&nbsp;<div style=\"text-align:center\">...</div><br />) "
                        f"(Elite, 4.6.RD1, 2026-11-05)")
                    break


def check_formatted_column_in_mn(q, errors):
    """A big number in an iteration-table cell is written 1{,}947{,}792 (Elite's rule,
    4.6.TB6/TB13, 2026-11-16), and every expression holds that column as TEXT,
    <mtext>@Variable.var[S]</mtext>, never as a number, <mn>@Variable.var[S]</mn>.

    Proven live on 4.6.TB6 (Hala, 2026-11-16): with the same {,} cells, Step 1's
    <mtext> showed 119,759,850 while Step 2's <mn> showed 420{,}300{,}045; after the
    <mn> became <mtext>, Step 2 showed 97,704,407,790. Filling the table's student copy
    (SetMathML) with plain commas did NOT fix it (Writer v2.11.56, withdrawn).
    History: 2026-11-11 the cells went to plain commas, which Elite then flagged in the
    code. A column an answer box reads is exempt: the grader compares the raw text."""
    import re as _re
    graded = set()
    def _scan(o, in_ans=False):
        if isinstance(o, dict):
            for k, v in o.items():
                _scan(v, in_ans or k == "answers")
        elif isinstance(o, list):
            for v in o:
                _scan(v, in_ans)
        elif isinstance(o, str) and in_ans:
            for m in _re.finditer(r"(?:\variable\[|@Variable\.)(\w+)[\]\[]+(\w+)\]", o):
                graded.add((m.group(1), m.group(2)))
    _scan(q.get("steps") or [])
    col = lambda ci: chr(65 + ci) if ci < 26 else chr(64 + ci // 26) + chr(65 + ci % 26)
    plain = _re.compile(r"-?\d{1,3}(,\d{3})+(\.\d+)?")
    braced = set()
    for v in q.get("variables") or []:
        rows = v.get("set") or []
        bad = sorted({ci for r in rows for ci, c in enumerate(r)
                      if isinstance(c, str) and plain.fullmatch(c) and (v.get("name"), col(ci)) not in graded})
        if bad:
            errors.append(
                f"variables {v.get('name')}: column(s) {', '.join(col(ci) for ci in bad)} hold a plain-comma "
                f"thousands separator -- a cell writes 1{{,}}947{{,}}792 (Elite, 4.6.TB6/TB13, 2026-11-16)")
        braced |= {(v.get("name"), col(ci)) for r in rows for ci, c in enumerate(r) if isinstance(c, str) and "{,}" in c}
    mml = []
    def _mml(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, str) and k.lower() == "mathml":
                    mml.append(v)
                else:
                    _mml(v)
        elif isinstance(o, list):
            for v in o:
                _mml(v)
    _mml(q)
    inmn = sorted({(m.group(1), m.group(2)) for t in mml
                   for m in _re.finditer(r"<mn>\s*@Variable\.(\w+)\[(\w+)\]\s*</mn>", t)} & braced)
    if inmn:
        errors.append(
            f"variables: column(s) {', '.join(n + '[' + c + ']' for n, c in inmn)} hold 1{{,}}000 and sit in "
            f"<mn> -- students see the code '{{,}}'; hold them as text, <mtext>@Variable.var[X]</mtext> "
            f"(4.6.TB6 live test, 2026-11-16)")


def check_portal_spacing(q, errors):
    r"""Two spaces the QB editor shows but the student portal drops (Elite, 6.4, 2026-11-16):
    1. a plain space at the edge of <mtext> (' to ') -- write &#160; (6.4.CQ6);
    2. a unit after <mrow data-mjx-texclass="OP"><mo>&#x2062;</mo></mrow> with no rspace
       ('3712grams', 6.4.RD3) -- write <mo rspace="thickmathspace">&#x2062;</mo> then
       <mi class="MathML-Unit" mathvariant="normal">, the form \unitapplication gives."""
    import re as _re
    for e in q.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        m = str(e.get("mathml") or "")
        if _re.search(r"<mtext>( [^<]*|[^<]* )</mtext>", m):
            errors.append(f"expressions @Expression[{e.get('index')}]: <mtext> starts or ends with a plain space, "
                          f"which the portal drops -- use &#160; (Elite, 6.4.CQ6, 2026-11-16)")
        if _re.search(r'data-mjx-texclass="OP">\s*<mo>&#x2062;</mo>\s*</mrow>\s*</mrow>\s*<mrow class="MathML-Unit">\s*<mi data-mjx-auto-op', m):
            errors.append(f"expressions @Expression[{e.get('index')}]: the unit has no space before it in the portal -- "
                          f"use <mo rspace=\"thickmathspace\">&#x2062;</mo><mi class=\"MathML-Unit\" mathvariant=\"normal\"> "
                          f"(Elite, 6.4.RD3, 2026-11-16)")


def check_mc_main_with_sbs_mc(q, warnings):
    """When the main question is multiple choice AND its Step-By-Step has a
    multiple-choice sub-step, the student portal's screen reader announces the
    MAIN question's choice in the same position before each sub-step choice
    (4.5.TB35-TB40; Elite's NVDA log 2026-11-05: Step 5's buttons read
    "0", "n", "n!", "1", the main question's choices). Every Step-By-Step Elite
    passed has a free-response main question (4.4.TB5-TB10). A portal defect,
    not fixable in the question; WARN so it is known before review."""
    for si, st in enumerate(q.get("steps") or []):
        if (st.get("answerType") or "") != "multipleChoice":
            continue
        mc = [bi for bi, sb in enumerate(st.get("stepByStep") or [])
              if isinstance(sb, dict) and sb.get("answerType") == "multipleChoice"]
        if mc:
            warnings.append(
                f"steps[{si}]: multiple-choice main question with multiple-choice "
                f"Step-By-Step sub-steps {[b + 1 for b in mc]} -- the portal's screen "
                f"reader reads the main question's choices before each sub-step "
                f"choice (portal defect, 4.5.TB35-TB40, 2026-11-05)")


def check_sbs_mc_settings(q, warnings):
    """A Step-By-Step multiple-choice sub-step needs the full settings block,
    with ShowPreviousStepAnswer false, as 4.4.TB8 has. 4.5.TB35-TB40 left it
    as "metadata": {} after a free-response sub-step. Filling the block was
    applied 2026-11-04 but did NOT stop the extra reading in TB35-TB40; the
    cause found 2026-11-05 is check_mc_main_with_sbs_mc. Keep the block for
    consistency with 4.4.TB8."""
    for si, st in enumerate(q.get("steps") or []):
        sbs = st.get("stepByStep") or []
        for bi, sb in enumerate(sbs):
            if not isinstance(sb, dict) or sb.get("answerType") != "multipleChoice":
                continue
            md = sb.get("metadata")
            if not md:
                after_fr = bi > 0 and isinstance(sbs[bi - 1], dict) and \
                    sbs[bi - 1].get("answerType") == "freeResponse"
                warnings.append(
                    f"steps[{si}].stepByStep[{bi}].metadata: empty settings on a "
                    f"multiple-choice sub-step"
                    f"{' that follows a free-response sub-step' if after_fr else ''} "
                    f"-- copy 4.4.TB8's block (ShowPreviousStepAnswer false, "
                    f"MCAnswersPerLine 1, ...; no TextBoxSize inside metadata) "
                    f"(Elite, 4.5.TB35, 2026-11-04)")


def check_block_to_block_gap(q, NOTES):
    """`</div><br />&nbsp;<div>` renders TWO blank lines between two blocks
    (measured by rendering); one `<br />` is the house gap there (Elite,
    4.2.CQ3, 2026-10-06: "2 spaces after the calculation"). Advisory NOTE so
    the back catalogue does not trip the ratchet; fix it when the question is
    next touched."""
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        n = len(re.findall(r'</div>\s*<br\s*/?>\s*&nbsp;\s*<div\b', text))
        if n:
            NOTES.append(f"{label}: {n} block-to-block gap(s) written '</div><br />&nbsp;<div' "
                         f"render as two blank lines -- use '</div><br /><div' (Elite, 4.2.CQ3, 2026-10-06)")


def check_part_capitalized(q, warnings):
    """A back-reference to another part is "Part N", capitalized, in every
    field a student reads. Every example in the rules wrote "Part 1" but no
    rule said so, and the 4.2.CQ4-CQ12 template shipped "part 1" in the Part 2
    question and Hint beside "Part 1" in the Solution (Elite, 4.2.CQ11,
    2026-10-07). Multi-step questions only: a single-step question has no
    parts to point at."""
    if len(q.get("steps") or []) < 2:
        return
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        m = re.search(r'\bpart (\d+)\b', _strip_tags(text))
        if m:
            warnings.append(f"{label}: \"{m.group(0)}\" -- write the back-reference as "
                            f"capitalized Part N (\"Part {m.group(1)}\") (Elite, 4.2.CQ11, 2026-10-07)")
        # "the previous step" is the same back-reference in QB's wrong word:
        # the student sees parts. Step-by-Step fields are exempt -- there the
        # previous SBS step IS a step (4.4.RD1-RD3, 4.5.RD3, 2026-10-07).
        if ".stepByStep[" not in label:
            m2 = re.search(r'\b(?:the )?(?:previous|earlier) step\b', _strip_tags(text), re.I)
            if m2:
                warnings.append(f"{label}: \"{m2.group(0)}\" -- name the part as capitalized Part N "
                                f"(\"From Part 1, ...\"); QB shows the student parts, not steps")



def _strip_events(v):
    """A LaTeX value with every probability event P(...) and every HTML tag (the <br /> of a multi-line
    eqalign, read as 'less than') blanked out."""
    v = re.sub(r'<[a-zA-Z/][^>]*>', ' ', v or "")
    v = re.sub(r'P\s*\\left\s*\(.*?\\right\s*\)', ' ', v, flags=re.S)
    return re.sub(r'P\s*\([^()]*\)', ' ', v)

_CMP_VALUE = re.compile(r'(?:[<>]|\\[gl]eq?\b|\\[gl]t\b|\\ne\b|'
                        r'\\variable\[\w+\]\[\w+\]\s*\\variable\[\w+\]\[\w+\]\s*-?[\d.]+\s*$)')


def check_earlier_value_stated(q, warnings):
    """A later part's Solution that compares an earlier part's result states
    that value first: "From Part 1, P(E or F) = 0.65. Comparing this
    probability with 0.50:" then the inequality. The number may not appear for
    the first time inside the comparison (Elite, 4.2.CQ11, 2026-10-07). The
    2026-10-06 note "show the comparison as an inequality" was applied by
    deleting the stating sentence, which is how this shipped.

    Fires when steps[i>0].solution refers to an earlier part AND holds a
    comparison expression (an inequality symbol in the LaTeX value, or the
    house shape value + operator-column + constant) with no "From Part N,"
    or "In Part N," carrying an expression before it."""
    steps = q.get("steps") or []
    if len(steps) < 2:
        return
    ex = {str(e.get("index")): (e.get("value") or "") for e in (q.get("expressions") or [])}
    # the columns earlier free-response parts are graded on; a comparison that uses none of them
    # (the np >= 10 condition check in a later part) compares no earlier result (BEG4 7.3.TB12,
    # 2026-11-18). With no such column (earlier parts all multiple choice) every comparison counts.
    ans_cols = []
    for st in steps:
        cs = set()
        for a in st.get("answers") or []:
            if isinstance(a, dict) and str(a.get("credit")) == "100":
                for tb in [a] + list(a.get("textBoxes") or []):
                    cs |= set(re.findall(r'\\variable\[\w+\]\[([A-Z]+)\]', str(tb.get("value") or "")))
        ans_cols.append(cs)
    for si, st in enumerate(steps):
        if si == 0:
            continue
        sol = st.get("solution") or ""
        if not re.search(r'\bPart \d+\b', sol, re.I):
            continue
        earlier_cols = set().union(*ans_cols[:si])
        # Only the BODY is checked. The Header restates the question, and the
        # Header rule (§1a) requires it to carry every given -- including a
        # comparison-shaped value such as P(X >= 8) = 0.21 -- so a Header
        # given is not "the comparison" (6.5.CQ2, 2026-10-14: the two rules
        # contradicted each other on the same expression).
        sep = sol.find("<br />\n<br />\n")
        start = sep + len("<br />\n<br />\n") if sep >= 0 else 0
        cmp_pos = None
        for m in re.finditer(r'@Expression\[(\d+)\]', sol[start:]):
            # the inequality inside an event, P(p-hat < 0.69 or p-hat > 0.75), names what is asked; it
            # compares no earlier result (BEG4 7.3.TB12, 2026-11-18)
            val = _strip_events(ex.get(m.group(1), ""))
            # JMP's Probability Options label (X\le q, q_{1}\lt X\le q_{2}, ...) is a screen label
            # coded as math, not a comparison (BEG4 7.2.CQ3, 2026-12-09)
            if not re.search(r'\\variable|[0-9.]\d*(?![^{]*\})', val.replace(" ", "")) and "q" in val:
                continue
            # a condition check (n >= 30, np >= 10) compares no earlier result (BEG4 7.2.TB32, 2026-12-16)
            if re.search(r'\\geq?\s*(?:30|10|5)\s*$', val.strip()):
                continue
            # an interval stated right after "From Part 1, the confidence interval, in grams, is" IS the stated
            # value (it holds "<" itself); the comparison is the expression after it (BEG4 8.5.CQ5/RD1, 2026-12-19)
            if re.search(r'\b(?:From|In) Part \d+,[^.<]{0,80}$', re.sub(r'@Variable\.', '@', sol[start:start + m.start()])):
                continue
            if _CMP_VALUE.search(val) and (not earlier_cols or earlier_cols & set(
                    re.findall(r'\\variable\[\w+\]\[([A-Z]+)\]', val))):
                cmp_pos = start + m.start()
                break
        if cmp_pos is None:
            continue
        before = re.sub(r'@Variable\.', '@', sol[start:cmp_pos])   # a unit column's dot ends no sentence
        if not re.search(r'\b(?:From|In) Part \d+,[^.<]{0,80}@Expression\[\d+\]', before):
            warnings.append(f"steps[{si}].solution: compares an earlier part's result but never "
                            f"states the earlier part's value first -- write \"From Part N, "
                            f"<quantity> = <value>.\" before the comparison (Elite, 4.2.CQ11, 2026-10-07)")


def check_sbs_metadata_textboxsize(q, errors):
    """A Step-By-Step sub-step may not carry TextBoxSize inside its metadata.

    The server rejects the whole save with 400 "Metadata key 'TextBoxSize' is
    not recognised" (question.Steps[0].StepByStep.Steps[1].TextBoxSize,
    4.5.TB38, 2026-10-13). Main steps take metadata.TextBoxSize (the writer
    mirrors it to the step-level field); a sub-step keeps only its lowercase
    sibling `textBoxSize`.
    """
    for si, st in enumerate(q.get("steps") or []):
        for bi, sb in enumerate(st.get("stepByStep") or []):
            md = sb.get("metadata") if isinstance(sb, dict) else None
            if isinstance(md, dict) and "TextBoxSize" in md:
                errors.append(
                    f"steps[{si}].stepByStep[{bi}].metadata: TextBoxSize is not "
                    f"accepted in a Step-By-Step sub-step -- the save fails with "
                    f"400 'Metadata key TextBoxSize is not recognised'. Keep only "
                    f"the sub-step's own textBoxSize field (4.5.TB38, 2026-10-13).")


def check_expression_mathml(q, errors, warnings):
    """Every expression the question carries needs its MathML.

    The server rejects the whole save with 400 "question.Expressions[N].MathML:
    Expression MathML is required." for each one that is empty (DIS 4e 16.1.12,
    2026-10-19: 25 new or edited expressions were written with mathml ""). The
    index in that message is the expression's POSITION in the payload array,
    not its `index` field. Generate it from the LaTeX (MathJax tex2mml), with
    each \\variable[NAME][COL] as <mn>@Variable.NAME[COL]</mn>.
    """
    for pos, e in enumerate(q.get("expressions") or []):
        if not isinstance(e, dict):
            continue
        # An emptied expression (value "", <math></math>) fails the save the same way.
        # BEG 4e 8.2.RD1/RD2, 2026-10-30: an unused expression was emptied rather than
        # removed, to avoid renumbering; the batch save failed with 400 on both. Remove
        # it and renumber the later expressions instead.
        inner = re.sub(r"^\s*<math\b[^>]*>|</math>\s*$", "", str(e.get("mathml") or "")).strip()
        if not str(e.get("value") or "").strip():
            errors.append(
                f"expressions[{pos}] (@Expression[{e.get('index')}]): the expression is empty "
                f"(no value, MathML {'with no content' if not inner else 'left over'}) -- the save "
                f"fails with 400. Remove it and renumber the later expressions and every "
                f"@Expression[n] reference; never leave an unused expression emptied "
                f"(BEG 4e 8.2.RD1, 2026-10-30).")
            continue
        if not inner:  # "" or an empty <math></math>
            errors.append(
                f"expressions[{pos}] (@Expression[{e.get('index')}]): mathml is empty -- "
                f"Expression MathML is required; the save fails with 400 for every "
                f"empty one. Generate it from the LaTeX (DIS 4e 16.1.12, 2026-10-19).")
            continue
        # MathML that is really LaTeX text: QB renders the MathML, so the student sees
        # "Math input error" (BEG 3e 3.2.PCN1, 2026-10-25: "<math>x_i</math>",
        # "<math>{<mtext>@Variable...</mtext>}</math>")
        m = str(e.get("mathml") or "")
        if m.strip():
            # a brace that is its own <mo> is a real set bracket, not LaTeX (BEG 4e 4.1.CQ6, Ch4 walk 2026-12-05)
            m_chk = re.sub(r"<mo\b[^>]*>\s*[{}]\s*</mo>", " ", m)
            text = _html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"@Variable\.\w+\[[A-Z]+\]", " ", m_chk)))
            if not re.search(r"<m(i|n|o|text|row|frac|sup|sub|sqrt|over|under|style|space|table)\b", m) and re.sub(r"\s", "", text):
                bad = text.strip()
            else:
                hit = re.search(r"\\[A-Za-z]+|[{}]|(?<![\w\s])[\^_]|[\w)][\^_][\w{(]", text)
                bad = hit.group(0) if hit else None
            if bad:
                errors.append(
                    f"expressions[{pos}] (@Expression[{e.get('index')}]): the MathML holds LaTeX text "
                    f"({bad[:30]!r}), so QB shows 'Math input error'. Generate the MathML from the LaTeX "
                    f"with MathJax tex2mml (BEG 3e 3.2.PCN1, 2026-10-25).")
    # a Set column whose values are LaTeX goes into the MathML as plain text
    used = set()
    for e in q.get("expressions") or []:
        if isinstance(e, dict):
            used |= set(re.findall(r"@Variable\.(\w+)\[([A-Z]+)\]", str(e.get("mathml") or "")))
    for v in q.get("variables") or []:
        if not isinstance(v, dict) or v.get("type") != "Set":
            continue
        rows = v.get("set") or []
        for name, col in sorted(used):
            if name != v.get("name"):
                continue
            i = 0
            for ch in col:
                i = i * 26 + ord(ch) - 64
            i -= 1
            vals = [r[i] for r in rows if isinstance(r, list) and i < len(r)]
            # A number grouped 1{,}947{,}792 is exempt: held in <mtext> it shows the comma
            # (cell-braced-comma; check_formatted_column_in_mn errors on <mn>), 2026-11-16.
            hit = next((x for x in vals if re.search(r"\\[A-Za-z]+|[{}^]", str(x))
                        and not re.fullmatch(r"-?\d{1,3}(\{,\}\d{3})+(\.\d+)?", str(x))), None)
            if hit is not None:
                warnings.append(
                    f"variables[{name}][{col}]: the column holds LaTeX ({str(hit)[:30]!r}) and is used inside "
                    f"MathML, where it may show as plain text (questions Elite passed carry '70{{,}}000' and '15\\\\percent' "
                    f"this way, so check the QB preview). Prefer plain values with the notation built in the "
                    f"expression (BEG 3e 3.2.PCN1, 2026-10-25).")


def check_writer_mode_steps(q, errors):
    """One step is "nativeSynthesis"; two or more are "multiStepMixed" (hawkes-qb-authoring:
    number of steps). BEG 3e 3.2.PCN2 (2026-10-25) was a one-step question marked
    multiStepMixed, so the HQ Writer armed it as multi-step."""
    steps = q.get("steps") or []
    mode = q.get("_writerMode")
    if len(steps) == 1 and mode in ("multiStepMixed", "multiStep"):
        errors.append(f"_writerMode is {mode!r} but the question has one step -- use \"nativeSynthesis\" "
                      f"(BEG 3e 3.2.PCN2, 2026-10-25).")
    elif len(steps) > 1 and mode == "nativeSynthesis":
        errors.append(f"_writerMode is 'nativeSynthesis' but the question has {len(steps)} steps -- use "
                      f"\"multiStepMixed\".")


_CV_ASK = re.compile(r"coefficients? of variation", re.I)
_CV_INTERVAL = re.compile(
    r"°\s*[FC]\b|&#x0*B0;|&deg;|\bdegrees? (?:Fahrenheit|Celsius)\b|\btemperatures?\b|\bIQ\b"
    r"|\bSAT\b|\bACT\b|\bz-scores?\b|\bpH\b|\bratings?\b|\bLikert\b|\bbirth years?\b"
    r"|\byears? of birth\b|\byears? built\b|\bcalendar years?\b", re.I)


# a figure may sit inside layout <div>s (centering, side-by-side panels: 6.2.CQ2 N)
# a QB graph is wrapped in <p class="qml_graph ..."> or, as QB itself saves one in an answer
# choice, <span class="qml_graph ..."> (DIS 3e 3.5.5; BEG3 2.3 graph choices, 2026-11-19)
# a picture (<img aria-describedby> + its sr-only description) is one figure too (BEG 3e 2.3.8, 2026-11-19)
# a figure may sit in a <p class="text-center"> as well as a <div> (BEG4 Ch2 walk T-3: 2.4.CQ2 D-F, 2.4.CQ3 A)
_FIGURE_CELL = re.compile(r'(?:<(?:div|p)\b[^>]*>\s*)*(?:<svg\b|<(?:p|span) class="[^"]*\bqml_graph\b|<img\b[^>]*\baria-describedby=)')
# a whole lookup-table excerpt (the highlighted t/z table, "qbx-tthl") is one object too:
# its caption and screen-reader description repeat because they belong to the table
# (author, 2026-11-06, BEG3 9.2 critical-value excerpts)
# A Copy Data table opens with its title paragraph, linked by aria-labelledby
# (Hala, 2026-11-12); the title belongs to the table like a caption does.
_TABLE_CELL = re.compile(r'(?:<div\b[^>]*>\s*)*(?:<p id="qbx-[^"]*-title"[^>]*>.*?</p>\s*)?'
                         r'(?:<div class="[^"]*\bqbx-tthl\b|<table\b)', re.S)
# a cell that is only a <style> block (the z-table highlight rules, "qbx-zthl") holds CSS, not
# words a student reads; when every version highlights the same column its selectors repeat
# (BEG 4e 7.2.TB32 after version 1 was dropped, 2026-12-09)
_STYLE_CELL = re.compile(r'\s*<style\b[^>]*>[^<]*</style>\s*$')
# a whole source line ("Source: ... (22 Dec. 2026).") is one object too: Learn drops the italic
# style and adds gaps around a @Variable set inside the line on a one-step question's screen, so
# the line goes whole into the cell (Hala, 2026-12-22, BEG 4e 1.3.RD3)
_SOURCE_CELL = re.compile(r'\s*(?:<(?:small|em)>\s*)*Source: .+\(\d{1,2} [A-Z][a-z]+\.? \d{4}\)\.\s*(?:</(?:small|em)>\s*)*$', re.S)


def check_static_text_in_variables(q, errors):
    """The iteration table holds only what varies (a word, a phrase or a number). Text that
    is the same in every version stays in the stem (author, 2026-10-25, BEG3 3.2.PCN20,
    where whole questions sat in the table). An ERROR when every row of a text column
    starts, or ends, with the same four or more words.

    A FIGURE column is exempt (author, 2026-10-28): when every cell is one whole
    figure -- an <svg> (with its screen-reader description) or a QB graph
    (<p class="... qml_graph ...">) -- the shared words are the figure's own title,
    axis labels and description, not prose that belongs in the stem. Elite reviews
    a figure as one object (BEG 4e Chapter 6 notes, Aug-Sep 2026) and never asked
    for its text to leave the table. A whole table cell (a lookup-table excerpt such as
    the highlighted critical-value table, or any cell that is one <table>) is exempt
    the same way (author, 2026-11-06). So is a whole source line (Hala, 2026-12-22,
    BEG 4e 1.3.RD3)."""
    for v in q.get("variables") or []:
        if not isinstance(v, dict):
            continue
        rows = [r for r in (v.get("set") or []) if isinstance(r, list)]
        if len(rows) < 2:
            continue
        for i in range(max(len(r) for r in rows)):
            cells = [str(r[i]).strip() for r in rows if i < len(r) and str(r[i]).strip()]
            if cells and all(_FIGURE_CELL.match(c) or _TABLE_CELL.match(c) or _STYLE_CELL.match(c)
                             or _SOURCE_CELL.match(c) for c in cells):
                continue
            vals = [_html.unescape(re.sub(r"<[^>]+>", " ", str(r[i]))).split() if i < len(r) else [] for r in rows]
            if any(len(w) < 5 for w in vals):
                continue
            for side, pick in (("starts", lambda w, k: w[:k]), ("ends", lambda w, k: w[-k:] if k else [])):
                k = 0
                while all(len(w) > k for w in vals) and len({tuple(pick(w, k + 1)) for w in vals}) == 1:
                    k += 1
                if k >= 4:
                    # quote only the first 8 shared words: a long quote changed whenever
                    # any later cell text changed, and the commit gate then read the same
                    # old error as a new one (3.3.TB6, 2026-11-12)
                    errors.append(
                        f"variables {v.get('name')}[{_col_letter(i) if '_col_letter' in globals() else i}]: "
                        f"static text in the iteration table: every version {side} with the same words "
                        f"({' '.join(pick(vals[0], k)[:8] if side == 'starts' else pick(vals[0], k)[-8:])!r}, {k} words). "
                        f"The table holds only what varies; text that is the same in every version stays in the stem "
                        f"(author, 2026-10-25).")
                    break


def check_hint_or_sbs(q, errors):
    """A step has either a hint or a Step-By-Step, never both (hawkes-beg-authoring-rules
    5g item 6, author 2026-09-25, restated 2026-10-24). Missed in BEG3 3.2 cases 2-4 because
    nothing checked it."""
    for i, s in enumerate(q.get("steps") or []):
        if not isinstance(s, dict):
            continue
        hint = _html.unescape(re.sub(r"<[^>]+>", " ", str(s.get("hint") or ""))).strip()
        if hint and s.get("stepByStep"):
            errors.append(f"steps[{i}]: hint and Step-By-Step: a step has a hint or a Step-By-Step, never both; "
                          f"this step has both ({len(s['stepByStep'])} Step-By-Step steps). Keep the Step-By-Step and "
                          f"remove the hint (author, 2026-09-25).")


def check_cv_ratio_level(q, errors, warnings=None):
    """The coefficient of variation needs ratio data (hawkes-beg-authoring-rules §8.0a,
    author 2026-10-25). On an interval scale the zero is a convention, so the CV changes
    with the units while the data do not. Reads the question text and the data columns it
    shows: an interval cue in either, or a negative shown value, is an ERROR."""
    fields = list(_question_fields(q))
    text = " ".join(t for _, t in fields)
    # a step that COMPUTES a CV: free response, and the CV named in its question, answer
    # labels or solution. A multiple-choice item about why the CV does not fit
    # temperatures is teaching this rule, so it is not checked.
    asks = False
    keys = []
    for s in q.get("steps") or []:
        if not isinstance(s, dict) or s.get("answerType") not in (None, "freeResponse"):
            continue
        blob = " ".join(str(s.get(k) or "") for k in ("questionStatement", "questionTemplate", "solution"))
        blob += " " + " ".join(str(a.get("prefix") or "") for a in (s.get("answers") or []) if isinstance(a, dict))
        if _CV_ASK.search(_html.unescape(re.sub(r"<[^>]+>", " ", blob))):
            asks = True
            keys += [str(a.get("value") or "") for a in (s.get("answers") or [])
                     if isinstance(a, dict) and (a.get("isCorrect") or (a.get("credit") or 0) >= 100)]
    if not asks:
        return
    # 8.0a: not when the mean is close to zero. A keyed CV above 100% means the mean is
    # smaller than the standard deviation: the small mean inflates the CV.
    big = []
    vars_ = {v.get("name"): v for v in (q.get("variables") or []) if isinstance(v, dict)}
    for k in keys:
        m = re.fullmatch(r"\\variable\[(\w+)\]\[([A-Z]+)\]", k.strip())
        if not m or m.group(1) not in vars_:
            continue
        i = _col_index(m.group(2))
        for r in vars_[m.group(1)].get("set") or []:
            x = str(r[i]).replace(",", "") if isinstance(r, list) and i < len(r) else ""
            if _NUMERIC.fullmatch(x) and float(x.replace("−", "-")) > 100:
                big.append(f"{m.group(1)}[{m.group(2)}] = {r[i]}")
    if big and warnings is not None:
        warnings.append(
            f"coefficient of variation: the mean is close to zero in some versions, so the coefficient of variation "
            f"is inflated to an uninformative value ({', '.join(big[:3])}, above 100%). Use data whose mean is well "
            f"above zero (BEG authors, 2026-10-25).")
    shown = {}
    for _, t in fields:
        for name, col in re.findall(r"@Variable\.(\w+)\[([A-Z]+)\]", t):
            shown.setdefault(name, set()).add(col)
    words = [_html.unescape(re.sub(r"<[^>]+>", " ", t)) for _, t in fields]
    negative = []
    for v in q.get("variables") or []:
        if not isinstance(v, dict) or v.get("name") not in shown:
            continue
        for col in sorted(shown[v["name"]]):
            i = _col_index(col)
            vals = [str(r[i]).strip() for r in (v.get("set") or []) if isinstance(r, list) and i < len(r)]
            words.extend(x for x in vals if not _NUMERIC.fullmatch(x.replace(",", "")))
            neg = next((x for x in vals if _NUMERIC.fullmatch(x.replace(",", "")) and x.startswith(("-", "−"))), None)
            if neg is not None:
                negative.append(f"{v['name']}[{col}] = {neg}")
    lifted = re.search(r"(?:&#x2212;|−|-)\s*(?:</mo>\s*<mn>)?\s*@Variable\.\w+\[[A-Z]+\]", text)
    hit = next((m.group(0) for w in words for m in [_CV_INTERVAL.search(w)] if m), None)
    if hit:
        errors.append(
            f"coefficient of variation: the coefficient of variation needs ratio data, but the question "
            f"names an interval-scale variable ({hit!r}); its zero is a convention, so the CV changes when "
            f"the scale changes. Use a ratio variable such as prices, counts, weights or times (author, 2026-10-25).")
    if negative or lifted:
        where = ", ".join(negative[:3]) if negative else lifted.group(0)[:40]
        errors.append(
            f"coefficient of variation: the coefficient of variation needs ratio data, but a shown value "
            f"is below zero ({where}); ratio data are zero or more. Use a ratio variable (author, 2026-10-25).")


_ER_ASK = re.compile(r"empirical rule", re.I)
_ER_SHAPE = re.compile(r"bell[- ]shaped|approximately normal|normally distributed|normal distribution|mound[- ]shaped", re.I)
_CH_ASK = re.compile(r"Chebyshev", re.I)
_CH_MIN = re.compile(r"\bat least\b|\bminimum\b", re.I)


def check_empirical_chebyshev(q, errors, warnings):
    """The empirical rule needs a bell-shaped distribution; Chebyshev's Theorem gives a
    minimum (hawkes-beg-authoring-rules 8.0b, author 2026-10-25). Reads the question text
    and the variable values it shows."""
    fields = list(_question_fields(q))
    words = [_html.unescape(re.sub(r"<[^>]+>", " ", t)) for _, t in fields]
    refs = {}
    for _, t in fields:
        for name, col in re.findall(r"@Variable\.(\w+)\[([A-Z]+)\]", t):
            refs.setdefault(name, set()).add(col)
    for v in q.get("variables") or []:
        if isinstance(v, dict) and v.get("name") in refs:
            for col in refs[v["name"]]:
                i = _col_index(col)
                words.extend(str(r[i]) for r in (v.get("set") or []) if isinstance(r, list) and i < len(r))
    text = " ".join(words)
    if _ER_ASK.search(text):
        if not _ER_SHAPE.search(text):
            errors.append(
                "empirical rule: the empirical rule needs a bell-shaped distribution, but the question never says "
                "the data are bell-shaped (or approximately normal). State the shape in the stem (author, 2026-10-25).")
        sols = " ".join(str(s.get("solution") or "") for s in q.get("steps") or [] if isinstance(s, dict))
        if sols and not re.search(r"approximately", sols, re.I):
            warnings.append(
                "empirical rule: the empirical rule gives approximate percentages, but the solution never says "
                "'approximately' (author, 2026-10-25).")
    if _CH_ASK.search(text) and not _CH_MIN.search(text):
        errors.append(
            "Chebyshev: Chebyshev's Theorem gives a minimum, but the question does not ask for one ('at least', "
            "'the minimum percentage'); the true share can be larger (author, 2026-10-25).")


def check_graph_metadata_strings(q, errors):
    """StartingGraph / StartingDesmosGraph in any metadata must be a string.

    QB keeps both as OBJECTS in memory and the server parses them as STRINGS, so
    a writer file carrying the object fails with 400 "Unexpected character
    encountered while parsing value: {. Path 'Steps[0].StepByStep.Steps[0].
    Metadata.StartingDesmosGraph'" (StartingGraph: 2026-08, writer v2.11.47;
    StartingDesmosGraph: DIS 4e 16.1.12, 2026-10-19, writer v2.11.53 and
    collector v4.35). Neither is authored in a sub-step; delete the key.
    """
    def look(md, where):
        if not isinstance(md, dict):
            return
        for k in ("StartingGraph", "StartingDesmosGraph"):
            if k in md and md[k] is not None and not isinstance(md[k], str):
                errors.append(
                    f"{where}.metadata.{k} is an object, not a string -- the save fails "
                    f"with 400 'Unexpected character encountered while parsing value'. "
                    f"Delete the key (it is QB's default graph, not authored).")
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict):
            continue
        look(st.get("metadata"), f"steps[{si}]")
        for bi, sb in enumerate(st.get("stepByStep") or []):
            if isinstance(sb, dict):
                look(sb.get("metadata"), f"steps[{si}].stepByStep[{bi}]")


def check_solution_arithmetic(q, errors, warnings):
    """Each line of a tutor calculation must evaluate to the next one.

    DIS 4e 16.1.12 showed "s^2 = 77.221429 / 13 = 2.590" in all 50 iterations of
    its Solution: the formula pointed at the MEAN column, not the sum of squared
    deviations (77.221429 / 13 is 5.940). The key had its own column, so the
    grader, the answer-key scans and this validator all passed it. Every
    neighbouring pair of fully numeric segments is recomputed per iteration;
    a gap beyond the rounding of the shown values is a WARNING, and a gap over
    5 percent (a wrong value or a wrong column, not rounding) is an ERROR.
    """
    if _arith_lines is None:
        warnings.append("solution_arith_check.py not found -- the calculation-line "
                        "arithmetic check was SKIPPED")
        return
    try:
        found = _arith_lines(q)
    except Exception as exc:                           # pragma: no cover
        warnings.append(f"calculation-line arithmetic check could not run: {exc}")
        return
    try:
        from solution_arith_check import check_signs as _signs
        for idx, prob, its, (a, rel, b, x, y) in _signs(q):
            warnings.append(f"{('@Expression[' + str(idx) + ']') if isinstance(idx, int) else idx}: a tutor calculation line {prob} in {len(its)} of "
                            f"{len(((q.get('variables') or [{}])[0] or {}).get('set') or [[]])} iterations "
                            f"(first: iteration {its[0]}: '{a}' {rel} '{b}', exact {x:.10g}); "
                            f"use a per-version sign cell when some versions are exact and some rounded "
                            f"(independent review, DIS 4e ATU Bonus, 2026-11-17).")
    except ImportError:
        pass
    for idx, k, of, it, (a, rel, b, x, y) in found:
        if abs(x - y) > 0.05 * max(abs(x), abs(y), 1e-12):
            errors.append(f"@Expression[{idx}]: a tutor calculation line does not evaluate to the next "
                          f"in {k} of {of} iterations -- '{a}' {rel} '{b}' is {x:.6g}, not {y:.6g} "
                          f"(first: iteration {it}). A gap this size is a wrong value or a wrong column.")
        else:
            warnings.append(f"@Expression[{idx}]: a tutor calculation line does not evaluate to the next "
                            f"in {k} of {of} iterations -- '{a}' {rel} '{b}' is {x:.6g}, not {y:.6g} "
                            f"(first: iteration {it}), beyond the rounding of the values shown.")


try:
    from solution_arith_check import _chain as _arith_chain, _value as _arith_value
except ImportError:                                    # pragma: no cover
    _arith_chain = _arith_value = None


def _set_rows(q):
    return next((v.get("set") for v in q.get("variables") or []
                 if isinstance(v, dict) and v.get("set")), []) or []


def _ends_exact(q, latex):
    """True when the calculation's last '=' step evaluates exactly in every version (2 x 0.336302 =
    0.672604; p-hat = 66/150 = 0.44). False when it cannot be evaluated or is rounded anywhere."""
    if _arith_chain is None:
        return False
    rows = _set_rows(q) or [[]]
    for row in rows:
        try:
            segs, rels = _arith_chain(latex, row)
        except Exception:
            return False
        if not rels or rels[-1] != "=" or len(segs) != len(rels) + 1:
            return False
        a, b = _arith_value(segs[-2]), _arith_value(segs[-1])
        if not a or not b:
            return False
        x, y = a[1], b[1]
        if abs(x - y) > 1e-11 * max(1.0, abs(y)):
            return False
    return True


def _exact_columns(q):
    """Columns that are the exact result of a calculation the question shows with '=' in every version,
    e.g. p-hat = x/n = 66/150 = 0.44: a later part that computes with such a column is not using a rounded
    value (7.3.TB8/TB10, 2026-11-18)."""
    out = set()
    for e in q.get("expressions") or []:
        v = str(e.get("value") or "") if isinstance(e, dict) else ""
        for line in re.split(r"\\\\", v):
            m = re.search(r"=\s*\\variable\[\w+\]\[([A-Z]+)\]\s*\}*\s*(?:<br\s*/?>)?\s*\}*\s*$", line)
            if m and _ends_exact(q, re.sub(r"\\eqalign\{|&", "", line).rstrip("} \n")):
                out.add(m.group(1))
    return out


_ARITH_OP = re.compile(r"\\d?frac|\\sqrt|\\cdot|\\times|\^|[-+*/]")
_REL_SPLIT = re.compile(r"\\approx|\\[gl]eq?\b|\\[gl]t\b|\\ne\b|=|<|>|&lt;|&gt;|&")


def _computing_columns(text):
    """Columns that sit in an arithmetic side of a relation (an operand: (p-hat - p)/sigma), not ones
    that are only restated or compared (P = 0.1367; np = 52.8 >= 10; about 14 in 100)."""
    out = set()
    for side in _REL_SPLIT.split(text):
        if _ARITH_OP.search(re.sub(r"\\variable\[[^\]]+\]\[[A-Z]+\]|\\left|\\right|\{-|-\\infty|^\s*-", " ", side)):
            out |= set(re.findall(r"\\variable\[[^\]]+\]\[([A-Z]+)\]", side))
    return out


def check_full_precision_note(q, warnings):
    """A part that computes with an earlier part's ROUNDED answer column.

    When Part k's Solution or Step-By-Step uses the column that is Part j's
    correct answer (j < k) and that answer has decimals, Part k is computing
    with the rounded value -- the DIS 4e 16.1.12 defect, where Part 2's
    chi-square used Part 1's variance rounded to three places (2026-10-19). The
    later part should use a separate full-precision column and its question
    should say "Use full precision, or at least six decimal places, in your
    calculations, not the rounded answer from the previous part."
    """
    steps = [s for s in (q.get("steps") or []) if isinstance(s, dict)]
    if len(steps) < 2:
        return
    ex = {e.get("index"): str(e.get("value") or "") for e in q.get("expressions") or []
          if isinstance(e, dict)}
    ref = re.compile(r"\\variable\[[^\]]+\]\[([A-Z]+)\]|@Variable\.\w+\[([A-Z]+)\]")

    def cols(text, seen=None):
        seen = set() if seen is None else seen
        out = {a or b for a, b in ref.findall(text)}
        for m in re.findall(r"@Expression\[(\d+)\]", text):
            i = int(m)
            if i in ex and i not in seen:
                seen.add(i)
                out |= cols(ex[i], seen)
        return out

    rows = next((v.get("set") for v in q.get("variables") or []
                 if isinstance(v, dict) and v.get("set")), []) or []

    def has_decimals(c):
        n = 0
        for ch in c:
            n = n * 26 + ord(ch) - 64
        k = n - 1
        vals = [str(r[k]) for r in rows if k < len(r)]
        return any(re.fullmatch(r"-?[\d,{}]*\.\d+", v.strip()) for v in vals)

    exact_cols = _exact_columns(q)

    def operands(text, seen=None):
        # only the columns a shown calculation works WITH: restating the earlier answer, reading it as
        # a rate ("about 14 in every 100") or comparing it with a cutoff is not computing with it
        # (BEG4 7.2.CQ5, 7.3.CQ2/TB7/TB9/TB12, 2026-11-18)
        seen = set() if seen is None else seen
        out = set()
        for m in re.findall(r"@Expression\[(\d+)\]", text):
            i = int(m)
            if i in ex and i not in seen:
                seen.add(i)
                out |= _computing_columns(ex[i])
        return out

    earlier = {}
    for si, st in enumerate(steps):
        stmt = " ".join(str(st.get(k) or "") for k in ("questionStatement", "questionTemplate"))
        if si:
            used = operands(str(st.get("solution") or "") + " " + " ".join(
                str(sb.get("instruction") or "") for sb in st.get("stepByStep") or []
                if isinstance(sb, dict)))
            hit = sorted(c for c in used if c in earlier and has_decimals(c) and c not in exact_cols)
            if hit and "full precision" not in stmt.lower():
                warnings.append(
                    f"steps[{si}]: the Solution/Step-By-Step computes with Part "
                    f"{earlier[hit[0]] + 1}'s rounded answer column [{hit[0]}] -- store a "
                    f"full-precision column, compute the key from it, and add to the question: "
                    f"'Use full precision, or at least six decimal places, in your calculations, "
                    f"not the rounded answer from the previous part.' (DIS 4e 16.1.12, 2026-10-19)")
        if str(st.get("answerType") or "").lower() in ("freeresponse", "fr"):
            for a in st.get("answers") or []:
                if isinstance(a, dict) and str(a.get("credit")) == "100":
                    for c in cols(str(a.get("value") or a.get("text") or "") + json.dumps(a.get("textBoxes") or [])):
                        earlier.setdefault(c, si)


def check_value_mathml_refs_agree(q, errors):
    """An expression's LaTeX and its MathML must reference the SAME columns.

    Added 2026-08-30 after a chapter-wide lift pass rewrote seven expressions'
    `value` to a new absolute-value column while leaving `mathml` pointing at
    the old one -- because the pass matched `<mn>@Variable...` and those seven
    used `<mtext>`. The result renders as an EMPTY expression ("look up the
    unrounded z =:"), and every one of them passed this validator, the ratchet
    and the div-spacing check. It was caught by a human looking at the page.

    That is the failure mode SKILL.md's "ONE QUESTION AT A TIME" section is
    about: derive from the data, never assume the markup shape, and audit by
    what is LEFT. This check is the mechanical half of that -- a mismatch here
    is always a defect, whatever produced it.
    """
    # Two columns may legitimately hold the SAME content in different
    # encodings -- 6.2.RD1 carries the operator as ">" for the LaTeX and
    # "&gt;" for the XML, because a bare > is invalid in MathML. Comparing
    # column NAMES calls that a defect, so compare what the columns CONTAIN
    # before reporting. (False positive found on the first bank sweep.)
    cells = {}
    for var in q.get("variables") or []:
        rows = var.get("set") or []
        for i in range(len(rows[0]) if rows else 0):
            col = _col_name(i)
            cells[(var.get("name"), col)] = tuple(
                _html.unescape(str(r[i])).strip() for r in rows if i < len(r))

    # The LaTeX column may also carry a relation as its TeX command while the
    # XML column carries the character: "\\geq" beside "&#x2265;" (4.3.CQ4,
    # 2026-10-09, where "at least" needs >= and the TeX column cannot hold the
    # entity). Read both as the same symbol.
    _TEX_REL = {"\\geq": "\u2265", "\\ge": "\u2265", "\\leq": "\u2264",
                "\\le": "\u2264", "\\neq": "\u2260", "\\ne": "\u2260",
                "\\approx": "\u2248"}

    def _norm(col):
        return tuple(_TEX_REL.get(c, c) for c in col)

    def _same(a, b):
        va, vb = cells.get(a), cells.get(b)
        return va is not None and vb is not None and _norm(va) == _norm(vb)

    for e in q.get("expressions") or []:
        val = e.get("value") or ""
        mml = e.get("mathml") or ""
        vs = set(re.findall(r'\\variable\[(\w+)\]\[(\w+)\]', val))
        ms = set(re.findall(r'@Variable\.(\w+)\[(\w+)\]', mml))
        if not (vs and ms) or vs == ms:
            continue
        only_v = {r for r in vs - ms if not any(_same(r, o) for o in ms - vs)}
        only_m = {r for r in ms - vs if not any(_same(r, o) for o in vs - ms)}
        if only_v or only_m:
            errors.append(
                "expressions[%s]: value and mathml reference different "
                "variable columns — the expression will render wrong or empty. "
                "value only: %s; mathml only: %s."
                % (e.get("index"),
                   sorted("%s[%s]" % r for r in only_v) or "-",
                   sorted("%s[%s]" % r for r in only_m) or "-"))


def check_answer_choice_count(q, warnings):
    """House practice: one correct answer and THREE incorrect ones.

    Added 2026-09-03 from the 5.4.CQ7 review -- "typically we provide three
    incorrect answer choices and one correct answer" -- which until now lived
    only in a reviewer's note. That is failure mode 6 in the registry header, so
    it gets a check rather than another undocumented convention.

    MEASURED before enforcing, because the reviewer's one sentence does not
    describe FR steps correctly:

        multiple choice   1 wrong:  32 | 2 wrong:  36 | 3 wrong: 571
        free response     0 wrong:  34 | 1 wrong:  12 | 2 wrong:  25 | 3 wrong: 72

    So MC is a flat requirement, while an FR step legitimately carries NO
    anticipated wrong answers -- 34 do, and demanding three of them everywhere
    would be inventing a rule the bank has never followed. The defect is an FR
    step that catches SOME wrong answers but stops short of three: it has already
    decided the misconceptions are worth catching, and 5.4.CQ7 stopped at one.

    WARNING, not error: 68 MC and 37 FR steps are below standard today, and a
    check that blocks the whole bank on day one gets switched off. Promote once
    the backlog is worked, same discipline as the 2026-08-11 additions.
    """
    for si, step in enumerate(q.get("steps") or []):
        if not isinstance(step, dict):
            continue
        ans = [a for a in (step.get("answers") or []) if isinstance(a, dict)]
        if not ans:
            continue
        wrong = sum(1 for a in ans
                    if not a.get("isCorrect") and not (a.get("credit") or 0))
        kind = (step.get("answerType") or "").lower()
        is_mc = "multiple" in kind or "choice" in kind
        is_fr = not is_mc and ("free" in kind or "response" in kind)
        # NOTE, not WARN (2026-09-25): the author ruled on 2026-09-21 that a
        # distractor must carry a real misconception and that, when none is
        # available, the option is DROPPED rather than invented, "even though
        # house practice is three". That later ruling overrules the blanket
        # three-distractor warning of 2026-09-03; the count is now advice.
        if is_mc and wrong < 3:
            NOTES.append(
                "steps[%d]: %d incorrect answer choice(s) — house practice is one "
                "correct and THREE incorrect (571 of 639 MC steps in the bank). "
                "Add one only for a REAL misconception, never invent one (author, 2026-09-21), and re-check that none "
                "lands inside the correct answer's accepted band."
                % (si, wrong))
        elif is_fr and 0 < wrong < 3:
            NOTES.append(
                "steps[%d]: %d anticipated wrong answer(s) on a free-response step "
                "— house practice is THREE. A free-response step may carry none at "
                "all (34 in the bank do), but one that catches some misconceptions "
                "should catch three (5.4.CQ7, 2026-09-03). Each needs its own EE, "
                "and the values must clear the FR Tolerance against the correct "
                "answer and each other in EVERY iteration."
                % (si, wrong))


def check_dotted_function_names(q, warnings):
    """§3: a DOTTED function name is spoken "period" in every MathML form.

    Measured against speech-rule-engine 4.1.4 in both rule sets: the split
    <mi>NORM</mi><mo>.</mo><mi>S</mi>, the merged <mi>NORM.S.DIST</mi> and
    <mtext>NORM.S.DIST</mtext> all say "period", and intent= is ignored. The
    Builder cannot fix it, so the NAME leaves the Builder as plain text with an
    aria-hidden + sr-only twin and only the ARGUMENTS stay in an expression.
    Reference implementation: Chapter 6 BEG_4e_6_3_TB5.json.

    Added 2026-09-03, after 5.3.TB7-10 / 11-12 / 13-14 / 15-16 each shipped the
    finding twice: the rule was documented in §3 with no check behind it.

    NOTE this is NOT the run-together case (poissoncdf). That one IS fixed in
    the Builder, by splitting into adjacent <mi> tokens, and is checked by
    ADJACENT_MI elsewhere.
    """
    for e in q.get("expressions") or []:
        mml = e.get("mathml") or ""
        after = DOTTED_MI.search(mml)
        if not after:
            continue
        lead = DOTTED_LEAD.search(mml)
        before = lead.group(1) if lead else "…"
        warnings.append(
            "expressions[%s]: dotted function name %s.%s — SRE speaks the "
            "<mo>.</mo> as \"period\" in every MathML form (split, merged and "
            "<mtext> were all measured), so this is announced \"%s period %s\". "
            "The Builder cannot fix it: move the NAME out as plain text with an "
            "aria-hidden + sr-only twin (\"%s dot %s\") and keep ONLY the "
            "argument list in the expression, so no per-iteration value lands in "
            "the twin (ACCESSIBILITY §3; pattern in Ch6 BEG_4e_6_3_TB5.json)."
            % (e.get("index"), before, after.group(1),
               before, after.group(1), before, after.group(1)))


def check_negative_columns_lifted(q, warnings):
    for var in q.get("variables") or []:
        rows = var.get("set") or []
        if not rows:
            continue
        name = var.get("name")
        for i in range(len(rows[0])):
            vals = [str(r[i]).strip() for r in rows if i < len(r)]
            if not vals or not all(_NUMERIC.fullmatch(v) for v in vals):
                continue
            if not all(v.startswith(("-", "−")) for v in vals):
                continue                      # mixed-sign or positive: not this rule
            ref = "\\variable[%s][%s]" % (name, _col_name(i))
            refs = [e for e in (q.get("expressions") or []) if ref in (e.get("value") or "")]
            if refs and not all(_LIFT in (e.get("mathml") or "") for e in refs):
                warnings.append(
                    "variables[%s][%s]: the column is negative in every iteration but "
                    "its sign is stored inside the number token, so MathJax reads it "
                    "\"minus 1 period 5 5\" instead of \"negative 1 point 55\". Lift "
                    "the sign: value {-\\variable[%s][ABS]}, mathml "
                    "<mo>&#x2212;</mo><mn>@Variable.%s[ABS]</mn> against an "
                    "absolute-value column (Elite, 6.4.CQ5, 2026-08-30)."
                    % (name, _col_name(i), name, name))


_NUM_E = re.compile(r'^[-−]?\d+(\.\d+)?(E\d+)?$')
_SR_DIV = re.compile(r'<div class="sr-only"[^>]*>([^<]*)</div>')


def _all_strings(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _all_strings(v, path + "." + k if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _all_strings(v, "%s[%d]" % (path, i))
    elif isinstance(o, str):
        yield path, o


def check_elite_2026_11_12(q, warnings):
    """Elite's 6.2.CQ4-CQ8 notes (2026-11-12), SKILL.md §4c-ter.

    MIXED_SIGN     a column negative in some versions only, shown as <mn>/<mtext>@Variable
                   -- read "minus 0 point 50"; use a sign column + magnitude column.
    ZSCORE_OF_Z    "z-score of/is @Expression[n]" where expression n already shows "z =".
    SR_BARE_MINUS  U+2212 before a digit in an sr-only figure description (silent in NVDA).
    MICRO_SIGN     U+00B5 anywhere (read "macro"); micrograms use Greek mu U+03BC.
    """
    exprs = [e for e in (q.get("expressions") or []) if isinstance(e, dict)]
    sets = {v.get("name"): v.get("set") or [] for v in (q.get("variables") or [])
            if isinstance(v, dict) and v.get("type") == "Set"}
    seen = set()
    for e in exprs:
        for tag, name, col in re.findall(r"<(mn|mtext)>@Variable\.(\w+)\[([A-Z]+)\]</\1>", e.get("mathml") or ""):
            rows = sets.get(name)
            if not rows or (name, col) in seen:
                continue
            i = _col_index(col)
            vals = [str(r[i]).strip() for r in rows if isinstance(r, list) and i < len(r)]
            if not vals or not all(_NUM_E.fullmatch(v) for v in vals):
                continue
            neg = [v for v in vals if v.startswith(("-", "−"))]
            if neg and len(neg) < len(vals):
                seen.add((name, col))
                warnings.append(
                    "MIXED_SIGN: %s[%s] is negative in %d of %d versions and expression %s shows it as "
                    "<%s>@Variable.%s[%s]</%s>, so a negative is read \"minus 0 point 50\". Add a magnitude "
                    "column M and a sign column S (U+2212 or empty): value {\\variable[%s][S]\\variable[%s][M]}, "
                    "mathml <mrow><mo>@Variable.%s[S]</mo><mn>@Variable.%s[M]</mn></mrow> (Elite, 6.2.CQ4, 2026-11-12)."
                    % (name, col, len(neg), len(vals), e.get("index"), tag, name, col, tag, name, name, name, name))
    zexpr = {e.get("index") for e in exprs if re.match(r"\s*z\s*=", e.get("value") or "")}
    for path, t in _all_strings(q):
        if path.startswith(("expressions", "variables")):
            continue
        for m in re.finditer(r"<var>z</var>-score (?:of |is )?@Expression\[(\d+)\]", t):
            if int(m.group(1)) in zexpr:
                warnings.append(
                    "ZSCORE_OF_Z: %s: '%s' reads 'a z-score of z = 1.40' because expression %s already shows "
                    "'z ='. Write 'which corresponds to @Expression[%s]' or use a value-only expression "
                    "(Elite, 6.2.CQ4, 2026-11-12)." % (path, m.group(0), m.group(1), m.group(1)))
                break
    reported = set()
    for path, t in _all_strings(q):
        for m in _SR_DIV.finditer(t):
            if re.search(r"−\d", m.group(1)) and "sr" not in reported:
                reported.add("sr")
                warnings.append(
                    "SR_BARE_MINUS: %s: the figure description has a bare minus sign before a number; NVDA "
                    "skips it at the default punctuation level. Write it in words: 'z = negative 1.50' "
                    "(Elite, 6.2.CQ4, 2026-11-12)." % path)
        if "µ" in t and "mu" not in reported:
            reported.add("mu")
            warnings.append(
                "MICRO_SIGN: %s: the micro sign U+00B5 is read 'macro'. Use the Greek letter mu U+03BC "
                "(μg/m³) (Elite, 6.2.CQ8, 2026-11-12)." % path)


# §Card shape (METHOD_STEPS, Elite 6.4.CQ4 2026-08-30): a Technology Instruction
# card is <ol>/<li> steps, matching the lesson's reviewed sibling -- never a
# paragraph of prose. Checked only when a tech widget is present.
TECH_CARD_OL = re.compile(r'<ol\b', re.I)


def _strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).strip()


# De-dup key set for the per-iteration checks. A variable's set[] holds the SAME
# authored cell once per iteration, so a defect in one column would otherwise be
# reported fifteen times and bury everything else in the report.
_SEEN = set()


_ORD_SUFFIX = {"st", "nd", "rd", "th"}


def ordinal_suffix_cols(data):
    """Set of @Variable.NAME[COL] refs whose every non-empty cell is st/nd/rd/th.

    The house form for an ordinal is 35<sup>th</sup>, and the sub/superscript
    check exempts it by matching a LITERAL st/nd/rd/th inside the tag. But when
    the ordinal's number iterates, the suffix must iterate with it, so the
    suffix lives in its own variable column and the markup reads
    <sup>@Variable.var[O]</sup> -- the same exempt ordinal, assembled at render
    time. The literal-only exemption reported all nine of those as HTML
    superscripts (found 2026-09-08 in 3.3.TB5,7,9 var[O] and 3.3.TB6 var[G]).

    Deliberately narrow: EVERY non-empty cell of the column must be an ordinal
    suffix, so a column that also carries exponents, units or anything else is
    still reported.
    """
    refs = set()
    for v in data.get("variables", []) or []:
        if not isinstance(v, dict):
            continue
        name = v.get("name")
        rows = [r for r in (v.get("set") or []) if isinstance(r, list)]
        if not rows:
            continue
        for ci in range(max(len(r) for r in rows)):
            cells = [r[ci].strip().lower() for r in rows
                     if ci < len(r) and isinstance(r[ci], str)]
            cells = [c for c in cells if c]
            if cells and all(c in _ORD_SUFFIX for c in cells):
                refs.add("@Variable.%s[%s]" % (name, chr(ord("A") + ci)))
    return refs


def check_house_conventions(data, errors, warnings):
    _BLOCK_EXPR = {str(e.get("index")) for e in (data.get("expressions") or [])
                   if isinstance(e, dict)
                   and re.search(r'<math\b[^>]*display="block"', e.get("mathml") or "")}
    """Hard-enforce the SME-locked conventions that kept getting missed:
    data-table format (NO fixed width, caption, summary distinct from the
    caption, right-aligned Copy Data button directly after </table> and never in
    a tutor), Expression-Builder MathML in numeric <td> cells, list markup,
    screen-reader labels on formulas, tutor restatement voice, the
    'You may also use technology' wording, and no font-style:italic.

    Accessibility rules: 3.1.CQ6 NVDA review, Aug 2026 — see
    references/ACCESSIBILITY_MARKUP_STANDARDS.md."""
    _ord_cols = ordinal_suffix_cols(data)
    for label, text in _iter_text_fields(data):
        # -- data-table blocks --------------------------------------------
        for m in DT_BLOCK.finditer(text):
            tbl = m.group(0)
            tag = tbl[:tbl.index(">") + 1]
            # A published lookup table is reference data, not question data:
            # the Expression-Builder rule below does not apply to its cells.
            # Structure/accessibility rules still do, so only that check is
            # skipped -- caption, scope and width are still enforced.
            is_reference = bool(REFERENCE_TABLE.search(tbl))
            if TABLE_WIDTH.search(tag):
                errors.append(f"{label}: data-table has a fixed width — remove "
                              f'style="width: ...;" / width="..."; tables resize '
                              f"to their content (3.1.CQ6, Aug 2026)")
            # A Copy Data table names itself with aria-labelledby pointing at a
            # title just above it (Hala, 2026-11-12): Copy Data copies the whole
            # <table>, so a <caption> is pasted as the first line and R, SPSS,
            # JMP and Minitab read it as the column names. Tested in Learn: the
            # title is not copied and the accessibility tree still names the
            # table with it. Either form names the table; one is required.
            _lb = re.search(r'aria-labelledby="([^"]+)"', tag)
            _named_by_title = bool(_lb and re.search(r'id="' + re.escape(_lb.group(1)) + r'"', text))
            # '<caption\b', not "<caption>": a caption may carry a style (centred, 2026-11-19)
            _has_cap = re.search(r'<caption\b', tbl) is not None
            if not _has_cap and not _named_by_title:
                errors.append(f"{label}: data-table missing <caption> (or, on a "
                              f"Copy Data table, a title above it linked with "
                              f"aria-labelledby)")
            # NOTE, not WARN, while the bank is converted: a WARN would raise the
            # ratchet count of every unconverted file. Promote once BEG4 is done.
            if _has_cap and "data-clipboard-source" in tag:
                NOTES.append(f"{label}: Copy Data table carries its title in a "
                                f"<caption>, which Copy Data pastes as the first "
                                f"line — put the title in a <p id=\"qbx-<source>-title\"> "
                                f"above the table and add aria-labelledby "
                                f"(tools/copydata_title_out.py; Hala, 2026-11-12)")
            cap = CAPTION_TXT.search(tbl)
            summ = SUMMARY_TXT.search(tag)
            if cap and summ and _strip_tags(cap.group(1)) == _strip_tags(summ.group(1)):
                errors.append(f"{label}: data-table summary duplicates the "
                              f"<caption> — drop the summary attribute, or give "
                              f"it context the caption does not have")
            # CORRECTED 2026-09-09: both messages used to prescribe raw
            # MathML, the exact markup check_table_cell_expressions errors on,
            # so a cell could satisfy neither. @Expression[N] satisfies both.
            _baked = label.startswith("variables[")
            _fix = ("wrap it in Expression Builder MathML "
                    "(<td><math ...><mn>value</mn></math></td>) — this cell is "
                    "baked into a variable column, so it holds the rendered form"
                    if _baked else
                    "put it through the Expression Builder and reference it: "
                    "<td>@Expression[N]</td>")
            if RAW_TD_MATH.search(tbl) and not is_reference:
                errors.append(f"{label}: a data-table <td> holds a mathematical "
                              f"expression as plain text — {_fix}")
            if RAW_TD_NUM.search(tbl) and not is_reference:
                errors.append(f"{label}: raw number in a data-table <td> — {_fix}")
        # -- Copy Data button placement -----------------------------------
        if BTN_BELOW_DIVIDER.search(text):
            errors.append(f"{label}: Copy Data button fell BELOW the divider — "
                          f"it must sit directly after </table> "
                          f'(</table><div style="text-align:right">'
                          f"<button ...>Copy Data</button></div><br />)")
        # Copy Data is only for DATA (author, 2026-10-15): a stem table that
        # carries data-clipboard-source holds raw data a student pastes into a
        # tool, and needs the button. A summary-statistics or solution-steps
        # table is a BASIC table -- no clipboard source, no button.
        if (label in ("questionStatement", "questionHeader")
                and DT_BLOCK.search(text) and "data-clipboard-source" in text
                and "Copy Data" not in text):
            errors.append(f"{label}: data-table has data-clipboard-source but no "
                          f"Copy Data button -- a DATA table needs the button "
                          f"(right-aligned <div> directly after </table>, then "
                          f"<br />). A summary-statistics table is a basic table: "
                          f'<table class="basic">, no clipboard source, no button.')
        # superseded 2026-09-09 by check_copy_data_right (per button, ERROR)
        # -- the source line belongs to the stem only ------------------------
        # It is already on screen in the statement / questionHeader. Same
        # principle as the Copy Data button, and the same exception to the
        # "tutor header repeats the statement" rule: repeat the content the
        # student works WITH, drop the apparatus. (QB editors, 2026-08-05.)
        if any(t in label for t in TUTOR_LABELS) and SOURCE_LINE.search(text):
            errors.append(f"{label}: source line repeated in a TUTOR field — "
                          f"the citation belongs to the question statement / "
                          f"questionHeader only. Remove it (and the <br /> "
                          f"before it).")
        # The BUTTON, not the words: a tech block's step names it ("Click <b>Copy Data</b> under the
        # table in the question", P2-A 2026-12-10), and that is no button.
        if any(t in label for t in TUTOR_LABELS) and (
                "data-clipboard-target" in text
                or re.search(r"<button\b[^>]*>\s*Copy Data\s*</button>", text)):
            errors.append(f"{label}: Copy Data button in a TUTOR field — the "
                          f"button belongs only to the question statement / "
                          f"questionHeader. Repeat the table, drop the button.")
        # -- §3 a single character wearing <em> instead of <var> ------------
        # ACCESSIBILITY §3: single-character variables are <var>, never <em>,
        # and there is no table exception. WARNING for now -- whether a given
        # letter is a variable or genuine emphasis still needs a human, and the
        # back catalog is not clean yet.
        for m in EM_SINGLE.finditer(text):
            key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
            if ("em", key, m.group(0)) not in _SEEN:
                _SEEN.add(("em", key, m.group(0)))
                warnings.append(f"{key}: {m.group(0)!r} — a single character in "
                                f"<em>. Single-character variables and symbols "
                                f"are <var> (ACCESSIBILITY §3/§3a). No table "
                                f"exception: this holds in <caption>, <th> and "
                                f"<td> too.")
            break
        # -- §3 a single character wearing NO tag at all --------------------
        # The <em> check above catches the WRONG tag. It does not catch NO tag,
        # which is how "z-score" shipped as plain text in 6.2.CQ2/CQ3 and was
        # caught by an SME rather than by this validator (2026-08-13). The bank
        # is split about half and half on this, which is the signature of a rule
        # that was written down but never wired up.
        #
        # Deliberately narrow: only a lone letter bound to a statistics suffix
        # (z-score, x-value, p-hat). A general "single letter in prose" check
        # would fire on every "a", "I" and "n" in ordinary English.
        # typed text in an aria-hidden command ("sample proportion (p-hat)" typed in an Excel cell) cannot carry
        # a tag; its sr-only twin says "p hat" (H, Hala 2026-12-14; A5/A7, Ch8 tech block walk, 2026-12-15)
        bare_var = re.sub(r'<math.*?</math>|<style.*?</style>|<svg.*?</svg>'
                          r'|<var>.*?</var>|="[^"]*"', ' ', _HIDDEN_CODE.sub(' ', text), flags=re.S)
        m = BARE_STAT_LETTER.search(bare_var)
        if m:
            key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
            if ("barevar", key, m.group(0)) not in _SEEN:
                _SEEN.add(("barevar", key, m.group(0)))
                warnings.append(f"{key}: {m.group(0)!r} — the letter carries no "
                                f"tag. Single-character variables are <var>: "
                                f"<var>{m.group(1)}</var>-{m.group(2)} "
                                f"(ACCESSIBILITY §3). NVDA reads a bare letter "
                                f"as a word, not a variable.")
        # -- sub/superscript typed as HTML instead of built (Elite 2026-08-13)
        # Ordinals are exempt: "35<sup>th</sup>" is the standing house form.
        sub_src = re.sub(r'<math.*?</math>|<style.*?</style>|<svg.*?</svg>',
                         ' ', text, flags=re.S)
        # A sub/sup inside an aria-hidden half WITH its sr-only twin is the
        # prescribed prose form (check_prose_mathml, 2026-09-04: "a sub/sup or
        # x-bar is an aria-hidden/sr-only twin"). That later rule wins over the
        # blanket 2026-08-13 wording; only an UNtwinned sub/sup is reported.
        sub_src = re.sub(r'<span[^>]*aria-hidden="true"[^>]*>(?:(?!</span>).)*</span>'
                         r'\s*(?=<span[^>]*class="[^"]*\bsr-only\b)', ' ',
                         sub_src, flags=re.S)
        # 2026-09-08: skip past an ordinal whose suffix comes from a
        # variable column (see ordinal_suffix_cols) and keep looking, so a
        # real HTML superscript later in the same field is still reported.
        m = None
        for _m in SUBSUP_HTML.finditer(sub_src):
            if (_m.group(1).lower() == "sup"
                    and _m.group(2).strip() in _ord_cols):
                continue
            m = _m
            break
        if m and not ORDINAL_SUP.fullmatch(m.group(0)):
            key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
            if ("subsup", key) not in _SEEN:
                _SEEN.add(("subsup", key))
                warnings.append(f"{key}: {m.group(0)[:34]!r} — a "
                                f"{'superscript' if m.group(1).lower()=='sup' else 'subscript'} "
                                f"typed as HTML. Build it in the Expression "
                                f"Builder so the MathML carries the spoken form "
                                f"(ordinals like 35<sup>th</sup> stay plain).")
        # -- HTML spacing around <div> (§11c-ii, Elite 2026-08-13) ----------
        if "<div" in text:
            # The rule is about a CENTRED PANEL sitting under a line of prose:
            # it needs air above it. Two kinds of <div> are structural and are
            # not panels -- an sr-only description (invisible, so spacing is
            # meaningless) and an inline-block figure cell.
            #
            # DO NOT exempt text-align:center generally. An earlier version did,
            # to stop a three-panel figure reporting "7 of 7" -- but that is the
            # panel shape itself, so the exemption silenced the rule and hid
            # FIVE real bare '<br /><div>' in 6.2.CQ2, in the question
            # statement, the template and the SBS header.
            #
            # The figure row was never the problem: it opens its variable cell,
            # so nothing precedes it and there is nothing to space it from.
            # Judge by POSITION -- only a div with content before it in the same
            # field needs the '<br />&nbsp;'.
            divs = 0
            # 2026-08-14: count TOP-LEVEL divs only. The rule is about the
            # spacing before a content PANEL; a <div> nested inside another one
            # is a widget's own structure -- the scrollable z-table is
            # <div class="zthl"><div class="ztwrap">...  -- and nothing should
            # precede it. Counting every div made this warning ~80% false
            # positives (744 openings in Chapter 6, of which 605 were nested),
            # which is why it sat unactioned for months: a check that cries wolf
            # trains people to skim the whole list, so the REAL findings get
            # skimmed too. Depth-aware counting leaves 108 genuine cases.
            # 2026-09-02: a <div> inside a <foreignObject> is SVG foreign
            # content -- the XHTML wrapper that carries font-size and centring
            # for a MathML figure label (see the math-in-svg note below). It is
            # not a content panel and nothing precedes it inside the graphic.
            # Without this, every figure using wrapped MathML warns once per
            # question.
            _fo = [m.span() for m in
                   re.finditer(r'<foreignObject\b.*?</foreignObject\s*>', text,
                               re.S | re.I)]
            depth = 0
            for dm in re.finditer(r'<div\b[^>]*>|</div\s*>', text, re.I):
                if any(a <= dm.start() < b for a, b in _fo):
                    continue            # inside an <svg>, not a panel
                if dm.group(0).startswith('</'):
                    depth = max(0, depth - 1)
                    continue
                tag = dm.group(0)
                at_top = (depth == 0)
                depth += 1
                if not at_top:
                    continue            # widget internals, not a panel
                if re.search(r'class="sr-only"|display:\s*inline-block', tag, re.I):
                    continue
                # The right-aligned Copy Data block is not a panel. §7 puts it
                # "directly after </table>", which is what 137 files do; only 3
                # give it a <br />&nbsp; lead. Without this exemption the rule
                # fires on correctly-authored tables, and a warning that cries
                # wolf gets the whole list skimmed.
                if re.search(r'text-align:\s*right', tag, re.I):
                    continue
                if not text[:dm.start()].strip():
                    continue            # opens the field; nothing to space from
                # attached-panel-no-spacer (Elite, 3.3.TB8): a panel drawn with
                # a border-top AGAINST the widget above it (only a <style> block
                # or whitespace between) takes no spacer.
                if re.search(r'border-top\s*:', tag, re.I) and re.search(
                        r'</div\s*>\s*(?:<style\b.*?</style>\s*)?\Z',
                        text[:dm.start()], re.S | re.I):
                    continue
                # div-after-div (Elite, 4.2.CQ3, 2026-10-06): when the content
                # before this panel is ANOTHER panel, the lead is one <br />
                # after its </div>, not <br />&nbsp;. A break after a block
                # already makes a blank line; adding the &nbsp; line makes two,
                # which Elite read as "2 spaces after the calculation".
                # Measured by rendering both forms.
                if re.search(r'</div\s*>\s*<br\s*/?>\s*\Z', text[:dm.start()], re.I):
                    continue
                # Same rule when a <style> block sits between the two panels,
                # or when the block before is a display-mode expression
                # (<math display="block">), which MathJax already sets on its
                # own line (Elite, 4.3.RD1, 2026-10-12: "double spaces after
                # the calculation and the Definitions link").
                _bb = re.search(r'(?:</div\s*>|@Expression\[(\d+)\])\s*'
                                r'(?:<style\b.*?</style>\s*)?<br\s*/?>\s*\Z',
                                text[:dm.start()], re.S | re.I)
                if _bb and (_bb.group(1) is None or _bb.group(1) in _BLOCK_EXPR):
                    continue
                divs += 1
            lead = len(DIV_LEAD_OK.findall(text))
            if lead < divs:
                key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
                if ("divlead", key) not in _SEEN:
                    _SEEN.add(("divlead", key))
                    warnings.append(f"{key}: {divs - lead} of {divs} <div> "
                                    f"opening(s) not preceded by "
                                    f"'<br />&nbsp;' — that is the spacing "
                                    f"before a panel (§11c-ii).")
            # NOTE: "two <br /> after a </div>" and "two <br /> before a <div>"
            # are already checked further down (§5b S2, 2026-08-11). Only the
            # MISSING &nbsp; lead was uncovered, so that is all this adds --
            # duplicating a finding trains people to skim the warning list.
            # RULE div-spacing, second half: a SINGLE <br /> after the close.
            # DIV_CLOSE_EXTRA was compiled on 2026-08-11 and never called, so
            # this half of a registry ERROR rule has never fired -- 31 files
            # carry the defect and every one of them reports clean.
            if DIV_CLOSE_EXTRA.search(text):
                key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
                if ("divclose", key) not in _SEEN:
                    _SEEN.add(("divclose", key))
                    n = len(DIV_CLOSE_EXTRA.findall(text))
                    warnings.append(f"{key}: {n} '</div><br /><br />' — a <div> "
                                    f"already breaks the line, so the second "
                                    f"<br /> opens a two-line gap. House form is "
                                    f"a single <br /> after the close (§11c-ii).")
            if P_BEFORE_DIV.search(text):
                key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
                if ("pdiv", key) not in _SEEN:
                    _SEEN.add(("pdiv", key))
                    warnings.append(f"{key}: the line before a <div> is wrapped "
                                    f"in <p>. Write it untagged and use "
                                    f"'<br />&nbsp;' for the spacing (Elite "
                                    f"2026-08-13).")
        # -- a single <br /> where a paragraph break belongs ----------------
        # NOT inside a tutor HEADER. The Header/Body divider IS '<br /><br />',
        # so the single break between the restatement and the scenario data is
        # structural -- doubling it would end the Header early and push the
        # data (or a graph) into the Body, which check_tutor_standard then
        # fails. Judge the Body only.
        scan = text
        if any(t in label for t in TUTOR_LABELS):
            parts = DIVIDER.split(text, 1)
            scan = parts[1] if len(parts) > 1 else ''
        # A reference standing on its own line is a DISPLAY (a table or a
        # calculation injected by variable/expression), not prose: one <br />
        # follows it (Elite, 3.2.RD1, 2026-09-25: "after the table and after the
        # calculation ... only one space is required").
        _scan = re.sub(r'<(?:table|svg|style).*?</(?:table|svg|style)>', ' ',
                       scan, flags=re.S)
        _scan = re.sub(r'(?:<br\s*/?>|&nbsp;|\A)\s*@(?:Variable\.\w+\[\w+\]|'
                       r'Expression\[\d+\])\s*<br\s*/?>', '<br /><br />', _scan)
        m = SINGLE_BR_PARA.search(_scan)
        if m:
            key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
            if ("singlebr", key) not in _SEEN:
                _SEEN.add(("singlebr", key))
                warnings.append(f"{key}: a single <br /> between two runs of "
                                f"prose ({m.group(0).strip()[:30]!r}) — two "
                                f"<br /> separate paragraphs (Elite "
                                f"2026-08-13).")
        # -- §3a a Greek symbol loose in prose ------------------------------
        # Strip what legitimately contains entities: MathML, attribute values,
        # <style>, and anything already wrapped in <var>.
        # a symbol in an aria-hidden half WITH its spoken twin is already
        # handled for the reader ("&sigma;x" / "sigma x" in a tool card)
        bare_sym = re.sub(r'<span aria-hidden="true"[^>]*>(?:(?!</span>).)*</span>'
                          r'\s*(?=<span[^>]*class="[^"]*\bsr-only\b)', ' ',
                          text, flags=re.S)
        bare_sym = re.sub(
            r'<math.*?</math>|<style.*?</style>|<var>.*?</var>|="[^"]*"',
            ' ', bare_sym, flags=re.S)
        m = GREEK_ENTITY.search(bare_sym)
        if m:
            # A variable's set[] is the SAME cell repeated once per iteration --
            # report the column once, not fifteen times.
            key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
            if ("greek", key, m.group(0)) not in _SEEN:
                _SEEN.add(("greek", key, m.group(0)))
                warnings.append(f"{key}: {m.group(0)!r} as plain text — a symbol "
                                f"is a single character too. If it carries a value "
                                f"it goes through the Expression Builder (§1a); if "
                                f"it is narrative prose, wrap it: "
                                f"<var>{m.group(0)}</var> (ACCESSIBILITY §3a).")
        # -- §3b a run-together function name a screen reader truncates ------
        for m in CODE_BLOCK.finditer(text):
            inner = _strip_tags(m.group(1) or m.group(2) or "")
            f = RUNON_FUNC.search(inner)
            if not f:
                continue
            name = f.group(0)
            # A command that carries its own spoken twin ('<code><span aria-hidden>invNorm(</span><span
            # class="sr-only">inv Norm, open parenthesis</span></code>') already says the name in pieces: the
            # twin is the house form that replaced the per-symbol aria-label (2026-08-13), so the student
            # hears it (BEG4 8.1/8.4 TI-84 cards, 2026-12-07).
            twin = " ".join(re.findall(r'class="[^"]*\bsr-only\b[^"]*"[^>]*>(.*?)</span>',
                                       m.group(0), flags=re.S)).lower()
            if twin and name.lower() in re.sub(r"[^a-z]", "", twin) and name.lower() not in twin:
                continue
            stem = re.sub(r'(cdf|pdf)\Z', '', name, flags=re.I)
            kind = name[len(stem):].upper()          # CDF / PDF
            spoken = f"{stem.title()} {kind}".strip()
            # ALREADY NAMED? The house fix is to introduce the full term in the
            # prose that precedes the literal ("the Poisson CDF function,
            # <code>poissoncdf(</code>"). Once that is there the student hears
            # the whole name, so flagging it again is a false positive -- and a
            # check that cannot be satisfied is a check people learn to ignore.
            #
            # The introduction counts for the WHOLE FIELD, not just the sentence
            # it sits in: the house rule expands the FIRST mention only, because
            # repeating the full term on every mention makes the card stutter.
            # Scoping this to a 90-char lookbehind cleared mention 1 and then
            # flagged mention 2 -- inflating the count and demanding the exact
            # stutter the rule forbids.
            lead = _strip_tags(text[:m.start()]).lower()
            if spoken.lower() in lead or f"{stem} {' '.join(kind)}".lower() in lead:
                continue
            warnings.append(f"{label}: {name!r} as literal text — a screen "
                            f"reader announces only the leading word "
                            f"({name!r} is heard as {stem.title()!r}), so the "
                            f"student cannot tell the cumulative function "
                            f"from the pdf. Name it in the prose that "
                            f"introduces it (\"the {spoken} function, "
                            f"<code>{name}(</code>\"), route the command "
                            f"through the Expression Builder, or split the name "
                            f"into adjacent tokens -- <mi>poisson</mi><mi>pdf</mi> "
                            f"speaks 'poisson pdf' in both rule sets while "
                            f"rendering identically. A per-symbol aria-label on "
                            f"the name also works and IS stored (§3b, corrected "
                            f"2026-08-12).")
            break
        # -- rounding instruction repeated in a tutor field ------------------
        # The stem already states the decimal places; a second copy in the hint
        # and a third in the solution is noise, and the copies drift apart when
        # metadata.DecimalAccuracy changes. TUTOR_HEADER_STANDARD rule 6.
        # A Step-By-Step step's own question (stepByStep[i].instruction) is
        # directions, not a tutor field: when its neighbours say "do not round"
        # and it rounds, it MUST say so (Elite, 4.4.TB6/TB7 SBS 7, 2026-10-23).
        if any(t in label for t in TUTOR_LABELS) and not re.search(
                r"stepByStep\[\d+\]\.instruction$", label):
            stem = " ".join(
                _strip_tags(str(data.get(k) or ""))
                for k in ("questionStatement", "questionHeader"))
            for st in data.get("steps", []) or []:
                if isinstance(st, dict):
                    stem += " " + _strip_tags(str(st.get("statement") or ""))
            # a sentence that describes the data ("Shares are rounded to three decimal
            # places.") is not an instruction for the answer (BEG 4e 4.2.RD1, Ch4 walk 2026-12-05)
            data_note = re.compile(r"[^.]*\b(?:are|were|is|was|have been|has been)\s+rounded\b[^.]*\.?", re.I)
            if ROUND_ANY.search(data_note.sub(" ", stem)) and ROUND_ANY.search(data_note.sub(" ", _strip_tags(text))):
                warnings.append(f"{label}: rounding instruction repeated in a "
                                f"tutor field — the question already states the "
                                f"decimal places. Drop it here; when the accuracy "
                                f"changes, the stale copy contradicts the stem "
                                f"(TUTOR_HEADER_STANDARD rule 6).")
        # -- accessibility: list markup -----------------------------------
        if BULLET_LIST.search(text):
            errors.append(f"{label}: hand-built bullet list (&bull;) — use "
                          f"<ul><li>...</li></ul> (or <ol> for ordered items)")
        # -- accessibility: spoken labels on formulas ----------------------
        if any(t in label for t in TUTOR_LABELS) or label.endswith("questionStatement"):
            bare = re.sub(r'<style.*?</style>|<math.*?</math>|<table.*?</table>', ' ',
                          text, flags=re.S)
            # 2026-09-02: an operator inside the house ACCESSIBILITY TWIN is not
            # "plain text" -- <span aria-hidden="true">&radic;</span> followed by
            # <span class="sr-only">the square root of</span> is the documented
            # fix for a symbol a reader mis-speaks (§4c). Scanning it fired on
            # 3.2.CQ1_elite, which had done exactly the right thing, and the
            # advice ("wrap it in MathML") would have UNDONE the twin. Drop the
            # pair before the scan; a bare operator in prose still fires.
            bare = re.sub(
                r'<span[^>]*aria-hidden="true"[^>]*>.*?</span>\s*'
                r'<span[^>]*class="sr-only"[^>]*>.*?</span>', ' ', bare, flags=re.S)
            # HALF-BUILT relation -- one side through the Builder, the other
            # not: "once for x = <math><mn>0</mn></math> and fill down". This
            # runs on the RAW text, NOT on `bare`: the line above strips <math>
            # before scanning, so a pattern in PROSE_MATH cannot see the built
            # half at all. Putting it there was the first attempt and it matched
            # nothing, which is the same failure this file warns about twice.
            _half = HALF_BUILT.search(text)
            if _half:
                errors.append(f"{label}: a relation with only one side through "
                              f"the Expression Builder ({_half.group(0)[:40]!r}) "
                              f"-- build the whole relation as one expression "
                              f"(\u00a71a)")
            for pat, what in PROSE_MATH:
                m = pat.search(bare)
                if m:
                    errors.append(f"{label}: {what} as plain text "
                                  f"({m.group(0)[:40]!r}) — every mathematical string "
                                  f"goes through the Expression Builder (\u00a71a). "
                                  f"Wrap it in MathML; use <mi> inside, not <var>.")
        # ONE finding per field. 3.2.CQ1 carries 294 ARIA attributes in a single
        # solution; reporting each one buried the other 26 findings and made the
        # report unreadable. Same dedup as the Greek-symbol check.
        # a data list's role="presentation" is the author's ruling (2026-10-25, matching QB's own
        # DIS 3e 4.2.Bonus1): it tells a reader the one-row table is a list, so it is not this note
        _text_aria = re.sub(r'<table class="basic"[^>]*role="presentation"', '<table class="basic"', text)
        # the scroll box round a tech block's table is a named, focusable region so a keyboard user can scroll it
        # (A2, BEG4 Ch5 tech block walk, Hala 'Yes, apply all' 2026-12-13; axe scrollable-region-focusable). It
        # announces no value, so it is not this note; without the role, aria-labelledby on a div is an axe error.
        _text_aria = re.sub(r'(<div\b[^>]*) tabindex="0" role="region"( aria-labelledby="[^"]*">)(?=\s*<table\b)', r'\1\2', _text_aria)
        _aria = ARIA_ATTR.findall(_text_aria)
        if _aria:
            m = ARIA_ATTR.search(_text_aria)
            warnings.append(
                f"{label}: {m.group(0)[:44]!r} — prefer the Expression Builder. "
                f"ARIA on a technology block did NOT make the value announce: "
                f"Elite tested 5.2.CQ9 with 24 aria-labels in place and reported "
                f"'the highlighted value is still not being announced', then asked "
                f"for the maths to go through the Expression Builder (2026-08-06). "
                f"That is the reason to avoid it — NOT that QB discards it. QB "
                f"stores role/aria-* verbatim; verified 2026-08-12 by saving an "
                f"aria-label into a solution and scraping it back intact."
                + (f" [{len(_aria)} occurrences in this field]" if len(_aria) > 1 else ""))
        n_ref = n_lit = 0
        _twins = [mm.span() for mm in CODE_TWIN.finditer(text)]
        for m in CODE_BLOCK.finditer(text):
            # carries its spoken twin (wrapper form) -- the approved shape for a
            # command with no variable in it. See CODE_TWIN above.
            if any(a <= m.start() and m.end() <= b for a, b in _twins):
                continue
            # ...or the twin sits INSIDE the monospace span, as its first child:
            # <span style="font-family:Consolas,monospace"><span aria-hidden="true">
            # sd(denver)</span><span class="sr-only">...</span></span>. The lazy
            # CODE_BLOCK match stops at the aria-hidden span's own </span>, so the
            # visible half was tested as an unlabeled formula and the approved
            # twin came back as a warning (3.2.RD1, 2026-09-29).
            _in = m.start(1) if m.group(1) is not None else m.start(2)
            _lead = len(text[_in:]) - len(text[_in:].lstrip())
            if any(a == _in + _lead for a, b in _twins):
                continue
            inner = m.group(1) or m.group(2) or ""
            # Test the PLAIN text: per-symbol wrappers (a11y.py's pattern, which
            # is APPROVED for generated cards -- 3.2.CQ1_elite) split
            # "POISSON.DIST" from its "(" and defeat SR_SYMBOLS, so an
            # ARIA-wrapped formula would otherwise look symbol-free.
            plain = _strip_tags(inner)
            # Mixed-pipeline counting keys off formula SHAPE, not symbol
            # hostility: a call or an assignment is a formula whether or not
            # its glyphs happen to be hostile.
            if FORMULA_SHAPE.search(plain):
                if EXPR_REF.search(inner):
                    n_ref += 1
                else:
                    n_lit += 1
            if not SR_SYMBOLS.search(plain):
                continue
            if EXPR_REF.search(inner):
                pass
            else:
                warnings.append(f"{label}: <code> formula with screen-reader-"
                                f"hostile symbols as literal text — put the whole "
                                f"command through the Expression Builder "
                                f"(expressions[] with both value and mathml) and "
                                f"reference it as @Expression[N] "
                                f"({_strip_tags(inner)[:40]!r})")
        if n_ref and n_lit:
            errors.append(f"{label}: MIXED PIPELINE — {n_ref} formula(s) go "
                          f"through the Expression Builder and {n_lit} are literal "
                          f"text. This is the exact defect 5.2.CQ9 was failed for "
                          f"(\u00a71a): if one string in a Technology Instructions "
                          f"card goes through the Builder, they all do.")
        # -- accessibility: SVG figures need a name -----------------------
        for m in SVG_TAG.finditer(text):
            # No-title form (author, 2026-10-14, SKILL.md §7): when the title
            # would only repeat the description, the title is dropped and
            # aria-labelledby names the figure by its sr-only description.
            _lb = re.search(r'aria-labelledby="([^"]+)"', m.group(0))
            if _lb and len(_lb.group(1).split()) == 1:
                _d = re.search(r'<div[^>]*\bid="%s"[^>]*>'
                               % re.escape(_lb.group(1).strip()), text)
                if _d and "sr-only" in _d.group(0):
                    continue
            # aria-label does NOT count: QB strips it on save (§1a), so a figure
            # named that way is unnamed for the student. Only <title> survives.
            if re.search(r'aria-label=', m.group(0)) and "<title" not in text[m.end():m.end() + 400]:
                warnings.append(f"{label}: <svg> named with aria-label but no "
                                f"<title>. QB stores the aria-label (corrected "
                                f"2026-08-12 — it is not discarded), so the figure "
                                f"is named; prefer adding a <title> as well, since "
                                f"it survives export and is read by tools that "
                                f"ignore ARIA on inline SVG.")
            if "<title" not in text[m.end():m.end() + 400]:
                warnings.append(f"{label}: <svg> with no aria-label/<title> — an "
                                f"unnamed graphic. Describe what it shows and the "
                                f"values marked on it (no answer giveaways).")

        # -- MathML inside an <svg> renders as NOTHING (Elite, 6.2.CQ3) -----
        # SVG is its own namespace. A <math> element dropped into an <svg>
        # <text> is foreign content and needs a <foreignObject> wrapper; without
        # one the browser draws nothing at all. The source looks perfect and the
        # screen shows a hole.
        #
        # This is the single defect behind THREE of the reviewer's 6.2.CQ3
        # items: "the mean label displays 'mean (z = )'" (the number vanished),
        # "the axis should be labelled on both sides" (the positive labels were
        # MathML and disappeared, the negative ones were plain text and stayed),
        # and "numbers on the graph should go through the Expression Builder".
        # Inside a figure, a label is PLAIN TEXT in a <text> element.
        # 2026-09-02: judge each <math> INDIVIDUALLY, not the whole <svg>.
        # The old test exempted an entire figure as soon as any <foreignObject>
        # appeared anywhere in it, so one wrapped label let every bare one
        # through -- and a bare <math> still draws nothing. Verified live in QB
        # on 2026-09-02: bare <math> in a <text> renders blank, while
        # <foreignObject> -> XHTML <div> -> <math> renders correctly.
        for sm in re.finditer(r'<svg\b.*?</svg>', text, re.S | re.I):
            bare = re.sub(r'<foreignObject\b.*?</foreignObject\s*>', '',
                          sm.group(0), flags=re.S | re.I)
            n = len(re.findall(r'<math\b', bare, re.I))
            if n:
                key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
                if ("mathinsvg", key) not in _SEEN:
                    _SEEN.add(("mathinsvg", key))
                    errors.append(
                        f"{key}: {n} <math> element(s) inside an <svg> with no "
                        f"<foreignObject> — MathML does not render in the SVG "
                        f"namespace, so each one draws NOTHING. This is what "
                        f'shipped as "mean (z = )" in 6.2.CQ3. Wrap each one: '
                        f"<foreignObject> -> <div> -> <math>.")

        # -- <title>/<desc> are PLAIN TEXT (Elite, 6.2.CQ3) ----------------
        # The accessible name is computed from text content, so markup here is
        # at best inert and at worst swallows the value. Write "z equals 1.30",
        # not a <math> block and not an @Expression reference.
        # 2026-08-14: ERROR, not a warning, and the sr-only DESCRIPTION counts
        # too -- it was never checked at all. Both carry the accessible name;
        # markup in either is inert at best and swallows the value at worst,
        # which is the 'mean (z = )' defect. This was a warning while the same
        # finding kept coming back from review, and an auto-fixer nearly wrote
        # <var> into every description in 6.2.CQ3-CQ6 with nothing to stop it.
        ACCESSIBLE_TEXT = (
            (r'<title\b[^>]*>(.*?)</title>', '<title>'),
            (r'<div[^>]*class="sr-only"[^>]*>(.*?)</div>', 'sr-only description'),
            # NOT the visually-hidden announcement span: that is ordinary HTML
            # sitting OUTSIDE the <svg>, where MathML renders and is read
            # correctly. The rule's basis is that MathML inside an <svg> is
            # foreign content and draws nothing -- it does not reach into HTML.
            # Checking it flagged 234 correct spans across 24 files.
        )
        for pat, what in ACCESSIBLE_TEXT:
            for tm in re.finditer(pat, text, re.S | re.I):
                if re.search(r'<math\b|<var\b|@Expression', tm.group(1), re.I):
                    key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
                    if ("titlemath", key, what) not in _SEEN:
                        _SEEN.add(("titlemath", key, what))
                        errors.append(
                            f"{key}: {what} contains math markup — accessible "
                            f"text is PLAIN TEXT; use words or simple notation. "
                            f"<var>/<math>/@Expression there is inert and a "
                            f"sanitiser can take the value with it.")
        # -- tutor restatement voice --------------------------------------
        low = text.lower()
        for phrase in BANNED_RESTATEMENTS:
            if phrase in low:
                errors.append(f"{label}: generic tutor restatement "
                              f"({phrase!r}) — restate the ACTUAL question, e.g. "
                              f'"You were asked to determine the <quantity> for '
                              f'the following <information>."')
        # -- GEE header ends with <br />&nbsp; ----------------------------
        if label.endswith(".explainError") and DIVIDER.search(text):
            header = tutor_header(text)
            if not re.search(r'<br\s*/?>\s*&nbsp;\s*$', header):
                warnings.append(f"{label}: GEE header should end with "
                                f"<br />&nbsp; before the divider (invisible "
                                f"blank line — house formatting)")
        # -- and ONLY the GEE header takes it -----------------------------
        # The inverse of the rule above. 5.3.TB7-10/11-12/13-14/15-16 all had it
        # added to the Hint and Solution headers too, which the SME flagged on
        # 2026-08-14 as newly occurring. Checking one direction let that through.
        elif label.endswith((".hint", ".solution")) and DIVIDER.search(text):
            header = tutor_header(text)
            if re.search(r'<br\s*/?>\s*&nbsp;\s*$', header):
                warnings.append(f"{label}: only the GEE header takes the "
                                f"trailing <br />&nbsp; — remove it here "
                                f"(TUTOR_HEADER_STANDARD.md §3)")
        # -- technology sentence wording ----------------------------------
        if "You can also use" in text:
            errors.append(f'{label}: use "You may also use technology…" — '
                          f'never "You can also use"')
        # -- no italic styling (widget markers etc.) ----------------------
        if "font-style:italic" in text:
            errors.append(f"{label}: font-style:italic is banned (widget "
                          f"markers and cards are upright)")
        # -- the technology sentence: LINKED in the hint, PLAIN in the solution
        # (QB editors, 2026-08-04). The solution's widget already holds the
        # instructions, so a link there sends the student away from them.
        # The point is that the student is TOLD technology is an option before
        # the widget — not that this exact sentence appears. When the lead-in
        # already says it ("Find it using a table or technology:"), adding the
        # sentence puts "technology" in two consecutive sentences, which is the
        # duplication Elite removed from 6.3.CQ5's hint on 2026-08-21. Firing
        # here sent the author to re-introduce it in seven 6.3 questions before
        # it was caught. So: only warn when nothing nearby offers technology.
        if ".mp-" in text and "You may also use" not in text:
            # Drop the widget's own CSS first — it sits between the lead-in
            # prose and the widget and is long enough to push the prose out of
            # any fixed-size window.
            _lead = re.sub(r"<style[^>]*>.*?</style>", " ",
                           text[:text.find(".mp-")], flags=re.S)
            if "technolog" not in _strip_tags(_lead)[-400:].lower():
                warnings.append(f"{label}: 9-tool widget present and nothing "
                                f"above it offers technology — the student is "
                                f"not told the widget is an option. Either the "
                                f"lead-in mentions technology or add 'You may "
                                f"also use technology.' (not both).")
        if label.endswith(".solution") and "technology-table.html" in text:
            errors.append(f"{label}: the Solution's technology sentence is "
                          f"PLAIN TEXT — the link belongs in the hint only")
        if label.endswith(".hint") and "technology-table.html" in text and \
                'target="_blank"' not in text and "target='_blank'" not in text:
            errors.append(f"{label}: the technology link must open in a new tab "
                          f'(target="_blank" rel="noopener")')
        # -- §5b expression spacing: solutions must breathe -----------------
        # S0/S1/S2 -- a centred expression jammed against its neighbours.
        # Platform markup is exempt (§4b "never style qml_*"): a qml_graph <p>
        # self-centres and must not sit inside a styling div at all, so a
        # spacing rule has no business reaching into one.
        for m in (() if QML_MARKUP.search(text) else EXPR_DIV.finditer(text)):
            before, after = text[:m.start()], text[m.end():]
            # S0 -- in FRONT of the opening <div>: <br />&nbsp;, not <br /><br />.
            if before.strip():
                if DOUBLE_BEHIND.search(before):
                    warnings.append(f"{label}: two <br /> before a <div> — the "
                                    f"house form is <br />&nbsp; in front of the "
                                    f"opening tag; a <div> already breaks the "
                                    f"line, so the second <br /> opens a "
                                    f"two-line gap (§5b S0, 2026-08-11)")
                elif not NBSP_BEHIND.search(before) and not BREAK_BEHIND.search(before):
                    warnings.append(f"{label}: text runs straight into the centred "
                                    f"expression below it — put a <br />&nbsp; "
                                    f"before the <div> (§5b S0)")
            # S1 is tested FIRST: a stacked centred div opens with "<div", which
            # SINGLE_AHEAD would otherwise accept as an existing block break —
            # swallowing the very case this rule exists to catch. The fix is no
            # longer "add a break": if the two lines are one calculation they
            # belong in a single \eqalign{} expression (§5c).
            # ...but ONLY when the next centred div is another CALCULATION.
            # A centred expression followed by a centred FIGURE is the normal
            # "state it, then show it" shape -- 6.2.CQ2 has
            #   <div …>@Expression[15]</div><div …>@Variable.var[R]</div>
            # which is a probability statement and then its bell curve. Merging
            # those into one \eqalign is nonsense, and the writer would have to
            # break the figure to satisfy the check.
            nxt = after.lstrip()[:400]
            next_is_calc = bool(re.match(r'<div[^>]*text-align:\s*center[^>]*>\s*'
                                         r'@Expression\[', nxt, re.I))
            if next_is_calc and (EXPR_DIV.match(after) or EXPR_DIV.match(nxt or "")):
                warnings.append(f"{label}: two centred expression <div>s stacked "
                                f"back-to-back — if they are one continuous "
                                f"calculation, make them ONE expression with "
                                f"\\eqalign{{line 1\\\\line 2}} rather than "
                                f"spacing them apart (§5c, 2026-08-11)")
            # S2 -- BEHIND the closing </div>: exactly one <br />. A centred
            # expression that ENDS the tutor Header is followed by the divider,
            # not by spacing: leave it entirely alone.
            elif after.strip() and not DIVIDER_AHEAD.match(after):
                if DOUBLE_AHEAD.match(after):
                    warnings.append(f"{label}: two <br /> after a </div> — use a "
                                    f"single <br /> behind the closing tag "
                                    f"(§5b S2, 2026-08-11)")
                elif not SINGLE_AHEAD.match(after) and not BREAK_AHEAD.match(after):
                    warnings.append(f"{label}: centred expression jammed against "
                                    f"the text after it — put a single <br /> "
                                    f"after the </div> (§5b S2)")
        # S3 -- a BLANK line (two breaks) before the technology sentence, in
        # the Solution (plain form) and the Hint (linked form) alike.
        t = TECH_SENTENCE.search(text)
        if t and t.start() > 0:
            run = re.search(r'(?:\s*<br\s*/?>)*\s*\Z', text[:t.start()]).group(0)
            if len(re.findall(r'<br\s*/?>', run)) < 2:
                warnings.append(f"{label}: no blank line before the "
                                f"'You may also use technology' sentence — "
                                f"replace the trailing break run with "
                                f"<br /><br /> (§5b S3)")
        # -- §4b platform markup stays untouched ----------------------------
        # A qml_graph <p> already carries qml_align_center_vertical_horizontal
        # and self-centres. Wrapping it in a styling div is styling a qml_*
        # element, and 6.2.CQ1_elite -- the only native QGraph in BEG4 --
        # rendered with its tags stripped while wrapped that way.
        if QML_MARKUP.search(text):
            warnings.append(
                f"{label}: contains native QGraph markup (qml_/<graph>). The "
                f"Collector does not round-trip graphs yet, so this file is a "
                f"LOSSY record of the live question — do not edit it to satisfy "
                f"house rules and do not load it back into QB. Fix in QB and "
                f"re-scrape once the Collector supports graphing.")

        # -- §7 bell-curve conventions --------------------------------------
        # The 2026-08-05 check here told authors to REMOVE the italic x at the
        # axis end. SME reversed that on 2026-08-17 (SKILL §7: every bell curve
        # names its axis), so the old warning contradicted the rule and is gone.
        # Its replacement reports the opposite defect -- a curve naming nothing
        # (Elite, 3.2.CQ8, 2026-09-25: "No horizontal label for the SVG").
        for m in re.finditer(r"<svg\b.*?</svg>", text, re.S):
            if bell_curve_unlabelled(m.group(0)):
                NOTES.append(f"{label}: bell curve with no axis label — name the "
                             f"axis: italic x or z at the right end of the axis "
                             f"(class qbx-axislabel); a worded title below the "
                             f"tick row stays but does not replace it (§7; "
                             f"Hala, 2026-10-01)")
                break
        if QMARK_TICK.search(text):
            warnings.append(f"{label}: an unknown cutoff is marked with '?' — "
                            f"use an italic x instead (§7)")
        # §4b: an svg is named by aria-labelledby -> <title id> + sr-only div.
        # Check the reference resolves (a dangling id is an unnamed figure, and
        # is silent rather than visibly broken) and that the description reads
        # cleanly.
        for m in re.finditer(r"<svg\b[^>]*>", text):
            tag = m.group(0)
            lb = re.search(r'aria-labelledby="([^"]+)"', tag)
            if not lb:
                if 'role="img"' in tag or "<svg" in tag:
                    warnings.append(f"{label}: an <svg> with no "
                                    f"aria-labelledby — an unnamed graphic. "
                                    f"Use role=\"img\" + aria-labelledby, a "
                                    f"<title id>, <g aria-hidden>, and a "
                                    f"trailing sr-only div (§4b)")
                    break
                continue
            ids = lb.group(1).split()
            # CURRENT shape (SKILL.md §7, revised 2026-08-18): one -name id in
            # aria-labelledby resolving to the <title>, plus aria-describedby
            # pointing at the sr-only description div. The two-id labelledby
            # form below is the RETIRED shape, still accepted for the back
            # catalogue.
            db = re.search(r'aria-describedby="([^"]+)"', tag)
            if len(ids) == 1 and db:
                tid, did = ids[0], db.group(1).split()[0]
                if f'<title id="{tid}"' not in text:
                    warnings.append(f"{label}: svg aria-labelledby points at "
                                    f"{tid!r} with no matching <title> — the "
                                    f"description names it, but a <title> is "
                                    f"the house form (§4b)")
                    break
                dsc = re.search(r'<div[^>]*\bid="%s"[^>]*>(.*?)</div>'
                                % re.escape(did), text, re.S)
                if not dsc or 'sr-only' not in (re.search(
                        r'<div[^>]*\bid="%s"[^>]*>' % re.escape(did), text)
                        .group(0)):
                    errors.append(f"{label}: svg aria-describedby points at "
                                  f"{did!r} but no sr-only div with that id "
                                  f"follows the </svg> (§4b)")
                break
            did, tid = (ids + ids)[:2]
            if len(ids) == 1 and not db and re.search(
                    r'<div[^>]*\bid="%s"[^>]*>' % re.escape(did), text) and \
                    'sr-only' in re.search(r'<div[^>]*\bid="%s"[^>]*>'
                                           % re.escape(did), text).group(0):
                # No-title form (author, 2026-10-14, SKILL.md §7): the title
                # repeated the description, so it was dropped and
                # aria-labelledby names the figure by its description.
                break
            if f'<title id="{tid}"' not in text:
                # DEMOTED to a warning 2026-08-19 (author): a figure whose
                # aria-labelledby lists two ids but ships only the description
                # is still named -- the description carries the name. Firing as
                # a hard ERROR made 95 VLM files unblockable for something that
                # is not a requirement, and a gate that fails on non-rules is
                # the reason people stop reading it.
                warnings.append(f"{label}: svg aria-labelledby points at "
                                f"{tid!r} with no matching <title> — the "
                                f"description names it, but a <title> is the "
                                f"house form (§4b)")
                break
            # [^>]* since 2026-11-19: a description may carry its own style
            # (white-space:normal when it sits in a no-wrap row, 6.2.CQ2)
            dsc = re.search(r'<div class="sr-only" id="%s"[^>]*>(.*?)</div>'
                            % re.escape(did), text, re.S)
            if not dsc:
                errors.append(f"{label}: svg aria-labelledby points at "
                              f"{did!r} but no sr-only div with that id "
                              f"follows the </svg> (§4b)")
                break
            if re.search(r"&\w+;|&#\d+;", dsc.group(1)):
                warnings.append(f"{label}: HTML entity inside an svg "
                                f"description — use plain punctuation, "
                                f"entities read unpredictably (§7)")
                break


def check_cross_field(data, errors, warnings):
    """Rules that no single field can answer on its own.

    `check_house_conventions()` walks one field at a time, which is right for
    almost everything but cannot express two rules:

    * The technology sentence is SPLIT ACROSS FIELDS -- linked in the hint,
      plain in the solution. The per-field checks there catch a link in the
      wrong place; only a whole-question pass can notice the link is missing
      from the hint ENTIRELY, which reads as compliant field by field.
    * The §4a highlight announcement legitimately lives in a DIFFERENT field
      from the highlight it describes (the highlight rides in a variable column,
      the announcement lands wherever that column is injected), so a
      whole-question text search is the only honest test.
    """
    fields = list(_iter_text_fields(data))
    if not fields:
        return

    # -- technology link present in SOME hint ------------------------------
    # Only when the question has some hint at all: a step has either a hint
    # or a Step-By-Step (author, 2026-10-24), so a question whose tech-block
    # steps all use a Step-By-Step correctly has no hint to carry the link.
    _has_hint = any(label.endswith("hint") and _strip_tags(t).strip()
                    for label, t in fields)
    if _has_hint and any(TECH_WIDGET.search(t) for _, t in fields):
        if not any(label.endswith("hint") and "technology-table.html" in t
                   for label, t in fields):
            warnings.append(
                "Technology Instructions widget present but no hint links the "
                'word "technology" — the LINK belongs in the hint, which is '
                "where the student is sent to learn the tool (the Solution gets "
                "the sentence as plain text)")
        # The per-field rule errors on a link in a .solution; the same reasoning
        # applies to every other tutor field and to the stem.
        for label, t in fields:
            if (not label.endswith("hint") and not label.endswith(".solution")
                    and not label.startswith("variables[")
                    and "technology-table.html" in t):
                errors.append(
                    f"{label}: technology link outside a hint — the instructions "
                    f"are already in the widget, so a link here sends the "
                    f"student away from them. Plain text outside the hint.")

    # -- a unit belongs INSIDE the expression (EXPRESSION_BUILDER_RULE) -----
    for label, text in _iter_text_fields(data):
        m = re.search(r'@(?:Variable\.\w+\[\w+\]|Expression\[\d+\])\s*(%|&#37;)', text)
        if m:
            errors.append(f"{label}: a reference followed by a bare percent "
                          f"({m.group(0)[:32]!r}) — the unit goes INSIDE the "
                          f"expression: value \"\\variable[VAR][C]\\percent\" with "
                          f"mathml <mtext>@Variable.VAR[C]</mtext><mo>%</mo>. "
                          f"\\percent, never \\%.")
            break
    # ERROR, not a warning, since 2026-09-20. This shipped 39 times across five
    # chapters while the check sat here reporting a warning nobody reads -- the
    # author found it on the rendered screen. A warning that never blocks is a
    # log line, not a rule; that is written down in this very skill.
    for e in data.get("expressions") or []:
        if re.search(r'(?<!\\percent)\\%', str(e.get("value") or "")):
            errors.append(f"expressions[{e.get('index')}]: \\% is the LaTeX escape; "
                          f"the Hawkes unit macro is \\percent (QB editors, 2026-08-05)")

    # -- RULE html-in-expression (added 2026-09-04) ------------------------
    # The aria-hidden/sr-only twin is an HTML pattern. Inside an expression it
    # does not merely fail to help: `<`, `>` and `"` break the LaTeX parse, so
    # the formula renders as a red "Math input error", and where it does parse
    # the sr-only half has no CSS to hide it and prints on top of the visible
    # text. Found on 3.3.TB6 / TB8 / TB5,7,9, where every Excel cell range had
    # been given a twin inside \text{}. ERROR, not a warning: it is a hard
    # render failure that the other expression checks all passed.
    for e in data.get("expressions") or []:
        for fld in ("value", "mathml"):
            s = str(e.get(fld) or "")
            m = re.search(r'<span[^>]*(?:aria-hidden|sr-only)[^>]*>', s)
            if m:
                errors.append(
                    f"expressions[{e.get('index')}].{fld}: HTML markup inside an "
                    f"expression — {m.group(0)}. The aria-hidden/sr-only twin is "
                    f"an HTML pattern for prose; in LaTeX the angle brackets and "
                    f"quotes break the parse ('Math input error') and the sr-only "
                    f"half renders on top of the visible text. Put the bare string "
                    f"in \\text{{...}} and let the Builder generate the speech "
                    f"(3.3.TB6/TB8/TB5,7,9, 2026-09-04)")
                break

    # -- RULE negative-braces (added 2026-08-19) ---------------------------
    # A negative number is ONE braced token, {-1.45}, so it is grouped and read
    # as "negative" rather than a stray minus. A ref into a column that holds
    # negatives must be braced too. Documented since the Elite review of
    # 2026-08-19 and previously unchecked, which is how 89 expressions shipped
    # unbraced across four chapters.
    # NOTE: a bare '-' after ']' or a digit is BINARY subtraction
    # (\dfrac{x-26.2}{13.2}) and is deliberately not flagged.
    negcols = set()
    for v in data.get("variables") or []:
        for row in v.get("set") or []:
            for i, c in enumerate(row):
                if isinstance(c, str) and i < 26 and \
                        re.fullmatch(r'[-−]\d+(\.\d+)?', c.strip()):
                    negcols.add((str(v.get("name")), chr(65 + i)))
    for e in data.get("expressions") or []:
        val = str(e.get("value") or "")
        for nm, col in negcols:
            ref = "\\variable[%s][%s]" % (nm, col)
            for m in re.finditer(re.escape(ref), val):
                pre, post = val[:m.start()].rstrip(), val[m.end():].lstrip()
                if not (pre.endswith("{") and post.startswith("}")):
                    warnings.append(
                        f"expressions[{e.get('index')}]: {ref} points at a column "
                        f"holding negative values but is not braced — a negative "
                        f"number is one token, {{-1.45}}")
                    break

    # units-form (2026-08-19): see check_units_form

    # -- every @Variable reference resolves to a real column ---------------
    for v in data.get("variables") or []:
        ncols = len(v["set"][0]) if v.get("set") else 0
        for m in re.finditer(r'@Variable\.%s\[([A-Z]+)\]' % re.escape(str(v.get("name"))),
                             json.dumps(data)):
            col = m.group(1)
            n = 0
            for ch in col:
                n = n * 26 + (ord(ch) - 64)
            if n > ncols:
                errors.append(f"@Variable.{v.get('name')}[{col}] does not resolve — "
                              f"the variable has only {ncols} column(s)")
                break

    # -- reference integrity: what QB rejects on save ----------------------
    blob = json.dumps(data)
    for m in BAD_REF.finditer(blob):
        errors.append(f"markup inside a reference near {blob[m.start():m.start()+60]!r} — "
                      f"QB rejects this: 'is not a valid expression reference'. A "
                      f"numeral-wrapping pass that does not exclude @Expression[N] "
                      f"causes it.")
        break
    # -- a hard-coded value that should track the iteration -----------------
    # Both real correctness bugs found in the 2026-08-25 Chapter 6 sweep were
    # this shape: a literal in answer text or an EE that matches SOME iterations
    # of a varying column and contradicts the rest.
    #
    #   6.3.CQ6  "the recommended 7-9 hours"  vs a range that runs 6.9-9, 6.8-8.9,
    #            7-9.1  -> wrong in 6 of 10
    #   6.3.CQ7  "(2 hours 55 minutes)"       vs a cutoff of 172-180 minutes
    #            -> wrong in 6 of 10, in the stem
    #
    # Deliberately narrow, because a loose version fires on every "1" and "2" in
    # prose: the literal must (a) appear in student-facing copy, (b) equal a value
    # that a variable column actually takes, and (c) NOT equal it in every
    # iteration. A column that never varies is a constant and is fine hard-coded.
    _vars = data.get("variables") or []
    for _v in _vars:
        _name, _set = _v.get("name"), _v.get("set") or []
        if not _name or len(_set) < 2:
            continue
        for _ci in range(len(_set[0])):
            _col = [str(r[_ci]) for r in _set if _ci < len(r)]
            if len(set(_col)) < 2:
                continue                      # constant column: fine as a literal
            if not all(re.fullmatch(r'-?\d+(?:\.\d+)?', c) for c in _col):
                continue                      # only numeric columns
            for _lbl, _txt in _iter_text_fields(data):
                if _lbl.startswith("variables"):
                    continue
                if not (_lbl.endswith((".text", ".EE")) or "questionStatement" in _lbl
                        or "questionHeader" in _lbl):
                    continue
                # The SOURCE LINE is a citation, not scenario data: §11a puts
                # it in <small><em>Sources: ...</em></small> and §8 says it is
                # the same for every iteration, so its years and table numbers
                # are FIXED by definition and must not track a column. The
                # header-completeness scan above already strips it for exactly
                # this reason; not stripping it here made 3.3.RD1's citation
                # ("Classes of 2022, 2023, 2024") collide with var[O], the
                # iterated report year -- 2 warnings, both on a literal the
                # student must see unchanged (2026-09-08).
                _txt_nc = re.sub(r'(?is)<small>.*?</small>|<em>\s*Sources?:.*?</em>',
                                 ' ', _txt)
                _bare = re.sub(r'<[^>]+>|@Expression\[\d+\]|@Variable\.\w+\[\w+\]',
                               ' ', _txt_nc)
                # "Part 1", "Step 2" — a part reference, never scenario data.
                # 6.1.RD1_sat's "Based on your answer in Part 1" matched a
                # varying column in 6 of 8 iterations purely by coincidence.
                _bare = re.sub(r'(?i)\b(?:part|step|question|version)\s+\d+', ' ',
                               _bare)
                for _lit in set(re.findall(r'(?<![\w.])\d+(?:\.\d+)?(?![\w.])', _bare)):
                    _match = sum(1 for c in _col if c == _lit)
                    # THRESHOLD, tuned 2026-08-25 against the whole bank. A literal
                    # equal to ONE iteration out of 50 is a coincidence, not a
                    # defect -- 3.1.CQ1b ('39' in 1 of 50) and 11.5.CQ5 ('2' in 1
                    # of 8) were the noise this removes. The two real bugs both
                    # matched a clear majority (6 of 10), which is the signature
                    # of a literal typed from one iteration and never generalised.
                    # Require at least 2 hits AND at least a third of the set.
                    if _match >= 2 and _match * 3 >= len(_col) and _match < len(_col):
                        warnings.append(
                            f"{_lbl}: the literal {_lit!r} matches "
                            f"@Variable.{_name}[{_col_letter(_ci)}] in "
                            f"{_match} of {len(_col)} iterations but not the rest "
                            f"— a hard-coded value that should track the column. "
                            f"Reference the expression instead.")
                        break

    # A reference split in half by an injected break (see SPLIT_REF). The student
    # is shown a literal "@Variable." and no value substitutes.
    _split = SPLIT_REF.findall(blob)
    if _split:
        m = SPLIT_REF.search(blob)
        errors.append(
            f"{len(_split)} variable/expression reference(s) SPLIT by injected "
            f"markup, e.g. {blob[max(0, m.start() - 30):m.end()]!r} — the "
            f"student sees a literal '@Variable.' and the value never "
            f"substitutes. Remove the injected break; do not re-run the spacing "
            f"pass that created it (§5b).")
    # A truncated tag left in the prose by a pass that ate what it matched.
    # NOTE: this runs over the RAW field strings, NOT json.dumps(data) — in the
    # dumped blob every quote is escaped ('...MathML\\">'), so a pattern written
    # with a literal '"' matches nothing and reports clean forever (§8b). That
    # mistake was made and caught while adding this check on 2026-08-25.
    for _lbl, _txt in _iter_text_fields(data):
        _m = TAG_FRAGMENT.search(_txt)
        if _m:
            errors.append(
                f"{_lbl}: truncated tag fragment "
                f"{_txt[max(0, _m.start() - 45):_m.end() + 20]!r} — a pass "
                f"consumed part of the tag it matched. Check what text was "
                f"swallowed IN FRONT of it against the last intact backup; the "
                f"browser eats the rest of the line, so the student loses a "
                f"sentence (§5b).")
            break
    # indices are int in most files and str in a few -- compare as ints
    have = {int(e["index"]) for e in (data.get("expressions") or [])
            if str(e.get("index", "")).lstrip("-").isdigit()}
    for n in sorted({int(x) for x in DANGLING.findall(blob)} - have):
        errors.append(f"@Expression[{n}] does not resolve — no expressions[] entry "
                      f"with that index")

    # -- \left( \right) around tall content -------------------------------
    for e in data.get("expressions") or []:
        v = str(e.get("value") or "")
        if not v:
            continue
        bare = re.sub(r'\\left\s*[\(\[\{]|\\right\s*[\)\]\}]', '', v)
        if ("(" in bare or ")" in bare):
            if TALL_CONTENT.search(v):
                warnings.append(f"expressions[{e.get('index')}]: bare parentheses "
                                f"around tall content — use \\left( \\right) so "
                                f"they size to it ({v[:44]!r})")
            else:
                warnings.append(f"expressions[{e.get('index')}]: bare parentheses "
                                f"in an expression value — house form is "
                                f"\\left( \\right) throughout, so the pair still "
                                f"sizes correctly if the contents grow later "
                                f"({v[:44]!r})")

    # -- GEE header: ONE <br /> before the &nbsp;, never two ----------------
    # (Elite, 2.1 review 2026-09-10 -- flagged with identical wording on
    # 2.1.TB27, 2.1.TB30 and all three steps of 2.1.RD3: "we usually use only
    # one <br/> and one &nbsp; at the end of the information in the general
    # error explanation tutor header section".)
    #
    # NOT the same rule as the closing statement, which is a NOTE. This one is
    # regex-clean and swept lesson-wide: the &nbsp; is present and correct, so
    # the header LOOKS right; it is the break in front of it that is doubled.
    # A Chapter 2 sweep on 2026-09-10 found it in five files.
    for label, text in _iter_text_fields(data):
        if "explainError" not in label:
            continue
        m = GEE_DOUBLE_BREAK.search(text)
        if m:
            warnings.append(f"{label}: gee-header-double-break — "
                            f"{m.group(0)!r} before the divider. The GEE header "
                            f"takes ONE <br /> and one &nbsp;, not two breaks "
                            f"(Elite 2.1 review 2026-09-10)")

    # -- GEE list markup and punctuation (Elite 2026-08-13) -----------------
    # A GEE's points are an <ol>, each <li> closing with a semicolon except the
    # last, which closes with a period. Points strung together with <br /> are
    # a pseudo-list -- the same defect as &bull;, one level subtler.
    for label, text in _iter_text_fields(data):
        if "explainError" not in label:
            continue
        body = text.split("<br />\n<br />\n", 1)[-1]
        if "<ol" not in body.lower() and GEE_BR_LIST.search(body):
            warnings.append(f"{label}: points separated by <br /> — a GEE's "
                            f"list is <ol><li>…</li></ol> (Elite 2026-08-13)")
            break
        items = re.findall(r'<li\b[^>]*>(.*?)</li>', body, re.S | re.I)
        if len(items) < 2:
            continue
        bad = []
        for i, it in enumerate(items):
            # NB: str.rstrip takes a CHARACTER SET, not a suffix -- rstrip("&nbsp;")
            # eats a trailing ';' and made a correct list look wrong. Strip the
            # entity explicitly.
            t = _strip_tags(it).strip()
            while t.endswith("&nbsp;"):
                t = t[:-6].strip()
            t = t.strip()
            if not t:
                continue
            last = i == len(items) - 1
            if last and not t.endswith("."):
                bad.append(f"last item ends {t[-1]!r}, expected '.'")
            elif not last and not t.endswith(";"):
                bad.append(f"item {i+1} ends {t[-1]!r}, expected ';'")
        if bad:
            warnings.append(f"{label}: GEE list punctuation — {bad[0]}. Each "
                            f"point ends with a semicolon except the last, "
                            f"which ends with a period (Elite 2026-08-13)")
            break

    # -- the Solution restating an answer it has already given --------------
    # "Therefore, the correct answer is X" after a sentence that already gave X
    # in context. (Elite 2026-08-13 cut exactly this from 6.2.CQ2; the 6.4.RD5
    # reviewer asked for it on 2026-09-01.) DOWNGRADED to a NOTE 2026-09-01 --
    # see the NOTES comment above: this is an editorial judgment call, not a
    # defect, so it reports and the author decides.
    for label, text in _iter_text_fields(data):
        if not label.endswith("solution"):
            continue
        plain = _strip_tags(text)
        m = ANSWER_RESTATED.search(plain)
        if not m:
            continue
        tail = plain[m.start():][:160]
        before = plain[:m.start()].rstrip()
        # Only flag when the preceding sentence already stated a result -- a
        # solution whose ONLY conclusion is this sentence is fine.
        # \b guards added 2026-08-20: the bare alternation matched "are" inside
        # "barely"/"compare" and reported clean prose as a restated conclusion.
        if re.search(r'(?:\b(?:is|are|equals)\b|=)\s*[^.]{0,60}[.]\s*$', before[-120:]):
            NOTES.append(f"{label}: {tail[:52]!r} — the sentence before this "
                         f"already states the result, so the closer may read "
                         f"as a repeat. Keep it if the Solution needs a clear "
                         f"ending; otherwise connect the value back to the "
                         f"question. Author's call — advisory, not enforced "
                         f"(Elite 2026-08-13 vs 6.4.RD5 review 2026-09-01)")
        break

    # -- maths typed into a prefix/suffix box (Elite 2026-08-13) ------------
    # A prefix renders verbatim, so an equation typed there never reaches
    # MathML and is announced glyph by glyph. Units and words are fine.
    for si, step in enumerate(data.get("steps") or []):
        seen_pref = False
        boxes = []
        for ai, a in enumerate(step.get("answers") or []):
            boxes.append((f"steps[{si}].answers[{ai}]", a))
            for bi, tb in enumerate(a.get("textBoxes") or []):
                boxes.append((f"steps[{si}].answers[{ai}].textBoxes[{bi}]", tb))
        for sbi, sb in enumerate(step.get("stepByStep") or []):
            for ai, a in enumerate(sb.get("answers") or []):
                boxes.append((f"steps[{si}].stepByStep[{sbi}].answers[{ai}]", a))
                for bi, tb in enumerate(a.get("textBoxes") or []):
                    boxes.append((f"steps[{si}].stepByStep[{sbi}].answers[{ai}].textBoxes[{bi}]", tb))
        for lbl, box in boxes:
            if seen_pref:
                break
            for fld in ("prefix", "suffix"):
                v = str(box.get(fld) or "")
                if not v.strip() or "@Expression" in v or "<math" in v:
                    continue          # already built, or empty
                if PREFIX_MATH.search(_strip_tags(v)):
                    warnings.append(f"{lbl}.{fld}: maths as plain text "
                                    f"({_strip_tags(v)[:34]!r}) — a prefix "
                                    f"renders verbatim, so build it in the "
                                    f"Expression Builder and reference it "
                                    f"(@Expression[N]).")
                    seen_pref = True
                    break

    # -- LaTeX conventions: \dfrac for display, \frac only in an exponent ----
    # In the conventions table in SKILL.md since it was written, never checked,
    # so roughly 470 \frac survive in the bank. A display \frac renders small
    # enough that a variable subscript in the numerator is hard to read, which
    # is the reason for the rule. WARNING until the back catalogue is clean.
    for e in data.get("expressions") or []:
        v = str(e.get("value") or "")
        if not FRAC_DISPLAY.search(v) or EXPONENT_CTX.search(v):
            continue
        warnings.append(f"expressions[{e.get('index')}]: \\frac in display "
                        f"position — house form is \\dfrac; \\frac is for a "
                        f"fractional EXPONENT only ({v[:52]!r})")
        break                       # one per question, not one per expression

    # -- §0 the retired aria-label pattern ----------------------------------
    # Official standard, 2026-08-13: content markup uses
    #   <span aria-hidden="true">glyph</span><span class="sr-only">spoken</span>
    # and SVGs use aria-labelledby + <title id> + <g aria-hidden> + sr-only div.
    # An aria-label in a question or tutor field is the retired shape. It is an
    # ERROR, not a warning: it announces content as a picture, is unreliably
    # spoken in full, and having two competing patterns in the bank is exactly
    # what the official document was written to end. Migrate with
    # scripts/a11y_sronly_convert.py.
    seen_aria = set()
    for label, text in _iter_text_fields(data):
        if not ARIA_LABEL_IN_CONTENT.search(text):
            continue
        n = len(ARIA_LABEL_IN_CONTENT.findall(text))
        key = label.split("[")[0]
        if key in seen_aria:
            continue
        seen_aria.add(key)
        errors.append(f"{label}: {n} aria-label attribute(s) in content — the "
                      f"retired pattern (ACCESSIBILITY §0). Use "
                      f'<span aria-hidden="true">…</span>'
                      f'<span class="sr-only">…</span>, or for an <svg> the '
                      f"aria-labelledby shape (§4b). Run "
                      f"scripts/a11y_sronly_convert.py to migrate.")

    # -- a hidden glyph with no spoken twin ---------------------------------
    # aria-hidden on its own REMOVES content from the reader. That is correct
    # for a decorative separator and a defect for anything meaningful, so this
    # is a note rather than an error -- but a lone hidden <code> formula is
    # always wrong.
    for label, text in _iter_text_fields(data):
        for m in LONE_HIDDEN.finditer(text):
            inner = _strip_tags(m.group(0))
            if not inner.strip() or inner.strip() in (
                    "&rsaquo;", "›", "·", "&middot;",
                    # disclosure triangles on a reveal panel: the <label>
                    # carries the name and the checkbox carries the state,
                    # so the glyph is decoration. Added 2026-09-08 after the
                    # 3.3 RD fixes silenced them and this fired on all three.
                    "&#9654;", "▶", "&#9660;", "▼", "&#9658;", "&#9660", "&blacktriangleright;",
                    # the info icon on the approved Hawkes-availability note
                    # (hawkes-tool-availability-note): the sentence after it
                    # is the content, the icon is decoration (2026-09-25).
                    "&#9432;", "ⓘ",
            ):
                continue                     # decorative separator: silence is right
            # the tech block's bar captions (S6, Hala 2026-12-10): their spoken
            # half is the sr-only "Choose the ..." line before the first tool tab
            if inner.strip() in ("Show:", "Technology Instructions:") and \
                    re.search(r'class="sr-only"(?: id="[^"]+")?>Choose (?:the|how)', text):   # id: fix B, 2026-12-14
                continue
            warnings.append(f"{label}: {inner[:40]!r} is aria-hidden with no "
                            f"sr-only twin — a screen reader hears nothing "
                            f"here. Add the spoken half, or leave the glyph "
                            f"unhidden.")
            break

    # -- tech block keyboard + speech (Elite 7.3.RD1, Hala 'Yes, test then apply' 2026-12-14) --------------
    # A: Tab after choosing a tool must land on its instructions, so every tool panel is a Tab stop.
    # B: each tool radio is described by the block's hidden 'Choose ...' line.
    # F: a typed '*' is read 'asterisk' by MathJax 4; wrap it: <mrow aria-label="times"><mo>*</mo></mrow>.
    # Fix: python tools/align_tech_blocks.py (templates carry it), or tools/tb_ot.py a11y_1214 / times_mathml.
    for label, text in _iter_text_fields(data):
        for code in set(re.findall(r'class="qbx-bar-([A-Za-z0-9]+)"', text)):
            pans = re.findall(r'<div [^>]*class="[^"]*qbx-pan-%s\b[^"]*"[^>]*>' % code, text)
            if any("tabindex" not in d for d in pans):
                errors.append(f"{label}: tech block {code}: a tool panel is not a Tab stop (tabindex=\"0\"); Tab "
                              f"after choosing a tool skips its steps (Elite 7.3.RD1). Re-apply the template.")
            radios = re.findall(r'<input\b[^>]*class="qbx-r-%s-[a-z]+"[^>]*>' % code, text)
            if radios and any("aria-describedby" not in r for r in radios):
                errors.append(f"{label}: tech block {code}: tool radios lack aria-describedby to the 'Choose ...' "
                              f"line. Re-apply the template.")
    for e in data.get("expressions", []) or []:
        if re.search(r'(?<!aria-label="times">)<mo>\*</mo>', e.get("mathml") or ""):
            errors.append(f"@Expression[{e.get('index')}]: '*' is read 'asterisk'; wrap it "
                          f"<mrow aria-label=\"times\"><mo>*</mo></mrow> (tb_ot.times_mathml).")

    # -- punctuation captured inside a numeric element ----------------------
    # <mn>2,</mn> -- the comma is sentence punctuation, so a reader announces it
    # as part of the number. Number inside, punctuation outside. (5.3.TB11-12.)
    for label, text in _iter_text_fields(data):
        m = MN_PUNCT.search(text)
        if m:
            warnings.append(f"{label}: {m.group(0)!r} — punctuation inside <mn>. "
                            f"It is announced as part of the number; close the "
                            f"</math> first and leave the punctuation outside.")
            break
    # -- a NUMERIC variable used raw in tutor prose -------------------------
    # Numbers go through the Expression Builder, not straight from the Variable
    # Manager (§2). A column holding only numbers referenced bare in prose is the
    # Variable-Manager shortcut. Columns holding markup (a baked table panel) are
    # injections, not values, and are exempt.
    numeric_cols = set()
    for v in data.get("variables") or []:
        rows = v.get("set") or []
        if not rows:
            continue
        for ci in range(len(rows[0])):
            vals = [str(r[ci]).strip() for r in rows if ci < len(r)]
            # years stay plain text (Hala 2026-11-24; same exemption as check_text_variable_number)
            if vals and all(re.fullmatch(r'(1[89]|20)\d\d', x) for x in vals):
                continue
            if vals and all(re.fullmatch(r'-?[\d.,]+', x) for x in vals):
                numeric_cols.add((str(v.get("name")), _col_letter(ci)))
    seen_bare = set()
    for label, text in _iter_text_fields(data):
        if not any(t in label for t in TUTOR_LABELS):
            continue
        # a technology formula typed as code (<samp>=PERCENTRANK.INC(A1:Q1,@Variable...)</samp>) is the
        # command as the student types it: its arguments are not prose (2026-11-17)
        bare = re.sub(r'<math.*?</math>|<style.*?</style>|<table.*?</table>|<samp\b.*?</samp>',
                      ' ', text, flags=re.S)
        # a command typed in aria-hidden <code> (tech blocks; its sr-only twin holds the math): H, Hala 2026-12-14
        bare = _HIDDEN_CODE.sub(' ', bare)
        for m in re.finditer(r'@Variable\.(\w+)\[(\w+)\]', bare):
            if (m.group(1), m.group(2)) not in numeric_cols:
                continue
            # ORDINAL EXCEPTION (wiki: Question Builder - Math Formatting Tips;
            # SME-confirmed 2026-08-12). An ordinal does NOT go through the
            # Expression Builder — it is plain text with an HTML superscript,
            # e.g. 35<sup>th</sup>. Without this the fix for the ordinal rule
            # trips the very check the exception overrides, and the next author
            # "corrects" it straight back into the Builder.
            tail = bare[m.end():m.end() + 60]
            if re.match(r'\s*<sup>\s*(?:st|nd|rd|th|@Variable\.\w+\[\w+\])\s*</sup>',
                        tail, re.I):
                continue
            key = (re.sub(r'\[\d+\]', '[*]', label), m.group(0))
            if key in seen_bare:
                continue
            seen_bare.add(key)
            warnings.append(f"{label}: {m.group(0)} is a NUMERIC column used raw "
                            f"in tutor prose — numbers go through the Expression "
                            f"Builder (§2), not the Variable Manager. Add an "
                            f"expressions[] entry \\variable[{m.group(1)}]"
                            f"[{m.group(2)}] and reference it as @Expression[N].")
    # -- §12 platform settings, readable from the scrape since Collector v4.18 --
    # These used to be marked "requires QB platform access". Step metadata now
    # round-trips in full, so they are checkable here.
    for si, step in enumerate(data.get("steps") or []):
        if not isinstance(step, dict):
            continue
        # (a) boxes that sit side by side need a separator
        for ai, a in enumerate(step.get("answers") or []):
            if not isinstance(a, dict):
                continue
            tbs = a.get("textBoxes")
            if not isinstance(tbs, list) or len(tbs) < 2:
                continue
            # All but the LAST box needs something between it and the next one.
            # &nbsp; survives a QB round trip (verified 2026-08-12: &nbsp;,
            # &rsquo;, &mdash; come back as entities; &sigma; and &le; come back
            # as literal characters), so either spelling is acceptable.
            # A box that ends in punctuation, or whose NEXT box opens with prose,
            # is an inline fill-in-the-sentence answer -- 3.3.CQ1 uses ';' and a
            # prose prefix -- and needs no spacer.
            for bi, tb in enumerate(tbs[:-1]):
                suf = str(tb.get("suffix") or "")
                nxt = str((tbs[bi + 1] or {}).get("prefix") or "")
                if suf.strip() or nxt.strip():
                    continue
                warnings.append(
                    f"steps[{si}].answers[{ai}].textBoxes[{bi}]: no suffix and the "
                    f"next box has no prefix — side-by-side boxes render flush. "
                    f"Put ;&nbsp; (after punctuation) or &nbsp;&nbsp; in the suffix of every box except the last "
                    f"(§12); a box separated by punctuation or prose needs none.")
        # (b) a step that reuses an earlier answer must show it
        md = step.get("metadata") or {}
        if si > 0 and "ShowPreviousStepAnswer" in md and not md["ShowPreviousStepAnswer"]:
            blob_step = " ".join(str(step.get(k) or "")
                                 for k in ("questionStatement", "hint", "solution"))
            if re.search(r'previous (?:step|part)|answer from (?:step|part)|'
                         r'the value you found|your answer (?:from|to) (?:step|part)',
                         _strip_tags(blob_step), re.I):
                warnings.append(
                    f"steps[{si}]: the text refers back to an earlier part but "
                    f"metadata.ShowPreviousStepAnswer is False — the student "
                    f"cannot see the value they are being asked to reuse (§12).")

    # -- the technology LINK belongs in the hint ----------------------------
    # §4: linked in the Hint, plain in the Solution. A question whose solution
    # carries the 9-tool widget but whose hint has no link leaves the student no
    # route to the instructions. All four 5.3 questions shipped this way.
    # PER STEP, not per question: a two-step question typically carries the
    # widget on step 1 only (find the probability) while step 2 interprets the
    # result and needs no tool. Asking "does this QUESTION have a widget" flagged
    # every step 2 in 6.3 -- seven false positives, and a check that cries wolf
    # on every multi-step question is one people learn to skip.
    for si, step in enumerate(data.get("steps") or []):
        if isinstance(step, dict) and ".mp-" in str(step.get("solution") or ""):
            hint = str(step.get("hint") or "")
            # Only a step that HAS a hint is checked: a step has either a hint
            # or a Step-By-Step, never both (author, 2026-10-24), so an empty
            # hint on a Step-By-Step step is correct, not a missing link.
            if hint.strip() and "technology-table.html" not in hint:
                warnings.append(f"steps[{si}].hint: the solution carries the "
                                f"9-tool technology widget but the hint has no "
                                f"technology link — the hint is where the student "
                                f"is sent to learn the tool (§4). Add the linked "
                                f"'You may also use technology' sentence with "
                                f'target="_blank" rel="noopener".')

    # A variable whose every cell is a plain word ("increases" / "decreases")
    # is prose, not Expression Builder content: bolding the key word of a
    # conclusion is ordinary emphasis (4.3.CQ2, 2026-09-25).
    def _word_only_var(ref, _vs={v.get("name"): v for v in (data.get("variables") or [])}):
        _pm = re.fullmatch(r"@Variable\.(\w+)\[([A-Z]+)\]", ref.strip())
        if not _pm or _pm.group(1) not in _vs:
            return False
        _ci = 0
        for _ch in _pm.group(2):
            _ci = _ci * 26 + ord(_ch) - 64
        _ci -= 1
        _cells = [r[_ci] for r in (_vs[_pm.group(1)].get("set") or []) if _ci < len(r)]
        return bool(_cells) and all(isinstance(c, str) and re.fullmatch(r"[A-Za-z][A-Za-z '\-]*", c.strip())
                                    for c in _cells)

    # -- bold on mathematical content ---------------------------------------
    # Review rubric §11f: strip bold from Expression Builder content, which is
    # already visually emphasised; KEEP it on control names and keystrokes
    # (2nd, VARS, ENTER, and dialog fields like Mean / Value). The recurring
    # shape is a label with the value swept inside the same bold run --
    # "<strong>Mean @Expression[16]</strong>" -- which bolds the maths as a side
    # effect. 44 instances across ch5.3/6.2/6.3/6.4/6.5, and nothing was
    # checking for it: the rule lived in the rubric only.
    for label, text in _iter_text_fields(data):
        m = BOLD_MATH.search(text)
        if m and _word_only_var(_strip_tags(m.group(2))):
            m = None
        if m:
            inner = re.sub(r'\s+', ' ', _strip_tags(m.group(2)))[:44]
            warnings.append(f"{label}: bold wraps Expression Builder content "
                            f"({inner!r}) — close the bold around the reference "
                            f"so the label stays bold and the maths does not: "
                            f"<strong>Mean </strong>@Expression[N] (§11f)")
            break

    # -- a variable REFERENCE typeset as literal words ----------------------
    # The highest-value expression check there is. A formula converted by
    # selecting literal text and typesetting it keeps no chip: the reference
    # becomes the WORDS "Variable . VAR A", which renders exactly that way to
    # the student and never takes the iteration's value. It is invisible in the
    # repo (the expression looks well-formed) and only shows up on screen --
    # 5.3.TB7-10 shipped six of them. ERROR, not a warning: nothing about it is
    # a judgement call, and the output is garbled for every iteration.
    for e in data.get("expressions") or []:
        v, mm = str(e.get("value") or ""), str(e.get("mathml") or "")
        if REF_AS_TEXT_LATEX.search(v) or REF_AS_TEXT_MML.search(mm):
            errors.append(
                f"expressions[{e.get('index')}]: a variable REFERENCE is typeset "
                f"as literal words — \\text{{Variable}}.\\text{{VAR}}\\text{{A}} "
                f"instead of the chip \\variable[VAR][A] (mathml must be "
                f"<mtext>@Variable.VAR[A]</mtext>, not <mi>Variable</mi>). It "
                f"renders as 'Variable . VAR A' and never resolves to the "
                f"iteration's value ({v[:56]!r})")
    # -- \eqalign needs its & alignment markers -----------------------------
    for e in data.get("expressions") or []:
        v = str(e.get("value") or "")
        if "\\eqalign" in v and "&" not in v:
            warnings.append(f"expressions[{e.get('index')}]: \\eqalign without "
                            f"any & alignment marker — put & before the = on "
                            f"each line so the lines align on the operator "
                            f"(§5c)")
        # -- §5c the left-hand side is named ONCE -------------------------
        # "P = l/n·100 \\ P = 21/52·100" reads as two assertions about P
        # rather than one derivation; later lines start at the relation.
        # (Elite, 3.3.TB8, 2026-09-23.) The stored form may carry <br />\n
        # inside the braces — that is QB's source box, not content (§5c).
        if "\\eqalign" in v:
            _body = re.search(r"\\eqalign\{(.*)\}", v, re.S)
            if _body:
                _txt = re.sub(r"<br\s*/?>", " ", _body.group(1))
                _lines = [ln for ln in re.split(r"\\\\", _txt) if ln.strip()]
                _lhs = [ln.split("&", 1)[0].strip() for ln in _lines]
                if len(_lhs) > 1 and _lhs[0] and _lhs.count(_lhs[0]) > 1:
                    warnings.append(
                        f"expressions[{e.get('index')}]: the \\eqalign repeats "
                        f"its left-hand side ({_lhs[0]!r}) on a later line — "
                        f"name the variable ONCE, on the first line, and start "
                        f"every later line at the relation (§5c)")

    # -- §5c one continuous calculation is ONE expression -------------------
    # Two expressions that both open with the same assignment shape, referenced
    # back-to-back, are the classic split derivation. Detected on the rendered
    # side by the stacked-div check; this catches the authoring side.
    exprs = [e for e in (data.get("expressions") or [])
             if str(e.get("value") or "").strip()]
    for a, b in zip(exprs, exprs[1:]):
        va, vb = str(a.get("value")), str(b.get("value"))
        if "\\eqalign" in va or "\\eqalign" in vb:
            continue
        # both are assignments, neither is a lone value: a two-line derivation
        if "=" in va and "=" in vb and va != vb:
            ia, ib = a.get("index"), b.get("index")

            def only_displayed(i):
                """True when EVERY reference to this expression sits in a
                centred div. A formula quoted INLINE in a sentence is not a
                line of a derivation, however much it looks like one.

                6.2.CQ2: [12] is `z = (x-mu)/sigma`, cited mid-sentence as
                "standardize each endpoint with @Expression[12]"; [14] is
                `z_2 = ... = H` in a display block. Adjacent in the expression
                list, unrelated on the page. Without this test the pair reads
                as a split derivation and the advice is to merge a general
                formula into a specific evaluation."""
                # 2026-09-02: expressions[].index is normally an int, but three
                # entries in 5.1.CQ2 carry it as a STRING ('78'). '%d' % '78'
                # raises TypeError and the whole validator dies, so that file was
                # silently unchecked -- a crash reports nothing, which reads as a
                # pass in any sweep. Coerce here; the malformed type is reported
                # separately by the schema check.
                i = int(i)
                refs = len(re.findall(r'@Expression\[%d\]' % i, blob))
                shown = len(re.findall(
                    r'<div[^>]*text-align:\s*center[^>]*>\s*@Expression\[%d\]' % i,
                    blob, re.I))
                return refs > 0 and refs == shown

            def back_to_back(i, j):
                """True when the two references sit in the SAME field with
                nothing but markup between them — §5c's own test: "if the lines
                run back-to-back with nothing between them, they belong in one
                \\eqalign".

                Array adjacency is not page adjacency, and testing only the
                former produced a false positive every time a question reused
                the same shape twice: 6.3.TB5's two z-scores are in different
                STEPS, 6.4.CQ4/CQ5's two conversions have "Version 2 …" between
                them, 6.5.RD1's three np checks are per-group. All five read as
                split derivations and none of them are. Worse, the pair only
                became adjacent in the array after dead expressions were pruned,
                so the warning appeared without the question changing.
                (2026-08-21.)"""
                for _, t in _iter_text_fields(data):
                    ra = t.find(f"@Expression[{i}]")
                    rb = t.find(f"@Expression[{j}]")
                    if ra < 0 or rb < 0:
                        continue
                    lo, hi = (ra, rb) if ra < rb else (rb, ra)
                    between = t[lo + len(f"@Expression[{i}]"):hi]
                    if not _strip_tags(between).strip():
                        return True
                return False

            if (f"@Expression[{ia}]" in blob and f"@Expression[{ib}]" in blob
                    and only_displayed(ia) and only_displayed(ib)
                    and back_to_back(ia, ib)):
                warnings.append(
                    f"expressions[{ia}] and expressions[{ib}]: two assignments in "
                    f"a row — if they are lines of ONE continuous calculation, "
                    f"combine them into a single expression with "
                    f"\\eqalign{{line 1\\\\line 2}} instead of two entries "
                    f"(§5c, 2026-08-11). Separate entries are correct only when "
                    f"prose sits between the two results.")
                break

    # -- a lowercase variable must not open a sentence ----------------------
    vs = {v.get("name"): v for v in (data.get("variables") or [])}
    for label, text in _iter_text_fields(data):
        if label.startswith("variables["):
            continue
        for m in re.finditer(r'(?:<br />|<br /><br />)\s*@Variable\.(\w+)\[(\w)\]', text):
            v = vs.get(m.group(1))
            if not v:
                continue
            ci = ord(m.group(2)) - 65
            vals = [r[ci] for r in (v.get("set") or []) if ci < len(r)]
            if vals and all(isinstance(x, str) and x[:1].islower() for x in vals):
                errors.append(f"{label}: sentence opens with {m.group(0).split()[-1]}, "
                              f"whose values are lowercase on every iteration "
                              f"({vals[0][:24]!r}) — restore the stem's lead-in rather "
                              f"than capitalising the data")
                break

    # -- bold on maths / 'Step N' / Source in <small> ------------------------
    for label, text in _iter_text_fields(data):
        for m in re.finditer(r'<(b|strong)>\s*(@Expression\[\d+\]|@Variable\.\w+\[\w+\])\s*</\1>', text):
            if _word_only_var(m.group(2)):
                continue
            warnings.append(f"{label}: bold on Expression Builder content "
                            f"({m.group(2)}) — it is already emphasised. Keep bold "
                            f"for keystrokes and control names only.")
            break
        # "part N" is how a tutor REFERS BACK to another step of a MULTI-step
        # question, because "part" is what QB shows the student. It is not a ban
        # on the word "Step": a SINGLE-step question whose solution walks through
        # stages has no parts to refer to, so "Step 1 — Find the z-scores" is
        # correct there and "part 1" would point at something that does not
        # exist. The check matched \bStep \d in every field regardless, so it
        # fired on 6.4.CQ4 and CQ5 for labelling their own working.
        # (Author ruling, 2026-08-27.)
        if len(data.get("steps") or []) > 1 and re.search(r'\bStep \d', text):
            warnings.append(f"{label}: refer back with \"Part N\", not \"Step N\" "
                            f"— QB shows the student parts, not steps")
    # Per-CITATION, and across step statements too. The old check concatenated
    # only the two TOP-LEVEL fields and asked whether "<small" appeared anywhere
    # in the result -- so a citation inside steps[*].questionStatement was
    # invisible to it, and one unwrapped citation was excused by any unrelated
    # <small> elsewhere in the string. Every unwrapped citation in Chapter 6 sat
    # in that blind spot: 8 of 8 header citations were wrapped and 5 of 5 step
    # citations were not, which reads as a font change between 6.4.RD1/RD2 and
    # 6.4.RD3-RD6 on screen. (2026-08-21.)
    _src_fields = [("questionHeader", data.get("questionHeader") or ""),
                   ("questionStatement", data.get("questionStatement") or "")]
    for _s in data.get("steps") or []:
        if not isinstance(_s, dict):
            continue
        for _k in ("questionStatement", "questionTemplate", "hint", "solution",
                   "explainError"):
            _src_fields.append((f"steps[{_s.get('step')}].{_k}", _s.get(_k) or ""))
    for _lbl, _t in _src_fields:
        for _m in re.finditer(r"<em>\s*Source:", _t):
            if "<small" not in _t[max(0, _m.start() - 25):_m.start() + 10]:
                warnings.append(
                    f"{_lbl}: Source citation is not wrapped in <small> — house "
                    f"formatting. A citation in a step statement renders at body "
                    f"size beside the header citations, which are all <small>.")

    # The citation is a footnote: it goes LAST in its field, under the question.
    # Nothing checked this, so four of 6.4's RDs shipped with the citation
    # sitting between the worked solution and "What is the error in this
    # solution?" while the other ten had it last. (2026-08-21.)
    _CIT = re.compile(r"<small>\s*<em>\s*Source:.*?</em>\s*</small>", re.S)
    for _lbl, _t in _src_fields:
        _m = _CIT.search(_t)
        if _m and _strip_tags(_t[_m.end():]).strip():
            warnings.append(
                f"{_lbl}: text follows the Source citation — the citation is a "
                f"footnote and belongs LAST in the field, under the question "
                f"(house form: question, blank line, citation).")

    # Elite's div-spacing rule applied to the tutor header's OPENING break:
    # "<br />&nbsp;" before a <div>, two <br /> before prose. The §11c-ii check
    # covers <div> openings but nothing covered the prose case, so 69 headers in
    # Chapter 6 ran the restated statement straight on after "You were asked …"
    # with no blank line. (2026-08-21.)
    for _s in data.get("steps") or []:
        if not isinstance(_s, dict):
            continue
        for _k in ("hint", "solution", "explainError"):
            _t = _s.get(_k) or ""
            if not _t.startswith("You were asked"):
                continue
            _hdr = _t.split("<br />\n<br />\n")[0]
            # Anchor on the OPENING sentence and test what immediately follows
            # it. An earlier version searched for "a sentence end followed by a
            # break", which happily matched a LATER sentence inside the restated
            # statement and passed a header whose opening ran straight on.
            # (2026-08-21.)
            #
            # The sentence end must be FOLLOWED by whitespace, a tag or the end
            # of the header. Without the lookahead, `.*?[.!?]` stops at the dot
            # inside a reference -- "You were asked ... if @Variable.var[A] ..."
            # ends the "sentence" at "@Variable." -- and the check then reports a
            # correct header as running straight on. That hit 315 tutor fields
            # across 90 files, including every RD and CQ in Chapter 4 that names
            # a variable before its first full stop, and because the rule landed
            # after the ratchet baseline was recorded it turned the whole chapter
            # red at once. (2026-08-24.)
            #
            # Two more things end a sentence and neither used to be handled:
            # a closing quote after the stop (`… &ldquo;race.&rdquo;`) and an
            # abbreviation that is NOT the end of one (`the U.S. Census Bureau`).
            # Miss the first and the opening sentence looks unfinished, so the
            # check reads on into the restatement and reports a break that is
            # there; miss the second and it stops early and reports one that is
            # not. Both shapes are common in the RD scenarios. (2026-08-24.)
            _open = _opening_sentence(_hdr)
            if not _open:
                continue
            _rest = _hdr[_open:]
            if not _rest.strip():
                continue                      # opening sentence is the whole header
            _m = re.match(r"(<br />(?:\s*&nbsp;\s*)?(?:<br />)?)(\s*<?\w*)",
                          _rest, re.S)
            if not _m:
                warnings.append(
                    f"steps[{_s.get('step')}].{_k}: the \"You were asked …\" "
                    f"sentence runs straight into the restated statement — they "
                    f"render as one paragraph. Two <br /> starts the statement's "
                    f"own paragraph (Elite's div rule, prose case).")
                continue
            _sep, _nxt = _m.group(1), _m.group(2).strip()
            if _nxt.startswith("<div"):
                if "&nbsp;" not in _sep:
                    warnings.append(
                        f"steps[{_s.get('step')}].{_k}: a <div> follows the "
                        f"\"You were asked …\" sentence, so the break is "
                        f"'<br />&nbsp;' — two <br /> drops the spacing the "
                        f"panel needs (Elite's div rule).")
            elif _sep.replace("\n", "") != "<br /><br />":
                warnings.append(
                    f"steps[{_s.get('step')}].{_k}: no blank line after the "
                    f"\"You were asked …\" sentence — prose takes two <br />, so "
                    f"the restated statement starts its own paragraph "
                    f"(Elite's div rule, prose case).")

    # A bare "percent"/"percentage" in the opening sentence is a dropped value:
    # "the weight below which the lowest percent … fall". The header-givens check
    # is token-based and passes when the same token appears anywhere else in the
    # header, so it never saw this. (2026-08-21, 6.4.RD3-RD6.)
    for _s in data.get("steps") or []:
        if not isinstance(_s, dict):
            continue
        for _k in ("hint", "solution", "explainError"):
            _t = _s.get(_k) or ""
            if not _t.startswith("You were asked"):
                continue
            _open = re.match(r"You were asked.*?[.!?]", _t, re.S)
            if _open and re.search(r"(?:the|a)\s+(?:lowest|top|highest|central|"
                                   r"bottom)\s+percent(?:age)?\b", _open.group(0)):
                warnings.append(
                    f"steps[{_s.get('step')}].{_k}: \"the lowest/top percent\" "
                    f"with no value — the percentage was dropped from the "
                    f"opening sentence. Name it (@Expression[N]).")

    # -- §5e: two rules Elite confirmed in writing, 2026-08-21 (6.3.CQ5) ----
    # Both were applied inconsistently across Chapter 6 because neither was
    # written down. Warnings, not errors: a genuine exception is conceivable
    # (an MC step whose choices are themselves rounded differently), but it
    # should be a decision, not an oversight.
    _steps = data.get("steps") or []
    for _s in _steps:
        _stmt = (_s.get("questionStatement") or "") + (_s.get("questionTemplate") or "")
        if _s.get("answerType") == "multipleChoice" and re.search(r"\bRound\b", _stmt, re.I):
            warnings.append(
                f"steps[{_s.get('step')}]: rounding instruction on a "
                f"multiple-choice step — the student picks a printed choice, so "
                f"there is nothing to round. Remove it from questionStatement "
                f"AND questionTemplate (§5e, Elite 2026-08-21).")
    # Elite's wording is conditional — "IF a subsequent part uses the correct
    # answer from a previous part". So look for the back-reference rather than
    # warning on every later step: 6.3.TB5's three parts are independent
    # probabilities and 6.4.CQ6's part 2 re-derives from the same two rules, and
    # flagging those made a correct question look defective. (2026-08-21.)
    # 2026-09-08: "Step N" alongside "Part N". 12.3.RD1 part 2 opens "Using
    # your regression equation from Step 1" -- a textbook back-reference that
    # this pattern never actually matched; it fired only because the rounding
    # instruction later in the same sentence contains the words "your answer".
    # Scrubbing that instruction (below) would have silenced a TRUE positive,
    # so name the real back-reference instead of relying on the coincidence.
    _BACKREF = re.compile(r"your (?:probability|answer|result|value|cutoff)"
                          r"|you found|(?:in|from) (?:Part|Step) \d"
                          r"|Based on the",
                          re.I)
    for _s in _steps[1:]:
        _txt = _strip_tags((_s.get("questionStatement") or "")
                           + (_s.get("questionTemplate") or ""))
        # "Round your answer to ..." is the ROUNDING INSTRUCTION every step
        # carries (§1 rule 6); "your answer" there means the one being typed
        # now, not an earlier part's. 3.3.TB5,7,9 part 2 re-derives its
        # percentile from var[K] and never touches part 1's answer, and this
        # fired on it purely because the two words sit next to "Round"
        # (2026-09-08). Drop the instruction's own phrase -- not the rest of
        # the sentence -- so a real back-reference alongside it still counts.
        _txt = re.sub(r'(?i)\bround(?:ed|ing|s)?\s+(?:off\s+)?your\s+'
                      r'(?:final\s+)?answers?\b', ' ', _txt)
        if not _BACKREF.search(_txt):
            continue
        if not (_s.get("metadata") or {}).get("ShowPreviousStepAnswer"):
            warnings.append(
                f"steps[{_s.get('step')}]: this part refers back to an earlier "
                f"answer but ShowPreviousStepAnswer is not set (§5e, Elite "
                f"2026-08-21).")

    # -- §4a: a highlighted lookup cell must be announced -------------------
    highlighted = [l for l, t in fields
                   if HL_WRAPPER.search(t) or HL_STYLE.search(t) or HL_CELL.search(t)]
    if highlighted and not any(HL_SPOKEN.search(_strip_tags(t)) for _, t in fields):
        for label in highlighted:
            warnings.append(
                f"{label}: table cell highlighted by colour only — nothing tells "
                f"a screen reader which cell was looked up or that its value is "
                f"the one to use (§4a). Put the sentence in a leading sr-only "
                f"<thead> row via a11y_table.announce_row(): "
                f"all_highlighted_note() when every row is highlighted, "
                f"row_highlight_sentence() when one row is.")

    # §4a, CHANGED 2026-08-26: the announcement is the FIRST row of <thead> —
    # after the <caption>, before the header row. Elite, 6.3.RD1: "Table
    # information; Table caption; Highlighted values or rows; All values in the
    # table. The highlighted values should not be mentioned in the table caption
    # or at the bottom of the table."
    #
    # That names the after-</table> position directly as "the bottom of the
    # table", which retires it. A leading <thead> row is the only slot that
    # yields the stated order, since <table> takes nothing but
    # caption/colgroup/thead/tbody.
    #
    # FOURTH position (after </table> 08-14, <caption> 08-21, after </table>
    # 08-25, leading <thead> row 08-26). The 08-21 change was made here, in
    # SKILL.md, in ACCESSIBILITY §4a and in a11y_table.py — but NOT in
    # RULES.json, and the registry names the winner when documents disagree,
    # which is what let that contradiction stand. Move it in all five or none.
    #
    # De-duplicated on the iteration-collapsed label: a variable column holds the
    # SAME authored cell once per iteration, so without this a single defect is
    # reported fifteen times and buries the rest of the report.
    for label, text in fields:
        plain = _strip_tags(text)
        key = re.sub(r'\[\d+\]\[(\w+)\]\Z', r'[*][\1]', label)
        hit = HL_STALE_DIR.search(plain)
        if hit and ("hldir", key) not in _SEEN:
            _SEEN.add(("hldir", key))
            warnings.append(
                f"{key}: the highlight announcement says \"{hit.group(0)}\" — "
                f"drop the direction word; the sentence sits inside the table, "
                f"in the caption, and needs no pointer (§4a).")
        # REVERSED 2026-08-30 (Elite): the highlight announcement now BELONGS
        # in the <caption>, appended after the structure sentence. The check
        # that forbade it -- written for the 2026-08-25 note -- is retired;
        # HL_ANNOUNCE_ROW below now tests for its PRESENCE there instead.
        # 2026-08-26: and it must not sit AFTER </table> either — Elite named
        # that "the bottom of the table". Test it positively, on the markup we
        # can see: a highlighted table's <thead> must OPEN with the sr-only
        # announcement row. Testing the tail instead gives a false positive on
        # every question, because the highlight <style> column legitimately
        # stays after </table>.
        if "<table" in text and (HL_WRAPPER.search(text) or HL_STYLE.search(text)
                                 or HL_CELL.search(text)):
            if not HL_ANNOUNCE_ROW.search(text) and ("hlaftertbl", key) not in _SEEN:
                _SEEN.add(("hlaftertbl", key))
                warnings.append(
                    f"{key}: the highlighted table's <caption> does not carry the "
                    f"announcement, so the highlight is being announced as a "
                    f"<thead> row or after </table> (§4a, Elite 2026-08-30). "
                    f"Append the announcement reference to the caption, after "
                    f"the sentence describing the table's structure.")
        if HL_STALE_ROW.search(text) and ("hlstalerow", key) not in _SEEN:
            _SEEN.add(("hlstalerow", key))
            warnings.append(
                f"{key}: the announcement is still a leading <thead> row — a "
                f"screen reader counts it as Row 1, which is what Elite "
                f"reported on 6.4.CQ4/CQ5. It belongs in the <caption> "
                f"(§4a, 2026-08-30).")
        # §0a (2026-08-30, BINDING): no hand-written <math> in a lookup-table
        # cell or a highlight announcement. MathJax speaks its own string.
        # WARNING while the back catalogue is cleaned up; promote to ERROR once
        # the bank is clean (same discipline as the 2026-08-11 additions).
        # Gated on REFERENCE_TABLE: the ban is a LOOKUP-table rule (see the
        # MATH_IN_CELL scope note). A DATA table's numeric <td> still REQUIRES
        # Builder MathML under §4, and firing there would contradict it.
        _mathcell = any(MATH_IN_CELL.search(t) for t in ANY_TABLE.findall(text)
                        if REFERENCE_TABLE.search(t))
        if _mathcell and ("mathcell", key) not in _SEEN:
            _SEEN.add(("mathcell", key))
            warnings.append(
                f"{key}: <math> inside a lookup-table cell — MathJax attaches its own "
                f"speech string as aria-label on role=\"img\", so this is "
                f"announced \"number minus 2 period 5\". Lookup-table cells stay "
                f"PLAIN TEXT; where a sign or operator needs saying, use the §0 "
                f"twin: <span aria-hidden=\"true\">&#8722;3.4</span>"
                f"<span class=\"sr-only\">negative 3.4</span> (ACCESSIBILITY §0a). "
                f"This is NOT the §4 data-table rule — see the lookup-vs-data note.")
        if MATH_IN_ANNOUNCE.search(text) and ("mathann", key) not in _SEEN:
            _SEEN.add(("mathann", key))
            warnings.append(
                f"{key}: <math> inside the highlight announcement — MathJax "
                f"announces it twice (once inline, once as its own speech "
                f"string). The announcement is plain prose: plain digits, "
                f"&#8722; for the sign (ACCESSIBILITY §0a).")
        if BARE_MINUS_TH.search(text) and ("baremin", key) not in _SEEN:
            _SEEN.add(("baremin", key))
            warnings.append(
                f"{key}: a negative row header carries a bare minus sign with "
                f"no spoken twin — NVDA suppresses it at the default "
                f"punctuation level, so the row announces as positive and the "
                f"student looks up the wrong value (ACCESSIBILITY §0a).")
        # The z-table <caption> must carry STRUCTURE, not a repeat of the
        # visible .ztcap title — both are announced (Elite 2026-08-25).
        _zt = re.search(r'<span class="ztcap">(.*?)</span>', text, re.S)
        _cp = re.search(r'<caption[^>]*>(.*?)</caption>', text, re.S)
        if (_zt and _cp and _zt.group(1).strip() == _cp.group(1).strip()
                and ("ztcapdup", key) not in _SEEN):
            _SEEN.add(("ztcapdup", key))
            warnings.append(
                f"{key}: the <caption> repeats the visible .ztcap title word for "
                f"word, so a screen reader announces the same sentence twice. "
                f"The caption carries the table's STRUCTURE instead — rows, "
                f"columns, what each cell holds (ACCESSIBILITY §0a).")
        # Technology Instruction cards are <ol>/<li> steps, never prose.
        if (TECH_WIDGET.search(text) and "Technology Instructions" in text
                and not TECH_CARD_OL.search(text)
                and ("techsteps", key) not in _SEEN):
            _SEEN.add(("techsteps", key))
            warnings.append(
                f"{key}: the Technology Instruction cards carry no <ol>/<li> "
                f"steps — a card is numbered steps matching the lesson's "
                f"reviewed sibling, not a paragraph of prose, with every value "
                f"an @Expression ref and the result in green on the last step "
                f"(METHOD_STEPS, Elite 6.4.CQ4 2026-08-30).")
        # A highlighted table still needs a caption — for its own description.
        if ("<table" in text
                and (HL_WRAPPER.search(text) or HL_STYLE.search(text)
                     or HL_CELL.search(text))
                and "<caption" not in text
                and ("hlcap", key) not in _SEEN):
            _SEEN.add(("hlcap", key))
            warnings.append(
                f"{key}: highlighted table has no <caption>. The caption names "
                f"the table so a reader knows what it is before the grid; the "
                f"highlight sentence then follows </table> (§4a). Use "
                f"a11y_table.caption().")

    # §4a, 2026-08-14: a row already painted yellow does not take a second,
    # invisible highlight. <mark> inside a highlighted cell is that second one.
    for label, text in fields:
        if HL_CELL.search(text) and "<mark" in text:
            warnings.append(
                f"{label}: <mark> inside an already-highlighted cell — the "
                f"yellow background carries it, so the extra element only makes "
                f"the reader say \"highlighted\" again per cell. Drop it "
                f"(mark_cell() is a passthrough since 2026-08-14).")
            break

    # Technology Instructions lists: ';' on each item, '.' on the last.
    for label, text in fields:
        if not TECH_WIDGET.search(text):
            continue
        for ol in re.findall(r'<ol[^>]*>(.*?)</ol>', text, re.S):
            items = re.findall(r'<li[^>]*>(.*?)</li>', ol, re.S)
            if not items:
                continue
            bad = 0
            for n, it in enumerate(items):
                seen = _strip_tags(it).rstrip()
                # MENU-NAME EXCEPTION (author, 2026-09-03). A Minitab/SPSS menu
                # item ends in an ellipsis -- that is how the product signals
                # "this opens a dialog" -- and appending the list separator to it
                # renders as a doubled mark: "Probability Density Function&hellip;;".
                # The ellipsis IS the item's terminator. Found on 5.4.CQ7 and the
                # four 5.3 TB questions, 5 occurrences.
                if seen.endswith("&hellip;") or seen.endswith("…"):
                    continue
                # &hellip; and friends end in ';' as characters, not punctuation
                probe = re.sub(r'&(?:hellip|mdash|ndash|nbsp|rsquo|rArr|middot);',
                               'X', seen)
                want = "." if n == len(items) - 1 else ";"
                if not probe.endswith(want):
                    bad += 1
            if bad:
                warnings.append(
                    f"{label}: {bad} of {len(items)} Technology Instructions "
                    f"list items lack their terminal punctuation — ';' on each, "
                    f"'.' on the last (SME 2026-08-14; the GEE list rule of "
                    f"Aug 3 applies to these lists too).")
                break

    # -- ORPHAN VARIABLE ------------------------------------------------
    # A variable with real iteration rows that NOTHING references. Cause, twice
    # in Chapter 5 (2026-08-14): a question's JSON was loaded into the wrong
    # question, the mistake was spotted, and the right JSON was re-uploaded --
    # but the writer matches variables by NAME and never deletes, so an empty
    # `variables` array leaves the wrong question's variable behind. Nothing in
    # the save flow reports it. The question then renders identically on every
    # iteration while QB advertises N of them, and the iteration workbook ships
    # values that appear nowhere in the question.
    #
    # Only multi-row sets are flagged: a 1-row variable carries no iteration
    # and is a common, harmless placeholder (60 of them across BEG4).
    steps_blob = json.dumps(data.get("steps") or [])
    expr_blob = json.dumps(data.get("expressions") or [])
    for vi, var in enumerate(data.get("variables") or []):
        rows = var.get("set") or []
        name = var.get("name") or "?"
        if len(rows) < 2:
            continue
        used = (f"@Variable.{name}[" in steps_blob
                or f"variable[{name}][" in expr_blob
                or f"\\variable[{name}][" in expr_blob)
        if not used:
            errors.append(
                f"variables[{vi}] '{name}': {len(rows)} iteration rows and NOT "
                f"ONE reference — no @Variable.{name}[..] in any step and no "
                f"\\variable[{name}][..] in any expression. Every iteration will "
                f"render identically. This is what a wrong-question upload leaves "
                f"behind: the writer matches variables by name and never deletes "
                f"them, so re-uploading the correct JSON does not clear it. "
                f"Delete the variable in the QB editor, or wire the question to "
                f"it if it was meant to iterate.")

    # A run-together function name split at the wrong place speaks worse than
    # the unsplit form: "poissond ist". Catch it in the stored mathml.
    for i, e in enumerate(data.get("expressions") or []):
        for a, b in ADJACENT_MI.findall(e.get("mathml") or ""):
            joined = a + b
            if joined.lower() in [n.lower() for n in RUNTOG_NAMES] \
                    and b not in RUNTOG_TAILS:
                good = next((f"{joined[:-len(t)]}|{t}" for t in RUNTOG_TAILS
                             if joined.lower().endswith(t.lower())), "?")
                warnings.append(
                    f"expressions[{i}]: '{joined}' is split as '{a}|{b}', which "
                    f"speaks as \"{a} {b}\". Split before the tail instead: "
                    f"'{good}'.")



# ---------------------------------------------------------------------------
# The lesson 3.2 review, 2026-09-18.  Ten reviewed questions produced ten
# findings, of which only three had a rule behind them.  The seven below are
# the ones that had nothing -- every one of them shipped through a gate that
# said "0 errors, ready to load".
# ---------------------------------------------------------------------------

# A single trailing <br /> is the house form after the Copy Data <div>, so only
# a RUN of breaks, or a trailing &nbsp;, is the defect.  Matching one break
# would fire on every question that carries a data table.
_TRAILING_RUN = re.compile(r'(?:<br\s*/?>\s*){2,}$|&nbsp;\s*(?:<br\s*/?>\s*)*$')


def _question_fields(q):
    for k in ("questionStatement", "questionHeader"):
        if isinstance(q.get(k), str) and q[k].strip():
            yield k, q[k]
    for si, s in enumerate(q.get("steps", []) or []):
        if not isinstance(s, dict):
            continue
        for k in ("questionStatement", "questionTemplate"):
            if isinstance(s.get(k), str) and s[k].strip():
                yield f"steps[{si}].{k}", s[k]


def check_question_trailing_spacing(q, warnings):
    """Nothing follows the question, so nothing needs spacing after it.

    Elite, lesson 3.2 (CQ2-CQ8, 2026-09-18): "once the question is complete, no
    extra spacing is necessary. The extra spacing is only needed in the general
    Explain Error section."  The <br />&nbsp; at the end of a GEE header is a
    DIFFERENT rule (gee-header-nbsp) and is not this one.
    """
    for label, text in _question_fields(q):
        if _TRAILING_RUN.search(text):
            warnings.append(
                f"{label}: trailing spacing after the question ends — nothing "
                f"follows it, so the break run only opens a gap. The "
                f"<br />&nbsp; belongs to the general error explanation header "
                f"alone (Elite, lesson 3.2, 2026-09-18)")


def check_tutor_header_connector(q, warnings):
    """"You were asked to <ask>, for the following <noun>."

    Elite, lesson 3.2 (CQ5-CQ7, TB40): the comma separates what the learner was
    asked to determine from the information provided to answer it.  The
    connector itself was already house ("for the following", not "given the
    following"); the comma was not written down anywhere.
    """
    for si, s in enumerate(q.get("steps", []) or []):
        if not isinstance(s, dict):
            continue
        for k in ("hint", "solution", "explainError"):
            t = s.get(k)
            if not isinstance(t, str) or not t:
                continue
            head = t.split("<br />\n<br />\n")[0]
            if "for the following" not in head:
                continue
            # the comma may sit inside a closing quote (rule 7c: "for &ldquo;blood type,&rdquo; for the
            # following information."; BEG4 1.2 fresh review R1, Hala 2026-12-21)
            if not re.search(r",(?:&rdquo;|\u201d|&rsquo;|\u2019)?\s*for the following", head):
                warnings.append(
                    f"steps[{si}].{k}: no comma before 'for the following' — "
                    f"the comma separates the ask from the information given "
                    f"to answer it (Elite, lesson 3.2, 2026-09-18)")


def check_list_lead_spacer(q, warnings):
    """<br />&nbsp; before a list, the same as before a panel <div>.

    div-spacing has said this for a <div> since 2026-08-11; Elite restated it
    for <ol>/<ul> on lesson 3.2.  SEP (the Header/Body divider, with newlines)
    legitimately precedes a list that opens a body, so match SEP_PARA only.
    """
    for label, text in _iter_text_fields(q):
        for _ in re.finditer(r'(?<!&nbsp;)(?:<br\s*/?>){2,}\s*<(?:ul|ol)\b', text):
            warnings.append(
                f"{label}: two breaks before a list — the house spacer before a "
                f"list is <br />&nbsp;, exactly as it is before a panel div "
                f"(§5b; Elite restated it on lesson 3.2, 2026-09-18)")


def check_mc_closer_shape(q, warnings):
    """WHETHER to write a closer is editorial; its SHAPE is not.

    solution-closer stays advisory — Elite cut the closer from 6.2.CQ2 and the
    6.4.RD5 reviewer asked for it, and no regex separates those.  But once a
    Solution has one, lesson 3.2 pins the form: the option quoted verbatim, so
    the student can match it against the choice on screen.  Reported as a NOTE
    for the same reason the parent rule is one.
    """
    for si, s in enumerate(q.get("steps", []) or []):
        if not isinstance(s, dict) or s.get("answerType") != "multipleChoice":
            continue
        sol = s.get("solution") or ""
        m = re.search(r"Therefore,?\s+the\s+correct\s+answer\s+is[:,]?\s*(.{0,12})",
                      sol)
        if not m:
            continue
        after = m.group(1)
        quoted = "&ldquo;" in after or "&quot;" in after or '"' in after
        colon = bool(re.search(r"correct\s+answer\s+is:", m.group(0)))
        if quoted and colon:
            continue
        warnings.append(
            f"steps[{si}].solution: the closing statement quotes the option — "
            f"Therefore, the correct answer is: &ldquo;<option, verbatim>&rdquo; "
            f"(colon after 'is', settled 2026-10-14; quotes, Elite lesson 3.2, "
            f"2026-09-18; approved rule C4, 2026-11-10). Whether "
            f"to carry a closer at all remains the author's call "
            f"(solution-closer)")


def check_mc_gee_short_fallback(q, warnings):
    """A general explanation that repeats what each option already says.

    Elite, 3.2.TB40: "if specific Error Explanations are provided for each of
    the remaining incorrect options, the information in the General Error
    Explanation Tutor becomes unnecessary because the learner is already
    receiving specific guidance for the selected incorrect answer."  Scoped to
    MC steps where EVERY incorrect option carries its own explanation -- with a
    gap anywhere in that set the general body is the only thing the student
    gets.
    """
    # TWO sentences are approved here and a check that demands one fights the
    # other.  §1's MC filler ("The answer you submitted is incorrect. Review
    # your work and try again.") was set by an SME on 2026-08-05 and scoped as
    # EXEMPT in the review rubric on 2026-08-24; Elite asked for the redirect
    # line on 3.2.TB40.  Both are one short sentence the student never sees, so
    # the defect is a BODY that explains — not whichever of the two is used.
    approved = ("You may want to check your work and try again.",
                "The answer you submitted is incorrect. Review your work and "
                "try again.")
    want = approved[0]
    for si, s in enumerate(q.get("steps", []) or []):
        if not isinstance(s, dict) or s.get("answerType") != "multipleChoice":
            continue
        wrong = [a for a in (s.get("answers") or [])
                 if isinstance(a, dict) and not a.get("isCorrect")]
        if not wrong or not all((a.get("explainError") or "").strip()
                                for a in wrong):
            continue
        gee = s.get("explainError") or ""
        if "<br />\n<br />\n" not in gee:
            continue
        # A body may carry BOTH approved sentences -- 2.1.CQ1 pairs the filler
        # with the redirect line and is not a defect. Strip what is approved and
        # look at what is LEFT; an exact-match check reported that question as
        # broken, which is the residue lesson from §8b in another costume.
        body = gee.split("<br />\n<br />\n")[-1].strip()
        residue = body
        # The filler is also written across two lines -- 2.4.TB19 and 2.4.TB21
        # break it at the full stop. Same words, same slot.
        for ok in approved + ("The answer you submitted is incorrect.",
                              "Review your work and try again."):
            residue = residue.replace(ok, "")
        residue = re.sub(r"(?:<br\s*/?>|&nbsp;|\s)+", "", residue)
        if body and residue:
            warnings.append(
                f"steps[{si}].explainError: the general error explanation is "
                f"the short fallback when every incorrect option carries its "
                f"own — the body explains nothing, it redirects: '{want}' "
                f"(Elite, 3.2.TB40, 2026-09-18). §1's MC filler is equally "
                f"acceptable here")


# Short forms that are set as upright maths, not typed as letters.  \minorm is
# the same macro \miitalic{df} uses for degrees of freedom; these are the ones
# the bank actually writes.
_MINORM_ABBREV = ("SD", "CV", "IQR", "MAD")


def check_abbrev_minorm(q, warnings):
    """CV and SD are maths, not two capital letters in a sentence.

    Elite, 3.2.CQ5 / CQ6: "Use \\minorm for abbreviations such as CV, SD so that
    the short forms are formatted and highlighted appropriately when required."
    """
    for label, text in _iter_text_fields(q):
        if label.startswith("variables["):
            continue
        plain = re.sub(r"<style>.*?</style>", "", text, flags=re.S)
        plain = re.sub(r"<svg.*?</svg>", "", plain, flags=re.S)
        plain = re.sub(r"<[^>]+>", "", plain)
        # a column reference is not typed text: @Variable.VAR[CV] (8.5.CQ5, 2026-12-19)
        plain = re.sub(r"@Variable\.\w+\[\w+\]", "", plain)
        for ab in _MINORM_ABBREV:
            if re.search(r"(?<![A-Za-z\\])%s(?![A-Za-z])" % ab, plain):
                warnings.append(
                    f"{label}: '{ab}' typed as letters — a short form goes "
                    f"through \\minorm{{{ab}}} so it is set as maths "
                    f"(Elite, lesson 3.2, 2026-09-18)")
                break


def check_subscript_label_size(q, warnings):
    """A WORD subscript in <mtext> renders at full size.

    Elite, 3.2.RD1: "the font size of the subscript text is inconsistent. For
    example, in SD_Denver, the subscript 'Denver' appears larger in some
    instances and smaller in others."  MathJax applies scriptlevel to <mi> and
    not reliably to a text token, so the MathML subscript ended up matching the
    body text while the HTML <sub> beside it shrank correctly.

    A NUMERIC placeholder in <mtext> is a different rule (the braced form of
    EXPRESSION_BUILDER_RULE) and is left alone here.
    """
    pat = re.compile(r"<msub>.*?</msub>", re.S)
    inner = re.compile(r"<mtext>\s*([^<>]*?)\s*</mtext>")
    for e in q.get("expressions", []) or []:
        mm = e.get("mathml") or ""
        for block in pat.findall(mm):
            head = block.split("</m", 1)[0]
            for word in inner.findall(block):
                # QB's own <mtext>SAT</mtext> from \text{SAT} sizes correctly --
                # 3.3.RD1 carries seven of them and renders fine.  What does not
                # is a VARIABLE placeholder, substituted after MathJax has sized
                # the row, which is the SD_Denver shape.  Matching \text{} too
                # would have flagged seven correct expressions in one file.
                if "@Variable." in word and "displaystyle" not in head:
                    warnings.append(
                        f"expressions[{e.get('index')}]: a word subscript "
                        f"renders at full size in <mtext> — write it as "
                        f"<mi mathvariant=\"normal\">…</mi> so the subscript "
                        f"shrinks the way the HTML <sub> beside it does "
                        f"(Elite, 3.2.RD1, 2026-09-18)")
                    break


def _answer_referenced_columns(q):
    """Columns a grader reads. Their formatting is not ours to change."""
    cols = set()
    def walk(o):
        if isinstance(o, str):
            cols.update(re.findall(r"\\variable\[[^\]]+\]\[([A-Z]{1,2})\]", o))
            cols.update(re.findall(r"@Variable\.[^\[]+\[([A-Z]{1,2})\]", o))
        elif isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            for x in o.values():
                walk(x)
    for s in q.get("steps", []) or []:
        if isinstance(s, dict):
            walk(s.get("answers"))
    return cols


def check_thousands_separator(q, notes):
    """Over 9,999 takes a comma -- but only where the number is DISPLAY.

    Elite, 3.2.TB40: "values greater than 9,999 are not formatted with a comma
    separator. We usually follow the 10{,}000 format for numbers of this type."

    Two carve-outs, both measured on the bank (2026-09-18) rather than reasoned:

      * a value a grader compares against, or one shown as the number a
        TECHNOLOGY displays, stays bare -- a comma there breaks grading, or
        misreports what the tool put on screen;
      * a plain-comma cell pairs with <mn> (33 columns across BEG4); the braced
        {,} form pairs with <mtext> (14). They are two dialects, not one right
        and one wrong, and value/mathml may not be split across them --
        check_value_mathml_refs_agree rejects that outright.

    A NOTE, because telling a display column from a tool-output column reads
    prose.
    """
    graded = _answer_referenced_columns(q)
    for vi, v in enumerate(q.get("variables", []) or []):
        rows = (v or {}).get("set") or []
        if not rows:
            continue
        for ci in range(len(rows[0])):
            col = _col_name(ci) if "_col_name" in globals() else chr(65 + ci)
            if col in graded:
                continue
            for row in rows:
                if ci >= len(row):
                    continue
                cell = row[ci]
                if isinstance(cell, str) and re.fullmatch(r"\d{5,}(\.\d+)?", cell):
                    NOTES.append(
                        f"variables[{vi}] column {col}: a number over 9,999 with "
                        f"no comma separator ({cell}) — the house display form "
                        f"is 10{{,}}000. Advisory, not enforced: a graded value "
                        f"and the number a technology displays both stay bare "
                        f"(Elite, 3.2.TB40, 2026-09-18)")
                    break


def check_lesson22_review(q, notes):
    """Findings from the 2.1/2.2 Elite rounds of 2026-09-24/25.

    All NOTES, not warnings: each is live in dozens of shipped BEG4 files
    (closer 73, list lead-in 72, comma under 10,000 31, GEE bullets 23), and a
    warning would trip the ratchet on every one of them the next time it is
    touched. Fix them when the file is open for its own review. Each message is
    a literal NOTES.append so rule_registry.py can bind it to its rule.
    """
    CLOSER = "You may want to check your work and try again."
    done = set()
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str):
            continue
        if "Therefore, the answer is" in text and "closer" not in done:
            done.add("closer")
            NOTES.append(f"{label}: 'Therefore, the answer is' — the house closer "
                         f"is 'Therefore, the correct answer is' (Elite, 2026-09-24)")
        plain = re.sub(r"<[^>]+>", " ", text)
        m = re.search(r"(?<![\d,.])\d,\d{3}(?![\d,])", plain)
        if m and "comma" not in done:
            done.add("comma")
            NOTES.append(f"{label}: '{m.group(0)}' — a number under 10,000 takes no "
                         f"comma separator (Elite, 2.2.RD2, 2026-09-25)")
        # A list inside a screen-reader-only description has no visual gap.
        visible = re.sub(r'<(div|span)[^>]*class="sr-only"[^>]*>.*?</\1>', "",
                         text, flags=re.S)
        for lm in re.finditer(r"(.{0,30})<(?:ol|ul)\b", visible, re.S):
            pre = lm.group(1).rstrip()
            if pre and not pre.endswith("&nbsp;") and not pre.endswith(">") \
                    and ("lead", label) not in done:
                done.add(("lead", label))
                NOTES.append(f"{label}: text runs straight into a list — put "
                             f"<br />&nbsp; between the lead-in and the list "
                             f"(Elite, 2.2.TB5, 2026-09-25)")
                break
    for si, st in enumerate(q.get("steps", []) or []):
        gee = (st or {}).get("explainError") or ""
        # Only the error-points list: a <ul> of givens in the restated header
        # (3.2.CQ5's two product categories) is data, not the GEE's points.
        if isinstance(gee, str) and re.search(
                r"following(?: areas)?:\s*(?:<br\s*/?>|&nbsp;|\s)*<ul\b", gee):
            NOTES.append(f"steps[{si}].explainError: a general error explanation "
                         f"lists its points as numbered points (`<ol>`), never "
                         f"<ul> bullets (Elite, 2.1.RD2, 2026-09-24)")
    for vi, v in enumerate(q.get("variables", []) or []):
        rows = (v or {}).get("set") or []
        if not rows:
            continue
        for ci, cell in enumerate(rows[0]):
            if isinstance(cell, str) and cell.rstrip().endswith(CLOSER) and all(
                    ci < len(r) and isinstance(r[ci], str)
                    and r[ci].rstrip().endswith(CLOSER) for r in rows):
                NOTES.append(f"variables[{vi}] column {ci}: every row ends with the "
                             f"static closer — it belongs in the option's "
                             f"explainError, never inside a variable cell "
                             f"(Elite, 2.2.TB1-2, 2026-09-25)")


# Pairs a reader says as a word rather than as letters.  Deliberately tiny:
# a general two-capital rule fires on CSS hex, MathML entities and every
# variable-column letter in the file.
_SPOKEN_PAIR = re.compile(r"(?<=, )([A-Z]{2})(?![A-Za-z])")


def check_letter_pair_spoken(q, warnings):
    """"Denver, CO" is read as one word.

    Elite, 3.2.RD1: "CO and MA are being read as single words instead of being
    read as individual letters."  Scoped to the "<place>, XX" shape, which is
    where it actually bites, and skipped where the twin is already present.
    """
    for label, text in _iter_text_fields(q):
        if "<svg" in text[:20]:
            continue
        for m in _SPOKEN_PAIR.finditer(text):
            tail = text[m.end():m.end() + 160]
            if "sr-only" in tail:
                continue
            # "Issue 7, CD013705" is a catalogue ID inside the source
            # citation, not a place code (4.4.RD3, 2026-09-25).
            if text[m.end():m.end() + 1].isdigit():
                continue
            warnings.append(
                f"{label}: '{m.group(1)}' — a letter pair is spoken as a word "
                f"unless it carries the twin: <span aria-hidden=\"true\">"
                f"{m.group(1)}</span><span class=\"sr-only\">"
                f"{' '.join(m.group(1))}</span> (Elite, 3.2.RD1, 2026-09-18)")
            break


def check_signed_number_token(q, warnings):
    """A sign inside the number token is read "minus … period".

    The expression-side rules have said this since 2026-08-26.  What had no
    check was hand-written MathML in a VARIABLE CELL: 3.2.RD1's squared-
    deviation tables carried <mn>-1.71</mn> in every row and read "minus 1
    period 71" all the way down.  The sign is its own operator:

        <mrow data-mjx-texclass="ORD"><mo data-latex="-">&#x2212;</mo>
          <mn>1.71</mn></mrow>
    """
    for label, text in _iter_text_fields(q):
        n = len(re.findall(r"<mn>\s*[-+\u2212]", text))
        if n:
            warnings.append(
                f"{label}: {n} sign(s) inside the number token — MathJax spells "
                f"the token out, so <mn>-1.71</mn> is read 'minus 1 period 71'. "
                f"Lift the sign into its own <mo> inside a braced ORD row "
                f"(Elite, 3.2.RD1, 2026-09-18)")


_ORDINAL = re.compile(r"<sup>\s*(?:th|st|nd|rd)\s*</sup>", re.I)


def check_ordinal_spoken(q, warnings):
    """An ordinal stays plain HTML -- and still needs a spoken form.

    Two rules that look like one.  The Expression Builder exception keeps
    35<sup>th</sup> out of the Builder; §0's twin rule still applies to it.
    Elite, 3.2.RD1 asked for the VARIABLE case by name: i<sup>th</sup> is read
    "i superscript t h", not "ith" and not "eyeth".
    """
    for label, text in _iter_text_fields(q):
        for m in _ORDINAL.finditer(text):
            pre = text[max(0, m.start() - 260):m.start()]
            if "aria-hidden" in pre and "sr-only" in text[m.end():m.end() + 260]:
                continue
            warnings.append(
                f"{label}: an ordinal takes a spoken form — a numeric one reads "
                f"as the word ('fourth'), a variable one as "
                f"'i superscript t h' (Elite, 3.2.RD1, 2026-09-18)")
            break


# Run-together names the Builder cannot split because the pieces are not
# separate morphemes.  poissoncdf splits before cdf; stdev does not split at
# all, so it takes the twin instead.
_RUNTOGETHER_SPOKEN = {"stdevp": "S T dev p", "stdev": "S T dev"}


def check_runtogether_spoken(q, warnings):
    """"stdev" is announced as one word and the reader loses the "dev".

    Elite, 3.2.RD1: "'stdev' is not being read properly. It should be read as
    either 'standard deviation' or 'S T dev'."  The dotted-name family already
    had a rule; this is the run-together name that no split repairs.
    """
    for label, text in _iter_text_fields(q):
        for name, spoken in _RUNTOGETHER_SPOKEN.items():
            for m in re.finditer(re.escape(name), text):
                if "sr-only" in text[m.end():m.end() + 160]:
                    continue
                # The literal "S T dev" stays in the message text. Written
                # only as {spoken} it is stripped by rule_registry's extractor,
                # and the rule reports NONE while the check is running — the
                # false-safe direction that file's header warns about.
                warnings.append(
                    f"{label}: '{name}' — a run-together function name is "
                    f"spoken in full, S T dev: pair it with an sr-only twin "
                    f"reading '{spoken}' (Elite, 3.2.RD1, 2026-09-18)")
                break
            else:
                continue
            break



# A spoken twin must say every symbol the visible half shows. "stdev()" twinned
# as "S T dev" drops the call: the student hears a word, not a function they can
# type. Same rule as runtogether-spoken, one step further.
_TWIN_PAIR = re.compile(
    r'<span[^>]*aria-hidden="true"[^>]*>((?:(?!</span>).)*?)</span>\s*'
    r'<span[^>]*class="sr-only"[^>]*>((?:(?!</span>).)*?)</span>', re.S | re.I)


def check_twin_parentheses(q, warnings):
    """Elite, 3.2.RD1 (2026-09-29): in "stdev(), R's sd(), stdevp()" the
    parentheses were not read. The twins said "S T dev" / "S T dev p", which the
    runtogether-spoken rule had written down as the whole spoken form."""
    for label, text in _iter_text_fields(q):
        for m in _TWIN_PAIR.finditer(text):
            vis = re.sub(r"<[^>]+>", "", m.group(1))
            if "()" in vis and "parenthes" not in m.group(2).lower():
                warnings.append(
                    f"{label}: {vis[:30]!r} — the spoken twin drops the "
                    f"parentheses; a twin speaks the parentheses too: "
                    f"'S T dev, open parenthesis, close parenthesis' "
                    f"(Elite, 3.2.RD1, 2026-09-29)")
                break


# Two calculations with the same steps, stacked one under the other with a
# lead-in each. Elite wants them side by side, the way the book prints them.
_STACKED_PAIR = re.compile(
    r"\blower\b(?:(?!<div).){0,300}?<div[^>]*text-align:\s*center[^>]*>\s*"
    r"@Expression\[\d+\]\s*</div>\s*(?:<br\s*/?>\s*)*"
    r"(?:(?!<div).){0,300}?\bupper\b(?:(?!<div).){0,300}?"
    r"<div[^>]*text-align:\s*center[^>]*>\s*@Expression\[\d+\]\s*</div>",
    re.S | re.I)


def check_parallel_calc_table(q, warnings):
    """Elite, 3.2.CQ8 (2026-09-29): "the lower-endpoint and upper-endpoint
    calculations follow the same structure and contain the same number of steps.
    Instead of displaying them as two separate vertical math expressions, use a
    basic table with two columns ... similar to the textbook format." """
    for label, text in _iter_text_fields(q):
        if _STACKED_PAIR.search(text):
            warnings.append(
                f"{label}: the lower and upper calculations are stacked — two "
                f"calculations with the same steps go side by side in a "
                f"two-column table (Elite, 3.2.CQ8, 2026-09-29)")


# A one-letter list name in a technology card. Elite could not hear "a" and "b"
# in "sd(a)" / "sd(b)". x and y pass (Elite's own 3.2.CQ1 uses x); other
# letters have no ruling, so the check fires only on the two that were reported.
_ONE_LETTER_LIST = re.compile(
    r"(?<![\w.])([ab])\s*(?:&lt;-|<-)\s*c\(|\bsd\((?:<[^>]+>)*([ab])(?:<[^>]+>)*\)|"
    r"\bsd<span[^>]*>\(</span><span[^>]*>[^<]*</span>([ab])<", re.S)


def check_tech_list_name(q, warnings):
    """Elite, 3.2.RD1 (2026-09-29): "the letters 'a' and 'b' are not being heard
    clearly by the screen reader." Fixed by naming the lists denver and boston."""
    for label, text in _iter_text_fields(q):
        m = _ONE_LETTER_LIST.search(text)
        if m:
            warnings.append(
                f"{label}: a one-letter list name in a technology step — name "
                f"the list for what it holds (denver, boston), since a reader "
                f"cannot say 'a' or 'b' clearly (Elite, 3.2.RD1, 2026-09-29)")


# --- Elite, 4.5.TB35, 2026-10-29 -------------------------------------------
# Ten notes on one question; the validator had passed it with 0 errors. These
# are the ones a script can see. Rules: hawkes-qb-authoring SKILL.md
# (Expression conventions), EXPRESSION_BUILDER_RULE.md, TUTOR_HEADER_STANDARD.md
# §1, ACCESSIBILITY_MARKUP_STANDARDS.md §0b.

_EXPR_REF = re.compile(r"@Expression\[(\d+)\]")
_SINGLE_LETTER = re.compile(r"(?:<var>)?\s*([A-Za-z])\s*(?:</var>)?")


def _expr_values(q):
    return {e.get("index"): (e.get("value") or "") for e in q.get("expressions", []) or []
            if isinstance(e, dict)}


def check_var_not_expression(q, errors):
    """No <var> in a Builder value; a lone variable is <var>n</var>, not an expression."""
    vals = _expr_values(q)
    for i, v in vals.items():
        if "<var>" in v:
            errors.append(
                f"expressions[{i}]: <var> inside an Expression Builder value — "
                f"write r=n, not r=<var>n</var> (Elite, 4.5.TB35, 2026-10-29)")
    single = {i for i, v in vals.items() if _SINGLE_LETTER.fullmatch(v.strip())}
    if not single:
        return
    for label, step in _iter_steps(q):
        for ai, a in enumerate(step.get("answers", []) or []):
            m = _EXPR_REF.fullmatch(str((a or {}).get("text") or "").strip())
            if m and int(m.group(1)) in single:
                errors.append(
                    f"{label}.answers[{ai}]: option is a single variable built as "
                    f"an expression — write <var>n</var> in the option, not "
                    f"@Expression[{m.group(1)}] (Elite, 4.5.TB35, 2026-10-29)")
    for label, text in _iter_text_fields(q):
        for m in re.finditer(r"&ldquo;@Expression\[(\d+)\]&rdquo;", text):
            if int(m.group(1)) in single:
                errors.append(
                    f"{label}: the closer quotes a single variable built as an "
                    f"expression — write &ldquo;<var>n</var>&rdquo; "
                    f"(Elite, 4.5.TB35, 2026-10-29)")


# --- Elite, 6.2/6.4 (2026-08-12 to 09-02) and 7.1.CQ8 (2026-12-03) ----------
# "The numerical values shown on the graph should be formatted using Math
# notation rather than as plain text." Chapter 6 was converted on 2026-10-28,
# but the skill still called plain <text> the default and nothing checked, so
# later figures shipped plain numbers. Rule: SKILL.md "The numbers drawn on a
# figure are Math"; fixer: svg_math_labels.py.

def check_figure_numbers_math(q, errors):
    """A number drawn on a figure is MathML in a <foreignObject>, never plain <text>."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from svg_math_labels import plain_number_labels
    seen = set()
    for label, text in _iter_text_fields(q):
        if "<svg" not in text:
            continue
        found = plain_number_labels(text)
        if not found:
            continue
        key = re.sub(r"\[\d+\]\[(\w+)\]\Z", r"[*][\1]", label)
        if key in seen:
            continue
        seen.add(key)
        sample = ", ".join(dict.fromkeys(found))[:80]
        errors.append(
            f"{key}: {len(found)} number(s) drawn as plain text on a figure "
            f"({sample}) — numbers on a figure are Math: <foreignObject> -> "
            f"<div> -> <math>. Run svg_math_labels.py FILE.json --write "
            f"(Elite, 6.2/6.4 2026-08 and 7.1.CQ8 2026-12-03)")


def check_fr_single_variable_plain(q, errors):
    """A free-response answer that is one variable is plain n, never <var>n</var>."""
    for label, step in _iter_steps(q):
        for ai, a in enumerate(step.get("answers", []) or []):
            if not isinstance(a, dict) or "value" not in a:
                continue
            boxes = [a.get("value")] + [b.get("value") for b in a.get("textBoxes", []) or []
                                        if isinstance(b, dict)]
            if any("<var>" in str(b or "") for b in boxes):
                errors.append(
                    f"{label}.answers[{ai}]: a free-response answer that is a single "
                    f"variable is plain n — the answer box is already math, so no "
                    f"<var> (Elite, 4.5.TB35, 2026-10-29)")


_PRESCRIPT_UNBRACED = re.compile(r"\{\}_(?:\{[^}]*\}|\w)[CP]_(?!\{)")
# Any shape the Builder has stored: one line or pretty-printed, MJX classes,
# data-latex attributes, braced or bare subscripts (4.5.CQ1, 5.4.CQ7).
_CS_ELEM = r'(?:<mrow[^>]*>(?:(?!</mrow>).)*?</mrow>|<m[ino][^>]*>[^<]*</m[ino]>)'
_COUNTING_MML = re.compile(
    r'<msub[^>]*>\s*<mrow[^>]*>\s*</mrow>\s*' + _CS_ELEM + r'\s*</msub>\s*'
    r'<msub[^>]*>\s*<mi[^>]*>[CP]</mi>', re.S)
_LABEL_BEFORE = re.compile(r'<mrow aria-label="[^"]+">\s*$')


def check_counting_notation(q, errors):
    """{}_{n}C_{r} with every subscript braced, spoken "n choose r" / "n P r"."""
    for e in q.get("expressions", []) or []:
        if not isinstance(e, dict):
            continue
        i, v, mm = e.get("index"), e.get("value") or "", e.get("mathml") or ""
        if _PRESCRIPT_UNBRACED.search(v):
            errors.append(
                f"expressions[{i}]: counting notation subscript unbraced — every "
                f"subscript takes braces, as in the nCr form used across the "
                f"question (Elite, 4.5.TB35, 2026-10-29)")
        for m in _COUNTING_MML.finditer(mm):
            if not _LABEL_BEFORE.search(mm[:m.start()]):
                errors.append(
                    f"expressions[{i}]: counting notation not spoken — it reads "
                    f"'sub n C sub r'; wrap the symbol in <mrow aria-label=\"n choose r\"> "
                    f"(\"n P r\" for a permutation) inside the MathML "
                    f"(ACCESSIBILITY_MARKUP_STANDARDS §0b; Elite, 4.5.TB35, 2026-10-29)")
                break


def _eqalign_rows(v):
    v = re.sub(r"<br\s*/?>|\n", "", v).strip()
    if not (v.startswith("\\eqalign{") and v.endswith("}")):
        return None
    rows = []
    for r in v[len("\\eqalign{"):-1].split("\\\\"):
        if "&" not in r:
            return None
        lhs, rhs = r.split("&", 1)
        rows.append((lhs.strip(), rhs.strip()))
    return rows


def _subscripts(s):
    return [a or b for a, b in re.findall(r"_\{([^{}]*)\}|_(\w)", s)]


def check_formula_then_case(q, warnings):
    """An \\eqalign whose 2nd row is its 1st with the variable substituted."""
    for e in q.get("expressions", []) or []:
        rows = _eqalign_rows((e or {}).get("value") or "")
        if not rows or len(rows) < 2:
            continue
        (l1, r1), (l2, r2) = rows[0], rows[1]
        if not l2 or l1 == l2:
            continue
        s1, s2 = _subscripts(l1), _subscripts(l2)
        if len(s1) != len(s2) or s1 == s2:
            continue
        sub = r1
        for a, b in zip(s1, s2):
            if a != b and re.fullmatch(r"[A-Za-z]", a):
                rep = "(%s)" % b if len(b) > 1 else b
                sub = re.sub(r"(?<![A-Za-z\\])%s(?![A-Za-z])" % a, lambda _m, rep=rep: rep, sub)
        squash = lambda s: re.sub(r"\\left|\\right|[\s(){}]", "", s)
        # The case row may carry on simplifying ("= ... = 1001", 4.6.CQ1).
        if sub != r1 and squash(r2).startswith(squash(sub)):
            warnings.append(
                f"expressions[{e.get('index')}]: a general formula and the formula "
                f"for the question's case share one \\eqalign — split them into two "
                f"expressions with a sentence between (Elite, 4.5.TB35, 2026-10-29)")


_OPENER = re.compile(r"^\s*(You were asked to [^.<]*\.)")


def check_sbs_header_matches_solution(q, warnings):
    """The SBS header opens with the Solution's sentence, word for word."""
    for label, step in _iter_steps(q):
        h, s = step.get("stepByStepHeader"), step.get("solution")
        if not (isinstance(h, str) and isinstance(s, str)):
            continue
        mh, ms = _OPENER.match(h), _OPENER.match(s)
        if mh and ms and mh.group(1) != ms.group(1):
            # Say which one is right, so the fix goes the right way: the tutor-header standard is
            # 'You were asked to ..., for the following ...' (Elite, lesson 3.2). 3.2.CQ1, 2026-12-16:
            # the SBS lacked the comma and a fix that copied the SBS into the Solution broke the standard.
            std = re.compile(r",(?:&rdquo;|\u201d|&rsquo;|\u2019)?\s+for the following\b")
            h_ok, s_ok = bool(std.search(mh.group(1))), bool(std.search(ms.group(1)))
            if s_ok and not h_ok:
                fix = (f"the Solution's opener is the standard; copy it, and the setup after it, into the SBS "
                       f"header: '{ms.group(1)}'")
            elif h_ok and not s_ok:
                fix = (f"the SBS header's opener is the standard; copy it into the Solution and every other "
                       f"tutor: '{mh.group(1)}'")
            else:
                fix = ("write every tutor's opener in the standard form 'You were asked to ..., for the "
                       "following ...' (TUTOR_HEADER_STANDARD), the same in each")
            warnings.append(
                f"{label}.stepByStepHeader: SBS header opener differs from the "
                f"Solution's — '{mh.group(1)}' vs '{ms.group(1)}'; {fix} "
                f"(Elite, 4.5.TB35, 2026-10-29)")


_LONE_EXPR = re.compile(r"(?:^|<br\s*/?>)\s*(@Expression\[\d+\])\s*<br\s*/?>")


def check_display_expression_in_div(q, warnings):
    """A displayed expression in the SBS header sits in a centred <div>."""
    for label, step in _iter_steps(q):
        h = step.get("stepByStepHeader")
        if isinstance(h, str):
            m = _LONE_EXPR.search(h)
            if m:
                warnings.append(
                    f"{label}.stepByStepHeader: displayed expression not in a centred "
                    f"div — write <br />&nbsp;<div style=\"text-align:center\">"
                    f"{m.group(1)}</div><br />, as in the Solution "
                    f"(Elite, 4.5.TB35, 2026-10-29)")


# --- BEG4 chapters 5-6 Elite notes and close review, 2026-11-18 ---------------------------------
def _mathml_cell_refs(q, tag):
    """(expression index, set name, column) for every @Variable placed directly inside <tag> in an
    expression's MathML."""
    rx = re.compile(r'<' + tag + r'\b[^>]*>\s*@Variable\.(\w+)\[([A-Z]+)\]\s*</' + tag + '>')
    for e in q.get("expressions") or []:
        if isinstance(e, dict):
            for m in rx.finditer(e.get("mathml") or ""):
                yield e.get("index"), m.group(1), m.group(2)


def _named_set_rows(q, name):
    for v in q.get("variables") or []:
        if isinstance(v, dict) and (v.get("name") == name or len(q.get("variables") or []) == 1):
            return v.get("set") or []
    return []


def check_mathml_cell_raw_lt(q, errors):
    """A cell inserted inside MathML is pasted in as-is, so a raw '<' breaks the MathML (6.5.CQ1a/b,
    close review 2026-11-18). Store the sign as '&lt;' (5.2.CQ6 column W, Elite-passed)."""
    seen = set()
    for idx, name, col in _mathml_cell_refs(q, r'(?:mo|mn|mi|mtext)'):
        rows = _named_set_rows(q, name)
        bad = [i + 1 for i, r in enumerate(rows)
               if _col_index(col) < len(r) and re.search(r'<(?![a-zA-Z/!])', str(r[_col_index(col)]))]
        if bad and (name, col) not in seen:
            seen.add((name, col))
            errors.append(f"expressions[{idx}]: column {col} holds a raw '<' (versions {bad[:6]}) and is "
                          f"inserted into MathML, which breaks the line -- store it as '&lt;' "
                          f"(close review 2026-11-18, 6.5.CQ1a/b; pattern of 5.2.CQ6)")


def check_mtext_cell_latex(q, errors):
    """A cell shown through <mtext> prints as plain text, so a LaTeX command in it (\\gt, \\lt, \\le)
    shows as '7.00 \\gt 3' in Learn (5.2.CQ1_elite, 30 of 46 versions, close review 2026-11-18). Put
    the sign in <mo> and the cell as '&gt;' / '&lt;' / '='."""
    seen = set()
    for idx, name, col in _mathml_cell_refs(q, 'mtext'):
        rows = _named_set_rows(q, name)
        bad = [i + 1 for i, r in enumerate(rows)
               if _col_index(col) < len(r) and re.search(r'\\[A-Za-z]+', str(r[_col_index(col)]))]
        if bad and (name, col) not in seen:
            seen.add((name, col))
            errors.append(f"expressions[{idx}]: column {col} is shown in <mtext> but holds a LaTeX command "
                          f"(versions {bad[:6]}), so Learn prints it as text -- put a sign in <mo> as "
                          f"'&gt;' / '&lt;' / '=' (close review 2026-11-18, 5.2.CQ1_elite)")


_PLURAL_UNITS = ("hours|minutes|seconds|days|weeks|months|years|successes|failures|people|persons|"
                 "students|customers|points|units|items|calls|cars|children|trials|games|goals|errors|"
                 "defects|dollars|miles|inches|feet|meters|pounds|ounces|visits|patients")


def check_one_before_plural(q, warnings):
    """A per-version number that is 1 in some version must not sit before a fixed plural unit:
    '1 hours' (6.3.CQ6 v1-6), '1 successes' (Elite, 5.3.TB7-10, 2026-11-18). Put the unit in a
    per-version cell (hour/hours, success/successes)."""
    exprs = {e.get("index"): (e.get("value") or "") for e in (q.get("expressions") or []) if isinstance(e, dict)}
    single = {}
    for k, v in exprs.items():
        m = re.fullmatch(r'\s*\\variable\[(\w+)\]\[([A-Z]+)\]\s*', v)
        if m:
            single[k] = (m.group(1), m.group(2))
    # one word may sit between the number and the unit ("1 passing units", 5.2.CQ3 Part 2, re-review 2026-11-18)
    rx = re.compile(r'(@Expression\[(\d+)\]|@Variable\.(\w+)\[([A-Z]+)\])(?:\s|&nbsp;)+(?:[a-z]+(?:\s|&nbsp;)+)?('
                    + _PLURAL_UNITS + r')\b')
    done = set()
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or label.startswith("variables"):
            continue
        for m in rx.finditer(text):
            ref = single.get(int(m.group(2))) if m.group(2) else (m.group(3), m.group(4))
            if not ref or (ref, m.group(5)) in done:
                continue
            rows = _named_set_rows(q, ref[0])
            ones = [i + 1 for i, r in enumerate(rows)
                    if _col_index(ref[1]) < len(r) and re.fullmatch(r'\s*1(?:\.0+)?\s*', str(r[_col_index(ref[1])]))]
            if ones:
                done.add((ref, m.group(5)))
                warnings.append(f"{label}: column {ref[1]} is 1 in versions {ones[:6]} but is followed by the plural "
                                f"'{m.group(5)}' -- put the unit in a per-version cell (1 hour, 1 success) "
                                f"(close review 2026-11-18, 6.3.CQ6; Elite, 5.3.TB7-10)")


_CARD_FIELD_TO = re.compile(r'</b>\s*(?:\([^)]{0,30}\))?\s*(?:to|as)\s+@Expression\[\d+\]')
_CARD_SET_TO_CHOICE = re.compile(r'\bSet <b>[^<]+</b> to <b>')
# Hawkes card only (the other tools' cards keep their own prompt wording): a bold field followed straight by
# its value ("Enter <b>Mean</b> 32"), or a value with no field at all ("Pick the region to the right, enter 46",
# "the values are 332 and 700", "and the area 0.90").
_HK_FIELD_NO_IS = re.compile(r'</b>\s*@Expression\[\d+\]|\benter @Expression\[\d+\]|\bthe values are @Expression\['
                             r'|\bthe area @Expression\[|\bPick the region\b')
_CARD_HEAD = re.compile(r'>\s*([A-Z][\w\- ]{0,20}?)\s*(?:&middot;|·)')


def check_card_field_is(q, warnings):
    """In a Technology Instructions card each field is named and linked to its value with 'is': 'Value (x) is 4',
    'Mean (lambda) is 1.80', never 'set Value (x) to 4' (Elite, 5.3 technology notes, 2026-11-18;
    missed on the Hawkes and Desmos cards until the fresh review). Widened 2026-11-18 (Hala): the cards are
    found by their header ("Hawkes &middot; Normal"), so panels whose class order is "pan-X p-X-hk" are read
    too (5.2.CQ3, 5.2.CQ9 and 5.3.RD1-RD3 passed with the old form); "Enter the Mean as 1.8", "Set Region to
    exactly" and, on the Hawkes card, a field with no "is" ("Enter Mean 32", "Pick the region ..., enter 46")
    are flagged. The Hawkes field names are the page's own: Mean (mu), Standard deviation (sigma), x value,
    Lower/Upper x value, Area in the left tail (stat-tool/src/calcs/normal.js)."""
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or ('pan-' not in text and '&middot;' not in text):
            continue
        heads = list(_CARD_HEAD.finditer(text))
        for i, h in enumerate(heads):
            tool = h.group(1).strip()
            end = text.find('</ol>', h.end())
            nxt = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            seg = text[h.end():(end if 0 <= end < nxt else nxt)]
            hits = [_CARD_FIELD_TO.search(seg)]
            if tool == 'Hawkes':
                # Minitab and JMP keep "Set <b>Form of input</b> to <b>A single value</b>" (a dropdown, FF house
                # style); on the Hawkes card the region is chosen: "Choose <b>R</b> from <b>Region</b>"
                hits.append(_CARD_SET_TO_CHOICE.search(seg))
                for x in _HK_FIELD_NO_IS.finditer(seg):
                    if re.match(r'\s*<b>', seg[x.end():]):
                        # "<b>Sample</b> @Expression[3] <b>data</b>": one box name with its number kept out of
                        # the bold (§11f), not a field and its value (TH1 walk 2026-12-13)
                        continue
                    li = seg.rfind('<li>', 0, x.start())
                    if 'read' not in seg[li if li >= 0 else 0:x.start()].lower():   # "read <b>Mean</b> 28" is output
                        hits.append(x)
                        break
            m = next((x for x in hits if x), None)
            if m:
                warnings.append(f"{label}: the {tool} card does not link a field to its value with 'is' "
                                f"({_plain(seg[max(0, m.start() - 40):m.end() + 20])[:90]!r}) -- name the field as the "
                                f"tool names it and write '<b>Field</b> is value', 'Choose <b>R</b> from <b>Region</b>' "
                                f"(Elite, 5.3 technology notes, 2026-11-18)")


# What a part asks, read from its prompt; what a card gives, read from its Result line and its method headings.
_ASK_TS = re.compile(r'test statistic', re.I)
_ASK_MORE = re.compile(r'p-value|<var>p</var>-value|critical value|rejection region|conclu|reject|decision|decide|'
                       r'confidence interval|degrees of freedom', re.I)
_CARD_GIVES = [
    ('a critical value', re.compile(r'critical value', re.I)),
    ('a p-value', re.compile(r'\bp-value\b|(?<![\w-])p\s*(?:=|&asymp;|≈|@Expression)', re.I)),
    ('a P-value or Rejection Region method', re.compile(r'P-value Method|Rejection Region Method', re.I)),
]


def check_card_scope(q, errors):
    """A technology card shows only what its part asks (Hala 2026-12-08, BEG4 Ch11: 'Ok then fix it'). A part
    that asks for the test statistic alone shows the test statistic: no critical value, no p-value, no P-value or
    Rejection Region method. Those belong to the part that asks for them, and in an earlier part they hand a
    later part's answer over. 11.4.TH10 Parts 1 and 3 and 11.4.TH9 Part 1 gave 'z, p' and 'z, critical value'
    in every card, and the walk passed them because it checked each card against its tool, not against the
    part. Checked on the steps' Solutions; the prompt is the step's question (the stem for one step)."""
    steps = q.get('steps') or []
    for i, st in enumerate(steps):
        if not isinstance(st, dict):
            continue
        ask = st.get('questionStatement') or (q.get('questionStatement', '') if len(steps) == 1 else '')
        ask = _plain(_html.unescape(ask or ''))
        if not _ASK_TS.search(ask) or _ASK_MORE.search(ask):
            continue
        sol = st.get('solution') or ''
        if '&middot;' not in sol and '·' not in sol:
            continue
        t = re.sub(r'<span class="sr-only">.*?</span>', '', sol, flags=re.S)
        heads = list(_CARD_HEAD.finditer(t))
        for k, h in enumerate(heads):
            seg = t[h.end():heads[k + 1].start() if k + 1 < len(heads) else len(t)]
            plain = _html.unescape(_plain(seg))
            res = ' '.join(re.findall(r'Result:(.{0,160})', plain))
            for what, rx in _CARD_GIVES:
                m = rx.search(res) if what != 'a P-value or Rejection Region method' else rx.search(plain)
                if m:
                    errors.append(f"steps[{i}].solution: the {h.group(1).strip()} card gives {what} "
                                  f"({m.group(0)!r}) but the part asks only for the test statistic -- a card shows "
                                  f"only what its part asks; the rest goes in the part that asks it "
                                  f"(Hala 2026-12-08, BEG4 Ch11)")
                    break


def _svg_paths(svg):
    out = []
    for m in re.finditer(r'<path\b([^>]*)>', svg):
        attrs = m.group(1)
        d = re.search(r'\sd="([^"]+)"', attrs)
        fill = re.search(r'fill="([^"]+)"', attrs)
        if not d:
            continue
        xs = [float(x) for x in re.findall(r'[ML]\s*(-?\d+(?:\.\d+)?)', d.group(1))]
        if xs:
            out.append(((fill.group(1) if fill else ''), min(xs), max(xs), len(xs)))
    return out


def check_figure_shading_description(q, warnings):
    """A figure's description must say what is shaded. Three Chapter 6 questions said 'the area to the
    left of it is shaded' where only the strip from the mean to the marker was shaded, and 6.2.RD1 said
    'region beyond 20 minutes' for a left tail (close review 2026-11-18). Compares the description's side
    with the shaded path against the curve."""
    for vi, v in enumerate(q.get("variables") or []):
        for ri, row in enumerate((v or {}).get("set") or []):
            for ci, cell in enumerate(row or []):
                if not isinstance(cell, str) or '<svg' not in cell:
                    continue
                txt = _plain(cell)
                left = re.search(r'area to the left of (?:it|the boundary|the marker)|region below\b', txt)
                right = re.search(r'area to the right of (?:it|the boundary|the marker)|region (?:beyond|above)\b', txt)
                if not (left or right) or (left and right):
                    continue
                paths = _svg_paths(cell)
                curves = [p for p in paths if p[0] in ('none', '') and p[3] > 20]
                shaded = [p for p in paths if p[0] not in ('none', '') and p[3] > 3]
                if not curves or len(shaded) != 1:
                    continue
                c0, c1 = min(p[1] for p in curves), max(p[2] for p in curves)
                s0, s1 = shaded[0][1], shaded[0][2]
                tol = 0.04 * (c1 - c0)
                wrong = (left and s0 > c0 + tol) or (right and s1 < c1 - tol)
                if wrong:
                    side = 'left' if left else 'right'
                    warnings.append(f"variables[{vi}].set[{ri}][{ci}] (version {ri + 1}): the description says the "
                                    f"{side} tail is shaded, but the shaded region runs from x = {s0:.0f} to "
                                    f"{s1:.0f} on a curve from {c0:.0f} to {c1:.0f} -- describe what is shaded "
                                    f"(e.g. 'the area between the mean and that marker') (close review 2026-11-18)")


# --- BEG4 Elite notes, 2026-11-19 -------------------------------------------------------------
# Five were rules already that no check could see; five are new. Each check was run on the
# copies Elite flagged (QB-source git ccd477f4) and on the fixed copies (f173596b, ceb512b3).

# "is the same as" / "is the complement of" (5.3.TB13-16) relate events; they define no letter
_DEF_CUE = re.compile(r'\b(?:where|stands? for|represent\w*|is the(?! same| complement)|are the|denotes?|equals?|'
                      r'equal to)\b|\bhere,', re.I)


def check_hint_formula_symbols(q, warnings):
    """A hint that shows a formula says what each letter stands for (rule hint-gives-solution-formula,
    Elite 2026-11-10). 5.3.TB11-16 showed the Poisson sum with lambda and k and never said what they
    were; the general feedback did (Elite, 2026-11-19). Flags a hint whose centred formula has no
    'where ... is' / 'Here, ... is the ...' sentence before or after it in the hint body."""
    E = {e.get("index"): (e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)}
    if re.search(r'\bDIS\d', str(q.get("name") or "")):
        return

    def is_formula(v):
        # a word formula (z = (value - mean)/standard deviation) names its parts in words: no letters
        # to explain beyond the one the sentence defines (BEG4 7.2.TB31 Part 1, Elite 2026-12-09)
        if "\\text{" in v and set(re.findall(r'[A-Za-z]', re.sub(r'\\text\{[^}]*\}|\\[A-Za-z]+', '', v))) <= {"z"}:
            return False
        return "=" in v and "\\variable" not in v and not re.search(r'\d{2,}|\d\.\d', v) and \
            re.search(r'\\dfrac|\\sum|\\sqrt|C_\{|!|\\lambda|\\mu|\\sigma', v)
    for label, st in _iter_steps(q):
        h = st.get("hint") or ""
        # the tutor header repeats the question's setup (its formulas are the question's, not the
        # hint's): read the body below the header/body divider only
        if h.lstrip().startswith("You were asked"):
            dv = re.search(r'<br\s*/?>[^\S\n]*\n\s*<br\s*/?>[^\S\n]*\n', h)
            h = h[dv.end():] if dv else h
        for m in _CENTERED.finditer(h):
            idx = [int(i) for i in re.findall(r"@Expression\[(\d+)\]", m.group(0))]
            f = next((i for i in idx if is_formula(E.get(i, ""))), None)
            if f is None:
                continue
            # the letters may be named before the formula too ("where n is the number of trials and
            # p is ...: mu = np", 5.2.CQ6; "the standard error is the ... divided by ... n", 7.1.CQ4)
            rest = h[:m.start()] + " " + h[m.end():]
            # a definition list built as an expression ("n &= \text{total number of items}") also counts
            defs = any("\\text{" in E.get(int(i), "") and "=" in E.get(int(i), "")
                       for i in re.findall(r"@Expression\[(\d+)\]", rest))
            if not defs and not _DEF_CUE.search(_plain(rest)):
                warnings.append(f"{label}.hint: formula @Expression[{f}] is shown but the hint never says what "
                                f"its letters stand for -- add 'Here, ... is ...' after it (Elite, 5.3.TB11-12, "
                                f"2026-11-19; hint-gives-solution-formula)")
            break


def check_sbs_last_accepts_main(q, warnings):
    """The last Step-By-Step sub-step that asks for the step's answer accepts every value the main
    screen credits at 100% (Elite, 6.2.CQ2, 2026-11-19: the main screen took the table and the
    technology value, the last sub-step only the table value)."""
    for si, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict) or not st.get("stepByStep"):
            continue
        main = {str(a.get("value")).strip() for a in st.get("answers") or []
                if isinstance(a, dict) and a.get("credit") == 100}
        if len(main) < 2:
            continue
        frs = [(bi, s) for bi, s in enumerate(st["stepByStep"])
               if isinstance(s, dict) and s.get("answerType") == "freeResponse"]
        if not frs:
            continue
        bi, last = frs[-1]
        got = {str(a.get("value")).strip() for a in last.get("answers") or []
               if isinstance(a, dict) and a.get("credit") == 100}
        if got & main and main - got:
            warnings.append(f"steps[{si}].stepByStep[{bi}]: the last Step-By-Step step does not accept "
                            f"{sorted(main - got)} that the main screen credits at 100% -- add it at credit 100, "
                            f"isCorrect false (Elite, 6.2.CQ2, 2026-11-19)")


_CARD_CODE_SPLIT = re.compile(r'</code>\s*@Expression\[(\d+)\]')


def check_card_function_one_expression(q, warnings):
    """In a technology card a function and its arguments are ONE expression: '=NORM.S.DIST(z, TRUE)',
    'CDF.NORMAL(z, 0, 1)' (method-blocks 'Card wording', 2026-11-18). 6.2.RD1 typed the name as code
    and the arguments as an expression (Elite, 2026-11-19). Flags a <code> span followed straight by
    an expression that opens with a parenthesis."""
    E = {e.get("index"): (e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)}
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or ('pan-' not in text and '&middot;' not in text):
            continue
        for m in _CARD_CODE_SPLIT.finditer(text):
            v = E.get(int(m.group(1)), "").lstrip()
            # "\left (" with a space too (7.3.RD1/RD2 slipped past the first version of this check)
            if re.match(r'\\left\s*\(|\(', v):
                code = _plain(text[text.rfind('<code', 0, m.start()):m.start()])
                warnings.append(f"{label}: function {code[:30]!r} is code text and its arguments "
                                f"@Expression[{m.group(1)}] a separate expression -- write the function and its "
                                f"arguments as one expression (Elite, 6.2.RD1, 2026-11-19)")
                break


_DOTTED_NO_FA = re.compile(r'<mtext>[A-Za-z][A-Za-z0-9]*(?:\.[A-Za-z0-9]+)+</mtext>(?:\s*</mrow>)*\s*<mo[^>]*>\(</mo>')
_SINGLE_ARG_MN = re.compile(r'<mo>&#x2061;</mo>\s*<mo[^>]*>\(</mo>\s*(?:<mn>[^<]*</mn>|<mtext>@Variable[^<]*</mtext>)\s*<mo[^>]*>\)</mo>')
_OLD_UNIT = re.compile(r'<mrow[^>]*class="MathML-Unit"[^>]*>\s*<mi mathvariant="normal"[^>]*>[^<]{1,8}</mi>\s*</mrow>')


def check_learn_speech_forms(q, errors):
    """MathML forms that Learn's reader (MathJax 4.1.0) speaks wrongly, measured on the live page
    2026-11-20 (Elite 6.3.CQ3: 'NVDA reads times between DIST and the parenthesis'):
    - a dotted command name in <mtext> straight before '(' -> 'NORM dot DIST times open paren'. Put
      <mo>&#x2061;</mo> after the name. An Expression Builder re-save drops the mark, so this guards it;
    - a single <mn> argument after the mark -> 'NORM dot S dot INV of 0.7000' (parentheses lost). An
      <mtext>@Variable</mtext> argument does not help: Learn swaps in the cell's SetMathML (<mn>), walk 3
      2026-11-20. Hold the brackets as text beside the name, with aria-labels:
      <mrow aria-label="NORM dot S dot INV open paren"><mtext>NORM.S.INV(</mtext></mrow> arg
      <mrow aria-label="close paren"><mtext>)</mtext></mrow> (tested on Learn);
    - a unit whose class sits on an <mrow> around <mi mathvariant="normal"> -> '98.25 normal F'. Use
      <mo rspace="thickmathspace">&#x2062;</mo><mi class="MathML-Unit" mathvariant="normal">F</mi>."""
    for e in q.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        m = e.get("mathml") or ""
        idx = e.get("index")
        if _DOTTED_NO_FA.search(m):
            errors.append(f"expressions[{idx}]: a dotted command name is followed by '(' with no "
                          f"<mo>&#x2061;</mo> -- Learn reads it 'times open paren' (Elite 6.3.CQ3, 2026-11-20)")
        if _SINGLE_ARG_MN.search(m):
            errors.append(f"expressions[{idx}]: single <mn> argument after a command -- Learn drops the "
                          f"parentheses ('of 0.7000'); put '(' in the name's <mtext> with aria-label '... open paren' and ')' in "
                          f"an <mtext> labelled 'close paren' (2026-11-20)")
        if _OLD_UNIT.search(m):
            errors.append(f"expressions[{idx}]: unit class on an <mrow> -- Learn reads 'normal' before the "
                          f"unit; use <mi class=\"MathML-Unit\" mathvariant=\"normal\"> after "
                          f"<mo rspace=\"thickmathspace\">&#x2062;</mo> (2026-11-20)")


# --- Hint level rule (Hala 2026-11-20, from VanLehn 2006 and Shute 2008) ---
_HINT_DIV = "<br />\n<br />\n"
_REL = re.compile(r"=|\\le|\\ge|\\lt|\\gt|\\leq|\\geq|<|>|\\ne")
_PCALL = re.compile(r"P\s*\\left|P\s*\(")
_SIMPLE_EVENT = re.compile(r"^\s*X\s*(\\gt|\\ge|\\geq|\\lt|\\le|\\leq|<|>|=)\s*\\variable\[[^\]]+\]\[[^\]]+\]\s*$")
_RESULT_WORDS = re.compile(r"raised to the negative|is the same as the cumulative probability through|"
                           r"so evaluate|which gives|the answer is", re.I)


def _hint_body(h):
    parts = (h or "").split(_HINT_DIV)
    return parts[-1] if len(parts) > 1 else (h or "")


def _words(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = re.sub(r"&[a-z]+;|&#\d+;", " ", s)
    return re.findall(r"[a-z0-9@\[\]\.]+", s.lower())


def _runs(ws, n=6):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def check_hint_level(q, errors, warnings):
    """The Hint is the first, weakest level of help: it points to the idea and states it in general
    form; it never applies the idea to this question (Hala 2026-11-20; VanLehn 2006 'How to hint the
    next step': Point, Teach, Bottom-out; Shute 2008 Table 1 p. 160, Table 3 p. 179). Applying it is
    the Step-By-Step's job; the finished work is the Solution's.
    ERROR: a hint shows an expression that rewrites this question's probability (two P(...) with a
           version value, or 1 - P(...): P(X < 4) = P(X <= 3), P(X >= 5) = 1 - P(X <= 4)),
           or a result phrase ('raised to the negative ...', 'so evaluate ...').
    WARN:  a hint expression puts a version value into a relation (other than the plain event
           X > value), or a hint shares a run of 6+ words with the correct choice; wrong-answer
           feedback that shares 6+ words with the correct choice (feedback states the rule, not
           the deciding fact)."""
    ev = {e.get("index"): (e.get("value") or "") for e in (q.get("expressions") or []) if isinstance(e, dict)}
    stem_runs = _runs(_words(q.get("questionStatement") or ""))
    for si, s in enumerate(q.get("steps") or []):
        if not isinstance(s, dict):
            continue
        body = _hint_body(s.get("hint") or "")
        if body.strip():
            for k in sorted({int(x) for x in re.findall(r"@Expression\[(\d+)\]", body)}):
                v = ev.get(k, "")
                if "\\variable" not in v or not _REL.search(v):
                    continue
                if len(_PCALL.findall(v)) >= 2 or re.search(r"1\s*-\s*P", v):
                    errors.append(f"steps[{si}].hint: @Expression[{k}] ({v[:60]}) rewrites or evaluates this "
                                  f"question's probability -- that is the Step-By-Step/Solution's work. Give the "
                                  f"rule in general form with letters (hint level rule, 2026-11-20)")
                elif not _SIMPLE_EVENT.match(v):
                    warnings.append(f"steps[{si}].hint: @Expression[{k}] ({v[:60]}) puts this question's value in "
                                    f"a relation -- a hint gives the general form only (hint level rule, 2026-11-20)")
            m = _RESULT_WORDS.search(re.sub(r"<[^>]+>", " ", body))
            if m:
                errors.append(f"steps[{si}].hint: '{m.group(0)}' hands over the step's result -- a hint names the "
                              f"idea, it does not apply it (hint level rule, 2026-11-20)")
        answers = [a for a in (s.get("answers") or []) if isinstance(a, dict)]
        correct = [a for a in answers if a.get("isCorrect") or a.get("credit") == 100]
        if len(answers) < 2:
            continue
        for c in correct:
            cr = _runs(_words(c.get("text") or "")) - stem_runs
            if not cr:
                continue
            if body.strip() and cr & _runs(_words(body)):
                warnings.append(f"steps[{si}].hint shares 6+ words with the correct choice "
                                f"('{sorted(cr & _runs(_words(body)))[0]}') (hint level rule, 2026-11-20)")
            for ai, a in enumerate(answers):
                if a is c:
                    continue
                hit = cr & _runs(_words(a.get("explainError") or ""))
                if hit:
                    warnings.append(f"steps[{si}].answers[{ai}].explainError shares 6+ words with the correct choice "
                                    f"('{sorted(hit)[0]}') -- feedback explains the mistake by the rule, not by "
                                    f"the deciding fact (hint level rule, 2026-11-20)")


_COND_SOL = [
    # sample mean: n >= 30 (the Central Limit Theorem condition)
    ("n >= 30", re.compile(r"n\s*(?:=\s*[^\s<>]{1,30}\s*)?(?:\\geq?|&ge;|≥)\s*\{?30\b")),
    # sample proportion / normal approximation to the binomial: np >= 10 (or 5) and n(1-p) >= 10
    ("np >= 10", re.compile(r"n\s*\\?(?:hat\{?p\}?|p)\s*(?:=\s*[^\s<>]{1,30}\s*)?(?:\\geq?|&ge;|≥)\s*\{?(?:10|5)\b")),
]
_COND_HINT = re.compile(r"(?:\\geq?|&ge;|≥)\s*\{?(?:30|10|5)\b|approximately normal when|Central Limit")


def check_hint_names_condition(q, warnings):
    """A Solution that checks a condition before it uses a method has a Hint that names the condition in
    general form (hint level rule part 5, Hala 2026-12-08, from Elite's 7.2.RD1 note: 'The Solution says
    ... n = 40 >= 30, a normal approximation can be applied ... The Hint doesn't mention this
    condition'). WARN when the Solution states n >= 30 or np >= 10 and the Hint body has no
    condition. Only free-response steps with a Hint body are checked: there the condition is a
    precondition for the calculation. In a multiple-choice step that ASKS whether the conditions hold
    (7.3.CQ2 P3, 8.4.TH4 P2, 10.4.CQ1-3_elite, 6.5.CQ6_compare), the Hint points to the conditions and
    stating the cut-off would hand over the answer, so those are left to the walk."""
    ev = {e.get("index"): (e.get("value") or "") for e in (q.get("expressions") or []) if isinstance(e, dict)}

    def expand(t):
        return re.sub(r"@Expression\[(\d+)\]", lambda m: " " + ev.get(int(m.group(1)), "") + " ", t or "")
    for si, s in enumerate(q.get("steps") or []):
        if not isinstance(s, dict):
            continue
        body = _hint_body(s.get("hint") or "")
        if not body.strip() or (s.get("answerType") or q.get("answerType")) != "freeResponse":
            continue
        # strip tags BEFORE expanding: an expression such as P(x-bar < 3126) holds a '<' that would
        # otherwise swallow the text up to the next '>' (it hid 7.2.RD2's condition sentence)
        sol = re.sub(r"<style.*?</style>", " ", s.get("solution") or "", flags=re.S)
        sol = expand(re.sub(r"<[^>]+>", " ", sol))
        hit = next((name for name, pat in _COND_SOL if pat.search(sol)), None)
        if hit and not _COND_HINT.search(expand(body)):
            warnings.append(f"steps[{si}].hint: the Solution checks the condition {hit} but the Hint does not name "
                            f"it -- add the condition in general form, e.g. 'Recall that when the population is "
                            f"not normal, the distribution of sample means is approximately normal when n >= 30.' "
                            f"(hint level rule part 5, 2026-12-08)")


def check_header_paraphrase_repeats(q, warnings):
    """The tutor header's opening line paraphrases the QUESTION only and does not re-describe the
    scenario (TUTOR_HEADER_STANDARD 1a). 6.5.CQ4 opened 'You were asked to critique a student's
    normal approximation of P(X >= 52) ...' and the setup below said 'A student approximates
    P(X >= 52)'; 6.5.CQ3 named the event twice (Elite, 2026-11-19). Flags a probability statement
    (P(...)) that sits in both the opening line and the setup below it. A given such as '95%' or
    'H0: rho = 0' named in both is left alone: the setup is copied as is and the paraphrase may
    name what the question is about."""
    E = {e.get("index"): (e.get("value") or "") for e in q.get("expressions") or [] if isinstance(e, dict)}

    def is_prob(i):
        return re.match(r'\s*P\s*\\left\s*\(|\s*P\s*\(', E.get(int(i), "")) is not None
    for label, st in _iter_steps(q):
        for k in ("hint", "solution", "explainError"):
            t = st.get(k) or ""
            m = re.match(r'\s*You were asked to(.*?)<br\s*/?>\s*<br\s*/?>(.*?)(?:<br\s*/?>\s*(?:&nbsp;\s*)?<br\s*/?>|<hr\b|\Z)',
                         t, re.S)
            if not m:
                continue
            both = sorted((i for i in set(re.findall(r'@Expression\[(\d+)\]', m.group(1)))
                           & set(re.findall(r'@Expression\[(\d+)\]', m.group(2))) if is_prob(i)), key=int)
            if both:
                warnings.append(f"{label}.{k}: the header's opening line repeats @Expression[{both[0]}], which the "
                                f"setup below also gives -- paraphrase the question only (Elite, 6.5.CQ4, "
                                f"2026-11-19; TUTOR_HEADER_STANDARD 1a)")
                break


def check_double_break_nbsp(q, warnings):
    """'<br /><br />&nbsp;' before a centred block renders two blank lines; the house lead is
    '<br />&nbsp;' (div-spacing). The S0 check caught '<br /><br />' straight before a <div> but not
    this form, which shipped in 6.5.CQ7, RD2 and RD3 (Elite, 'double spaces', 2026-11-19)."""
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or label.startswith("variables["):
            continue
        n = len(re.findall(r'<br\s*/?>[^\S\n]*<br\s*/?>[^\S\n]*&nbsp;\s*<div\b', text))
        if n:
            warnings.append(f"{label}: {n} '<br /><br />&nbsp;' before a <div> -- two blank lines; use "
                            f"'<br />&nbsp;' (Elite, 6.5.CQ7, 2026-11-19; div-spacing)")


_SR_DIV = re.compile(r'<div class="sr-only"([^>]*)>([^<]{60,})</div>')


def check_sr_desc_in_nowrap(q, warnings):
    """A figure description must be able to wrap: in 6.2.CQ2 the three-curve row is white-space:nowrap
    and each curve's sr-only description sat inside it, so a reviewer's 'show sr-only text' pushed the
    curves out of view (Elite, 2026-11-19). The description carries white-space:normal there."""
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or 'white-space:nowrap' not in text or 'sr-only' not in text:
            continue
        for m in _SR_DIV.finditer(text):
            if 'white-space:normal' in m.group(1):
                continue
            opens = [x.start() for x in re.finditer(r'<div style="[^"]*white-space:nowrap', text[:m.start()])]
            if not opens:
                continue
            before = text[opens[-1]:m.start()]
            if before.count('<div') > before.count('</div>'):
                warnings.append(f"{label}: a figure description sits inside a white-space:nowrap row -- add "
                                f"style=\"white-space:normal\" to its sr-only div (Elite, 6.2.CQ2, 2026-11-19)")
                break


def _svg_cells(q):
    for vi, v in enumerate(q.get("variables") or []):
        for ri, row in enumerate((v or {}).get("set") or []):
            for ci, cell in enumerate(row or []):
                if isinstance(cell, str) and '<svg' in cell:
                    yield (vi, ci), ri, cell


def check_shaded_region_visible(q, warnings):
    """A shaded area under a curve that is only a few units tall cannot be seen (6.2.CQ9 at
    z = -3.00: 1.2 of 226 units; Elite, 2026-11-19). It gets an outline and an arrow pointing to it
    with its value. Flags a filled region under 3 units tall in a figure with no arrowhead."""
    bad = {}
    for col, ri, svg in _svg_cells(q):
        if '<polygon' in svg or 'marker-end' in svg:
            continue
        for m in re.finditer(r'<path\b([^>]*)>', svg):
            a = m.group(1)
            fill = re.search(r'fill="([^"]+)"', a)
            d = re.search(r'\sd="([^"]+)"', a)
            if not fill or not d or fill.group(1) in ('none', '#ffffff', '#fff', 'white'):
                continue
            ys = [float(y) for y in re.findall(r'-?\d+(?:\.\d+)?[ ,]+(-?\d+(?:\.\d+)?)', d.group(1))]
            if len(ys) > 3 and max(ys) - min(ys) < 3:
                bad.setdefault(col, []).append(ri + 1)
                break
    for (vi, ci), rows in bad.items():
        warnings.append(f"variables[{vi}] column {ci}: the shaded region cannot be seen (under 3 units tall) in "
                        f"versions {rows[:8]} -- outline it and point an arrow at it with its value (Elite, "
                        f"6.2.CQ9, 2026-11-19)")


def check_legend_clear_of_lines(q, warnings):
    """A legend box sits clear of the plot: top-right only when nothing crosses it, otherwise below
    the axis (STAT SVG rule, ACCESSIBILITY_MARKUP_STANDARDS). 6.5.CQ2_compare's legend crossed the
    dashed boundary line in 16 of 22 versions (Elite, 2026-11-19). Flags a vertical dashed line that
    passes through a white legend box."""
    bad = []
    for col, ri, svg in _svg_cells(q):
        boxes = [tuple(map(float, b)) for b in re.findall(
            r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="(?:#ffffff|#fff|white)"', svg)]
        boxes = [b for b in boxes if b[2] > 60]
        for ln in re.finditer(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"[^>]*stroke-dasharray', svg):
            x1, y1, x2, y2 = map(float, ln.groups())
            if abs(x1 - x2) > 0.5:
                continue
            lo, hi = min(y1, y2), max(y1, y2)
            if any(bx <= x1 <= bx + bw and lo < by + bh and hi > by for bx, by, bw, bh in boxes):
                bad.append(ri + 1)
                break
    if bad:
        warnings.append(f"figure legend crosses a dashed line in versions {bad[:8]}{' ...' if len(bad) > 8 else ''} "
                        f"-- move the legend below the axis (Elite, 6.5.CQ2_compare, 2026-11-19)")


def check_caption_centered(q, warnings):
    """A visible table caption is centred above the table (Elite, 6.5.RD2/RD3, 2026-11-19: the
    platform sets captions left). Screen-reader-only captions are exempt."""
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or '<caption' not in text:
            continue
        for m in re.finditer(r'<caption([^>]*)>', text):
            a = m.group(1)
            if 'clip' in a or 'sr-only' in a or 'text-align:center' in a.replace(' ', ''):
                continue
            warnings.append(f"{label}: a visible table caption is not centred -- write "
                            f"<caption style=\"text-align:center\"> (Elite, 6.5.RD2, 2026-11-19)")
            break


_SRC_LINE = re.compile(r'Sources?:\s*(.*?)(?=</em>|</small>|</p>|</div>|$)', re.S)   # "Sources:" too (TH9 review R12)
_SRC_MON = r'(?:Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)\.?'
_SRC_ACCESS = re.compile(r'\(\s*\d{1,2}\s+' + _SRC_MON + r'\s+\d{4}\s*\)\.?\s*$')
_SRC_TITLE = re.compile(r'(?:&ldquo;|“|")[^"”]+?(?:&rdquo;|”|")')


def check_source_line_form(q, warnings):
    """A real-data source line follows the book's citation pattern (Hala, 2026-12-03):
    Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).
    With no person as author, the organization takes the author's place. Checks the two parts
    every such line has: a quoted title and the access date in brackets at the end."""
    for label, text in _iter_text_fields(q):
        if not isinstance(text, str) or not re.search(r'Sources?:', text):
            continue
        for m in _SRC_LINE.finditer(text):
            line = re.sub(r'<[^>]+>', '', m.group(1)).strip()
            if not line:
                continue
            miss = []
            if not _SRC_TITLE.search(line):
                miss.append('the quoted title')
            if not _SRC_ACCESS.search(line):
                miss.append('the access date in brackets at the end, e.g. (28 Jan. 2019)')
            if miss:
                warnings.append(f"{label}: the source line lacks {' and '.join(miss)} -- write it in the book's "
                                f"pattern: Source: Last, First. \"Title.\" Publisher. Day Mon. Year. URL (access date). "
                                f"(Hala, 2026-12-03)")
            break


def check_normal_figure_description(q, warnings):
    """A normal-curve figure's description follows Elite's model (6.2.RD1, 2026-11-19): 'A bell-shaped
    normal distribution curve drawn on a horizontal x-axis using a mean of 26.2 minutes and a standard
    deviation of 13.2 minutes, with the values 26.2 and 45 labeled on the axis. A dashed vertical line
    marks the mean at 26.2, and a red tick mark marks 45. The area under the curve to the right of 45
    is shaded blue.' Flags a normal curve on an x-axis (not the standard normal z-axis, whose standard
    deviation is 1 by definition) whose description never gives the standard deviation."""
    rows = []
    for col, ri, svg in _svg_cells(q):
        dm = re.search(r'<div class="sr-only"[^>]*>(.*?)</div>', svg, re.S)
        if not dm:
            continue
        d = dm.group(1).lower()
        if ('normal' in d and 'curve' in d and 'standard deviation' not in d and 'binomial' not in d
                and 'standard normal' not in d and not re.search(r'\blabeled z\b|\bz-axis\b|\bz = ', d)):
            rows.append(ri + 1)
    if rows:
        warnings.append(f"normal-curve description(s) never give the standard deviation in versions {rows[:8]} -- "
                        f"use Elite's model: shape, axis, mean and standard deviation, labeled values, dashed "
                        f"mean line, marker, what is shaded and its colour (Elite, 6.2.RD1, 2026-11-19)")



_SRONLY_STYLED = re.compile(r'<(?:span|div|caption|p)\b(?=[^<>]*class=\\*"sr-only\\*")(?=[^<>]*\sstyle=)[^<>]*>', re.I)


_FN_MROW_PAREN = re.compile(
    r'(?:<mrow\b[^>]*aria-label="[^"]*"[^>]*>\s*<mtext>[A-Za-z][A-Za-z0-9.]*</mtext>\s*</mrow>'
    r'|<mi\b[^>]*>[A-Za-z]{2,}</mi>)(?:\s*</mrow>)*\s*<mrow\b[^>]*>\s*<mo\b[^>]*>\(</mo>')


def check_function_mrow_paren(data, errors):
    """A function name followed by an opening <mrow> that holds '(' with no <mo>&#x2061;</mo>. Learn reads
    'NORM dot DIST times open paren ... SQRT times open paren' (7.3.RD1/RD2, Learn walk 2026-11-23); R cards
    where '(' follows the name directly (pnorm(...), dbinom(...)) read correctly. Put <mo>&#x2061;</mo>
    between the name and the group."""
    for e in data.get("expressions") or []:
        if isinstance(e, dict) and _FN_MROW_PAREN.search(str(e.get("mathml") or "")):
            errors.append(f"expressions[{e.get('index')}]: a function name is followed by a group that opens "
                          f"with '(' and no <mo>&#x2061;</mo> -- Learn reads 'times open paren' (7.3.RD1, 2026-11-23)")


_EXPR_FOUR_DIGIT_COMMA = re.compile(r'(?<![\d{},])\d\{,\}\d{3}(?![\d{]|\{,\})')


def check_expression_four_digit_comma(data, errors):
    """A number under 10,000 takes no comma separator (Elite, 2.2.RD2, 2026-09-25) -- inside an expression
    too: '6{,}010' shows students '6,010'. check_lesson22_review only read plain text, so six such
    expressions reached Learn (1.5.RD1, 5.4.RD2, 7.1.RD1, 8.4.RD1; found on the Ch4 walk 2026-11-23).
    Write 6010."""
    for e in data.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        m = _EXPR_FOUR_DIGIT_COMMA.search(str(e.get("value") or ""))
        if m:
            errors.append(f"expressions[{e.get('index')}]: '{m.group(0)}' -- a number under 10,000 takes no "
                          f"comma separator, in an expression too (Elite 2.2.RD2; Ch4 walk 2026-11-23)")


_SPEECH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "speech")


def check_function_speech(data, errors):
    """A function name Learn reads as multiplication: 'q norm times open paren 1 minus ...' (BEG4 8.1.RD1,
    Ch8 Learn walk 2026-11-23). Whether MathJax treats a name as a function depends on the argument as well as
    the name (pnorm, sqrt, RND read 'of' in one formula and 'times' in another), so no regex can tell. This
    asks the same speech engine Learn runs (speech/fn_speech.mjs, MathJax 4.1.0; its speech for 8.1.RD1 matched
    the Learn page word for word) and reports only names where <mo>&#x2061;</mo> after the name turns
    'times' into 'of' and changes nothing else. Skipped, with a note, when node or the engine is missing
    (npm install in scripts/speech once)."""
    import shutil, subprocess
    node = shutil.which("node")
    if not node or not os.path.isdir(os.path.join(_SPEECH_DIR, "node_modules", "speech-rule-engine")):
        NOTES.append("function-speech check skipped: run 'npm install' in "
                     "hawkes-beg-authoring-rules/scripts/speech (needs node)")
        return
    try:
        r = subprocess.run([node, os.path.join(_SPEECH_DIR, "fn_speech.mjs")], input=json.dumps(data),
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
        found = json.loads(r.stdout or "[]")
    except Exception as exc:  # the check must never hide the rest of the report
        NOTES.append(f"function-speech check could not run: {exc}")
        return
    for f in found:
        errors.append(f"{f['where']}: Learn reads '{f['name']} times open paren' -- put <mo>&#x2061;</mo> between "
                      f"'{f['name']}' and '(' (reads '{f['name']} of open paren'; BEG4 8.1.RD1, 2026-11-23)")


def check_sronly_no_inline_style(data, errors):
    """An element with class="sr-only" carries no inline style: the class does the hiding (Learn's
    .sr-only measured working, FIGURE_STANDARD). Elite 6.4.CQ5, 2026-11-23 asked for
    <span aria-hidden="true">75<sup>th</sup></span><span class="sr-only">seventy-fifth</span>; Hala chose
    class-only the same day (1,493 styled spans in 59 BEG4 files cleaned). Captions and cells that hide
    themselves with a style and NO class (a11y_table.SR_STYLE) are a different pattern and pass."""
    for label, text in _iter_text_fields(data):
        if isinstance(text, str) and _SRONLY_STYLED.search(text):
            errors.append(f"{label}: an sr-only element also carries an inline style -- use "
                          f"class=\"sr-only\" alone (Elite 6.4.CQ5, 2026-11-23)")


# --- QB editor and screen-reader checks (Hala 2026-11-23: "why does this keep happening") ---
# Elite reviews in the QB editor and with a screen reader; we tested the stored MathML and Learn.
# These five checks cover what that gap let through, one Elite note at a time.

_LT_TAG = re.compile(r'<(?=[A-Za-z!/?])')
_TEXT_VAR = re.compile(r'@Variable\.([A-Za-z0-9_]+)\[([A-Z]+)\]')
_NUM_CELL = re.compile(r'^\s*(?:[-−]\s*)?\$?(?:\d[\d,]*(?:\.\d+)?|\.\d+)\s*%?\s*$')
_SPLIT_NAME_PAREN = re.compile(
    r'(?:<m(?:i|text)\b[^>]*>[A-Za-z]+</m(?:i|text)>){2,}(?:</mrow>)*(?:<mrow\b[^>]*>)?<mo\b[^>]*>\(</mo>'
    r'(?:<mrow\b[^>]*>)?<m(?:n|i|text)\b[^>]*>[^<]*</m(?:n|i|text)>(?:</mrow>)?<mo\b[^>]*>\)</mo>')
_CARD_LABEL_BEFORE = re.compile(
    r'(?:</b>|\b(?:Value(?:\s*\d)?|Mean|Std\.\s*Dev\.|Standard deviation|SD|Lower|Upper|Lambda|Trials|'
    r'Successes|df|x value|Lower x value|Upper x value))\s*$', re.I)


def _col_letters(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def check_latex_tag_lt(data, errors):
    """A '<' straight before a letter in an expression's LaTeX. QB's Expression Builder holds the LaTeX as
    HTML, reads '<X' as the start of a tag and drops the rest: in 6.3.CQ3 Step 2 the Builder showed
    'P\\left( [V[C]] V[D]\\right)= [V[I]]' -- the '< X <' gone and V[D] turned into typed text (Elite
    2026-11-23: 'the variable is written manually'). Learn reads the stored MathML, so the walk never sees
    it. Write \\lt (and \\gt), as Elite's own questions do (8.5.CQ2, 10.3.CQ6)."""
    for e in data.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        v = re.sub(r'<br\s*/?>', '', str(e.get("value") or ""))
        if _LT_TAG.search(v):
            errors.append(f"expressions[{e.get('index')}]: '<' before a letter in the LaTeX "
                          f"({v[max(0, _LT_TAG.search(v).start() - 15):_LT_TAG.search(v).start() + 15]!r}) -- QB's "
                          f"Expression Builder reads it as an HTML tag and turns the next variable into typed text; "
                          f"write \\lt (Elite 6.3.CQ3, 2026-11-23)")


def _set_columns(data):
    """{(name, letter): [cell per row]} for every Set variable."""
    cols = {}
    for v in data.get("variables") or []:
        if not isinstance(v, dict):
            continue
        rows = v.get("set") or []
        width = max((len(r or []) for r in rows), default=0)
        for c in range(width):
            cols[(v.get("name"), _col_letters(c))] = [
                (r[c] if r and c < len(r) else "") for r in rows]
    return cols


_HIDDEN_CODE = re.compile(r'<span aria-hidden="true">(?:(?!</span>).)*?<code>(?:(?!</span>).)*?</span>'
                          # the other tag order, <code><span aria-hidden>..</span> (A7, Ch8 tech block walk, Hala 2026-12-15)
                          r'|<code[^>]*>\s*<span aria-hidden="true">(?:(?!</span>).)*?</span>', re.S)


def _in_hidden_code(text, pos):
    """Is pos inside an aria-hidden span holding a typed <code> command (a tech block's visible command, whose
    spoken twin is the sr-only line)? There a value is plain typed text: math would be a Tab stop NVDA cannot
    read (axe aria-hidden-focus). Hala 'Yes, allow both' 2026-12-14 (H)."""
    return any(m.start() < pos < m.end() for m in _HIDDEN_CODE.finditer(text))


def check_text_variable_number(data, errors):
    """A plain-text @Variable whose cells are all numbers. House rule: every number goes in the Expression
    Builder. 6.3's Table-tab caption ('the row z = @Variable.V[S] in column @Variable.V[T] ...') held
    three per lookup and nothing caught it because the caption is screen-reader-only (Elite 6.3.CQ3,
    2026-11-22). Figures, tables and word cells are not numbers, so they pass."""
    cols = _set_columns(data)
    fields = list(_iter_text_fields(data))
    for si, step in enumerate(data.get("steps") or []):
        for ai, a in enumerate((step or {}).get("answers") or []):
            if isinstance(a, dict):
                for k in ("text", "prefix", "suffix"):
                    if isinstance(a.get(k), str):
                        fields.append((f"steps[{si}].answers[{ai}].{k}", a[k]))
    seen = set()
    for label, text in fields:
        if not isinstance(text, str) or label.startswith("variables"):
            continue
        for m in _TEXT_VAR.finditer(text):
            pre = text[:m.start()]
            if max(pre.rfind('<td'), pre.rfind('<th')) > max(pre.rfind('</td>'), pre.rfind('</th>')):
                continue   # lookup-table cells stay plain, like the static z-table (open question to Hala)
            if _in_hidden_code(text, m.start()):
                continue   # a value typed in an aria-hidden command: its spoken twin carries the math (H, Hala 2026-12-14)
            key = (m.group(1), m.group(2))
            cells = [str(c) for c in cols.get(key, []) if str(c).strip() != ""]
            if cells and all(re.fullmatch(r"\s*(1[89]|20)\d\d\s*", c) for c in cells):
                continue   # a year stays plain text (rule 2026-10-08; Hala 2026-11-24 "yes year in text")
            if cells and all(_NUM_CELL.match(c) for c in cells) and (label, key) not in seen:
                seen.add((label, key))
                errors.append(f"{label}: @Variable.{key[0]}[{key[1]}] holds a number ({cells[0]!r}) but sits in "
                              f"plain text -- put it in a math expression from the variable manager "
                              f"(Elite 6.3.CQ3, 2026-11-22)")


_YEAR_LEAD = r'(?:\b(?:[Ii]n|[Ss]ince|[Dd]uring|[Yy]ears?|[Ff]rom|[Bb]etween|[Uu]sing)|[”"]|&rdquo;|&#8221;)[\s,]*(?:<[^>]+>)*\s*'


def check_year_in_math(data, errors):
    """An expression that holds only a year (1800-2099), shown where the sentence reads it as a year. Years are
    plain text, even from a variable (Hala 2026-11-24, 3.3.RD1_v1). 'from 1995 calories' and other counts pass."""
    cols = _set_columns(data)
    isy = lambda c: re.fullmatch(r"\s*(?:1[89]|20)\d\d\s*", str(c))
    body = json.dumps([t for _, t in _iter_text_fields(data)], ensure_ascii=False).replace('\\"', '"').replace("&nbsp;", " ")
    for e in data.get("expressions") or []:
        v = str(e.get("value", "")).strip()
        m = re.fullmatch(r"\\variable\[(\w+)\]\[([A-Z]+)\]", v)
        cells = [c for c in cols.get(m.groups(), []) if str(c).strip()] if m else [v]
        if not cells or not all(isy(c) for c in cells):
            continue
        ref = r"@Expression\[%s\]" % e.get("index")
        # a round number before a plural noun is a count ('in 2000 trials')
        count = r"(?!(?:<[^>]+>|\s)*(?:[a-z]+s\b|people\b))" if all(int(str(c)) % 100 == 0 for c in cells) else ""
        if re.search(_YEAR_LEAD + ref + count, body) or re.search(r"(?:\b[Tt]he|\bon|,)\s+" + ref + r"\s+[A-Z]", body) \
                or re.search(r"\b[Ff]rom\s+@Expression\[\d+\]\s+to\s+" + ref + r"(?=[.,;])", body):
            errors.append(f"expressions[{e.get('index')}] holds only a year ({str(cells[0]).strip()}) -- years are plain "
                          f"text, not math (Hala 2026-11-24)")


def check_card_label_value(data, errors):
    """In a technology card a field label runs straight into its value: 'enter Mean 216 and Std. Dev. 25',
    'Value 1 7 Value 2 9'. A screen reader runs them together (Elite 6.3.CQ6/CQ7, 2026-11-23: 'check these
    in all areas'). Link them: 'Mean is 216', 'Value 1 is 7 and Value 2 is 9'. Widens check_card_field_is,
    which covered only the Hawkes card and only warned."""
    for label, text in _iter_text_fields(data):
        for m in card_label_runs(text):
            plain = _plain(text[max(0, m - 60):m + 16])
            errors.append(f"{label}: a card field runs into its value ({plain[-60:]!r}) -- write "
                          f"'<b>Field</b> is value' (Elite 6.3.CQ6/CQ7, 2026-11-23)")


_CARD_FIELD = (r'Value(?:\s*\d)?|Mean(?:\s*\(lambda\))?|Std\.\s*Dev\.|Standard deviation|(?:stdev\s*)?S T dev(?: p)?|'
               r'number of (?:successes|trials)|trials|(?:success|event) probability|No\.\s*of\s*Trials|'
               r'Prob\.\s*of\s*Success|P\(Success\)|N|DF\s*\(\s*\S+\s*\)|degrees of freedom|df|'
               r'(?:lower|upper) endpoint|critical value|Population [Ss]ize(?:\s*\(\s*N\s*\))?|'
               r'Event count in population\s*\(\s*M\s*\)|Sample [Ss]ize(?:\s*\(\s*n\s*\))?|Sample Mean|'
               r'Sample Average|Pop\.\s*S\.d\.|Population Standard Deviation|x value|Lower x value|Upper x value|'
               r'Area in the left tail|Probability|Lambda|Trials|Successes|'
               # TI-84 fields whose keys are kbd twins (8.1 walk PLATFORM-4, 2026-12-05)
               r'area(?<!the area)(?<!with area)|C[- ]Level|mu|sigma|'
               # BEG4 Ch5 walk CT6 (5.2-T3, Hala 2026-12-05 'Yes'): TI 'the probability of success 0.3', SPSS
               # 'then the number of trials 8', Excel column-A labels 'x (successes) 1 in row 1'
               r'probability of success|[A-Za-z]\s*\((?:successes|trials|success prob[^)]*)\)')   # 'type the area 0.95', 'the z-score with area 0.95' are not fields
_CARD_LABEL_RUN = re.compile(
    r'(?:(?:(?:^|\b)(?:enter|set|input|type|fill in|and|with|choose|read|then)|[,;:])\s+|\u2014\s*)(?:the\s+)?(?:%s)\s*$' % _CARD_FIELD,
    re.I)


def card_label_runs(text):
    """Positions of @Expression[n] inside a technology card (from its 'Tool &middot; ...' header to the
    end of its steps list) that follow a field label right after an entry verb or a list separator:
    'enter Mean @E', ', Standard deviation @E', 'Result: critical value @E'. Prose such as 'for the
    critical value @E' or 'a random variable with mean @E' is not a field entry and is left alone."""
    if not isinstance(text, str) or '&middot;' not in text:
        return []
    spans = []
    for h in re.finditer(r'&middot;', text):
        end = text.find('</ol>', h.end())
        spans.append((h.end(), end if end >= 0 else len(text)))
    out = []
    # a value may also be a plain-text variable whose cell holds math plus words ("110 (the standard
    # error)", 7.2.CQ3 Minitab card, Learn walk 2026-11-23)
    for m in re.finditer(r'@Expression\[\d+\]|@Variable\.[A-Za-z0-9_]+\[[A-Z]+\]', text):
        if not any(a <= m.start() < b for a, b in spans):
            continue
        # read a key with a spoken twin once: drop the aria-hidden copy, keep the sr-only words
        raw = re.sub(r'<span aria-hidden="true">(?:(?!</span>).)*</span>', '', text[max(0, m.start() - 600):m.start()], flags=re.S)
        pre = _plain(raw).replace(' ', ' ')
        pre = re.sub(r'\s+', ' ', pre)
        if re.search(r'variable with mean\s*$', pre, re.I):
            continue
        if _CARD_LABEL_RUN.search(pre):
            out.append(m.start())
    return out


def check_split_function_name(data, errors):
    """A function name built from two or more tokens ('inv' + 'Norm') with ONE argument in parentheses:
    Learn reads 'inv norm times 0.2500' (Elite 6.4.RD4, 2026-11-23). Measured with speech-rule-engine
    (MathJax 4.1 ClearSpeak) 2026-11-23: several arguments read 'p norm of open paren ...', a bare
    'normalcdf(' reads 'open paren' -- only the one-argument form says 'times', and adding
    <mo>&#x2061;</mo> alone drops the parentheses ('inv Norm equals'). Use the tested form from
    check_learn_speech_forms: '(' inside the name's text with aria-label '... open paren', the argument,
    then ')' in an <mtext> labelled 'close paren'."""
    for e in data.get("expressions") or []:
        if not isinstance(e, dict):
            continue
        m = re.sub(r'>\s+<', '><', str(e.get("mathml") or ""))
        if _SPLIT_NAME_PAREN.search(m):
            errors.append(f"expressions[{e.get('index')}]: a function name in pieces takes one argument in "
                          f"parentheses -- Learn reads 'inv norm times 0.2500'; hold '(' in the name's text with "
                          f"aria-label '... open paren' and ')' labelled 'close paren' (Elite 6.4.RD4, 2026-11-23)")


def check_variable_columns(data, errors):
    """Empty, repeated and unused columns in the variable manager (Elite 6.4.CQ5, RD2, RD4-RD6, 2026-11-23).
    A column is used when a used place names it: question text, tutors, answers, visuals, another
    column's cell, or an expression that one of those shows. A column named only by expressions that
    nothing shows is unused (6.4.CQ5 column K)."""
    cols = _set_columns(data)
    if not cols:
        return
    body = {k: v for k, v in data.items() if k not in ("variables", "expressions")}
    shown_text = json.dumps(body, ensure_ascii=False)
    var_text = json.dumps(data.get("variables") or [], ensure_ascii=False)
    exprs = {e.get("index"): e for e in data.get("expressions") or [] if isinstance(e, dict)}
    used_ex = {int(n) for n in re.findall(r'@Expression\[(\d+)\]', shown_text + var_text)}
    refs = shown_text + var_text + "".join(
        str(exprs[i].get("value", "")) + str(exprs[i].get("mathml", "")) for i in used_ex if i in exprs)
    names = {k[0] for k in cols}
    by_values = {}
    for (name, col), cells in cols.items():
        tag = f"variables {name}[{col}]"
        if all(str(c).strip() == "" for c in cells):
            errors.append(f"{tag}: empty column -- remove it (Elite 6.4.RD2, 2026-11-23)")
            continue
        sig = (name, tuple(str(c) for c in cells))
        if sig in by_values:
            errors.append(f"{tag}: repeats column {by_values[sig]} in every version -- point the references "
                          f"at one column and remove the other (Elite 6.4.RD2, 2026-11-23)")
        else:
            by_values[sig] = col
        pat = re.compile(r'(?:@Variable\.%s\[%s\]|\\\\?variable\[%s\]\[%s\])'
                         % (re.escape(name), col, re.escape(name), col))
        if not pat.search(refs):
            errors.append(f"{tag}: not used anywhere the student sees (cells like {str(cells[0])[:30]!r}) -- "
                          f"remove it (Elite 6.4.CQ5, 2026-11-23)")


def run_checks(data):
    """Every check this validator has, for one question: (errors, warnings, notes).

    The single entry point. check_lesson.py used to call three of the check
    groups by hand and so never ran the ~60 others main() calls -- the
    static-text, arithmetic and tolerance rules among them -- and reported
    "0 errors" on BEG 4e Chapter 6 while this file found 104 (2026-10-28).
    Anything that runs checks goes through here, so a new check reaches every
    caller the day it is added.
    """
    del NOTES[:]
    errors, warnings = [], []

    for field in REQUIRED:
        if field not in data:
            errors.append(f"missing required field: {field}")

    # Elite kept raising these after the check existed, as a WARN nobody had to act on (tracker notes
    # read 2026-12-16: 533 notes, 157 kinds). For BEG 4e they are ERRORs; other books keep them as WARNs
    # until their own rebuild walks (Hala 'Yes, the 13 now', 2026-12-16).
    elite_promoted = errors if str(data.get("name") or "").startswith("BEG 4e") else warnings
    check_textbox_size(data, errors)
    check_answer_order_lock(data, errors, warnings, NOTES)
    check_decimal_accuracy(data, errors)
    check_tolerance(data, errors, warnings, NOTES)
    check_written_but_unenforced(data, warnings)
    check_prose_mathml(data, warnings)
    check_formula_twin(data, errors)
    check_table_cell_expressions(data, errors)
    check_interval_bounds_built(data, errors)
    check_unit_suffix_built(data, errors)
    check_copy_data_right(data, errors)
    check_solution_full_stop(data, warnings)
    check_ask_not_repeated(data, warnings)
    check_dash_spacing(data, warnings)
    check_list_break_spacing(data, elite_promoted)
    check_operator_in_prose(data, elite_promoted)
    check_value_mathml_refs_agree(data, errors)
    check_sbs_metadata_textboxsize(data, errors)
    check_expression_mathml(data, errors, warnings)
    check_writer_mode_steps(data, errors)
    check_hint_or_sbs(data, errors)
    check_static_text_in_variables(data, errors)
    check_cv_ratio_level(data, errors, warnings)
    check_empirical_chebyshev(data, errors, warnings)
    check_graph_metadata_strings(data, errors)
    check_solution_arithmetic(data, errors, warnings)
    check_full_precision_note(data, warnings)
    check_expression_variable_chip(data, errors)
    check_rounding_instruction(data, warnings)
    check_outcome_sequence_spoken(data, warnings)
    check_prefix_equals(data, warnings)
    check_block_to_block_gap(data, NOTES)
    check_figure_box_width(data, errors)
    check_sbs_mc_settings(data, warnings)
    check_complement_markup(data, warnings)
    check_ee_formula_inline(data, warnings)
    check_mc_main_with_sbs_mc(data, warnings)
    check_formatted_column_in_mn(data, errors)
    check_portal_spacing(data, errors)
    check_tutor_formula_inline(data, warnings)
    check_var_equals_plain(data, warnings)
    check_article_before_vowel(data, elite_promoted)
    check_factor_dots(data, warnings)
    check_equals_on_rounded(data, warnings)
    check_math_in_card_title(data, errors)
    check_sbs_fr_settings(data, warnings)
    check_table_spacing(data, warnings)
    check_times_between_factors(data, warnings)
    check_dfrac_display_size(data, elite_promoted)
    check_one_calculation_split(data, warnings)
    check_work_once(data, errors)                    # Elite 7.3.RD1/TB9, 2026-12-16
    check_one_correct_shown(data, elite_promoted)    # dual correct answers, 2026-12-16
    check_fr_wrong_answers(data, elite_promoted)
    check_result_before_calculation(data, warnings)
    check_comparison_in_prose(data, warnings)
    check_hint_technology_once(data, warnings)
    check_partly_iterative_table(data, warnings)
    check_table_above_in_header(data, warnings)
    check_function_names_in_html(data, elite_promoted)
    check_single_letter_in_table(data, warnings)
    check_solution_technology_once(data, elite_promoted)
    check_doubled_spacing(data, warnings)
    check_calculator_name_spoken(data, warnings)
    check_units_form(data, errors)
    check_break_after_block_cell(data, errors)
    check_ncr_spoken_one_way(data, warnings)
    check_formula_in_var_tags(data, warnings)
    check_random_variable_stated(data, warnings)
    check_bare_P(data, warnings)
    check_count_without_substitution(data, warnings)
    check_long_expanded_sum(data, warnings)
    check_hint_gives_solution_formula(data, warnings)
    check_correct_option_longest(data, warnings)
    check_wrong_choice_opener(data, warnings)
    check_wrong_choice_length(data, errors)
    check_fr_required_settings(data, errors)
    check_closing_line_both_answers(data, warnings)
    check_constant_column(data, warnings)
    check_bare_menu_arrow(data, elite_promoted)
    check_fr_answer_mathml(data, errors)
    check_part_capitalized(data, warnings)
    check_earlier_value_stated(data, warnings)
    check_negative_columns_lifted(data, warnings)
    check_elite_2026_11_12(data, elite_promoted)
    check_dotted_function_names(data, warnings)
    check_answer_choice_count(data, warnings)

    # --- lesson 3.2 review, 2026-09-18 ---
    check_question_trailing_spacing(data, elite_promoted)
    check_tutor_header_connector(data, warnings)
    check_list_lead_spacer(data, elite_promoted)
    check_mc_closer_shape(data, warnings)
    check_mc_gee_short_fallback(data, warnings)
    check_abbrev_minorm(data, warnings)
    check_subscript_label_size(data, warnings)
    check_thousands_separator(data, NOTES)
    check_lesson22_review(data, NOTES)
    check_letter_pair_spoken(data, warnings)
    check_signed_number_token(data, warnings)
    check_ordinal_spoken(data, warnings)
    check_runtogether_spoken(data, warnings)
    check_twin_parentheses(data, warnings)
    check_parallel_calc_table(data, warnings)
    check_tech_list_name(data, warnings)
    check_var_not_expression(data, errors)
    check_figure_numbers_math(data, errors)
    check_fr_single_variable_plain(data, errors)
    check_counting_notation(data, errors)
    check_formula_then_case(data, warnings)
    check_sbs_header_matches_solution(data, elite_promoted)
    check_display_expression_in_div(data, warnings)

    # --- lesson 5.2 review, 2026-11-06 ---
    check_r_header_spoken(data, elite_promoted)
    check_one_minus_split(data, warnings)
    check_fr_closer_names_quantity(data, warnings)
    check_gee_one_structure(data, warnings)
    check_answer_decimals_stored(data, errors)
    check_fr_gee_banned_opener(data, errors)          # ee-gee-wording, 9.2 walk 2026-12-05

    # --- BEG4 ch5-6 Elite notes and close review, 2026-11-18 ---
    check_mathml_cell_raw_lt(data, errors)
    check_mtext_cell_latex(data, errors)
    check_one_before_plural(data, warnings)
    check_card_field_is(data, warnings)
    check_card_scope(data, errors)                    # Hala 2026-12-08, BEG4 Ch11
    check_figure_shading_description(data, warnings)

    # --- BEG4 Elite notes, 2026-11-19 ---
    check_hint_formula_symbols(data, warnings)
    check_sbs_last_accepts_main(data, warnings)
    check_card_function_one_expression(data, warnings)
    check_learn_speech_forms(data, errors)
    check_hint_level(data, errors, warnings)
    check_hint_names_condition(data, warnings)
    check_header_paraphrase_repeats(data, warnings)
    check_double_break_nbsp(data, warnings)
    check_sr_desc_in_nowrap(data, warnings)
    check_shaded_region_visible(data, warnings)
    check_legend_clear_of_lines(data, warnings)
    check_caption_centered(data, warnings)
    check_source_line_form(data, warnings)
    check_normal_figure_description(data, warnings)

    if data.get("_writerMode") not in ("nativeSynthesis", "multiStepMixed"):
        errors.append(
            f'_writerMode should be "nativeSynthesis" or "multiStepMixed", got '
            f'{data.get("_writerMode")!r}')

    if data.get("iterations"):
        warnings.append("iterations[] is non-empty; Format B usually ships "
                        "empty (writer populates iterations).")

    # Added 2026-08-20 (author): an FR answer carrying textBoxes[] needs the
    # step to say frPattern "multipleAnswers" explicitly — the multiStepMixed
    # default is "multipleTextBoxes", whose collapse drops SEEs and mis-builds
    # the boxes (FORMAT_B_SCHEMA §4; golden shape: TH6). Shipped twice in one
    # day before this check existed.
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        if str(step.get("answerType", "")).lower() != "freeresponse":
            continue
        has_boxes = any(isinstance(a, dict) and a.get("textBoxes")
                        for a in step.get("answers", []) or [])
        if has_boxes and step.get("frPattern") != "multipleAnswers":
            errors.append(
                f'steps[{si}]: an answer carries textBoxes[] but frPattern is '
                f'{step.get("frPattern")!r} — set frPattern "multipleAnswers" '
                f'or the writer collapses the boxes (FORMAT_B_SCHEMA §4, '
                f'TH6 golden shape)')
        # The same collapse on a Step-By-Step sub-step (2026-11-06, BEG3 9.1.14 and 9.1.15,
        # seen in the uploaded copies): with frPattern "multipleTextBoxes" and SEVERAL
        # answers, the writer folds them into ONE answer whose boxes are each answer's
        # first box (technology, table and TI-84 lower endpoints side by side, no
        # prefixes). One answer with several boxes uploads correctly either way.
        for sj, sb in enumerate(step.get("stepByStep") or [], 1):
            if not isinstance(sb, dict) or str(sb.get("answerType", "")).lower() != "freeresponse":
                continue
            sans = [a for a in sb.get("answers", []) or [] if isinstance(a, dict)]
            if (len(sans) > 1 and any(a.get("textBoxes") for a in sans)
                    and sb.get("frPattern") != "multipleAnswers"):
                errors.append(
                    f'steps[{si}].stepByStep[{sj - 1}]: {len(sans)} answers carry textBoxes[] but frPattern '
                    f'is {sb.get("frPattern")!r} -- the writer folds them into ONE answer of mixed boxes; '
                    f'set frPattern "multipleAnswers" (BEG3 9.1.14/9.1.15 upload, 2026-11-06)')

    # A SINGLE-STEP question carries NO questionHeader. QB renders a populated
    # header as its own box above "Step 1 of 1", so the student meets the
    # scenario twice, or meets it split from the ask it belongs to. The scenario
    # and the ask live together in questionStatement, and steps[0] repeats it
    # verbatim -- that is what 290 of the bank's 319 clean single-step questions
    # do. questionHeader is the MULTI-step field: the shared scenario shown above
    # every step's panel.
    #
    # Nothing checked this, and the per-lesson build scripts set
    # "questionHeader": STEM unconditionally, so every single-step question they
    # produced shipped with one -- 70 across BEG3 and BEG4 when this landed.
    # scrape_to_writer.py then carries the field back on from the repo copy, so a
    # re-scrape never washes it out. (2026-08-24.)
    if len(data.get("steps") or []) == 1 and str(data.get("questionHeader") or "").strip():
        errors.append(
            "single-step question carries a questionHeader — QB renders it as a "
            "box above 'Step 1 of 1'. Put the scenario and the ask together in "
            "questionStatement, repeat that string in steps[0].questionStatement, "
            "and leave questionHeader empty (TUTOR_HEADER_STANDARD §1c)")

    check_uuid(errors, "questionId", data.get("questionId"))
    for i, v in enumerate(data.get("variables", []) or []):
        if isinstance(v, dict):
            check_uuid(errors, f"variables[{i}].id", v.get("id"))
    for i, vis in enumerate(data.get("visuals", []) or []):
        if isinstance(vis, dict):
            check_uuid(errors, f"visuals[{i}].graphId", vis.get("graphId"))
    for i, e in enumerate(data.get("expressions", []) or []):
        if isinstance(e, dict):
            check_uuid(errors, f"expressions[{i}].id", e.get("id"))

    # tutor-header standard (the rule that kept getting missed)
    check_tutor_standard(data, errors, warnings)

    # ...and its §1a SHAPE half: the setup is questionHeader COPIED, not re-typed
    check_tutor_shape(data, errors, warnings)

    # house conventions: table format, Copy Data placement, wording, no italics
    check_house_conventions(data, errors, warnings)

    # rules that need the whole question: the hint/solution technology split,
    # and the §4a highlight announcement
    check_cross_field(data, errors, warnings)

    # §2 residual maths. WIRED IN 2026-09-01 — it was defined and never called,
    # registry failure mode #4 ("the gate not actually running"). Elite found
    # the bare "10" in "Rounding to the nearest 10 points" on 6.4.RD2 by eye,
    # which is exactly what this check is for. 36 residues across 7 questions in
    # Chapter 6 on the day it was connected, every one of them an RD.
    check_residual_maths(data, warnings)

    # QB editor + screen-reader checks (Hala 2026-11-23): what Elite kept finding one note at a time
    check_latex_tag_lt(data, errors)
    check_year_in_math(data, errors)
    check_text_variable_number(data, errors)
    check_card_label_value(data, errors)
    check_split_function_name(data, errors)
    check_variable_columns(data, errors)
    check_sronly_no_inline_style(data, errors)
    check_function_mrow_paren(data, errors)
    check_function_speech(data, errors)
    check_expression_four_digit_comma(data, errors)
    return errors, warnings, list(NOTES)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: validate_format_b.py question.json")
    # UTF-8 both ways: the Windows console default (cp1252) cannot read the
    # question files or print U+2212 and friends, and a crash looked exactly
    # like a clean run in a shell loop (BEG 4e 6.2.CQ8-CQ10, 6.4.CQ1, 2026-10-28).
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        sys.exit("FAIL: top level is an array. Format B is a single object "
                 "{...}. (This looks like Format A — scraped output.)")

    errors, warnings, notes = run_checks(data)

    for w in warnings:
        print(f"WARN  {w}")
    # NOTE is advisory: ratchet.py counts only "WARN" lines, so these never
    # block a commit or enter a baseline. Printed last so they read as the
    # editorial pass after the defects.
    for n in notes:
        print(f"NOTE  {n}")
    for e in errors:
        print(f"ERROR {e}")

    tail = f", {len(notes)} note(s)" if notes else ""
    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s){tail} — NOT ready to save.")
        sys.exit(1)
    print(f"\nOK — 0 errors, {len(warnings)} warning(s){tail}. Ready to load.")


if __name__ == "__main__":
    main()
