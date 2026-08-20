#!/usr/bin/env python3
r"""
make_desmos_csv.py -- turn a chapter's QUESTION SPEC into the Desmos live-recording CSV.

    python make_desmos_csv.py spec_ch06.csv           -> desmos_live_ch06.csv
    python make_desmos_csv.py spec_ch06.csv --show    -> print, write nothing

Reads the SAME spec file as the Excel, R, Minitab, Rguroo and SPSS generators.

Output is the ACTIONS CSV that `desmos_live_shots.py` records:
    slug, graph, actions, xmin, xmax, ymin, ymax, pw, vh, note

SCOPE: NORMAL CURVES ONLY
-------------------------
This covers `normal` and `norminv` - the shaded bell curves of ch6/ch7. The discrete
distributions and the ch3/ch5.1 data examples are typed differently (list expressions
rather than a shaded curve) and are still hand-authored; this refuses those rows rather
than guessing at them.

WHAT IT WORKS OUT FOR YOU
-------------------------
1. THE EXPRESSION, from the region:
     left     normaldist(m,s).cdf(-infinity,x)
     right    normaldist(m,s).cdf(x,infinity)
     between  normaldist(m,s).cdf(lo,hi)
     outside  1-normaldist(m,s).cdf(lo,hi)      <- complement, and TWO shaded strips
     inverse  normaldist(m,s).inversecdf(area)

2. THE SHADING. One-sided regions use a ONE-SIDED restriction - `{x<a}` or `{x>a}`,
   never a viewport-edge lower bound. An inverted range like `{-4<x<-4.01}` shades
   nothing, which is how a sliver once went missing.

3. THE VIEWPORT.
     x = mu +/- 4 sigma, widened to (bound -/+ 0.6 sigma) when a bound sits at or past
         the edge - otherwise the shaded sliver falls outside the picture
     y = [-0.15 * peak, 1.28 * peak]  where peak = pdf(mu) = 1/(sigma*sqrt(2*pi))
   Numbers are written to 6 significant figures, which is what the recorder expects.

4. THE INVERSE VALUE. An inverse example shades up to the computed z or x, so the
   restriction carries the answer - not the area.
"""

import argparse
import csv
import math

# Student's t from the one implementation every adapter checks against
from statfns import _t_inv, _phi_inv, _chisq_inv_rt   # noqa: E402
import os
import re
import sys

HEADER = ["slug", "graph", "actions", "xmin", "xmax", "ymin", "ymax", "pw", "vh", "note"]
PW = "560"
WAIT = "wait:1600"
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?(_m2)?$")
VAR = {"z": "z", "x": "X", "cc": "X", "xbar": "X-bar", "phat": "p-hat"}


class SpecError(Exception):
    pass


def g6(v):
    """6 significant figures, the form the recorder's CSVs use."""
    return "%.6g" % float(v)


def parse_params(raw, slug):
    out = {}
    for part in (raw or "").split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


# Chapter 8. Desmos is the only tool in the set that can do every example: it takes an
# arbitrary expression AND has the distributions - including chisqdist, which Rguroo's
# Probability Calculator has no equivalent of.
#     tdist(25).inversecdf(0.975)        critical t
#     chisqdist(14).inversecdf(0.975)    critical chi-square
#     normaldist(0,1).inversecdf(0.995)  critical z
# Every inversecdf takes the area to the LEFT, so the region is converted here, once.
# https://help.desmos.com/hc/en-us/articles/360022401451-Probability-Distributions
CH8_PLAIN = {"moe", "meanci", "propmoe", "pointest", "minn", "minnmean", "varci",
             "chisqcrit"}


VIEW_W = 1180          # the recorder's viewport width, from desmos_live_shots.py

