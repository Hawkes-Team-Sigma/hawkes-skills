"""Hawkes QB method blocks: table / technology / both.

Emits the proven HTML for the "how to find the value" block in a Solution or SBS.
Standard normal (cumulative, area to the LEFT of z) by default.

Conventions
-----------
z_arg  : the z passed to the formula / looked up. A bare number ("0") or a
         per-iteration variable ref, e.g. "@Variable.Table[A]" or
         "-@Variable.Table[A]". Whatever you put here is what renders.
result : the looked-up value, e.g. "@Variable.Table[B]" or "0.5". Pass None in
         SBS practice steps so the answer is NOT revealed (function only).

RENDERING RULES (see SKILL.md): no <details>/<summary>; checkbox collapsibles
only at top level; never nest interactive widgets; class-based :checked selectors;
@media print to expand for Word; highlight by nth-child position, not id.
"""
from statistics import NormalDist
from a11y_table import zcell_announcement, lookup_sentence, mark_cell, sr_only
import a11y                  # say_dotted(): spoken twins for NORM.S.DIST etc.
_N = NormalDist()
# F1 (Hala 2026-12-10, tested in Learn on BEG 4e 5.3.TB11-12): the tab radios stay out of sight but
# focusable, so Tab reaches the tabs and the arrow keys switch them; the focused pill gets a ring.
# Names come from the visible <label for> pills (aria-label on HTML is retired, a11y standards section 0).
RADIO_HIDE = "position:absolute !important;top:0 !important;left:0 !important;opacity:0 !important;width:1px !important;height:1px !important;margin:0 !important;"
TAB_RING = "outline:3px solid #1f6fb2;outline-offset:2px;"

# ---------------------------------------------------------------- technology
_TOOLS = {
    "TI": ("TI-84 Plus &middot; DISTR", "#3a3a3c", "#edf4ed", "&#8250;"),
    "XL": ("Excel &middot; Function",   "#217346", "#f6f8fa", "fx"),
    "DS": ("Desmos &middot; cdf",       "#26803a", "#f7f9fc", "1"),
}
_FN = '<span style="color:#8250df;font-weight:600;">%s</span>'
_PB = '<span style="color:#0550ae;">%s</span>'
def _f(tool, z):
    if tool == "TI": return _FN % "normalcdf" + _PB % "(" + "-1E99, " + z + ", 0, 1" + _PB % ")"
    if tool == "XL": return _FN % a11y.say_dotted("=NORM.S.DIST") + _PB % "(" + z + ", TRUE" + _PB % ")"
    # Desmos: latest two-arg cdf -> .cdf(lower, upper). Left area uses lower = -inf.
    return (_FN % "normaldist" + _PB % "(" + "0,1" + _PB % ")" + a11y.say_dotted(".cdf")
            + _PB % "(" + "&#8722;&#8734;, " + z + _PB % ")")
def _bar(tool, z, result):
    _, _, scr, gut = _TOOLS[tool]
    res = ' <span style="color:#1e7e34;font-weight:600;margin-left:8px;">= %s</span>' % result if result else ''
    return ('<span style="display:block;padding:7px 12px;background:%s;border-bottom:1px solid #e1e4e8;'
            'font-family:Consolas,monospace;color:#24292f;"><span style="display:inline-block;color:#9aa0a6;'
            'font-style:italic;margin-right:8px;border-right:1px solid #e1e4e8;padding-right:8px;">%s</span>%s%s</span>'
            ) % (scr, gut, _f(tool, z), res)
def tech_cards(rows):
    """rows: list of (z_arg, result_or_None). Returns the TI/Excel/Desmos cards."""
    out = []
    for tool in ("TI", "XL", "DS"):
        ttl, bar, _, _ = _TOOLS[tool]
        bars = "".join(_bar(tool, z, r) for z, r in rows)
        out.append('<span style="display:block;border:1px solid #d0d7de;border-radius:5px;overflow:hidden;'
                   'font-family:Calibri,\'Segoe UI\',sans-serif;font-size:0.9em;background:#fff;'
                   'box-shadow:0 1px 4px rgba(0,0,0,0.12);max-width:440px;margin:8px 0;">'
                   '<span style="display:block;background:%s;color:#fff;padding:4px 12px;font-weight:600;'
                   'letter-spacing:.3px;">%s</span>%s</span>' % (bar, ttl, bars))
    return "".join(out)

# ----------------------------------------------------------- standard table
ZTSTYLE = ("<style>.qbx-ztcap{display:block;font-size:11px;color:#64748b;margin:6px 0 3px;font-family:'Segoe UI',Arial,sans-serif;}"
 ".qbx-ztwrap{max-height:260px;overflow:auto;border:1px solid #d0d7de;border-radius:6px;display:inline-block;max-width:100%;margin-bottom:4px;}"
 "table.qbx-zt{border-collapse:collapse;font-size:12px;font-family:Consolas,monospace;}"
 "table.qbx-zt th,table.qbx-zt td{border:1px solid #e6e9ee;padding:3px 8px;text-align:center;white-space:nowrap;}"
 "table.qbx-zt thead th{position:sticky;top:0;background:#eef2f6;z-index:2;}"
 "table.qbx-zt tbody th{position:sticky;left:0;background:#eef2f6;font-weight:600;}"
 "@media print{.qbx-ztwrap{max-height:none !important;overflow:visible !important;}}</style>")
