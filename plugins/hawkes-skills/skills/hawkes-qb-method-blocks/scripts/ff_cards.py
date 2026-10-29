# -*- coding: utf-8 -*-
"""ff_cards.py — start a 9-tool tech block FROM the Function Finder, not from memory.

``solm_widget.py`` renders cards; this module decides what goes IN them. It reads
``references/ff_snapshot.json`` (written by ``ff_snapshot.py``) so the menu path
and function syntax on every card are the ones the student was actually taught.

Typical authoring call:

    from ff_cards import op_routes, precision, build_cards
    from solm_widget import solm_tech_only

    routes = op_routes("Descriptive Statistics: One Variable")
    # routes["rg"] -> "Analytics > Analysis > Numerical Summaries > Univariate: ..."

    cards = build_cards(
        op="Descriptive Statistics: One Variable",
        setup={"ti": "STAT &rsaquo; Edit &rsaquo; enter the sale prices in L1", ...},
        rows={"ti": [("Mean", "read x&#772;", "@Variable.var[M]")], ...},
    )
    html = solm_tech_only("rd1s1m", "Calculate the Mean and the Median", cards)

and to fill the green values at each tool's own display precision:

    vals = precision(1.1126972805)
    vals["ti"]  -> "1.112697281"     vals["r"]   -> "1.112697"
    vals["mt"]  -> "1.1127"          vals["sp"]  -> "1.11270"

DISPLAY PRECISION — where the rule set comes from
-------------------------------------------------
Reverse-engineered from the live 3.2.TH6 capture, where s = 406.90794160 and the
nine tools printed: TI/Excel/Desmos 406.9079416, R 406.9079, Minitab 406.91,
Rguroo 406.9079, SPSS 406.90794, JMP 406.90794, Hawkes 406.9079. That is:

    ti, xl, ds : 10 significant digits
    r          :  7 significant digits   (R's default options(digits = 7))
    mt         :  5 significant digits
    rg, hk     :  4 decimal places
    sp, jmp    :  5 decimal places

The rule reproduces all nine captured values exactly. PRECISION_BY_OP replaces it for
Normal Probability and Inverse Normal with the rule read from the Other Technologies
panels' Result lines (BEG4 ch06), which are the source of truth. It is a
good default, NOT a
substitute for a live capture on a new statistic — a tool that switches to
scientific notation, or prints a fixed width regardless of magnitude, will break
it. Re-verify when the magnitude is far from the captured case.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ff_snapshot import DEFAULT_OUT, TOOLS, load_snapshot, step_text  # noqa: E402
from solm_widget import TOOL_COLOR, scard                  # noqa: E402

# Tool label used in a card header, e.g. "Excel &middot; STDEV.S"
TOOL_NAME = {"ti": "TI-84 Plus", "xl": "Excel", "ds": "Desmos", "r": "R",
             "mt": "Minitab", "rg": "Rguroo", "sp": "SPSS", "jmp": "JMP",
             "hk": "Hawkes"}

ORDER = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]

# Expression tools read best from `syn`; menu tools from `sc`.
EXPRESSION_TOOLS = {"ti", "xl", "ds", "r"}

_SNAP = None


def snapshot(path: str = DEFAULT_OUT) -> dict:
    global _SNAP
    if _SNAP is None:
        _SNAP = load_snapshot(path)
    return _SNAP


def operations() -> list[str]:
    return sorted(snapshot()["operations"])


def find_op(fragment: str) -> str:
    """Resolve a partial operation name, e.g. "descriptive stat" -> the full key."""
    frag = fragment.lower()
    hits = [k for k in snapshot()["operations"] if frag in k.lower()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise KeyError("no Function Finder operation matching %r" % fragment)
    raise KeyError("ambiguous: %r matches %s" % (fragment, hits))


def op_routes(op: str) -> dict[str, str]:
    """{tool: the taught route/syntax}. Menu tools get `sc`, expression tools `syn`,
    each falling back to the other, then to the first line of `steps`."""
    rec = snapshot()["operations"].get(op) or snapshot()["operations"][find_op(op)]
    out = {}
    for tool in TOOLS:
        syn, sc = rec["syn"].get(tool), rec["sc"].get(tool)
        primary, secondary = (syn, sc) if tool in EXPRESSION_TOOLS else (sc, syn)
        val = primary or secondary
        if not val and tool == "hk":
            val = rec.get("hk") or ""
        if not val:
            first = step_text((rec["steps"].get(tool) or [""])[0])
            val = first
        if val:
            out[tool] = val
    return out


# -- run-on function names must be SPOKEN in full -------------------------------
# A screen reader segments "poissoncdf" on the word it recognises and drops the
# rest: the student hears "Poisson" and cannot tell the cumulative function from
# the pdf, which is the one distinction the step turns on. (QB editors,
# 2026-08-11; ACCESSIBILITY_MARKUP_STANDARDS 3b.)
#
# Fixed HERE rather than in references/ff_snapshot.json because the snapshot is
# REGENERATED from BEG_Function_Finder.html by ff_snapshot.py -- an edit to the
# JSON is overwritten the next time anyone runs it. Normalising on read covers
# the current snapshot and every future one. The upstream Function Finder HTML
# should be corrected too, at which point this becomes a harmless no-op.
#
# aria-label is deliberately NOT used. Not because QB discards it -- QB stores
# role/aria-* verbatim (verified 2026-08-12) -- but because a hand-written label is
# the route Elite tested on 5.2.CQ9 and rejected: with 24 labels in place they
# still reported the value not being announced (2026-08-06) and asked for the maths
# to go through the Expression Builder. Naming the function in the surrounding
# prose is heard by every student, on every reader, screen or paper.
SPOKEN_FUNC = {
    "poissoncdf":  "Poisson CDF",
    "poissonpdf":  "Poisson PDF",
    "binomcdf":    "binomial CDF",
    "binompdf":    "binomial PDF",
    "normalcdf":   "normal CDF",
    "geometcdf":   "geometric CDF",
    "geometpdf":   "geometric PDF",
    "invNorm":     "inverse normal",
    "tcdf":        "t CDF",
    "Fcdf":        "F CDF",
}
_RUNON_CODE = re.compile(
    r'<code>(' + "|".join(sorted(SPOKEN_FUNC, key=len, reverse=True)) + r')(\(?)</code>')


def speakable(text: str) -> str:
    """Name a run-on function in prose the first time it appears in a step.

    ``Scroll down to <code>poissoncdf(</code>.``
        -> ``Scroll down to the Poisson CDF function, <code>poissoncdf(</code>.``

    Only the FIRST occurrence in a given step is expanded -- repeating the full
    term on every mention makes the card read like a stutter.

    IDEMPOTENT. Once the upstream Function Finder names its own functions this
    becomes a no-op, so it must not expand a name that is already introduced --
    otherwise a snapshot refresh would produce "the Poisson CDF function, the
    Poisson CDF function, <code>poissoncdf(</code>".
    """
    seen = set()

    def sub(m):
        name, paren = m.group(1), m.group(2)
        if name in seen:
            return m.group(0)
        seen.add(name)
        # Already introduced in the prose immediately before it? Leave it alone.
        lead = text[:m.start()][-60:].lower()
        if SPOKEN_FUNC[name].lower() in lead:
            return m.group(0)
        return f"the {SPOKEN_FUNC[name]} function, <code>{name}{paren}</code>"

    return _RUNON_CODE.sub(sub, text)


def op_steps(op: str, tool: str) -> list[str]:
    """The numbered instruction text the Function Finder shows for one tool.

    Run-on function names are expanded for screen readers on the way out (3b)."""
    rec = snapshot()["operations"].get(op) or snapshot()["operations"][find_op(op)]
    return [speakable(step_text(s)) for s in (rec["steps"].get(tool) or [])]


def op_sections(op: str) -> list[str]:
    rec = snapshot()["operations"].get(op) or snapshot()["operations"][find_op(op)]
    return rec.get("sec", [])


def ops_for_section(sec: str) -> list[str]:
    """Every Function Finder operation tagged to a lesson, e.g. "3.3"."""
    return sorted(k for k, v in snapshot()["operations"].items() if sec in (v.get("sec") or []))


# --------------------------------------------------------------- display precision
def _sig(x: float, n: int) -> str:
    """x to n significant digits, in FIXED notation.

    Not `%g`: that flips to scientific past the precision (5 sig figs of
    104166.6667 gives '1.0417e+05'), and no stats tool prints a mean that way —
    Minitab shows 104167. Compute the decimal places from the magnitude instead.
    """
    if x == 0:
        return "0"
    import math
    places = n - 1 - math.floor(math.log10(abs(x)))
    if places < 0:
        places = 0
    s = "%.*f" % (places, x)
    return s.rstrip("0").rstrip(".") if "." in s else s


def _dp(x: float, n: int) -> str:
    return "%.*f" % (n, x)


PRECISION_RULE = {"ti": ("sig", 10), "xl": ("sig", 10), "ds": ("sig", 10),
                  "r": ("sig", 7), "mt": ("sig", 5),
                  "rg": ("dp", 4), "hk": ("dp", 4),
                  "sp": ("dp", 5), "jmp": ("dp", 5)}


# The Other Technologies (OT) panels are the source of truth (team rule, 2026-10-29).
# Their Result lines for the normal distribution (Content.Interactives
# Source/BEG4/Other_Technologies/ch06, 6.2.10a-6.5.5, e.g. 6.4.1 = 0.630144572 /
# 0.630144572002 / 0.630145 / 0.6301446 / 0.63014 / 0.63014 / 0.63014 / 0.630145)
# read, tool by tool:
#   Excel   9 decimal places, at most 10 significant digits   ("xl" kind)
#   Desmos  12 significant digits (the value opened at full precision)
#   Minitab 6 significant digits, trailing zeros kept (0.170730)   ("sigk" kind)
#   R       7 significant digits
#   Rguroo  5 significant digits
#   SPSS, JMP 5 decimal places
#   Hawkes  6 decimal places (0.926471, 198.676520, 0.537640)
# TI-84 is not in the OT panels. Its normalcdf / invNorm drift from the exact value
# past about the seventh digit (6.5.3 screen 0.5376405433, exact 0.5376404813;
# 6.5.4 screen 4.44429795E-5, exact 4.442470956E-5), so a card cannot match the
# screen to 10 digits from a computed value: it shows 7 significant digits (author,
# 2026-10-29).
NORMAL_OT = {"ti": ("sig", 7), "xl": ("xl", 10), "ds": ("sig", 12), "mt": ("sigk", 6), "r": ("sig", 7),
             "rg": ("sig", 5), "sp": ("dp", 5), "jmp": ("dp", 5), "hk": ("dp", 6),
             # JMP's Distribution Calculator (the OT's first route) prints 4 dp
             # (0.9938, 198.6765); its formula column, the second route, prints 5.
             "jmp_calc": ("dp", 4)}
PRECISION_BY_OP = {"Normal Probability": NORMAL_OT, "Inverse Normal": NORMAL_OT}


def _render(x: float, kind: str, n: int) -> str:
    if kind == "sig":
        return _sig(x, n)
    if kind == "sigk":                       # n significant digits, zeros kept
        import math
        places = max(n - 1 - math.floor(math.log10(abs(x))), 0) if x else 0
        return "%.*f" % (places, x)
    if kind == "xl":                         # Excel: 9 dp, at most n significant digits
        import math
        places = min(9, max(n - 1 - math.floor(math.log10(abs(x))), 0)) if x else 0
        s = "%.*f" % (places, x)
        return s.rstrip("0").rstrip(".") if "." in s else s
    return _dp(x, n)


def precision(x: float, op: str | None = None) -> dict[str, str]:
    """{tool: x rendered the way that tool displays it}. See the module docstring
    for provenance — verify against a live capture for unusual magnitudes. Pass the
    Function Finder operation name as ``op`` to apply the OT-derived rule for it."""
    rule = dict(PRECISION_RULE, **PRECISION_BY_OP.get(op or "", {}))
    return {tool: _render(x, kind, n) for tool, (kind, n) in rule.items()}


# ------------------------------------------------------------------- card assembly
def build_cards(op: str, setup: dict[str, str], rows: dict[str, list],
                headers: dict[str, str] | None = None,
                order: list[str] | None = None) -> list[tuple[str, str]]:
    """Assemble the ``(tool, card_html)`` list ``solm_tech_only`` expects.

    ``setup`` and ``rows`` are per-tool and question-specific — this function does
    not invent them. What it DOES do is default the card header to the tool name
    plus the Function Finder's own short route, so a card cannot silently drift to
    a tool or menu the student was never shown.

    rows[tool] = [(label, monospace_syntax, displayed_value_or_None), ...]
    """
    routes = op_routes(op)
    headers = headers or {}
    out = []
    for tool in (order or ORDER):
        if tool not in rows:
            continue
        hdr = headers.get(tool)
        if not hdr:
            tag = routes.get(tool, "")
            # keep headers short: first menu segment or first function
            tag = tag.split("·")[0].split(",")[0].strip()
            if len(tag) > 46:
                tag = tag[:43].rstrip() + "&hellip;"
            hdr = "%s &middot; %s" % (TOOL_NAME[tool], tag) if tag else TOOL_NAME[tool]
        out.append((tool, scard(hdr, TOOL_COLOR[tool], setup.get(tool, ""), rows[tool])))
    return out


def report(op: str) -> str:
    """Human-readable dump of everything the Function Finder says about an operation —
    read this BEFORE writing a card by hand."""
    name = op if op in snapshot()["operations"] else find_op(op)
    rec = snapshot()["operations"][name]
    lines = ["=" * 78, name, "  sections: %s   chapters: %s" % (rec.get("sec"), rec.get("ch")),
             "  what: %s" % rec.get("what", ""), "-" * 78]
    for tool in ORDER:
        route = op_routes(name).get(tool, "(nothing in the Function Finder)")
        lines.append("[%s] %s" % (TOOL_NAME[tool], route))
        for i, step in enumerate(op_steps(name, tool), 1):
            lines.append("      %d. %s" % (i, step))
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(report(" ".join(sys.argv[1:])))
    else:
        snap = snapshot()
        print("ff_snapshot generated %s — %d operations" % (snap["generated"], snap["operation_count"]))
        for name in operations():
            print("  %-52s %s" % (name, snap["operations"][name].get("sec")))