# PANEL SIZE for a row's `pw` / `vh`, overridable with --pw / --vh.
#
# These are the RECORDER's panel box, not the output size -- the shipped ch04 rows say
# 560/310 and the recordings came out 1200x620, because the recorder renders at 2x.
#
# The default is PW, which is what the normal-curve builders have always emitted. The
# COUNTING builders instead wrote `str(VIEW_W)`, and VIEW_W is 1180: the viewport width
# used for the x-range maths, not a panel width. That is a leak rather than a choice --
# it would have recorded chapter 4 in a panel more than twice as wide as the one that
# shipped and looked right. Other chapters vary deliberately (ch03 and ch5.1 use 720,
# ch08 uses `auto` with vh 310), which is what the overrides are for.
PW_OVERRIDE = None
VH_OVERRIDE = None


def _panel():
    """-> (pw, vh) for a row, honouring the CLI overrides."""
    return (str(PW_OVERRIDE) if PW_OVERRIDE is not None else PW,
            str(VH_OVERRIDE) if VH_OVERRIDE is not None else "")


def _menu_shot(expr):
    """An extra still of the Inference menu, for the rows that use a distribution.

    Typing normaldist(...) is not discoverable: Desmos puts its distributions behind
    Add Item > Inference, and a screenshot of the finished expression cannot tell a
    reader that the menu is there. Rows that are only arithmetic - 301/345 - get no
    menu still, because there is nothing hidden to show."""
    if any(d in expr for d in ("normaldist", "tdist", "chisqdist")):
        return ["openmenu:Inference", "shot:menu", "key:Escape"]
    # nCr, nPr and ! ARE hidden - they live on the keypad's `func` menu - but that is
    # the on-screen KEYPAD, not the Add Item menu `openmenu` clicks, and the selector
    # for it has not been established. Rather than spend a recording run finding out,
    # the counting rows carry no menu still and the widget text names the menu instead.
    return []


EXIT = "@"     # "step out of this box before typing the rest"


def type_actions(expr):
    """Type an expression, pressing ArrowRight at each EXIT marker.

    Desmos is a live maths editor, not a text box. Two constructs swallow everything
    typed after them, and BOTH need an explicit ArrowRight to escape:

      ^   opens a superscript. `0.1400^2/chisqdist(...)` put the whole fraction inside
          the exponent - 8.5.5's warning triangle.
      /   opens a fraction and puts the cursor in the DENOMINATOR. Typing `)` does not
          leave it, it wraps the denominator: `(z*8.4/2)^2` came out as `z*8.4/((2)^2)`,
          squaring the 2 instead of the bracket. That one produced no warning at all -
          a plausible wrong number, which is the worst kind.

    `^{2}` is not an alternative: `{` opens a RESTRICTION in Desmos, the `{x<3}` these
    scripts use to shade a curve. It rendered literally as {2}."""
    acts = []
    parts = expr.split(EXIT)
    for part in parts[:-1]:
        if part:
            acts.append("type:" + part)
        acts.append("key:ArrowRight")
    if parts[-1]:
        acts.append("type:" + parts[-1])
    return acts


# Chapter 4. Desmos documents nCr(6,2) and nPr(6,2) for the graphing calculator, and
# factorial as 4! (documented for the scientific calculator; the page is incomplete
# rather than restrictive - sqrt is likewise undocumented for the graphing calculator
# and works). These are the `func` menu, so the menu still earns its place here.
# https://help.desmos.com/hc/en-us/articles/212235786-Supported-Functions
COUNTING = {"combination", "permutation", "factorial"}


def _factorial_expr(slug, p, label):
    """4.5.4 -- the book's factorial expression, typed as the book writes it.

    Desmos types `!` directly, so this is the one tool that needs no translation at
    all: 6!/(2!(6-2)!) is literally what goes in the expression box. The subtraction
    stays live, matching the Excel worksheet's FACT(B1-B2) and R's factorial(6-2).
    """
    n = p["n"]
    r = p.get("r")
    raw = (p.get("over") or "").strip()
    if not raw:
        return "%s!" % n, label or "number of arrangements"
    terms = []
    for t in raw.replace("|", ",").split(","):
        t = t.strip()
        if not t:
            continue
        low = t.lower().replace(" ", "")
        if low in ("r", "n-r") and r is None:
            raise SpecError("%s: over=%r uses %r, but no r= was given" % (slug, raw, low))
        terms.append("%s!" % (r if low == "r"
                              else "(%s-%s)" % (n, r) if low == "n-r"
                              else t))
    denom = terms[0] if len(terms) == 1 else "(%s)" % "".join(terms)
    return "%s!/%s" % (n, denom), label or "value of the expression"