def normal_table():
    """Static scrollable cumulative standard-normal table (z = -3.4..3.4)."""
    head = '<th scope="col"><var>z</var></th>' + ''.join('<th scope="col">.0%d</th>' % c for c in range(10))
    rows = ''
    for r in range(-34, 35):
        R = r / 10.0
        cells = ''.join('<td>%.4f</td>' % _N.cdf(R + (c / 100.0 if R >= 0 else -c / 100.0)) for c in range(10))
        # A negative row label needs its spoken half: NVDA suppresses a bare
        # minus at the default punctuation level, so "-1.1" announces as "1.1"
        # and a left-tail lookup lands on the positive row. Visible output is
        # unchanged. ACCESSIBILITY 0a; added 2026-09-18 for lesson 7.3, whose
        # lookups are all negative (7.2's are not, which is why it never showed).
        lab = (('<span aria-hidden="true">&#8722;%.1f</span>'
                '<span class="sr-only">negative %.1f</span>') % (abs(R), abs(R))
               ) if R < 0 else ('%.1f' % R)
        rows += '<tr><th scope="row">%s</th>%s</tr>' % (lab, cells)
    return ('<span class="qbx-ztcap">Standard normal distribution table &mdash; cumulative area to the left of <var>z</var></span>'
            '<div class="qbx-ztwrap" tabindex="0" role="region" aria-label="Standard normal distribution table"><table class="qbx-zt"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>') % (head, rows)
def table_highlight(zstr, both_tails=True, announce=True, area=None, neg=False):
    """Per-iteration solution highlight <style>. zstr like '2.09'. Scope = .qbx-zthl.
    both_tails=True highlights -z and +z rows (area-between style); False = +z only.

    !! both_tails DEFAULTS TO TRUE AND IS WRONG FOR EVERY SINGLE-LOOKUP QUESTION.
    Pass both_tails=False whenever Step 2 names ONE area -- every inverse-normal,
    every one-tail cdf. The tell is the read-off sentence: "find the area X and
    read off the matching z-score" is singular, so exactly one row may be lit.
    Left at the default, the mirror row is also highlighted; the student scrolls
    to the wrong half of the table and meets a highlighted cell holding 1-X.
    Found 2026-09-02 in 6.4.RD4 (instruction said 0.8000, the visible highlight
    was 0.2005), and in 6.4.CQ5, 6.4.CQ6 and 6.4.RD6.

    A mirror pair is not automatically wrong -- a symmetric two-sided interval
    genuinely looks up +/-z. Decide by the INSTRUCTION, not the geometry, and
    verify by reading the highlighted cell: its value must equal the area the
    prose names. 6.2.CQ2 / 6.3.CQ3 / 6.3.CQ6 / 6.3.TB5 light two rows correctly,
    because theirs are two DISTINCT z-values, not a +/- pair.

    Returns the <style> block PLUS a visually-hidden sentence naming the
    highlighted row, column and value (ACCESSIBILITY_MARKUP_STANDARDS.md 4a).
    Background colour carries no accessible name: without the sentence a
    screen-reader student meets 700 four-decimal numbers with nothing marking
    the cell that was looked up.

    PLACEMENT, changed 2026-08-26 (§4a): the two halves go to DIFFERENT
    places, so prefer `table_highlight_split()` for new work.

      * the `<style>` half is position-independent and stays where it was,
        after `</table>`;
      * the announcement goes in the LEADING sr-only row of `<thead>` -- after
        the `<caption>`, before the header row -- emitted by
        `a11y_table.announce_row()`. Elite (6.3.RD1, 2026-08-26) stated the
        order outright: "Table information; Table caption; Highlighted values
        or rows; All values in the table", and excluded both the caption and
        "the bottom of the table". A leading <thead> row is the only slot that
        yields it, since <table> takes nothing but
        caption/colgroup/thead/tbody. The 2026-08-21 `<caption>` placement and
        the 2026-08-25 after-`</table>` placement are both withdrawn.

    Bundling them, as this function does when `announce=True`, is the 2026-08-14
    shape: it forces both halves into one variable column and therefore into one
    position. Every Chapter 6 question built that way had to be split by hand in
    August 2026. Keep `announce=True` only for a question that is already built
    that way and is not being revisited.

    announce=False for a table that already describes its own lookup in visible
    prose; `area` overrides the computed value when the question shows a rounded
    one. Never announce in the SBS -- that table ships unhighlighted by design
    so the student reads it themselves.
    """
    r = round(float(zstr[:3]) * 10); c = int(zstr[3]); col = c + 2
    rp, rn = r + 35, -r + 35
    teal, yel = "#cfe6ec", "#fff2a6"
    s = "<style>" + ".qbx-zthl .qbx-zt thead th:nth-child(%d){background:%s !important;}" % (col, teal)
    s += ".qbx-zthl .qbx-zt tbody td:nth-child(%d){background:%s !important;}" % (col, teal)
    # neg=True lights the MINUS-z row only. both_tails still wins when set.
    # A left-tail lookup under the sampling distribution of the proportion
    # (7.3) is always at a negative z, and neither existing mode reaches it:
    # both_tails lights the mirror row the student never looked up, and the
    # default lights the positive row instead of the one they read. 2026-09-18.
    rowset = [rp, rn] if both_tails else ([rn] if neg else [rp])
    for rr in rowset:
        s += ".qbx-zthl .qbx-zt tbody tr:nth-child(%d) th,.qbx-zthl .qbx-zt tbody tr:nth-child(%d) td{background:%s !important;}" % (rr, rr, teal)
    cells = ",".join(".qbx-zthl .qbx-zt tbody tr:nth-child(%d) td:nth-child(%d)" % (rr, col) for rr in rowset)
    s += "%s{background:%s !important;font-weight:700;color:#1e5631;}" % (cells, yel)
    s += "</style>"
    if announce:
        s += zcell_announcement(zstr, both_tails=both_tails, area=area, neg=neg)
    return s


