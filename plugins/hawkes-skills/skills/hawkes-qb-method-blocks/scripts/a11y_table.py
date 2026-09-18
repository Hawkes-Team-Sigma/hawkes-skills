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

WHERE THE ANNOUNCEMENT SITS: A LEADING sr-only ROW INSIDE `<thead>`
-------------------------------------------------------------------
Read this before moving it again. It has now moved FOUR times:

    2026-08-14   after </table>        "not *before* describing the table"
    2026-08-21   into the <caption>    "...or not at the end of the table"
    2026-08-25   after </table>        "not in the caption itself"
    2026-08-26   leading <thead> row   the ORDER, stated explicitly  <- current

The 2026-08-26 note (Elite, 6.3.RD1) is the first to state the required reading
order as a list rather than as a set of exclusions, and the list is what the
placement now serves:

  > "Technology Instructions (Table Values): The information in the table should
  >  be presented in the following order for screen-reader accessibility: Table
  >  information; Table caption; Highlighted values or rows; All values in the
  >  table. The highlighted values should not be mentioned in the table caption
  >  or at the bottom of the table. They should be announced immediately after
  >  the table information and caption, followed by the remaining values in the
  >  table."

WHY THIS RETIRES THE after-`</table>` FORM. That form put the sentence after ALL
the values, which the note names directly as "at the bottom of the table". The
order it asks for -- caption, then highlight, then values -- has exactly one
legal home, because <table> accepts only caption/colgroup/thead/tbody as
children: a row at the TOP of <thead>, before the real header row. The 2026-08-21
reading of "the end of the table" as "a trailing row inside the grid" is
therefore correct and unchanged; a LEADING row was never excluded, and the
2026-08-26 note makes it the required one.

    <tr><td colspan="N" style="SR_STYLE">@Variable.V[ANNOUNCE]</td></tr>

A <td>, not a <th> -- it is not a header for anything. It carries SR_STYLE
itself so the row has no visible height. It sits in <thead>, so `tbody
tr:nth-child(k)` highlight rules are unaffected, and it does not disturb any
row-number wording (`row_highlight_sentence` counts the *real* header as row 1;
an sr-only announcement row is not part of that count).

CHANGE ALL FIVE OR NONE. RULES.json, this module, SKILL.md,
ACCESSIBILITY_MARKUP_STANDARDS.md and validate_format_b.py must move together.
The 2026-08-21 change was made in four of them and not in the registry, which is
the one place that would have flagged the contradiction -- per the registry rule,
if two documents disagree the registry names the winner.

The older history below is kept because the 2026-08-14 reasoning is still what
justifies the ORDER; only the placement conclusion changed.

Elite, 2026-08-14 (5.3.TB7-10/11-12/13-14/15-16):

  > "the screen reader should first announce the table information and then
  >  identify the highlighted row. It should not announce the highlighted value
  >  before describing the table. Also, when a row is already visually
  >  highlighted in yellow, additional highlighting to indicate the selected row
  >  is not necessary."

That note makes TWO findings, and both are about ORDER and REDUNDANCY, not about
where the sentence sits relative to `</table>`:

  1. describe the table first, THEN name the highlighted row;
  2. drop the per-cell `<mark>` + "highlighted: " prefix, which is what was
     announcing highlighted values scattered through the grid with no table
     description anywhere.

Finding 2 was actioned correctly (`mark_cell()` is deprecated below). Finding 1
was read as a PLACEMENT instruction -- "not before the table" was taken to mean
"not before the `<table>` element" -- and the sentence was moved after
`</table>`. "before describing the table" is before an *action*, not before the
markup. The move was collateral, and it created the next defect.

Elite, 2026-08-21 (6.3.CQ4/CQ5), same ask plus four words that close it:

  > "...should not announce the highlighted value before describing the table
  >  OR NOT AT THE END OF THE TABLE."