_DS_TERM = {"comb": "nCr(%s,%s)", "perm": "nPr(%s,%s)"}


def _counting_expr(slug, p, label):
    """4.6 -- a sum or product of counting numbers, optionally a ratio.

    Term grammar is imported from make_excel_csv so the tools cannot disagree about
    what a spec row means; only the rendering differs (nCr / nPr / !).

    THE SHAPE MATTERS HERE, not just the value. Desmos's `/` opens a fraction and
    drops the cursor into the DENOMINATOR, so an expression is typed, not pasted. A
    numerator that is a PRODUCT is therefore left FLAT -- a*b*c/d rather than
    (a*b*c)/d -- because a leading bracket before the slash is exactly the case the
    type_actions docstring records as producing a plausible wrong number with no
    warning. Flat is safe: a*b*(c/d) and (a*b*c)/d are the same number.
    """
    import make_excel_csv as _XL

    def render(op, terms):
        bits = []
        for kind, args in terms:
            bits.append(str(args[0]) if kind == "lit"
                        else "%s!" % args[0] if kind == "fact"
                        else _DS_TERM[kind] % args)
        return op.join(bits)

    op_n, num = _XL._counting_terms(p.get("num"), slug, "num")
    fn_s = render(op_n, num)
    raw_den = p.get("den")
    if not raw_den:
        return fn_s, label or "number of ways"
    op_d, den = _XL._counting_terms(raw_den, slug, "den")
    fd = render(op_d, den)
    if len(den) > 1:
        fd = "(%s)" % fd
    if len(num) > 1 and op_n == "+":
        # A SUM as the numerator would need a bracket before the slash. Nothing in 4.6
        # does this; refuse rather than emit a shape that has never been recorded.
        raise SpecError("%s: a summed numerator over a denominator has not been "
                        "recorded in Desmos - the leading bracket before `/` is the "
                        "shape that mis-typed 8.5.5. Split it into two rows." % slug)
    return "%s/%s" % (fn_s, fd), label or "probability"


def _build_counting(slug, fn, p, label):
    if fn == "special_permutation":
        groups = [g.strip() for g in p["groups"].replace("|", ",").split(",") if g.strip()]
        expr = "%s!/(%s)" % (p["n"], "".join("%s!" % g for g in groups))
        note = label or "number of arrangements"
    else:
        core = ("nCr(%s,%s)" % (p["n"], p["r"]) if fn == "combination"
                else "nPr(%s,%s)" % (p["n"], p["r"]) if fn == "permutation"
                else "%s!" % p["n"])
        if "favorable" in p:
            # The lesson states these as a probability: one favourable arrangement out
            # of every possible one.
            expr = "%s/%s" % (p["favorable"], core)
            note = label or "probability"
        else:
            expr = core
            note = label or "count"
    return [slug, "0", " | ".join(_menu_shot(expr) + ["newline"]
                                  + type_actions(expr) + [WAIT]),
            "", "", "", "", _panel()[0], _panel()[1], note]


def _zc(c):
    return "normaldist(0,1).inversecdf(%s)" % g6(1 - (1 - float(c)) / 2)


def _tc(c, n):
    return "tdist(%d).inversecdf(%s)" % (int(float(n)) - 1, g6(1 - (1 - float(c)) / 2))