def table_highlight_split(zstr, both_tails=True, area=None, neg=False):
    """`(style, announcement)` for two SEPARATE variable columns.

    The style column is injected after `</table>` exactly as before; the
    announcement column is referenced from the LEADING sr-only row of `<thead>`,
    after the `<caption>` and before the header row (2026-08-26, §4a):

        <table class="qbx-zt">%s              % caption("…")        <- static title
        <thead>%s<tr><th…>                    % announce_row(ann_col_ref, N)
        ...</table></div>%s                   % style_col_ref

    Two columns rather than one because the halves sit in different places and a
    single column can only be injected once. Build the row with
    `a11y_table.announce_row()` — do NOT pass the announcement to
    `a11y_table.caption()`, which refuses a @Variable reference for this reason.
    See ACCESSIBILITY_MARKUP_STANDARDS.md 4a for the full placement history.
    """
    style = table_highlight(zstr, both_tails=both_tails, announce=False, neg=neg)
    return style, zcell_announcement(zstr, both_tails=both_tails, area=area, neg=neg)

# ---------------------------------------------------------------- reveal
def collapsible(suf=None, label="Show more", content=""):
    """A tutor-field reveal, built on native <details>/<summary>.

    ZERO CSS: no <style> block, no class names, no !important, no @media print.
    Engineering's guardrails G1-G8 govern *inline CSS*; a built-in HTML element
    is outside them entirely -- nothing to collide with during the Bootstrap
    4->5 migration, nothing a future server-side sanitizer could strip, and no
    style block that could leak into a Word document as visible text.

    Verified on the live student view 2026-07-27 (BEG 3e 3.2.PCN2): <details>
    renders and works for students. The old house note that it was "STRIPPED"
    referred to the EXPORT pipeline, not the renderer.

    TUTOR FIELDS ONLY -- solution / stepByStep / hint / explainError. <details>
    does not survive Word export and prints collapsed, which is exactly why it
    is safe here (those fields never print or export) and unusable in a stem.

    This replaces the old qbcoll checkbox pattern (15 lines of scoped CSS with
    ~10 !important declarations). Use the radio widget in solm_widget.py only
    when you need real one-of-N TABS; <details> cannot do that.

    `suf` is accepted and ignored -- kept so existing callers don't break. There
    are no ids or class names left to make unique.
    """
    return "<details><summary>%s</summary>%s</details>" % (label, content)

# ------------------------------------------------------------- assembly
def method_section(method, table_inner=None, tech_inner=None, layout="collapsibles", suf="m"):
    """method: 'table' | 'technology' | 'both'.
    layout (for 'both'): 'collapsibles' (default, student-safe) or 'tabs'.
    Returns a string to drop into the Solution/SBS body."""
    if method == "table":
        return collapsible(suf + "tbl", "Using a table", table_inner)
    if method == "technology":
        return collapsible(suf + "tec", "Using external technology software", tech_inner)
    # both
    if layout == "tabs":
        return _radio_tabs(suf, table_inner, tech_inner)
    return (collapsible(suf + "tbl", "Using a table", table_inner)
            + collapsible(suf + "tec", "Using external technology software", tech_inner))

def _radio_tabs(S, table_inner, tech_inner):
    """Radio 'Table | External technology software' tabs. Renders in the QB
    editor; confirm on the live student screen. Put the table DIRECTLY in the
    Table tab -- do NOT nest a collapsible here."""
    css = ("<style>"
     + '.qbx-mt-%s{display:block !important;float:none !important;clear:both !important;width:auto !important;position:static !important;margin:14px 0 !important;padding:0 !important;border:1px solid #d7dee6;border-radius:10px;overflow:hidden;background:#fff;}' % S
     + '.qbx-mt-%s{position:relative !important;}.qbx-mt-%s input[type="radio"]{%s}' % (S, S, RADIO_HIDE)
     + '.qbx-mt-%s input.qbx-rt-%s:focus-visible ~ .qbx-bar-%s label.qbx-lt-%s,.qbx-mt-%s input.qbx-rx-%s:focus-visible ~ .qbx-bar-%s label.qbx-lx-%s{%s}' % (S, S, S, S, S, S, S, S, TAB_RING)
     + '.qbx-mt-%s .qbx-bar-%s{display:flex;background:#f2f5f8;border-bottom:1px solid #d7dee6;}' % (S, S)
     + '.qbx-mt-%s .qbx-bar-%s label{flex:1;text-align:center;padding:10px 14px;font-weight:600;font-size:14px;color:#5b6b7b;cursor:pointer;user-select:none;border-bottom:3px solid transparent;}' % (S, S)
     + '.qbx-mt-%s input.qbx-rt-%s:checked ~ .qbx-bar-%s label.qbx-lt-%s,.qbx-mt-%s input.qbx-rx-%s:checked ~ .qbx-bar-%s label.qbx-lx-%s{color:#1f6fb2;background:#fff;border-bottom-color:#1f6fb2;}' % (S, S, S, S, S, S, S, S)
     + '.qbx-mt-%s .qbx-pan-%s{display:none !important;padding:14px 16px;}' % (S, S)
     + '.qbx-mt-%s input.qbx-rt-%s:checked ~ .qbx-pans-%s .qbx-pt-%s{display:block !important;}' % (S, S, S, S)
     + '.qbx-mt-%s input.qbx-rx-%s:checked ~ .qbx-pans-%s .qbx-px-%s{display:block !important;}' % (S, S, S, S)
     + '@media print{.qbx-mt-%s .qbx-pan-%s{display:block !important;}.qbx-mt-%s .qbx-bar-%s{display:none !important;}}' % (S, S, S, S)
     + "</style>")
    html = ('<div class="qbx-mt-%s"><input type="radio" name="%s" class="qbx-rt-%s" id="%s_t" checked><input type="radio" name="%s" class="qbx-rx-%s" id="%s_x">' % (S, S, S, S, S, S, S)
     + '<div class="qbx-bar-%s"><label class="qbx-lt-%s" for="%s_t">Table</label><label class="qbx-lx-%s" for="%s_x">External technology software</label></div>' % (S, S, S, S, S)
     + '<div class="qbx-pans-%s"><div class="qbx-pan-%s qbx-pt-%s" id="%s_pt">%s</div>' % (S, S, S, S, table_inner)
     + '<div class="qbx-pan-%s qbx-px-%s" id="%s_px">%s</div></div></div>' % (S, S, S, tech_inner))
    return css + html

