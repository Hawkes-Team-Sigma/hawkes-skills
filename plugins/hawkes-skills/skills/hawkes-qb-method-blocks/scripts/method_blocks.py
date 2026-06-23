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
_N = NormalDist()

# ---------------------------------------------------------------- technology
_TOOLS = {
    "TI": ("TI-84 Plus &middot; DISTR", "#3a3a3c", "#edf4ed", "&#8250;"),
    "XL": ("Excel &middot; Function",   "#217346", "#f6f8fa", "fx"),
    "DS": ("Desmos &middot; cdf",       "#2f9e44", "#f7f9fc", "1"),
}
_FN = '<span style="color:#8250df;font-weight:600;">%s</span>'
_PB = '<span style="color:#0550ae;">%s</span>'
def _f(tool, z):
    if tool == "TI": return _FN % "normalcdf" + _PB % "(" + "-1E99, " + z + ", 0, 1" + _PB % ")"
    if tool == "XL": return _FN % "=NORM.S.DIST" + _PB % "(" + z + ", TRUE" + _PB % ")"
    return _FN % "normaldist" + _PB % "(" + "0,1" + _PB % ")" + ".cdf" + _PB % "(" + z + _PB % ")"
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
ZTSTYLE = ("<style>.ztcap{display:block;font-size:11px;color:#64748b;margin:6px 0 3px;font-family:'Segoe UI',Arial,sans-serif;}"
 ".ztwrap{max-height:260px;overflow:auto;border:1px solid #d0d7de;border-radius:6px;display:inline-block;max-width:100%;margin-bottom:4px;}"
 "table.zt{border-collapse:collapse;font-size:12px;font-family:Consolas,monospace;}"
 "table.zt th,table.zt td{border:1px solid #e6e9ee;padding:3px 8px;text-align:center;white-space:nowrap;}"
 "table.zt thead th{position:sticky;top:0;background:#eef2f6;z-index:2;}"
 "table.zt tbody th{position:sticky;left:0;background:#eef2f6;font-weight:600;}"
 "@media print{.ztwrap{max-height:none !important;overflow:visible !important;}}</style>")
def normal_table():
    """Static scrollable cumulative standard-normal table (z = -3.4..3.4)."""
    head = '<th scope="col">z</th>' + ''.join('<th scope="col">.0%d</th>' % c for c in range(10))
    rows = ''
    for r in range(-34, 35):
        R = r / 10.0
        cells = ''.join('<td>%.4f</td>' % _N.cdf(R + (c / 100.0 if R >= 0 else -c / 100.0)) for c in range(10))
        lab = ('&#8722;%.1f' % abs(R)) if R < 0 else ('%.1f' % R)
        rows += '<tr><th scope="row">%s</th>%s</tr>' % (lab, cells)
    return ('<span class="ztcap">Standard normal distribution table &mdash; cumulative area to the left of z</span>'
            '<div class="ztwrap"><table class="zt"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>') % (head, rows)
def table_highlight(zstr, both_tails=True):
    """Per-iteration solution highlight <style>. zstr like '2.09'. Scope = .zthl.
    both_tails=True highlights -z and +z rows (area-between style); False = +z only."""
    r = round(float(zstr[:3]) * 10); c = int(zstr[3]); col = c + 2
    rp, rn = r + 35, -r + 35
    teal, yel = "#cfe6ec", "#fff2a6"
    s = "<style>" + ".zthl .zt thead th:nth-child(%d){background:%s !important;}" % (col, teal)
    s += ".zthl .zt tbody td:nth-child(%d){background:%s !important;}" % (col, teal)
    rowset = [rp, rn] if both_tails else [rp]
    for rr in rowset:
        s += ".zthl .zt tbody tr:nth-child(%d) th,.zthl .zt tbody tr:nth-child(%d) td{background:%s !important;}" % (rr, rr, teal)
    cells = ",".join(".zthl .zt tbody tr:nth-child(%d) td:nth-child(%d)" % (rr, col) for rr in rowset)
    s += "%s{background:%s !important;font-weight:700;color:#1e5631;}" % (cells, yel)
    return s + "</style>"