def _build_plain(slug, fn, p, label):
    """An arithmetic example: type the expression, read the value. No curve.

    Kept on the GRAPHING calculator (graph=1). The distributions are documented as a
    graphing-calculator feature and I have not confirmed the scientific calculator has
    them, so this does not gamble on it."""
    if fn == "pointest":
        expr = "%s/%s" % (p["x"], p["n"])
        note = label or "point estimate (p-hat)"
    elif fn == "propmoe":
        ph, n = p["p"], p["n"]
        expr = "%s*sqrt(%s(1-%s)/%s)" % (_zc(p["c"]), ph, ph, n)
        note = label or "margin of error (E)"
    elif fn == "moe":
        known = "sigma" in p
        sd = p["sigma"] if known else p["s"]
        crit = _zc(p["c"]) if known else _tc(p["c"], p["n"])
        expr = "%s*%s/sqrt(%s)" % (crit, sd, p["n"])
        note = label or "margin of error (E)"
    elif fn == "meanci":
        op = "-" if (p.get("side") or "lower").lower() == "lower" else "+"
        if "E" in p:
            expr = "%s%s%s" % (p["xbar"], op, p["E"])
        else:
            known = "sigma" in p
            sd = p["sigma"] if known else p["s"]
            crit = _zc(p["c"]) if known else _tc(p["c"], p["n"])
            expr = "%s%s%s*%s/sqrt(%s)" % (p["xbar"], op, crit, sd, p["n"])
        note = label or "%s endpoint" % (p.get("side") or "lower")
    elif fn == "minn":
        # exit the denominator, close the bracket, THEN square it; exit again
        expr = "ceil(%s(1-%s)(%s/%s@)^2@)" % (p["p"], p["p"], _zc(p["c"]), p["E"])
        note = label or "minimum sample size (n)"
    elif fn == "minnmean":
        expr = "ceil((%s*%s/%s@)^2@)" % (_zc(p["c"]), p["sigma"], p["E"])
        note = label or "minimum sample size (n)"
    elif fn == "chisqcrit":
        expr = "chisqdist(%s).inversecdf(%s)" % (p["df"], g6(1 - float(p["area"])))
        note = label or "chi-square critical value"
    else:                                                       # varci
        n = int(float(p["n"]))
        from_sd = "s" in p
        stat = p["s"] if from_sd else p["s2"]
        # The numerator is BRACKETED so the fraction takes all of it: without the
        # brackets Desmos makes a fraction of just the last term.
        num = "((%d-1)%s^2@)" % (n, stat) if from_sd else "(%d-1)%s" % (n, stat)
        side = (p.get("side") or "lower").lower()
        left = (g6(1 - (1 - float(p["c"])) / 2) if side == "lower"
                else g6((1 - float(p["c"])) / 2))
        core = "%s/chisqdist(%d).inversecdf(%s)" % (num, n - 1, left)
        as_sd = (p.get("sd") or "").lower() in ("yes", "true", "1")
        expr = "sqrt(%s)" % core if as_sd else core
        note = label or "%s endpoint" % side

    # NO GRAPH. The `graph` column drives graphpaper: in the harness, so 0 turns the
    # grid off entirely - it is still Desmos's GraphingCalculator, so the distributions
    # all still work. Widening the expression panel was the wrong lever: the empty grid
    # was still being drawn behind it.
    return [slug, "0", " | ".join(_menu_shot(expr) + ["newline"]
                                  + type_actions(expr) + [WAIT]),
            "", "", "", "", _panel()[0], _panel()[1], note]


def _t_pdf0(df):
    """Height of the t density at 0 - the peak, for the viewport."""
    return (math.gamma((df + 1) / 2.0)
            / (math.sqrt(df * math.pi) * math.gamma(df / 2.0)))


def _build_invt(slug, region, p, label):
    """A critical t-value, drawn the way chapters 6 and 7 draw a normal: a shaded curve."""
    a, df = float(p["area"]), int(float(p["df"]))
    if region in ("lt", "le", "left"):
        left, what = a, "t with area %s to the left" % p["area"]
    elif region in ("gt", "ge", "right"):
        left, what = 1 - a, "t with area %s to the right" % p["area"]
    elif region in ("two", "twotail", "outside"):
        left, what = 1 - a / 2, "t for %s in two tails" % p["area"]
    elif region in ("between", "conf"):
        left = 1 - (1 - a) / 2
        what = ("critical t for a %s confidence interval" % p["area"]
                if region == "conf" else "t with %s between -t and t" % p["area"])
    else:
        raise SpecError(f"{slug}: region {region!r} is not valid for invt")

    val = _t_inv(left, df)
    expr = "tdist(%d).inversecdf(%s)" % (df, g6(left))
    sd = math.sqrt(df / (df - 2.0)) if df > 2 else 2.0
    xmin, xmax = min(-4 * sd, val - 0.6 * sd), max(4 * sd, val + 0.6 * sd)
    peak = _t_pdf0(df)
    actions = (_menu_shot(expr) + ["newline"] + type_actions(expr)
               + ["enter", "type:f(x)=tdist(%d).pdf(x)" % df,
                  "enter", "type:0<=y<=f(x){x<%s}" % g6(val), "bounds", WAIT])
    return [slug, "1", " | ".join(actions), g6(xmin), g6(xmax),
            g6(-0.15 * peak), g6(1.28 * peak), PW, "", label or what]