# ============================================================================
# Technology Instructions -- 9-tool tabbed "Table + Technology" layout
# (the BEG 4e 6.2.28 house pattern). ONE pill tab-bar: a "Table" tab plus a
# "Technology Instructions" group (TI-84, Excel, Desmos, R, Minitab, Rguroo,
# SPSS, JMP, Hawkes); each tab is a value-filled card. Confirmed on the live
# student screen (radios are siblings of the bar + panels; class-based
# :checked selectors; @media print expands every panel). Build the Table tab
# with build_table_tab(); pass per-iteration value refs in `vals`.
#
# Desmos uses the LATEST gap-filled syntax from the embedded Function Finder
# (source of truth: BEG/BEG4/tools/BEG_Function_Finder.html, syn.ds):
#   Inverse Normal -> normaldist(0,1).inversecdf(area)
#   Normal cdf     -> normaldist(0,1).cdf(lower, upper)   (two-arg interval)
# Help (both): https://help.desmos.com/hc/en-us/articles/360022401451-Distributions
# ============================================================================
DS_HELP = "https://help.desmos.com/hc/en-us/articles/360022401451-Distributions"
_LABELS = {"ti": "TI-84", "xl": "Excel", "ds": "Desmos", "r": "R",
           "mt": "Minitab", "rg": "Rguroo", "sp": "SPSS", "jmp": "JMP", "hk": "Hawkes"}

# Per-operation card specs. {a}=area, {lo}/{hi}=lower/upper z bound, {z}=single z,
# {res}=the answer shown after "=". syntax: (key, header, bg, func, args_tmpl).
# menu: (key, header, bg, [chip, chip, ...], desc_tmpl).
TAB_OPS = {
  "inverse-normal": {
    "title": "Find the z-Score",
    "footer": "This gives z &asymp; <b>{res}</b>.",
    "syntax": [
      ("ti", "TI-84 Plus &middot; DISTR", "#3a3a3c", "invNorm",     "({a}, 0, 1)"),
      ("xl", "Excel &middot; Function",   "#217346", "=NORM.S.INV", "({a})"),
      ("ds", "Desmos &middot; inverse",   "#26803a", "normaldist",  "(0,1).inversecdf({a})"),
      ("r",  "R &middot; console",        "#276DC3", "qnorm",       "({a})"),
    ],
    "menus": [
      ("mt", "Minitab &middot; menu", "#4b2e83",
       ["Calc", "Probability Distributions", "Inverse Cumulative Distribution Function&hellip;"],
       "Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {a}&mdash;the area to "
       "the left; set <b>Distribution</b> to <b>Normal</b>, Mean <b>0</b>, Standard deviation <b>1</b>."),
      ("rg", "Rguroo &middot; menu", "#6f42c1",
       ["Probability-Simulation", "Probability", "Probability Calculator", "Continuous"],
       "Select <b>Probability &rArr; Values</b> and <b>Normal</b>; set Mean <b>0</b>, SD <b>1</b>, choose "
       "<b>Lower Tail</b> and type the left area {a}."),
      ("sp", "SPSS &middot; Compute", "#1f5fa6", ["Transform", "Compute Variable&hellip;"],
       'Use <span style="font-family:Consolas,monospace;">IDF.NORMAL({a}, 0, 1)</span>.'),
      ("jmp", "JMP &middot; formula", "#b35409", ["Cols", "New Formula Column", "Normal Quantile"],
       'Use <span style="font-family:Consolas,monospace;">Normal Quantile({a}, 0, 1)</span>.'),
      ("hk", "Hawkes &middot; menu", "#b8121b", ["Continuous Distributions", "Normal (inverse)"],
       "Enter Mean <b>0</b>, SD <b>1</b>; read the z for cumulative area {a}."),
    ],
  },
  "normal-probability-cdf": {
    "title": "Find the Area",
    "footer": "This gives an area of <b>{res}</b>.",
    "syntax": [
      ("ti", "TI-84 Plus &middot; DISTR", "#3a3a3c", "normalcdf",    "({lo}, {hi}, 0, 1)"),
      ("xl", "Excel &middot; Function",   "#217346", "=NORM.S.DIST", "({z}, TRUE)"),
      ("ds", "Desmos &middot; cdf",       "#26803a", "normaldist",   "(0,1).cdf({lo}, {hi})"),
      ("r",  "R &middot; console",        "#276DC3", "pnorm",        "({z})"),
    ],
    "menus": [
      ("mt", "Minitab &middot; menu", "#4b2e83",
       ["Calc", "Probability Distributions", "Cumulative Distribution Function&hellip;"],
       "Set <b>Form of input</b> to <b>A single value</b> and enter the bound as the <b>Value</b>; set "
       "<b>Distribution</b> to <b>Normal</b>, Mean <b>0</b>, Standard deviation <b>1</b> (for a "
       "between-area, run it twice and subtract the two cumulative results)."),
      ("rg", "Rguroo &middot; menu", "#6f42c1",
       ["Probability-Simulation", "Probability", "Probability Calculator", "Continuous"],
       "Select <b>Values &rArr; Probability</b> and <b>Normal</b>; set Mean <b>0</b>, SD <b>1</b>, then "
       "choose the region and type the bound(s)."),
      ("sp", "SPSS &middot; Compute", "#1f5fa6", ["Transform", "Compute Variable&hellip;"],
       'Use <span style="font-family:Consolas,monospace;">CDF.NORMAL(z, 0, 1)</span>.'),
      ("jmp", "JMP &middot; formula", "#b35409", ["Cols", "New Formula Column", "Normal Distribution"],
       'Use <span style="font-family:Consolas,monospace;">Normal Distribution(z, 0, 1)</span>.'),
      ("hk", "Hawkes &middot; menu", "#b8121b", ["Continuous Distributions", "Normal"],
       "Enter Mean <b>0</b>, SD <b>1</b>; read the area for the chosen region."),
    ],
  },
}

