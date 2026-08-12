"""Screen-reader announcement for HIGHLIGHTED cells in a lookup table.

Companion to `a11y.py` (which labels formula glyphs). This module owns the other
half of the Aug-2026 NVDA findings: a table whose looked-up cell is marked ONLY
by a background colour. Sighted students see teal row + column and a yellow
intersection; a screen-reader student hears an undifferentiated grid of numbers
with nothing saying which cell was looked up or that its value is the one to
carry into the calculation.

WHY REAL TEXT AND NOT `aria-label`
----------------------------------
NOT because QB discards the attribute -- it does not. QB stores `role` and
`aria-*` verbatim, verified 2026-08-12 by typing an `aria-label` into a Solution,
saving, and scraping it back intact (`BEG_4e_3_2_CQ1_elite.json` holds 128 of
each). An earlier version of this docstring cited "48 labels in, 0 stored"; that
measurement is not reproducible and the claim is withdrawn.

The reason is that ARIA did not achieve the announcement. Elite tested 5.2.CQ9
WITH 24 aria-labels in place and reported on 2026-08-06 that "the highlighted
value is still not being announced as highlighted by the screen reader", then
asked for the maths to go consistently through the Expression Builder. Real text
plus `<mark>` is what produced the announcement, and Elite approved that shape on
2026-08-09. See ACCESSIBILITY_MARKUP_STANDARDS.md sections 1a and 4a.

So the announcement is a REAL TEXT NODE, hidden visually by an INLINE `style`
attribute: every screen reader speaks a text node, in every reading mode, with no
attribute support to negotiate. No class name is involved either -- so nothing
depends on the `<style>` block reaching the page.

Degradation is deliberate: with styles disabled (one of the two required test
modes for tutor fields) the sentence becomes VISIBLE, which is why it is written
as ordinary prose that reads correctly out loud. Nothing is lost, nothing looks
broken; pass `visible=True` to render it visibly on purpose.

WHY THE ANNOUNCEMENT SITS BEFORE THE TABLE, NOT ON THE CELL
-----------------------------------------------------------
For the standard normal table the highlight is PER-ITERATION and rides in a
variable column, while the table markup itself is STATIC and shared by every
iteration. There is no per-iteration `<td>` to attach anything to. The sentence
goes where the highlight goes -- the same variable column, injected in the
Solution only -- and names the row, the column and the value.

For a table built per-iteration with a known cell (`cum_binom_table`) the cell
IS addressable, so `mark_cell()` additionally marks it in place: a student
browsing the grid in table-navigation mode then hears "highlighted" on arrival
rather than only in the lead-in sentence. Use both; they serve different reading
modes.
"""
import re
from statistics import NormalDist

_N = NormalDist()

# Inline and class-free visually-hidden. `clip` is deprecated but is
# what older engines honour; `clip-path` covers the current ones.
SR_STYLE = ("position:absolute;width:1px;height:1px;padding:0;margin:-1px;"
            "overflow:hidden;clip:rect(0,0,0,0);clip-path:inset(50%);"
            "white-space:nowrap;border:0;")

# POSITIVE z only. `table_highlight()` parses zstr[:3]/zstr[3], so a negative
# string ('-2.09') silently reads column 0 instead of 9 and highlights the wrong
# cell; the contract is a positive z plus both_tails for the mirrored row.
# Accepting one here would announce a cell that is not the one highlighted --
# strictly worse than the silence this module exists to fix. So: refuse loudly,
# which also turns that long-standing silent mis-highlight into a build error.
_Z = re.compile(r"^(\d)\.(\d)(\d)$")


def sr_only(text, visible=False):
    """A text node the eye skips and the screen reader reads.

    `visible=True` returns the same sentence as ordinary prose -- use it when a
    question would rather state the lookup out loud for everyone (always safe;
    it is the same words either way).
    """
    if visible:
        return '<span>%s</span>' % text
    return '<span style="%s">%s</span>' % (SR_STYLE, text)