So the requirement never changed: **table information first, then the
highlighted row.** The 2026-08-26 note settles which markup delivers that:

    <span class="ztcap">Standard normal distribution table...</span>   <- 1. table information
    <table class="zt">
      <caption style="SR_STYLE">Standard normal distribution table...</caption>   <- 2. table caption
      <thead>
        <tr><td colspan="11" style="SR_STYLE">@Variable.V[ANNOUNCE]</td></tr>     <- 3. highlighted values
        <tr><th scope="col">z</th>...</tr>                                        <- 4. all values
      </thead>
      ...grid...
    </table></div>@Variable.V[STYLE]                                   <- paint only

The sentence rides in a per-iteration variable column (Solution only), because
the table markup is static and shared by every iteration -- the `<td>` holds the
reference, not the text. The `<style>` block that paints the highlight is
position-independent and stays after `</table>`.

Do NOT `aria-hidden` the visible `.ztcap` span. It is the "table information"
the note asks to be read first, and a lone aria-hidden span with no `sr-only`
twin is its own finding in validate_format_b.py.

What has NEVER changed across all of this: the announcement is real text, not
`aria-label`. That finding survives every move and is still why this module
exists.

OPEN WITH ELITE (asked 2026-08-25): the `<caption>` currently repeats the visible
`.ztcap` title verbatim, so a reader hears the same sentence twice. Proposed that
the caption instead carry the table's STRUCTURE ("rows are the z-score to one
decimal, columns the hundredths digit, cells the cumulative area"), which meets
"table structure and information" without the duplication. Not changed pending
their answer.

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
    # No "above"/"below": the sentence lives in the table's own <caption> as of
    # 2026-08-21, so a direction word would be wrong. The table description is
    # the prose before the table; this sentence only names the lookup.
    return ("The highlighted row is %s and the highlighted column is %s. "
            "Their intersection, %s, is the %s."
            % (row, col, value, value_name))


def _fmt_z(row_tenths):
    """Row label as the announcement must SPEAK it: "negative 2.0", in words.

    This label goes into `lookup_sentence()`, whose whole output is sr-only --
    it is the spoken half of the twin, never seen. ACCESSIBILITY  3: a bare
    U+2212 in plain text is SILENT at NVDA's default punctuation level, so the
    entity here made a screen-reader student hear "1.1" for the row that reads
    -1.1 and look up the wrong value. That is a reader setting, so no markup
    fixes it; only the word does. Changed 2026-09-18; 7.2.RD1 and three other
    questions already spelled it out and were the ones that were right.
    """
    v = row_tenths / 10.0
    return ('negative %.1f' % abs(v)) if v < 0 else ('%.1f' % v)


def zcell_sentence(zstr, both_tails=False, area=None, neg=False):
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
    # neg=True: the lookup is at MINUS this z and only that row is lit. Every
    # left-tail sampling-distribution lookup in 7.3 is negative, and without
    # this the sentence names the positive row while the highlight is on the
    # negative one -- the sighted and spoken versions disagreeing, which is the
    # failure the 6.2.CQ2 review called indefensible. 2026-09-18.
    signed = -row if (neg and not both_tails) else row
    pos = _fmt_z(signed)
    a_pos = area if area is not None else "%.4f" % _N.cdf(signed / 10.0 + (hund / 100.0 if signed >= 0 else -hund / 100.0))

    s = lookup_sentence(pos, col, a_pos, row_name="z",
                        value_name="cumulative area to use")
    if both_tails:
        neg = _fmt_z(-row)
        a_neg = "%.4f" % _N.cdf(-(row / 10.0 + hund / 100.0))
        s += (" The row z = %s in the same column is also highlighted; its value "
              "is %s." % (neg, a_neg))
    return s


def zcell_announcement(zstr, both_tails=False, area=None, visible=False, neg=False):
    """`zcell_sentence()` wrapped for delivery. Deliver it through
    `announce_row()` as the FIRST row of `<thead>`, before the real header row
    -- Solution only. Changed 2026-08-26; see the module docstring for the full
    move history and why neither the `<caption>` nor the markup after
    `</table>` is the right home for it."""
    return sr_only(zcell_sentence(zstr, both_tails, area, neg=neg), visible=visible)