_CARD = ('<span style="display:block;border:1px solid #d0d7de;border-radius:6px;overflow:hidden;'
         'font-family:Calibri,\'Segoe UI\',sans-serif;background:#fff;max-width:520px;margin:4px 0;">')
def _hdr(bg, t):
    return '<span style="display:block;background:%s;color:#fff;padding:4px 12px;font-weight:600;letter-spacing:.3px;">%s</span>' % (bg, t)
def _foot(html):
    return '<span style="display:block;padding:6px 12px 2px;color:#24292f;font-size:13px;">%s</span>' % html
def _syncard(bg, header, fn, args, res, footer):
    line = ('<span style="display:block;padding:7px 12px;background:#f6f8fa;border-bottom:1px solid #e1e4e8;'
            'font-family:Consolas,monospace;color:#24292f;font-size:13px;">'
            '<span style="display:inline-block;color:#9aa0a6;font-style:italic;margin-right:8px;'
            'border-right:1px solid #e1e4e8;padding-right:8px;">&#8250;</span>'
            '<span style="color:#8250df;font-weight:600;">%s</span>%s '
            '<span style="color:#1e7e34;font-weight:600;">= %s</span></span>'
            % (a11y.say_dotted(fn), a11y.say_dotted(args), res))
    return _CARD + _hdr(bg, header) + line + "</span>" + _foot(footer)
def _menucard(bg, header, chips, desc, footer):
    desc = a11y.say_dotted(desc)   # SPSS/JMP descriptions carry CDF.NORMAL etc.
    sep = ' <span style="color:#9aa0a6;">&rsaquo;</span> '
    chip = '<span style="display:inline-block;background:#eef2f6;border:1px solid #dde3ea;border-radius:5px;padding:2px 8px;margin:2px 0;font-size:13px;color:#24323f;">%s</span>'
    body = '<span style="display:block;padding:8px 12px;">' + sep.join(chip % c for c in chips) + '</span>'
    dsc = '<span style="display:block;padding:4px 12px 8px;color:#57606a;font-size:12.5px;line-height:1.45;">%s</span>' % desc
    return _CARD + _hdr(bg, header) + body + dsc + "</span>" + _foot(footer)

SAY_TABLE = '<span class="sr-only">Choose the table or the technology instructions for one tool:&nbsp;</span>'


def _tabcss(S, keys):
    c = "<style>"
    c += ".qbx-w-%s{display:block;border:1px solid #d7dee6;border-radius:10px;overflow:hidden;background:#fff;margin:14px 0;max-width:640px;}" % S
    c += '.qbx-w-%s{position:relative !important;}.qbx-w-%s input[type="radio"]{%s}' % (S, S, RADIO_HIDE)
    c += ".qbx-w-%s .qbx-bar-%s{display:flex;flex-wrap:wrap;gap:5px;background:#f2f5f8;border-bottom:1px solid #d7dee6;padding:8px 10px;align-items:center;}" % (S, S)
    for k in keys:
        c += ".qbx-w-%s input.qbx-r-%s-%s:focus-visible ~ .qbx-bar-%s label.qbx-l-%s-%s{%s}" % (S, S, k, S, S, k, TAB_RING)
    c += ".qbx-w-%s .qbx-bar-%s .qbx-lbl{font-weight:700;font-size:12px;color:#5b6b7b;margin-right:2px;text-transform:uppercase;letter-spacing:.4px;}" % (S, S)
    c += ".qbx-w-%s .qbx-bar-%s label{padding:5px 12px;border-radius:999px;font-size:13px;font-weight:600;color:#41506b;background:#fff;border:1px solid #d7dee6;cursor:pointer;user-select:none;}" % (S, S)
    c += ".qbx-w-%s .qbx-bar-%s label:hover{background:#eef3f8;}" % (S, S)
    for k in keys:
        c += ".qbx-w-%s input.qbx-r-%s-%s:checked ~ .qbx-bar-%s label.qbx-l-%s-%s{background:#1f6fb2;color:#fff;border-color:#1f6fb2;}" % (S, S, k, S, S, k)
    c += ".qbx-w-%s .qbx-bar-%s .qbx-grp{font-weight:700;font-size:12px;color:#5b6b7b;margin:0 2px 0 8px;padding-left:10px;border-left:1px solid #cdd6df;text-transform:uppercase;letter-spacing:.4px;}" % (S, S)
    c += ".qbx-w-%s .qbx-pan-%s{display:none !important;padding:14px 16px;}" % (S, S)
    for k in keys:
        c += ".qbx-w-%s input.qbx-r-%s-%s:checked ~ .qbx-pans-%s .qbx-p-%s-%s{display:block !important;}" % (S, S, k, S, S, k)
    c += ".qbx-w-%s .qbx-ph-%s{display:none;}" % (S, S)
    c += "@media print{.qbx-w-%s .qbx-pan-%s{display:block !important;border-top:1px solid #eef1f4;}.qbx-w-%s .qbx-bar-%s{display:none !important;}.qbx-w-%s .qbx-ph-%s{display:block;font-weight:700;margin:6px 0 4px;color:#1f6fb2;}}" % (S, S, S, S, S, S)
    return c + "</style>"

