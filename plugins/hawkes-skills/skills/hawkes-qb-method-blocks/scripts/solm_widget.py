"""solm_widget.py — the house 9-tool Technology Instructions tab widget.

THE technology method block. NO IFRAMES — the Function Finder embed is retired.
Every technology block is this value-filled widget: a pill tab-bar over nine
steps-only cards (TI-84, Excel, Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes),
each card showing that tool's own steps and the value EXACTLY as that tool
displays it (full precision, green). The Solution prose keeps the ROUNDED answer;
the accepted FR answers come from hawkes-qb-tech-answers (one 100%-credit answer
box per method cluster; per-answer `textBoxes` when a step has several boxes).

Card rules (the BEG 4e 3.3.TH6 standard — widgets q33qrt / q33iqr):
  * steps only: a Setup line + one labeled `›` row per step — no prose that
    explains or compares tools;
  * one value per row, shown as the tool displays it (Excel QUARTILE.EXC 555.35,
    R quantile 559.475, SPSS 555.3500, ...);
  * when tools legitimately disagree, close the widget with ONE line: values
    vary with the tool's convention; each method-consistent answer is accepted.

Rendering rules honored: class-based :checked ~ selectors only, radios precede
.bar and .pans, no <details>/<summary>, @media print expands every panel, widget
placed at the TOP LEVEL of the tutor field (never nested in another widget).

Usage:
    from solm_widget import scard, solm_tech_only, solm
    tools = [
      ("ti", scard("TI-84 Plus &middot; 1-Var Stats", "#3a3a3c",
                   "STAT &rsaquo; Edit &rsaquo; enter the data in L1",
                   [("Compute", "STAT &rsaquo; CALC &rsaquo; 1:1-Var Stats L1", None),
                    ("Q&#8321;", "scroll down to Q1", "558.3")])),
      ...
    ]
    html = solm_tech_only("q33qrt", "Find the Quartiles", tools)   # no Table tab
    # or, when the operation HAS a lookup table (6.2.28 layout):
    html = solm("cq3f", "Find the Area", table_inner, tools)

House tool colors: ti #3a3a3c, xl #217346, ds #26803a, r #276DC3, mt #4b2e83,
rg #6f42c1, sp #1f5fa6, jmp #b35409, hk #b8121b.
"""

TOOL_LABEL = {"ti": "TI-84", "xl": "Excel", "ds": "Desmos", "r": "R",
              "mt": "Minitab", "rg": "Rguroo", "sp": "SPSS", "jmp": "JMP",
              "hk": "Hawkes"}

TOOL_COLOR = {"ti": "#3a3a3c", "xl": "#217346", "ds": "#26803a", "r": "#276DC3",
              "mt": "#4b2e83", "rg": "#6f42c1", "sp": "#1f5fa6",
              "jmp": "#b35409", "hk": "#b8121b"}

_CARD_OPEN = ('<span style="display:block;border:1px solid #d0d7de;border-radius:6px;overflow:hidden;'
              'font-family:Calibri,\'Segoe UI\',sans-serif;background:#fff;max-width:520px;margin:4px 0;">')


def _hdr(bg, t):
    return ('<span style="display:block;background:%s;color:#fff;padding:4px 12px;font-weight:600;'
            'letter-spacing:.3px;">%s</span>' % (bg, t))


def scard(header, bg, setup, rows):
    """Steps-only tool card: colored header + Setup line + one labeled &rsaquo; row
    per step. rows = [(label, monospace_syntax, displayed_result_or_None), ...].
    The result is what the STUDENT SEES in that tool (full precision), in green."""
    out = _CARD_OPEN + _hdr(bg, header)
    out += ('<span style="display:block;padding:7px 12px 4px;font-size:12.5px;color:#24292f;">'
            '<span style="font-weight:700;color:#5b6b7b;">Setup:</span> %s</span>' % setup)
    for label, syn, res in rows:
        row = ('<span style="display:block;padding:5px 12px;border-top:1px solid #f0f3f6;font-size:13px;">'
               '<span style="display:inline-block;color:#9aa0a6;margin-right:8px;">&rsaquo;</span>'
               '<span style="font-weight:700;color:#5b6b7b;margin-right:8px;">%s</span>'
               '<span style="font-family:Consolas,monospace;color:#24292f;">%s</span>' % (label, syn))
        if res:
            row += ' <span style="color:#1e7e34;font-weight:600;">= %s</span>' % res
        row += '</span>'
        out += row
    return out + '</span>'