def eval_desmos(expr):
    """Evaluate a Desmos expression the way Desmos would.

    The second route. Every other adapter computes its answer twice - from the region,
    and by evaluating the thing it just generated - and refuses to write on
    disagreement. Desmos had no such check, which for a tool whose whole output is a
    typed expression is the worst place to lack one."""
    # `^2` is now what the generator emits (see type_actions); `^{...}` was the old,
    # broken form and is still translated so an older CSV can be re-checked.
    e = (expr.replace(EXIT, "").replace("^{", "**(").replace("}", ")")
             .replace("^", "**"))
    e = re.sub(r"nCr\(([^(),]+),([^(),]+)\)", r"math.comb(int(\1),int(\2))", e)
    e = re.sub(r"nPr\(([^(),]+),([^(),]+)\)", r"math.perm(int(\1),int(\2))", e)
    # A PARENTHESISED factorial, `(5-3)!`, which 4.5.4d and 4.5.4e need. This must run
    # BEFORE the digit rule below: that one requires digits immediately before the `!`,
    # so it leaves `(5-3)!` untouched and the eval then dies on a stray `!`.
    # `9!/(1!4!2!2!)` is unaffected -- its `)` is not followed by `!`.
    e = re.sub(r"\(([^()]*)\)!", r"math.factorial(\1)", e)
    e = re.sub(r"(\d+)!", r"math.factorial(\1)", e)
    e = re.sub(r"normaldist\(0,1\)\.inversecdf\(([^()]*)\)",
               lambda m: "_phi_inv(%s)" % m.group(1), e)
    e = re.sub(r"tdist\((\d+)\)\.inversecdf\(([^()]*)\)",
               lambda m: "_t_inv(%s,%s)" % (m.group(2), m.group(1)), e)
    e = re.sub(r"chisqdist\((\d+)\)\.inversecdf\(([^()]*)\)",
               lambda m: "_chisq_inv_rt(1-(%s),%s)" % (m.group(2), m.group(1)), e)
    e = e.replace("sqrt(", "math.sqrt(").replace("ceil(", "math.ceil(")
    # Desmos multiplies implicitly: 0.54(1-0.54), )( and 1!4! all mean a product.
    # The `)` rule has to run AFTER the factorial substitution, and must reach a
    # following name as well as a digit or bracket - 9!/(1!4!2!2!) becomes
    # math.factorial(1)math.factorial(4)... which is not valid Python.
    e = re.sub(r"(\d)\(", r"\1*(", e)
    e = re.sub(r"\)(?=[\dA-Za-z(])", ")*", e)
    return eval(e, {"math": math, "_phi_inv": _phi_inv, "_t_inv": _t_inv,
                    "_chisq_inv_rt": _chisq_inv_rt})