# ---------------------------------------------------------- checkbox collapse
def collapsible(suf, label, content):
    """qbcoll checkbox collapsible (proven on the student screen at top level)."""
    C = "qbcoll_" + suf
    css = ("<style>"
     + ".%s{float:none !important;clear:both !important;width:auto !important;display:block !important;margin:10px 0 !important;padding:0 !important;position:static !important;}" % C
     + '.%s input[type="checkbox"]{display:none !important;}' % C
     + ".%s label.collapse-label{display:inline-block !important;padding:4px 0 !important;color:#1f6fb2 !important;font-weight:600 !important;font-size:14px !important;cursor:pointer !important;user-select:none !important;}" % C
     + ".%s label.collapse-label:hover{text-decoration:underline !important;}" % C
     + ".%s .collapse-content{display:none !important;}" % C
     + '.%s input[type="checkbox"]:checked ~ .collapse-content{display:block !important;}' % C
     + ".%s .icon-expanded{display:none;}" % C
     + '.%s input[type="checkbox"]:checked ~ label.collapse-label .icon-collapsed{display:none;}' % C
     + '.%s input[type="checkbox"]:checked ~ label.collapse-label .icon-expanded{display:inline;}' % C
     + "@media print{.%s label.collapse-label{display:none !important;}.%s .collapse-content{display:block !important;}}" % (C, C)
     + "</style>")
    html = ('<div class="%s"><input id="%s_check" type="checkbox" />' % (C, C)
     + '<label class="collapse-label" for="%s_check"><span class="icon-collapsed">&#9654;</span><span class="icon-expanded">&#9660;</span> %s</label>' % (C, label)
     + '<div class="collapse-content">%s</div></div>' % content)
    return css + html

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
     + '.mt-%s{display:block !important;float:none !important;clear:both !important;width:auto !important;position:static !important;margin:14px 0 !important;padding:0 !important;border:1px solid #d7dee6;border-radius:10px;overflow:hidden;background:#fff;}' % S
     + '.mt-%s input[type="radio"]{display:none !important;}' % S
     + '.mt-%s .bar-%s{display:flex;background:#f2f5f8;border-bottom:1px solid #d7dee6;}' % (S, S)
     + '.mt-%s .bar-%s label{flex:1;text-align:center;padding:10px 14px;font-weight:600;font-size:14px;color:#5b6b7b;cursor:pointer;user-select:none;border-bottom:3px solid transparent;}' % (S, S)
     + '.mt-%s input.rt-%s:checked ~ .bar-%s label.lt-%s,.mt-%s input.rx-%s:checked ~ .bar-%s label.lx-%s{color:#1f6fb2;background:#fff;border-bottom-color:#1f6fb2;}' % (S, S, S, S, S, S, S, S)
     + '.mt-%s .pan-%s{display:none !important;padding:14px 16px;}' % (S, S)
     + '.mt-%s input.rt-%s:checked ~ .pans-%s .pt-%s{display:block !important;}' % (S, S, S, S)
     + '.mt-%s input.rx-%s:checked ~ .pans-%s .px-%s{display:block !important;}' % (S, S, S, S)
     + '@media print{.mt-%s .pan-%s{display:block !important;}.mt-%s .bar-%s{display:none !important;}}' % (S, S, S, S)
     + "</style>")
    html = ('<div class="mt-%s"><input type="radio" name="%s" class="rt-%s" id="%s_t" checked><input type="radio" name="%s" class="rx-%s" id="%s_x">' % (S, S, S, S, S, S, S)
     + '<div class="bar-%s"><label class="lt-%s" for="%s_t">Table</label><label class="lx-%s" for="%s_x">External technology software</label></div>' % (S, S, S, S, S)
     + '<div class="pans-%s"><div class="pan-%s pt-%s" id="%s_pt">%s</div>' % (S, S, S, S, table_inner)
     + '<div class="pan-%s px-%s" id="%s_px">%s</div></div></div>' % (S, S, S, tech_inner))
    return css + html