# A1/A2 (BEG4 Ch5 tech block walk, Hala 'Yes, apply all' 2026-12-13): a visible caption carries its own colour,
# #595959 (Learn's CSS greys captions to #777, 4.48:1); the scroll box round a table is a named, focusable region
# (tabindex="0" role="region") so a keyboard user can scroll it (axe scrollable-region-focusable).
def build_table_tab(highlight_var, table_html, readoff):
    """Table-tab inner: per-iteration highlight <style> ref + scoped table + read-off.
    highlight_var: a variable ref whose column holds table_highlight(...) (Solution
    only). table_html: the <table class="qbx-zt">...</table> from normal_table().
    readoff: the 'find the area ... read off z' sentence."""
    return (highlight_var + '<div class="qbx-zthl">'
            '<span class="qbx-ztcap">Standard normal distribution table &mdash; cumulative area to the left of <var>z</var></span>'
            '<div class="qbx-ztwrap" tabindex="0" role="region" aria-label="Standard normal distribution table">' + table_html + "</div></div><br />\n" + readoff)

def tech_tabs(suf, op, table_inner, vals, title=None):
    """The 9-tool Table + Technology Instructions tab widget (BEG 4e 6.2.28 house
    standard). suf: unique class token (e.g. 'cq2solm'). op: a TAB_OPS key
    ('inverse-normal' | 'normal-probability-cdf'). table_inner: from
    build_table_tab(). vals: dict of value refs for the card templates, e.g.
    {'a': '@Expression[7]', 'res': '@Expression[8]'} for inverse-normal, or
    {'lo': '...', 'hi': '...', 'z': '...', 'res': '...'} for the cdf op."""
    spec = TAB_OPS[op]
    S = suf
    title = title or spec["title"]
    res = vals["res"]
    keys = ["table"] + [t[0] for t in spec["syntax"]] + [m[0] for m in spec["menus"]]
    css = _tabcss(S, keys)
    # S6 (Hala 2026-12-10): one spoken line before the radios; the bar's captions are aria-hidden
    inputs = SAY_TABLE + "".join('<input type="radio" name="mp%s" class="qbx-r-%s-%s" id="qbx-%s-%s"%s>'
                     % (S, S, k, S, k, " checked" if k == "table" else "") for k in keys)
    bar = '<div class="qbx-bar-%s"><span class="qbx-lbl" aria-hidden="true">Show:</span><label class="qbx-l-%s-table" for="qbx-%s-table">Table</label><span class="qbx-grp" aria-hidden="true">Technology Instructions:</span>' % (S, S, S)
    for k in keys[1:]:
        bar += '<label class="qbx-l-%s-%s" for="qbx-%s-%s">%s</label>' % (S, k, S, k, _LABELS[k])
    bar += "</div>"
    pans = '<div class="qbx-pan-%s qbx-p-%s-table"><span class="qbx-ph-%s">Table</span>%s</div>' % (S, S, S, table_inner)
    for k, header, bg, fn, args in spec["syntax"]:
        pans += '<div class="qbx-pan-%s qbx-p-%s-%s"><span class="qbx-ph-%s">%s</span>%s</div>' % (
            S, S, k, S, _LABELS[k], _syncard(bg, header, fn, args.format(**vals), res, spec["footer"].format(**vals)))
    for k, header, bg, chips, desc in spec["menus"]:
        pans += '<div class="qbx-pan-%s qbx-p-%s-%s"><span class="qbx-ph-%s">%s</span>%s</div>' % (
            S, S, k, S, _LABELS[k], _menucard(bg, header, chips, desc.format(**vals), spec["footer"].format(**vals)))
    head = '<div style="background:#1f4e78;color:#fff;font-weight:600;padding:8px 14px;border-top-left-radius:10px;border-top-right-radius:10px;">%s</div>' % title
    return css + '<div class="qbx-w-%s">%s%s%s<div class="qbx-pans-%s">%s</div></div>' % (S, head, inputs, bar, S, pans)