def lookup_sentence(row_label, col_label, value, row_name=None, col_name=None,
                    value_name="value to use"):
    """The house sentence for ANY highlighted lookup table.

    `zcell_sentence()` is this with the standard-normal labels filled in; use
    `lookup_sentence()` directly for the binomial, t, and chi-square tables.
    Names are optional -- omit one when the table's own header already says it
    ("column 0.09" reads better than "column .09 = 0.09").
    """
    row = ("%s = %s" % (row_name, row_label)) if row_name else str(row_label)
    col = ("%s = %s" % (col_name, col_label)) if col_name else str(col_label)
    return ("In the table below, the highlighted row is %s and the highlighted "
            "column is %s. Their intersection, %s, is the %s."
            % (row, col, value, value_name))


def _fmt_z(row_tenths):
    """Row label as the table prints it: -2.0 uses the minus-sign entity."""
    v = row_tenths / 10.0
    return ('&#8722;%.1f' % abs(v)) if v < 0 else ('%.1f' % v)


def zcell_sentence(zstr, both_tails=False, area=None):
    """The spoken description of the highlighted cell(s) in the normal table.

    `zstr` is the same string `table_highlight()` takes ('2.09'), POSITIVE --
    `both_tails=True` adds the mirrored -z row, exactly as the highlight does.
    `area` overrides the computed cumulative value; pass it when the question
    shows a rounded value that must match the prose. Returns plain text.
    """
    m = _Z.match(zstr)
    if not m:
        raise ValueError(
            "zstr must be a POSITIVE z like '2.09' (got %r). For a left-tail or "
            "area-between lookup pass the positive z with both_tails=True -- "
            "that is also what table_highlight() expects, and a negative string "
            "silently highlights the wrong column there." % zstr)
    whole, tenth, hund = (int(g) for g in m.groups())
    row = whole * 10 + tenth
    col = "0.0%d" % hund
    pos = _fmt_z(row)
    a_pos = area if area is not None else "%.4f" % _N.cdf(row / 10.0 + hund / 100.0)

    s = lookup_sentence(pos, col, a_pos, row_name="z",
                        value_name="cumulative area to use")
    if both_tails:
        neg = _fmt_z(-row)
        a_neg = "%.4f" % _N.cdf(-(row / 10.0 + hund / 100.0))
        s += (" The row z = %s in the same column is also highlighted; its value "
              "is %s." % (neg, a_neg))
    return s


def zcell_announcement(zstr, both_tails=False, area=None, visible=False):
    """`zcell_sentence()` wrapped for delivery. Emit directly before the table,
    inside the same variable column as `table_highlight()` -- Solution only."""
    return sr_only(zcell_sentence(zstr, both_tails, area), visible=visible)


def mark_cell(inner, role="highlighted", visible=False, semantic=True):
    """Mark an individual pre-highlighted `<td>`/`<th>` payload.

    `inner` is the cell's existing content. `role` is what the student hears on
    arriving at the cell in table-navigation mode -- keep it to one or two
    words, it is announced on every visit.

        cells += '<td style="%s">%s</td>' % (YEL, mark_cell(v))

    `semantic=True` (default, PROVISIONAL Aug 7 2026 -- 5.2.CQ9) also wraps the
    payload in `<mark>`, which is the element browsers map to role="mark":
    NVDA announces "highlighted" and JAWS "mark / end mark" at DEFAULT settings,
    with no ARIA involved -- and unlike an `aria-label` it is a shape Elite has
    tested and approved (2026-08-09; module docstring above).

    The inline `background:transparent;color:inherit` cancels the UA yellow so
    the cell looks exactly as it did; `<mark>` is here for the accessibility
    tree, not the eye.

    The `sr_only` text is emitted EITHER WAY and is not optional: Narrator and
    both VoiceOvers announce nothing at all for `mark`, so the text is what
    gives universal coverage and `<mark>` is the addition for the two readers
    that support it. Pass `semantic=False` if QB's sanitizer is found to strip
    the tag -- see ACCESSIBILITY_MARKUP_STANDARDS.md section 4a, open item 1.
    """
    if semantic:
        inner = ('<mark style="background:transparent;color:inherit">%s</mark>'
                 % inner)
    return sr_only("%s: " % role, visible=visible) + inner


def announcement_present(html):
    """True if `html` already carries a highlight announcement. Used by the
    validator so a hand-authored sentence counts just as much as a generated
    one -- the rule is that the cell is announced, not that this module did it."""
    txt = re.sub(r"<[^>]+>", " ", html)
    return bool(re.search(r"highlight(ed)?\b", txt, re.I))