def announce_row(inner, colspan):
    """RETIRED 2026-08-30 -- the announcement belongs in the `<caption>` now.

    Elite, answering the Row 1 note: *"Instead of keeping the highlighted-value
    information outside the table, we can include it in the table caption
    itself."* A leading `<thead>` row IS a row, so a screen reader counts it as
    Row 1 -- which is what they reported on 6.4.CQ4/CQ5. Pass the announcement
    to `caption()` as its second argument instead. This reverses their
    2026-08-25 note; the full five-move history is in ACCESSIBILITY §4a.

    Kept so existing callers fail loudly rather than silently emitting the old
    shape.
    """
    raise RuntimeError(
        "announce_row() is retired (Elite, 2026-08-30). The highlight "
        "announcement goes in the <caption>, after the structure sentence: "
        "caption(structure_sentence, announcement).")


def _announce_row_legacy(inner, colspan):
    """The pre-2026-08-30 shape, kept only for reading the history.

    This is the delivery shape as of 2026-08-26 (Elite, 6.3.RD1). The required
    reading order is: table information, table caption, highlighted values, all
    values -- and a leading `<thead>` row is the only slot that produces it,
    since `<table>` accepts nothing but caption/colgroup/thead/tbody.

        <table class="zt">%s<thead>%s<tr><th scope="col">z</th>...
            % (caption("Standard normal distribution table..."),
               announce_row("@Variable.V[P]", 11))

    `colspan` must match the real header row's column count. `inner` is normally
    a per-iteration `@Variable` reference, because the table markup is static
    and shared by every iteration.

    A `<td>`, not a `<th>` -- it heads nothing. It carries SR_STYLE itself so the
    row has no visible height, and it lives in `<thead>`, so `tbody
    tr:nth-child(k)` highlight rules and any "Row N" wording are unaffected.
    """
    if not isinstance(colspan, int) or colspan < 1:
        raise ValueError("announce_row() needs the header row's column count, "
                         "got %r." % (colspan,))
    return ('<tr><td colspan="%d" style="%s">%s</td></tr>'
            % (colspan, SR_STYLE, inner))


def caption(structure, announcement=None):
    """The table's spoken caption: the table's STRUCTURE, then the highlight.

    Elite, 2026-08-30, answering the Row 1 note: *"Instead of keeping the
    highlighted-value information outside the table, we can include it in the
    table caption itself."* This REVERSES their 2026-08-25 "not in the caption
    itself" and retires the leading `<thead>` row, which a screen reader counted
    as Row 1. Fifth position for this sentence; history in ACCESSIBILITY §4a.

    `structure` says how to read the grid -- rows, columns, what a cell holds --
    rather than repeating the visible title above the scroll box, which would be
    announced twice.

        caption("Rows are the z-score to one decimal place, columns are the "
                "hundredths digit, and each cell is the cumulative area to the "
                "left of that z-score.",
                "@Variable.V[P]")

    `announcement` is normally a per-iteration `@Variable` reference, fed by
    `zcell_announcement()` / `row_highlight_sentence()` / `all_highlighted_note()`,
    because the table markup is static and shared by every iteration.
    """
    inner = structure if announcement is None else "%s %s" % (structure.rstrip(), announcement)
    return '<caption style="%s">%s</caption>' % (SR_STYLE, inner)


def all_highlighted_note(col_label=None, visible=False):
    """Every data row is highlighted -- say it once, in the leading `<thead>`
    row (`announce_row()`), never per cell.

    Added 2026-08-14. Enumerating the values is the WRONG shape here: if
    nothing is un-highlighted, a per-value list is 122 announcements that
    distinguish nothing. Name the column when only that column is painted
    (`col_label="P(X = x)"`); omit it when the whole row is.
    """
    what = f"{col_label} values" if col_label else "values"
    return sr_only(
        f"All of the {what} in this table are highlighted, and all of "
        "them are used in the calculation.",
        visible=visible,
    )


def row_highlight_sentence(row_index, cells, col_labels=None, visible=False):
    """One row is highlighted -- name it by position, then its cells.

    Added 2026-08-14, following the format the SME asked for:

        Row 4 of this table is highlighted, column 1 x is 2,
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
        f"Row {row_index} of this table is highlighted, "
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