def verify(specs, rows):
    """-> list of problems. Empty means every expression computes what the spec claims."""
    problems = []
    by_slug = {r[0]: r for r in rows}
    for sp in specs:
        slug = (sp.get("slug") or "").strip()
        exp = (sp.get("expected") or "").strip()
        if slug not in by_slug or not exp:
            continue
        fn = (sp.get("function") or "").strip().lower()
        # The answer is everything typed BEFORE the first `enter`; what follows draws
        # the curve. It can span several `type:` actions, because stepping out of a
        # superscript needs a key press in the middle of the expression.
        pieces = []
        for act in by_slug[slug][2].split(" | "):
            if act == "enter":
                break
            if act.startswith("type:"):
                pieces.append(act[5:])
        if not pieces:
            continue
        expr = "".join(pieces)
        try:
            got = eval_desmos(expr)
        except Exception as exc:                       # noqa: BLE001
            problems.append("%s: `%s` will not evaluate (%s)" % (slug, expr, exc))
            continue
        want = float(exp)
        integral = fn in ("minn", "minnmean")
        tol = 0.0 if integral else max(abs(want) * 5e-3, 5e-4)
        if abs(got - want) > tol:
            problems.append("%s: `%s` computes %.10g but the spec expects %s"
                            % (slug, expr, got, exp))
    return problems


def build_row(spec):
    slug = (spec.get("slug") or "").strip()
    if not SLUG_RE.match(slug):
        raise SpecError(f"{slug or '(blank)'}: slug should look like ex_6_2_10a")
    fn = (spec.get("function") or "").strip().lower()
    region = (spec.get("region") or "").strip().lower()
    profile = (spec.get("profile") or "").strip().lower()
    label = (spec.get("label") or "").strip()
    p = parse_params(spec.get("params"), slug)

    if fn in COUNTING or fn == "special_permutation":
        return _build_counting(slug, fn, p, label)
    if fn in ("factorial_expr", "counting"):
        expr, note = (_factorial_expr(slug, p, label) if fn == "factorial_expr"
                      else _counting_expr(slug, p, label))
        return [slug, "0", " | ".join(_menu_shot(expr) + ["newline"]
                                      + type_actions(expr) + [WAIT]),
                "", "", "", "", _panel()[0], _panel()[1], note]
    if fn == "multinomial":
        # Excel's method 2 is MULTINOMIAL and R's is prod(factorial(c(...))). Desmos
        # has neither: its counting functions are nCr, nPr and ! only, so the method-2
        # row has nothing to type that the method-1 row does not already show.
        raise SpecError(f"{slug}: Desmos has no multinomial function - its counting "
                        f"support is nCr, nPr and ! only, so there is no second method "
                        f"to record. Skip the _m2 rows for Desmos.")
    if fn == "invt":
        return _build_invt(slug, region, p, label)
    if fn in CH8_PLAIN:
        return _build_plain(slug, fn, p, label)

    if fn not in ("normal", "norminv"):
        raise SpecError(f"{slug}: {fn} is not a shaded curve - Desmos types those as list "
                        f"expressions, still hand-authored. Only normal/norminv here.")

    std = "mean" not in p
    m_raw = 0.0 if std else float(p["mean"])
    s_raw = 1.0 if std else float(p["sd"])
    m, s = g6(m_raw), g6(s_raw)
    ms = "%s,%s" % (m, s)
    # the recorder types the ROUNDED parameters, so the curve it draws uses them
    mf, sf = float(m), float(s)
    var = VAR.get(profile or ("z" if std else "x"), "X")

    shades = []
    if fn == "norminv":
        area = p["area"]
        val = g6(mf + sf * _phi_inv(float(area)))
        expr = "normaldist(%s).inversecdf(%s)" % (ms, g6(area))
        shades.append("0<=y<=f(x){x<%s}" % val)
        bounds = [float(val)]
        note = label or "%s for area-left %s" % ("z" if std else "x", area)
    elif region in ("between", "outside"):
        lo, hi = g6(p["lo"]), g6(p["hi"])
        if region == "between":
            expr = "normaldist(%s).cdf(%s,%s)" % (ms, lo, hi)
            shades.append("0<=y<=f(x){%s<x<%s}" % (lo, hi))
            note = label or "P(%s < %s < %s)" % (lo, var, hi)
        else:
            expr = "1-normaldist(%s).cdf(%s,%s)" % (ms, lo, hi)
            shades.append("0<=y<=f(x){x<%s}" % lo)
            shades.append("0<=y<=f(x){x>%s}" % hi)
            note = label or "P(%s < %s or %s > %s)" % (var, lo, var, hi)
        bounds = [float(lo), float(hi)]
    elif region in ("lt", "le", "gt", "ge"):
        x = g6(p["x"])
        right = region in ("gt", "ge")
        expr = ("normaldist(%s).cdf(%s,infinity)" % (ms, x) if right
                else "normaldist(%s).cdf(-infinity,%s)" % (ms, x))
        shades.append("0<=y<=f(x){x%s%s}" % (">" if right else "<", x))
        sym = {"lt": "<", "le": "<=", "gt": ">", "ge": ">="}[region]
        note = label or "P(%s %s %s)" % (var, sym, x)
        bounds = [float(x)]
    else:
        raise SpecError(f"{slug}: region {region!r} is not a shaded normal region")

    # viewport: mu +/- 4 sigma, widened so a boundary near the edge stays visible
    xmin = min([mf - 4 * sf] + [b - 0.6 * sf for b in bounds])
    xmax = max([mf + 4 * sf] + [b + 0.6 * sf for b in bounds])
    peak = 1.0 / (sf * math.sqrt(2 * math.pi))

    actions = ["newline", "type:" + expr, "enter",
               "type:f(x)=normaldist(%s).pdf(x)" % ms]
    for sh in shades:
        actions += ["enter", "type:" + sh]
    actions += ["bounds", WAIT]

    return [slug, "1", " | ".join(actions), g6(xmin), g6(xmax),
            g6(-0.15 * peak), g6(1.28 * peak), PW, "", note]