# ============================================================================
# Binomial method blocks + table/technology answer validation  (house standard)
# ----------------------------------------------------------------------------
# The TABLE method reads an ALREADY-ROUNDED cumulative value and subtracts, so
# its 4-dp answer can differ from TECHNOLOGY (which rounds the full-precision
# result) by 0.0001 in the last place. Therefore, for every binomial cumulative
# FR answer you MUST:
#   1. attach TABLE_TECH_TOLERANCE to the FR step's `metadata` (accepts both), and
#   2. show BOTH rounded answers in the Solution (table value in the Table tab,
#      technology value in the tool cards) plus a one-line note.
# Use binom_table_tech() to compute both answers + the tolerance metadata, and
# drive the widget with tech_tabs() using op 'binomial-upper' | 'binomial-atleast'
# | 'binomial-equal'. Build the Table tab from cum_binom_table().
# ============================================================================
import math as _math
TABLE_TECH_TOLERANCE = {"Tolerance": "0.0001", "DecimalAccuracy": "4"}

def _bpmf(k, n, p): return _math.comb(n, k) * p**k * (1 - p)**(n - k)
def _bcdf(x, n, p): return sum(_bpmf(k, n, p) for k in range(0, int(x) + 1))
def _r4f(v): return round(v + 1e-12, 4)
def _s4(v): return "%.4f" % _r4f(v)

def binom_table_tech(n, p, event, k):
    """Validate a binomial cumulative FR answer for BOTH methods.
    event: 'upper' -> P(X>k) | 'atleast' -> P(X>=k) | 'atmost' -> P(X<=k) |
           'equal' -> P(X=k). Returns a dict:
      ans_tech   : full-precision technology value, rounded 4 dp (store as the answer)
      ans_table  : value obtained from the already-rounded table, 4 dp (also accepted)
      cdf_table  : the rounded cumulative value the student reads from the table
      cdf_arg    : the x looked up in the table (k, k-1, or k)
      tolerance  : {"Tolerance":"0.0001","DecimalAccuracy":"4"} -> FR step metadata
    ans_tech and ans_table can differ by 0.0001; the tolerance accepts both."""
    T = dict(TABLE_TECH_TOLERANCE)
    if event in ("upper", "atleast", "atmost"):
        arg = k if event != "atleast" else k - 1
        ct = _r4f(_bcdf(arg, n, p))
        if event == "atmost":
            return dict(ans_tech="%.4f" % ct, ans_table="%.4f" % ct,
                        cdf_table="%.4f" % ct, cdf_arg=str(arg), tolerance=T)
        return dict(ans_tech=_s4(1 - _bcdf(arg, n, p)), ans_table=_s4(1 - ct),
                    cdf_table="%.4f" % ct, cdf_arg=str(arg), tolerance=T)
    if event == "equal":
        hi = _r4f(_bcdf(k, n, p)); lo = _r4f(_bcdf(k - 1, n, p))
        return dict(ans_tech=_s4(_bpmf(k, n, p)), ans_table=_s4(hi - lo),
                    cdf_table="%.4f" % hi, cdf_arg=str(k), tolerance=T)
    raise ValueError("event must be upper/atleast/atmost/equal, got %r" % event)

def cum_binom_table(n, p_used, x_look, pcols, caption):
    """Excerpt of the cumulative binomial table for this n: rows x=0..n, columns
    pcols (the cumulative P(X<=x)). Pre-highlighted for the Solution: the p_used
    column and x_look row teal, their intersection yellow. Bake into a variable
    column and inject via @Variable in the Solution only."""
    TEAL = "background:#d4efe6"; YEL = "background:#fff3b0;font-weight:700"
    th = '<th scope="col">x</th>' + ''.join(
        ('<th scope="col" style="%s">%.2f</th>' % (TEAL, pc)) if abs(pc - p_used) < 1e-9
        else ('<th scope="col">%.2f</th>' % pc) for pc in pcols)
    body = ""
    for x in range(0, n + 1):
        rhl = (x == x_look)
        cells = '<th scope="row"%s>%d</th>' % ((' style="%s"' % TEAL) if rhl else "", x)
        for pc in pcols:
            v = _s4(_bcdf(x, n, pc)); chl = abs(pc - p_used) < 1e-9
            st = YEL if (rhl and chl) else (TEAL if (rhl or chl) else "")
            # mark_cell() has been a passthrough since 2026-08-14: a cell already
            # painted yellow does not take a second, invisible highlight (§4a).
            # The table-level sentence below is the only announcement.
            payload = mark_cell(v) if (rhl and chl) else v
            cells += '<td%s>%s</td>' % ((' style="%s"' % st) if st else "", payload)
        body += "<tr>%s</tr>" % cells
    # §4a, changed 2026-08-14: the announcement follows the table so the reader
    # describes the table first and identifies the highlighted row second.
    tail = sr_only(lookup_sentence(
        x_look, "%.2f" % p_used, _s4(_bcdf(x_look, n, p_used)),
        row_name="x", col_name="p", value_name="cumulative probability to use"))
    return ('<table class="data-table" summary="Cumulative binomial probabilities '
            'P(X at most x) for n=%d; rows x=0..%d, columns are p; highlighted cell is '
            'the looked-up value."><caption style="color:#595959">%s</caption><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table>' % (n, n, caption, th, body)) + tail