def _solm_css(S, keys):
    c = "<style>"
    c += ".qbx-w-%s{display:block;border:1px solid #d7dee6;border-radius:10px;overflow:hidden;background:#fff;margin:14px 0;max-width:640px;}" % S
    # F1 (Hala 2026-12-10): radios out of sight but focusable; ring on the focused pill
    c += '.qbx-w-%s{position:relative !important;}.qbx-w-%s input[type="radio"]{position:absolute !important;top:0 !important;left:0 !important;opacity:0 !important;width:1px !important;height:1px !important;margin:0 !important;}' % (S, S)
    c += ".qbx-w-%s .qbx-bar-%s{display:flex;flex-wrap:wrap;gap:5px;background:#f2f5f8;border-bottom:1px solid #d7dee6;padding:8px 10px;align-items:center;}" % (S, S)
    for k in keys:
        c += ".qbx-w-%s input.qbx-r-%s-%s:focus-visible ~ .qbx-bar-%s label.qbx-l-%s-%s{outline:3px solid #1f6fb2;outline-offset:2px;}" % (S, S, k, S, S, k)
    c += ".qbx-w-%s .qbx-bar-%s .qbx-lbl{font-weight:700;font-size:12px;color:#5b6b7b;margin-right:2px;text-transform:uppercase;letter-spacing:.4px;}" % (S, S)
    c += ".qbx-w-%s .qbx-bar-%s .qbx-grp{font-weight:700;font-size:12px;color:#5b6b7b;margin:0 2px 0 8px;padding-left:10px;border-left:1px solid #cdd6df;text-transform:uppercase;letter-spacing:.4px;}" % (S, S)
    c += ".qbx-w-%s .qbx-bar-%s label{padding:5px 12px;border-radius:999px;font-size:13px;font-weight:600;color:#41506b;background:#fff;border:1px solid #d7dee6;cursor:pointer;user-select:none;}" % (S, S)
    c += ".qbx-w-%s .qbx-bar-%s label:hover{background:#eef3f8;}" % (S, S)
    for k in keys:
        c += ".qbx-w-%s input.qbx-r-%s-%s:checked ~ .qbx-bar-%s label.qbx-l-%s-%s{background:#1f6fb2;color:#fff;border-color:#1f6fb2;}" % (S, S, k, S, S, k)
    c += ".qbx-w-%s .qbx-pan-%s{display:none !important;padding:14px 16px;}" % (S, S)
    for k in keys:
        c += ".qbx-w-%s input.qbx-r-%s-%s:checked ~ .qbx-pans-%s .qbx-p-%s-%s{display:block !important;}" % (S, S, k, S, S, k)
    c += ".qbx-w-%s .qbx-ph-%s{display:none;}" % (S, S)
    c += ("@media print{.qbx-w-%s .qbx-pan-%s{display:block !important;}.qbx-w-%s .qbx-bar-%s{display:none !important;}"
          ".qbx-w-%s .qbx-ph-%s{display:block;font-weight:700;margin:6px 0 4px;color:#1f6fb2;}}" % (S, S, S, S, S, S))
    return c + "</style>"


def _title_bar(title):
    return ('<div style="background:#1f4e78;color:#fff;font-weight:600;padding:8px 14px;'
            'border-top-left-radius:10px;border-top-right-radius:10px;">%s</div>' % title)


def solm_tech_only(suf, title, tools):
    """9-tool value-filled Technology Instructions widget, NO Table tab — for
    operations with no lookup table (quartiles, IQR, descriptive stats).
    suf = unique class token per widget (e.g. q33qrt); tools = ordered
    [(key, card_html), ...] with keys from TOOL_LABEL."""
    S = suf
    keys = [k for k, _ in tools]
    css = _solm_css(S, keys)
    # S6 (Hala 2026-12-10): one spoken line before the radios; the bar's captions are aria-hidden
    inputs = '<span class="sr-only">Choose the technology instructions for one tool:&nbsp;</span>' + "".join(
        '<input type="radio" name="mp%s" class="qbx-r-%s-%s" id="qbx-%s-%s"%s>'
        % (S, S, k, S, k, " checked" if k == keys[0] else "") for k in keys)
    bar = '<div class="qbx-bar-%s"><span class="qbx-lbl" aria-hidden="true">Technology Instructions:</span>' % S
    for k, _ in tools:
        bar += '<label class="qbx-l-%s-%s" for="qbx-%s-%s">%s</label>' % (S, k, S, k, TOOL_LABEL[k])
    bar += "</div>"
    pans = ""
    for k, card in tools:
        pans += '<div class="qbx-pan-%s qbx-p-%s-%s"><span class="qbx-ph-%s">%s</span>%s</div>' % (S, S, k, S, TOOL_LABEL[k], card)
    return css + '<div class="qbx-w-%s">%s%s%s<div class="qbx-pans-%s">%s</div></div>' % (
        S, _title_bar(title), inputs, bar, S, pans)


def solm(suf, title, table_inner, tools):
    """Same widget with a leading Table tab (the BEG 4e 6.2.28 layout), for
    operations that DO have a lookup table. Table tab is checked by default."""
    S = suf
    keys = ["table"] + [k for k, _ in tools]
    css = _solm_css(S, keys)
    inputs = '<span class="sr-only">Choose the table or the technology instructions for one tool:&nbsp;</span>' + "".join(
        '<input type="radio" name="mp%s" class="qbx-r-%s-%s" id="qbx-%s-%s"%s>'
        % (S, S, k, S, k, " checked" if k == "table" else "") for k in keys)
    bar = ('<div class="qbx-bar-%s"><span class="qbx-lbl" aria-hidden="true">Show:</span>'
           '<label class="qbx-l-%s-table" for="qbx-%s-table">Table</label>'
           '<span class="qbx-grp" aria-hidden="true">Technology Instructions:</span>' % (S, S, S))
    for k, _ in tools:
        bar += '<label class="qbx-l-%s-%s" for="qbx-%s-%s">%s</label>' % (S, k, S, k, TOOL_LABEL[k])
    bar += "</div>"
    pans = '<div class="qbx-pan-%s qbx-p-%s-table"><span class="qbx-ph-%s">Table</span>%s</div>' % (S, S, S, table_inner)
    for k, card in tools:
        pans += '<div class="qbx-pan-%s qbx-p-%s-%s"><span class="qbx-ph-%s">%s</span>%s</div>' % (S, S, k, S, TOOL_LABEL[k], card)
    return css + '<div class="qbx-w-%s">%s%s%s<div class="qbx-pans-%s">%s</div></div>' % (
        S, _title_bar(title), inputs, bar, S, pans)