def read_spec(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("slug") or "").strip()]
    if not rows:
        raise SpecError(f"{path}: no rows")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--pw", help="recorder panel width for every row (default %s). "
                                 "ch03/ch5.1 use 720, ch08 uses 'auto'." % PW)
    ap.add_argument("--vh", help="recorder panel height for every row (default blank). "
                                 "ch04 and ch08 use 310.")
    ap.add_argument("--skip-unsupported", action="store_true",
                    help="skip discrete/data rows instead of failing")
    args = ap.parse_args()
    if not args.spec:
        print(__doc__)
        return 2
    global PW_OVERRIDE, VH_OVERRIDE
    PW_OVERRIDE = args.pw
    VH_OVERRIDE = args.vh

    try:
        specs = read_spec(args.spec)
    except (SpecError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    rows, errors, skipped = [], [], []
    for s in specs:
        try:
            rows.append(build_row(s))
        except SpecError as e:
            (skipped if args.skip_unsupported and "not a shaded curve" in str(e)
             else errors).append(str(e))
    if errors:
        print(f"{len(errors)} problem(s) in {args.spec}:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        print("\nNothing written. Use --skip-unsupported to leave those rows out.",
              file=sys.stderr)
        return 1
    problems = verify(specs, rows)
    if problems:
        print(f"{len(problems)} expression problem(s):", file=sys.stderr)
        for m_ in problems:
            print(f"  {m_}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1
    print(f"verified {len(rows)} expression(s): each one computes the value the spec "
          f"records")
    for s in skipped:
        print(f"  skipped: {s}")

    if args.show:
        for r in rows:
            print(f"--- {r[0]}  x=[{r[3]}, {r[4]}]  y=[{r[5]}, {r[6]}]")
            for a in r[2].split(" | "):
                print("      " + a)
        return 0

    m = re.search(r"(\d+)", os.path.basename(args.spec))
    nn = (m.group(1) if m else "").zfill(2)
    out = args.out or f"desmos_live_ch{nn}.csv"

    def field(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ',"\n') else v

    with open(out, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(HEADER) + "\n")
        for r in rows:
            fh.write(",".join(field(c) for c in r) + "\n")
    print(f"wrote {out}  ({len(rows)} rows)")
    print("\nNext: record it, then convert and embed:")
    print(f"  python desmos_live_shots.py {os.path.basename(out)} --headed")
    print("  python convert_live_videos.py     # gif masters -> mp4 + base64")
    print("  python embed_live_videos.py       # swap the widget's Desmos media")
    print("\nVerify every recording against the hand-computed value in the note column.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