# --- binomial ops for tech_tabs() (same 9-tool widget as the normal ops) -----
TAB_OPS["binomial-upper"] = {          # P(X>x) = 1 - P(X<=x); vals: n,p,x,res
    "title": "Find the Probability", "footer": "This gives P(X &gt; {x}) = <b>{res}</b>.",
    "syntax": [("ti", "TI-84 Plus &middot; DISTR", "#3a3a3c", "1 - binomcdf", "({n}, {p}, {x})"),
               ("xl", "Excel &middot; Function", "#217346", "=1 - BINOM.DIST", "({x}, {n}, {p}, TRUE)"),
               ("ds", "Desmos &middot; distribution", "#26803a", "1 - binomialdist", "({n}, {p}).cdf({x})"),
               ("r", "R &middot; console", "#276DC3", "1 - pbinom", "({x}, {n}, {p})")],
    "menus": [("mt", "Minitab &middot; menu", "#4b2e83", ["Calc", "Probability Distributions", "Binomial&hellip;"],
               "Choose <b>Cumulative probability</b>, trials <b>{n}</b>, event probability <b>{p}</b>; enter <b>{x}</b> as the Input constant, then subtract from 1."),
              ("rg", "Rguroo &middot; menu", "#6f42c1", ["Probability Calculator", "Discrete", "Binomial"],
               "Set trials <b>{n}</b>, success probability <b>{p}</b>; read the probability for X &gt; {x}."),
              ("sp", "SPSS &middot; Compute", "#1f5fa6", ["Transform", "Compute Variable&hellip;"],
               'Use <span style="font-family:Consolas,monospace;">1 - CDF.BINOM({x}, {n}, {p})</span>.'),
              ("jmp", "JMP &middot; formula", "#b35409", ["Cols", "New Formula Column", "Probability"],
               'Use <span style="font-family:Consolas,monospace;">1 - Binomial Distribution({p}, {n}, {x})</span>.'),
              ("hk", "Hawkes &middot; menu", "#b8121b", ["Discrete Distributions", "Binomial"],
               "Enter trials <b>{n}</b>, success probability <b>{p}</b>; take cumulative P(X &le; {x}) and subtract from 1.")],
}
TAB_OPS["binomial-atleast"] = {        # P(X>=m) = 1 - P(X<=m-1); vals: n,p,xm1,m,res
    "title": "Find the Probability", "footer": "This gives P(X &ge; {m}) = <b>{res}</b>.",
    "syntax": [("ti", "TI-84 Plus &middot; DISTR", "#3a3a3c", "1 - binomcdf", "({n}, {p}, {xm1})"),
               ("xl", "Excel &middot; Function", "#217346", "=1 - BINOM.DIST", "({xm1}, {n}, {p}, TRUE)"),
               ("ds", "Desmos &middot; distribution", "#26803a", "1 - binomialdist", "({n}, {p}).cdf({xm1})"),
               ("r", "R &middot; console", "#276DC3", "1 - pbinom", "({xm1}, {n}, {p})")],
    "menus": [("mt", "Minitab &middot; menu", "#4b2e83", ["Calc", "Probability Distributions", "Binomial&hellip;"],
               "Choose <b>Cumulative probability</b>, trials <b>{n}</b>, event probability <b>{p}</b>; enter <b>{xm1}</b> as the Input constant, then subtract from 1."),
              ("rg", "Rguroo &middot; menu", "#6f42c1", ["Probability Calculator", "Discrete", "Binomial"],
               "Set trials <b>{n}</b>, success probability <b>{p}</b>; read the probability for X &ge; {m}."),
              ("sp", "SPSS &middot; Compute", "#1f5fa6", ["Transform", "Compute Variable&hellip;"],
               'Use <span style="font-family:Consolas,monospace;">1 - CDF.BINOM({xm1}, {n}, {p})</span>.'),
              ("jmp", "JMP &middot; formula", "#b35409", ["Cols", "New Formula Column", "Probability"],
               'Use <span style="font-family:Consolas,monospace;">1 - Binomial Distribution({p}, {n}, {xm1})</span>.'),
              ("hk", "Hawkes &middot; menu", "#b8121b", ["Discrete Distributions", "Binomial"],
               "Enter trials <b>{n}</b>, success probability <b>{p}</b>; take cumulative P(X &le; {xm1}) and subtract from 1.")],
}
TAB_OPS["binomial-equal"] = {          # P(X=x); vals: n,p,x,res
    "title": "Find the Probability", "footer": "This gives P(X = {x}) = <b>{res}</b>.",
    "syntax": [("ti", "TI-84 Plus &middot; DISTR", "#3a3a3c", "binompdf", "({n}, {p}, {x})"),
               ("xl", "Excel &middot; Function", "#217346", "=BINOM.DIST", "({x}, {n}, {p}, FALSE)"),
               ("ds", "Desmos &middot; distribution", "#26803a", "binomialdist", "({n}, {p}).pdf({x})"),
               ("r", "R &middot; console", "#276DC3", "dbinom", "({x}, {n}, {p})")],
    "menus": [("mt", "Minitab &middot; menu", "#4b2e83", ["Calc", "Probability Distributions", "Binomial&hellip;"],
               "Choose <b>Probability</b>, trials <b>{n}</b>, event probability <b>{p}</b>; enter <b>{x}</b> as the Input constant."),
              ("rg", "Rguroo &middot; menu", "#6f42c1", ["Probability Calculator", "Discrete", "Binomial"],
               "Set trials <b>{n}</b>, success probability <b>{p}</b>; read the probability for X = {x}."),
              ("sp", "SPSS &middot; Compute", "#1f5fa6", ["Transform", "Compute Variable&hellip;"],
               'Use <span style="font-family:Consolas,monospace;">PDF.BINOM({x}, {n}, {p})</span>.'),
              ("jmp", "JMP &middot; formula", "#b35409", ["Cols", "New Formula Column", "Probability"],
               'Use <span style="font-family:Consolas,monospace;">Binomial Probability({p}, {n}, {x})</span>.'),
              ("hk", "Hawkes &middot; menu", "#b8121b", ["Discrete Distributions", "Binomial"],
               "Enter trials <b>{n}</b>, success probability <b>{p}</b>; read P(X = {x}).")],
}
