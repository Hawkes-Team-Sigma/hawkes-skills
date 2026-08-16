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
is what produced the announcement, and Elite approved that shape on 2026-08-09.
(The `<mark>` that shipped alongside it was withdrawn 2026-08-14 -- see below.)
See ACCESSIBILITY_MARKUP_STANDARDS.md sections 1a and 4a.

So the announcement is a REAL TEXT NODE, hidden visually by an INLINE `style`
attribute: every screen reader speaks a text node, in every reading mode, with no
attribute support to negotiate. No class name is involved either -- so nothing
depends on the `<style>` block reaching the page.

Degradation is deliberate: with styles disabled (one of the two required test
modes for tutor fields) the sentence becomes VISIBLE, which is why it is written
as ordinary prose that reads correctly out loud. Nothing is lost, nothing looks
broken; pass `visible=True` to render it visibly on purpose.

WHY THE ANNOUNCEMENT SITS AFTER THE TABLE  (CHANGED 2026-08-14)
--------------------------------------------------------------
It used to sit BEFORE the table, and `mark_cell()` additionally wrapped the
payload in `<mark>`. The SME review of 2026-08-14 reversed both, and the author
authorised the reversal the same day (STANDARDS_LOG.md, Aug 14 2026):

  > "the screen reader should first announce the table information and then
  >  identify the highlighted row. It should not announce the highlighted value
  >  before describing the table. Also, when a row is already visually
  >  highlighted in yellow, additional highlighting to indicate the selected row
  >  is not necessary."

So: the sentence is emitted AFTER `</table>`, and `<mark>` is off by default.
What did NOT change is that the announcement is real text rather than
`aria-label` -- that finding survives the reversal and is still the reason this
module exists.

The sentence still rides in the same per-iteration variable column as
`table_highlight()`, Solution only, because the table markup is static and
shared by every iteration; only its position within that column moved.

TWO SHAPES, CHOSEN BY HOW MUCH IS HIGHLIGHTED
---------------------------------------------
Enumerating each highlighted value is right when one row is picked out of many
and wrong when everything is picked out -- TB15-16 was announcing 122 values in
a table where nothing was un-highlighted. So:

  every data row highlighted -> `all_highlighted_note()`   (one sentence)
  one row highlighted        -> `row_highlight_sentence()` (row, then its cells)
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
    # "above", not "below": the sentence moved after the table on 2026-08-14.
    return ("In the table above, the highlighted row is %s and the highlighted "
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
    """`zcell_sentence()` wrapped for delivery. Emit directly AFTER `</table>`,
    inside the same variable column as `table_highlight()` -- Solution only.

    Changed 2026-08-14: this used to be emitted before the table."""
    return sr_only(zcell_sentence(zstr, both_tails, area), visible=visible)


def all_highlighted_note(col_label=None, visible=False):
    """Every data row is highlighted -- say it once, after the table.

    Added 2026-08-14. Enumerating the values is the WRONG shape here: if
    nothing is un-highlighted, a per-value list is 122 announcements that
    distinguish nothing. Name the column when only that column is painted
    (`col_label="P(X = x)"`); omit it when the whole row is.
    """
    what = f"{col_label} values" if col_label else "values"
    return sr_only(
        f"All of the {what} in the table above are highlighted, and all of "
        "them are used in the calculation.",
        visible=visible,
    )


def row_highlight_sentence(row_index, cells, col_labels=None, visible=False):
    """One row is highlighted -- name it by position, then its cells.

    Added 2026-08-14, following the format the SME asked for:

        Row 4 of the table above is highlighted, column 1 x is 2,
        column 2 P(X = x) is 0.2678.

    `row_index` counts the HEADER as row 1, which is what the reader itself
    says, so a first body row is `row_index=2`. `cells` are the row's cell
    values as plain text; `col_labels` are the column headings, also plain
    text, and may be shorter than `cells` (missing ones are numbered only).
    """
    col_labels = col_labels or []
    parts = []
    for n, value in enumerate(cells, start=1):
        label = col_labels[n - 1] if n <= len(col_labels) else ""
        parts.append(f"column {n} {label} is {value}".replace("  ", " "))
    return sr_only(
        f"Row {row_index} of the table above is highlighted, "
        + ", ".join(parts)
        + ".",
        visible=visible,
    )


def mark_cell(inner, role="highlighted", visible=False, semantic=False):
    """DEPRECATED 2026-08-14. Returns `inner` unchanged by default.

    This used to prefix every highlighted cell with an sr-only "highlighted: "
    and wrap the payload in `<mark>`. The SME review of 2026-08-14 asked for
    both to go: the yellow background already conveys the highlight to a sighted
    student, and a second per-cell signal is redundant -- ruinously so in an
    all-highlighted table, where it announced "highlighted" once per cell while
    distinguishing nothing.

    The table-level sentence (`all_highlighted_note()` /
    `row_highlight_sentence()` / `zcell_announcement()`) is now the ONLY
    announcement, and it is still required -- the reversal was about the second,
    per-cell signal, not about announcing the highlight at all.

    `semantic=True` restores the old `<mark>` behaviour for anything that still
    depends on it. Do not use it in new work; see ACCESSIBILITY_MARKUP_STANDARDS
    section 4a and STANDARDS_LOG.md, Aug 14 2026.
    """
    if semantic:
        return (sr_only("%s: " % role, visible=visible)
                + '<mark style="background:transparent;color:inherit">%s</mark>'
                % inner)
    return inner


def announcement_present(html):
    """True if `html` already carries a highlight announcement. Used by the
    validator so a hand-authored sentence counts just as much as a generated
    one -- the rule is that the cell is announced, not that this module did it."""
    txt = re.sub(r"<[^>]+>", " ", html)
    return bool(re.search(r"highlight(ed)?\b", txt, re.I))
