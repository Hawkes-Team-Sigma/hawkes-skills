#!/usr/bin/env python3
r"""
make_r_csv.py -- turn a chapter's QUESTION SPEC into the R capture CSV.

    python make_r_csv.py spec_ch06.csv                -> r_ch06.csv
    python make_r_csv.py spec_ch06.csv -o r_ch6.csv
    python make_r_csv.py --functions

The spec is the SAME FILE every tool reads (see make_excel_csv.py). Do a chapter
once, and R, Excel, Minitab and Rguroo all build from it -- which is what stops the
same example disagreeing between tools.

Output columns: slug, cmd, note      (note is a human reminder; r_capture.py ignores it)

WHAT IT GETS RIGHT SO YOU DO NOT HAVE TO
----------------------------------------
1. REGION -> COMMAND. An upper tail is a complement: `1 - pnorm(x)`, never the bare
   pnorm. Writing the bare CDF for `P(z >= -1.37)` is how Example 6.2.10b shipped as
   0.0853 instead of 0.9147.

2. DISCRETE BOUNDARIES. R's pbinom/ppois/phyper are all P(X <= k), so the lesson's
   `P(X >= 4)` becomes `1 - pbinom(3, ...)` -- the number drops by one but the note
   still reads P(X >= 4). Continuous distributions are NOT shifted.

3. HYPERGEOMETRIC ARGUMENT ORDER. R's dhyper(x, m, n, k) is x, successes-in-population,
   FAILURES-in-population, draws. The spec carries N (population) and k (successes), so
   the failures argument is N - k. Getting this backwards is silent and wrong.

Every row is verified before the file is written: the probability is computed from the
region as the lesson states it, and again by evaluating the generated R command. They
must agree.
"""

import argparse
import csv
import math
import os
import re
import sys
from decimal import Decimal, InvalidOperation

REGIONS = ["lt", "le", "gt", "ge", "eq", "between", "outside",
           "left", "right", "two", "twotail", "conf"]
SYM = {"lt": "<", "le": "<=", "gt": ">", "ge": ">="}
VAR = {"z": "z", "x": "X", "cc": "X", "xbar": "X-bar", "phat": "p-hat"}
HEADER = ["slug", "cmd", "note"]
# `_m2` is a SECOND METHOD for the same example, captured as <slug>_m2.png and shown
# as a labelled toggle beside <slug>.png. See make_excel_csv.py's SLUG_RE.
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?(_m2)?$")

DISCRETE = {
    "binomial":       {"d": "dbinom", "p": "pbinom", "keys": ["x", "n", "p"]},
    "poisson":        {"d": "dpois",  "p": "ppois",  "keys": ["x", "mean"]},
    "hypergeometric": {"d": "dhyper", "p": "phyper", "keys": ["x", "n", "k", "N"]},
}

# Counting (ch4). R has choose() and factorial() but NO nPr, so a permutation is written
# as the ratio the textbook itself uses: n!/(n-r)!.
COUNTING = {"combination", "permutation", "factorial"}


class SpecError(Exception):
    pass


# ------------------------------------------------------------------ helpers

def parse_params(raw, slug):
    out = {}
    for part in (raw or "").split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise SpecError(f"{slug}: params entry {part!r} is not key=value")
        k, v = part.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def need(params, keys, slug, what):
    missing = [k for k in keys if k not in params]
    if missing:
        raise SpecError(f"{slug}: {what} needs {', '.join(missing)}")
    return [params[k] for k in keys]


def shift_down(value, slug):
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        raise SpecError(f"{slug}: {value!r} is not a number, cannot shift the boundary")
    if d != d.to_integral_value():
        raise SpecError(f"{slug}: discrete boundary {value!r} is not a whole number")
    return str(int(d) - 1)


def minus(a, b, slug):
    """N - k, keeping it integral and readable."""
    try:
        return str(int(Decimal(str(a)) - Decimal(str(b))))
    except InvalidOperation:
        raise SpecError(f"{slug}: cannot compute {a} - {b}")


# ------------------------------------------------------------- command build

def build_normal(slug, region, profile, params, label):
    std = "mean" not in params and "sd" not in params
    if not profile:
        profile = "z" if std else "x"
    var = VAR.get(profile, "X")
    tail = "" if std else ", %s, %s" % (params["mean"], params["sd"])

    # The note is the human's reminder when checking the pictures, and for a
    # non-standard normal the command alone does not say WHICH distribution:
    # pnorm(183, 197, 2.857738) is a sampling distribution, not a population.
    # So carry the parameters. A sampling distribution names them mu and SE.
    if std:
        ctx = ""
    elif profile in ("xbar", "phat"):
        centre = "p" if profile == "phat" else "mean"
        ctx = " %s %s SE %s" % (centre, params["mean"], params["sd"])
    else:
        ctx = " mean %s sd %s" % (params["mean"], params["sd"])
    # A continuity correction is a property of the REGION, not of the parameters, and
    # it is the one thing a reviewer must know to judge the picture (is 100.5 right, or
    # should it be 101?). So it is flagged on every cc row, one bound or two.
    cc = " continuity correction" if profile == "cc" else ""
    # Two bounds already name both numbers, so the note is long enough without the
    # parameters -- unless the spec overrode the label, in which case they are all
    # the numbers the note would otherwise have.

    if region in ("between", "outside"):
        lo, hi = need(params, ["lo", "hi"], slug, f"region {region}")
        if not std:
            need(params, ["mean", "sd"], slug, "a non-standard normal")
        inner = "pnorm(%s%s) - pnorm(%s%s)" % (hi, tail, lo, tail)
        auto = ("P(%s < %s or %s > %s)" % (var, lo, var, hi) if region == "outside"
                else "P(%s < %s < %s)" % (lo, var, hi))
        note = ((label + ctx) if label else auto) + cc
        return ("1 - (%s)" % inner if region == "outside" else inner), note

    if region == "eq":
        raise SpecError(f"{slug}: a continuous normal has no P(X = x)")
    if region not in SYM:
        raise SpecError(f"{slug}: region {region!r} not valid for a normal")

    (x,) = need(params, ["x"], slug, "a one-bound normal")
    if not std:
        need(params, ["mean", "sd"], slug, "a non-standard normal")
    core = "pnorm(%s%s)" % (x, tail)
    note = (label or "P(%s %s %s)" % (var, SYM[region], x)) + ctx + cc
    if region in ("gt", "ge"):          # continuous: no shift, just the complement
        return "1 - " + core, note
    return core, note


def build_norminv(slug, params, label):
    """Inverse normal. The LABEL comes from the spec, so it is the same string the Excel
    worksheet prints in its result row -- that is what keeps the tools consistent. But a
    spec label is written for the worksheet, where column A already shows the area
    ("z-value" next to a cell labelled `area to the left`). The R console has no such
    column, so when the spec overrides the label the note carries the numbers itself."""
    std = "mean" not in params and "sd" not in params
    (area,) = need(params, ["area"], slug, "an inverse normal")
    if std:
        note = (label + " area-left %s" % area) if label else "z for area-left %s" % area
        return "qnorm(%s)" % area, note
    mean, sd = need(params, ["mean", "sd"], slug, "a non-standard inverse normal")
    note = ((label + " area-left %s mean %s sd %s" % (area, mean, sd)) if label
            else "x for area-left %s" % area)
    return "qnorm(%s, %s, %s)" % (area, mean, sd), note


def build_discrete(slug, family, region, params, label):
    spec = DISCRETE[family]
    if region in ("between", "outside"):
        raise SpecError(f"{slug}: {family} between/outside is not one command - split the row")
    if region not in ("eq", "lt", "le", "gt", "ge"):
        raise SpecError(f"{slug}: region {region!r} not valid for {family}")

    vals = need(params, spec["keys"], slug, family)
    x_display = vals[0]
    if region in ("lt", "ge"):
        vals[0] = shift_down(x_display, slug)

    if family == "binomial":
        x, n, p = vals
        args = "%s, %s, %s" % (x, n, p)
        ctx = "n=%s p=%s" % (n, p)
    elif family == "poisson":
        x, mean = vals
        args = "%s, lambda=%s" % (x, mean)
        ctx = "lambda=%s" % mean
    else:
        # R: dhyper(x, m = successes in population, n = FAILURES, k = draws)
        x, draws, k, N = vals
        args = "%s, %s, %s, %s" % (x, k, minus(N, k, slug), draws)
        ctx = "x=%s k=%s N-k=%s n=%s" % (x, k, minus(N, k, slug), draws)

    fn = spec["d"] if region == "eq" else spec["p"]
    cmd = "%s(%s)" % (fn, args)
    if region in ("gt", "ge"):
        cmd = "1 - " + cmd

    if label:
        return cmd, label
    pretty = family.capitalize() if family != "hypergeometric" else "Hypergeometric"
    if region == "eq":
        note = "%s P(X=%s) %s" % (pretty, x_display, ctx)
    elif region in ("lt", "ge"):
        note = "%s P(X%s%s)=%s %s" % (
            pretty, SYM[region], x_display,
            "P(X<=%s)" % vals[0] if region == "lt" else "1-P(X<=%s)" % vals[0], ctx)
    else:
        note = "%s P(X%s%s) %s" % (pretty, SYM[region], x_display, ctx)
    return cmd, note


def build_counting(slug, family, params, label):
    if family == "combination":
        n, r = need(params, ["n", "r"], slug, family)
        core, what = "choose(%s, %s)" % (n, r), "number of combinations"
    elif family == "permutation":
        n, r = need(params, ["n", "r"], slug, family)
        # R has no nPr; n!/(n-r)! is the form the textbook uses.
        #
        # NO COLLAPSE WHEN r == n. This used to emit a plain factorial(n), on the
        # grounds that the 0! denominator was noise. It is not noise: every other
        # permutation in the chapter is a quotient, so collapsing this one makes the
        # same idea look like two different ones, and 0! = 1 is a fact 4.5.4b exists
        # to teach. Decided against the old behaviour for 4.5.5a.
        left = minus(n, r, slug)
        core = "factorial(%s)/factorial(%s)" % (n, left)
        what = "number of permutations"
    else:
        (n,) = need(params, ["n"], slug, family)
        core, what = "factorial(%s)" % n, "number of arrangements"

    fav = params.get("favorable")
    if fav is None:
        return core, label or what
    # only parenthesise when the count is itself a quotient, or the division binds wrong
    wrapped = "(%s)" % core if "/" in core else core
    return "%s/%s" % (fav, wrapped), label or "probability"


def build_factorial_expr(slug, params, label):
    r"""Section 4.5.4 -- a factorial expression, kept in the book's own shape.

    R is the one tool where this needs almost no translation: `factorial()` reads as
    the book's own notation. See make_excel_csv.build_factorial_expr for why 4.5.4 must not be
    routed through permutation/combination (the lesson has not defined nPr/nCr yet).

        n=7                  -> factorial(7)
        n=4;over=0           -> factorial(4)/factorial(0)
        n=5;r=3;over=n-r     -> factorial(5)/factorial(5-3)
        n=6;r=2;over=r|n-r   -> factorial(6)/(factorial(2)*factorial(6-2))

    The subtraction stays LIVE, exactly as the Excel worksheet keeps B1-B2, so the
    (5-3)! the book wrote is what the console shows.
    """
    (n,) = need(params, ["n"], slug, "a factorial expression")
    r = params.get("r")
    raw = (params.get("over") or "").strip()
    if not raw:
        return "factorial(%s)" % n, label or "number of arrangements"
    terms = []
    for t in raw.replace("|", ",").split(","):
        t = t.strip()
        if not t:
            continue
        low = t.lower().replace(" ", "")
        if low in ("r", "n-r") and r is None:
            raise SpecError(f"{slug}: over={raw!r} uses {low!r}, but no r= was given")
        terms.append("factorial(%s)" % (r if low == "r"
                                        else "%s-%s" % (n, r) if low == "n-r"
                                        else t))
    denom = terms[0] if len(terms) == 1 else "(%s)" % "*".join(terms)
    return "factorial(%s)/%s" % (n, denom), label or "value of the expression"


def build_r_multinomial(slug, params, label):
    r"""Section 4.5.10 / 4.5.11 METHOD 2 -- the special permutation in one call.

    Base R has NO multinomial-coefficient function. `dmultinom()` sounds like one
    but returns the multinomial PROBABILITY, so it would give 3780 * (1/4)^9, not
    3780; `multicool::multinom` is a package and every other R shot here is base R.

    So method 2 is the vectorised form of the same formula:

        factorial(9)/prod(factorial(c(1,4,2,2)))    -> 3780

    which pairs with Excel's MULTINOMIAL tab -- one call, hand it the group sizes --
    and whose c(1,4,2,2) maps straight onto the book's k1, k2, ... kp.
    """
    (n,) = need(params, ["n"], slug, "a multinomial")
    raw = params.get("groups")
    if not raw:
        raise SpecError(f"{slug}: multinomial needs groups=1|4|2|2")
    groups = [g.strip() for g in raw.replace("|", ",").split(",") if g.strip()]
    if sum(int(g) for g in groups) != int(float(n)):
        raise SpecError(f"{slug}: groups {groups} do not sum to n={n}")
    return ("factorial(%s)/prod(factorial(c(%s)))" % (n, ",".join(groups)),
            label or "number of arrangements")


def build_r_counting(slug, params, label):
    r"""Section 4.6 -- a sum or product of counting numbers, optionally a ratio.

    The term grammar is IMPORTED from make_excel_csv rather than re-implemented, so
    the two tools can never disagree about what a spec row means. Only the rendering
    differs: choose(n, r) for a combination, and factorial(n)/factorial(n-r) for a
    permutation, since R has no nPr.
    """
    import make_excel_csv as _XL

    def render(op, terms):
        bits = []
        for kind, args in terms:
            if kind == "lit":
                bits.append(str(args[0]))
            elif kind == "comb":
                bits.append("choose(%d, %d)" % args)
            elif kind == "perm":
                bits.append("factorial(%d)/factorial(%d)" % (args[0], args[0] - args[1]))
            else:
                bits.append("factorial(%d)" % args[0])
        # A permutation term is itself a quotient. Inside a PRODUCT that would bind
        # left-to-right and still be right, but it reads as ambiguous, so wrap it.
        if op == "*" and len(bits) > 1:
            bits = [("(%s)" % b if "/" in b else b) for b in bits]
        return op.join(bits)

    op_n, num = _XL._counting_terms(params.get("num"), slug, "num")
    fn = render(op_n, num)
    raw_den = params.get("den")
    if not raw_den:
        return fn, label or "number of ways"
    op_d, den = _XL._counting_terms(raw_den, slug, "den")
    fd = render(op_d, den)
    if len(num) > 1 or "/" in fn:
        fn = "(%s)" % fn
    if len(den) > 1 or "/" in fd:
        fd = "(%s)" % fd
    return "%s/%s" % (fn, fd), label or "probability"


def build_special_permutation(slug, params, label):
    (n,) = need(params, ["n"], slug, "a special permutation")
    raw = params.get("groups")
    if not raw:
        raise SpecError(f"{slug}: special_permutation needs groups=1|4|2|2")
    groups = [g.strip() for g in raw.replace("|", ",").split(",") if g.strip()]
    if sum(int(g) for g in groups) != int(float(n)):
        raise SpecError(f"{slug}: groups {groups} do not sum to n={n}")
    denom = "*".join("factorial(%s)" % g for g in groups)
    return ("factorial(%s)/(%s)" % (n, denom),
            label or "number of arrangements")



# ------------------------------------------------- confidence intervals (ch8)
#
# R has no CONFIDENCE.NORM / CONFIDENCE.T, so a margin of error is written out as the
# textbook formula: critical value * standard error. That is a feature -- the R panel
# then shows the same expression the lesson does.
#
# `qnorm`/`qt`/`qchisq` all take the area to the LEFT by default. The book states
# chi-square critical values as the area to the RIGHT, so those carry lower.tail=FALSE
# rather than being rewritten as 1-area: it keeps the number in the command identical
# to the number in the lesson.

def _zcrit(c):
    return "qnorm(1 - (1 - %s)/2)" % c


def _tcrit(c, n):
    return "qt(1 - (1 - %s)/2, %s)" % (c, minus(n, 1, "df"))


def build_invt(slug, region, params, label):
    a, df = need(params, ["area", "df"], slug, "a critical t-value")
    if region in ("lt", "le", "left"):
        return "qt(%s, %s)" % (a, df), label or "t with area %s to the left" % a
    if region in ("gt", "ge", "right"):
        return "qt(%s, %s, lower.tail=FALSE)" % (a, df), \
               label or "t with area %s to the right" % a
    if region in ("two", "twotail", "outside"):
        return "qt(1 - %s/2, %s)" % (a, df), label or "t for %s in two tails" % a
    if region in ("between", "conf"):
        what = ("critical t for a %s confidence interval" if region == "conf"
                else "t with %s between -t and t")
        return "qt(1 - (1 - %s)/2, %s)" % (a, df), label or what % a
    raise SpecError(f"{slug}: region {region!r} not valid for invt")


def build_moe(slug, params, label):
    """Margin of error for a MEAN. sigma= means z; s= means t."""
    known = "sigma" in params
    if known == ("s" in params):
        raise SpecError(f"{slug}: give exactly one of sigma= (known) or s= (unknown)")
    c, n = need(params, ["c", "n"], slug, "a margin of error")
    sd = params["sigma" if known else "s"]
    crit = _zcrit(c) if known else _tcrit(c, n)
    return "%s * %s/sqrt(%s)" % (crit, sd, n), label or "margin of error (E)"


def build_meanci(slug, params, label):
    xbar, c = need(params, ["xbar", "c"], slug, "a confidence interval for a mean")
    side = (params.get("side") or "lower").lower()
    if side not in ("lower", "upper"):
        raise SpecError(f"{slug}: side must be lower or upper, got {side!r}")
    op = "-" if side == "lower" else "+"
    if "E" in params:
        return "%s %s %s" % (xbar, op, params["E"]), label or "%s endpoint" % side
    known = "sigma" in params
    if known == ("s" in params):
        raise SpecError(f"{slug}: give exactly one of sigma=, s= or E=")
    (n,) = need(params, ["n"], slug, "a confidence interval")
    sd = params["sigma" if known else "s"]
    crit = _zcrit(c) if known else _tcrit(c, n)
    return ("%s %s %s * %s/sqrt(%s)" % (xbar, op, crit, sd, n),
            label or "%s endpoint" % side)


def build_propmoe(slug, params, label):
    c, p, n = need(params, ["c", "p", "n"], slug, "a proportion margin of error")
    return ("%s * sqrt(%s*(1-%s)/%s)" % (_zcrit(c), p, p, n),
            label or "margin of error (E)")


def build_pointest(slug, params, label):
    x, n = need(params, ["x", "n"], slug, "a point estimate")
    return "%s/%s" % (x, n), label or "point estimate (p-hat)"


def build_minn(slug, params, label):
    p, c, e = need(params, ["p", "c", "E"], slug, "a minimum sample size")
    return ("ceiling(%s*(1-%s)*(%s/%s)^2)" % (p, p, _zcrit(c), e),
            label or "minimum sample size (n)")


def build_minn_mean(slug, params, label):
    sg, c, e = need(params, ["sigma", "c", "E"], slug, "a minimum sample size")
    return ("ceiling((%s * %s/%s)^2)" % (_zcrit(c), sg, e),
            label or "minimum sample size (n)")


def build_chisqcrit(slug, params, label):
    a, df = need(params, ["area", "df"], slug, "a chi-square critical value")
    return ("qchisq(%s, %s, lower.tail=FALSE)" % (a, df),
            label or "chi-square critical value")


def build_varci(slug, params, label):
    """One endpoint of a CI for a variance (or, with sd=yes, a standard deviation)."""
    if ("s2" in params) == ("s" in params):
        raise SpecError(f"{slug}: give exactly one of s2= (variance) or s= (std dev)")
    from_sd = "s" in params
    n, c = need(params, ["n", "c"], slug, "a variance interval")
    side = (params.get("side") or "lower").lower()
    if side not in ("lower", "upper"):
        raise SpecError(f"{slug}: side must be lower or upper, got {side!r}")
    stat = params["s"] if from_sd else params["s2"]
    num = "(%s - 1)*%s^2" % (n, stat) if from_sd else "(%s - 1)*%s" % (n, stat)
    tail = "(1 - %s)/2" % c if side == "lower" else "1 - (1 - %s)/2" % c
    core = "%s/qchisq(%s, %s, lower.tail=FALSE)" % (num, tail, minus(n, 1, slug))
    as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
    what = "standard deviation" if as_sd else "variance"
    cmd = "sqrt(%s)" % core if as_sd else core
    return cmd, label or "%s endpoint, %s" % (side, what)


# ------------------------------------------------- chapter 9: two samples
#
# R HAS real two-sample interval commands -- t.test, prop.test, var.test -- but they all
# want RAW DATA, and chapter 9 states summary statistics for all but the paired examples.
# So, exactly as in the lesson, a margin of error is written as critical value x standard
# error. Where that runs past ~70 characters the command is SPLIT ACROSS LINES with an
# intermediate, because the capture is a fixed-width crop and a long line is silently
# clipped -- the same fix "Fix R cutoffs Ch3" applied to 3.3.4a.


def _two(slug, params, keys, what):
    c, s1, n1, s2, n2 = need(params, ["c"] + keys, slug, what)
    return c, s1, n1, s2, n2


def build_diff2(slug, params, label):
    """Point estimate for a difference between two parameters."""
    a, b = need(params, ["a", "b"], slug, "a two-sample point estimate")
    of = (params.get("of") or "mean").lower()
    what = {"mean": "point estimate, x-bar1 - x-bar2",
            "proportion": "point estimate, p-hat1 - p-hat2",
            "paired": "point estimate, d-bar"}.get(of, "point estimate")
    return "%s - %s" % (a, b), label or what


def build_ratio2(slug, params, label):
    """Point estimate for a ratio of two variances or standard deviations."""
    a, b = need(params, ["a", "b"], slug, "a two-sample ratio")
    of = (params.get("of") or "variance").lower()
    what = ("point estimate, s1/s2" if of == "sd" else "point estimate, s1^2/s2^2")
    return "%s/%s" % (a, b), label or what


def build_moe2z(slug, params, label):
    """Margin of error, two means, both sigmas known: z * sqrt(s1^2/n1 + s2^2/n2)."""
    c, sg1, n1, sg2, n2 = _two(slug, params, ["sigma1", "n1", "sigma2", "n2"],
                               "a two-sample margin of error (sigma known)")
    return ("%s * sqrt(%s^2/%s + %s^2/%s)" % (_zcrit(c), sg1, n1, sg2, n2),
            label or "margin of error (E)")


def build_moe2t(slug, params, label):
    """Margin of error, two means, sigma unknown. Pooled uses df = n1+n2-2 and a
    weighted common variance; unpooled uses the book's conservative df = min(n1-1, n2-1)
    rather than Welch's -- t.test() would use Welch and give a narrower interval, which
    is the discrepancy 9.2.2 points out against its own by-hand answer."""
    c, s1, n1, s2, n2 = _two(slug, params, ["s1", "n1", "s2", "n2"],
                             "a two-sample margin of error (sigma unknown)")
    pooled = (params.get("pooled") or "no").lower() in ("yes", "true", "1")
    if pooled:
        df = "%s + %s - 2" % (n1, n2)
        cmd = ("tc <- qt(1 - (1 - %s)/2, %s)\n"
               "sp <- sqrt(((%s - 1)*%s^2 + (%s - 1)*%s^2)/(%s))\n"
               "tc * sp * sqrt(1/%s + 1/%s)"
               % (c, df, n1, s1, n2, s2, df, n1, n2))
        what = "margin of error (E), pooled"
    else:
        cmd = ("tc <- qt(1 - (1 - %s)/2, min(%s - 1, %s - 1))\n"
               "tc * sqrt(%s^2/%s + %s^2/%s)"
               % (c, n1, n2, s1, n1, s2, n2))
        what = "margin of error (E), unpooled"
    return cmd, label or what


def build_moe2prop(slug, params, label):
    """Margin of error, two proportions. Split: on one line it runs to 87 characters."""
    c, p1, n1, p2, n2 = _two(slug, params, ["p1", "n1", "p2", "n2"],
                             "a two-proportion margin of error")
    cmd = ("zc <- %s\n"
           "zc * sqrt(%s*(1 - %s)/%s + %s*(1 - %s)/%s)"
           % (_zcrit(c), p1, p1, n1, p2, p2, n2))
    return cmd, label or "margin of error (E)"


def build_fcrit(slug, params, label):
    """Critical F. Stated by the area to its RIGHT, as the F table prints it, so this
    carries lower.tail=FALSE rather than being rewritten as 1 - area -- the number in
    the command is then the number in the lesson."""
    a, df1, df2 = need(params, ["area", "df1", "df2"], slug, "an F critical value")
    return ("qf(%s, %s, %s, lower.tail=FALSE)" % (a, df1, df2),
            label or "F with area %s to the right" % a)


def build_varratio(slug, params, label):
    """One endpoint of a CI for a ratio of two variances (or standard deviations).
    Asymmetric, so one row per endpoint -- same rule as varci."""
    by_var = "var1" in params or "var2" in params
    if by_var == ("sd1" in params or "sd2" in params):
        raise SpecError(f"{slug}: give either var1=/var2= or sd1=/sd2=, not both")
    keys = ["var1", "n1", "var2", "n2"] if by_var else ["sd1", "n1", "sd2", "n2"]
    c, st1, n1, st2, n2 = _two(slug, params, keys, "a variance-ratio interval")
    side = (params.get("side") or "lower").lower()
    if side not in ("lower", "upper"):
        raise SpecError(f"{slug}: side must be lower or upper, got {side!r}")
    tail = "(1 - %s)/2" % c if side == "lower" else "1 - (1 - %s)/2" % c
    ratio = "%s/%s" % (st1, st2) if by_var else "%s^2/%s^2" % (st1, st2)
    core = "(%s)/qf(%s, %s, %s, lower.tail=FALSE)" % (
        ratio, tail, minus(n1, 1, slug), minus(n2, 1, slug))
    as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
    what = "standard deviations" if as_sd else "variances"
    cmd = "sqrt(%s)" % core if as_sd else core
    return cmd, label or "%s endpoint, ratio of %s" % (side, what)


CI = {"invt", "moe", "meanci", "propmoe", "pointest",
      "minn", "minnmean", "chisqcrit", "varci",
      # chapter 9 -- two samples
      "diff2", "ratio2", "moe2z", "moe2t", "moe2prop", "fcrit", "varratio"}


BUILDERS = ({"normal", "norminv", "special_permutation",
             "factorial_expr", "multinomial", "counting"}
            | set(DISCRETE) | COUNTING | CI)


def build_row(spec):
    slug = (spec.get("slug") or "").strip()
    if not slug:
        raise SpecError("a row has no slug")
    if not SLUG_RE.match(slug):
        raise SpecError(f"{slug}: slug should look like ex_6_2_10a")
    function = (spec.get("function") or "").strip().lower()
    region = (spec.get("region") or "").strip().lower()
    profile = (spec.get("profile") or "").strip().lower()
    label = (spec.get("label") or "").strip()
    params = parse_params(spec.get("params"), slug)

    if function not in BUILDERS:
        raise SpecError(f"{slug}: unknown function {function!r} "
                        f"(one of {', '.join(sorted(BUILDERS))})")
    if region and region not in REGIONS + ["inv"]:
        raise SpecError(f"{slug}: unknown region {region!r}")

    if function == "normal":
        cmd, note = build_normal(slug, region, profile, params, label)
    elif function == "norminv":
        cmd, note = build_norminv(slug, params, label)
    elif function in COUNTING:
        cmd, note = build_counting(slug, function, params, label)
    elif function == "special_permutation":
        cmd, note = build_special_permutation(slug, params, label)
    elif function == "factorial_expr":
        cmd, note = build_factorial_expr(slug, params, label)
    elif function == "multinomial":
        cmd, note = build_r_multinomial(slug, params, label)
    elif function == "counting":
        cmd, note = build_r_counting(slug, params, label)
    elif function == "invt":
        cmd, note = build_invt(slug, region, params, label)
    elif function == "diff2":
        cmd, note = build_diff2(slug, params, label)
    elif function == "ratio2":
        cmd, note = build_ratio2(slug, params, label)
    elif function == "moe2z":
        cmd, note = build_moe2z(slug, params, label)
    elif function == "moe2t":
        cmd, note = build_moe2t(slug, params, label)
    elif function == "moe2prop":
        cmd, note = build_moe2prop(slug, params, label)
    elif function == "fcrit":
        cmd, note = build_fcrit(slug, params, label)
    elif function == "varratio":
        cmd, note = build_varratio(slug, params, label)
    elif function == "moe":
        cmd, note = build_moe(slug, params, label)
    elif function == "meanci":
        cmd, note = build_meanci(slug, params, label)
    elif function == "propmoe":
        cmd, note = build_propmoe(slug, params, label)
    elif function == "pointest":
        cmd, note = build_pointest(slug, params, label)
    elif function == "minn":
        cmd, note = build_minn(slug, params, label)
    elif function == "minnmean":
        cmd, note = build_minn_mean(slug, params, label)
    elif function == "chisqcrit":
        cmd, note = build_chisqcrit(slug, params, label)
    elif function == "varci":
        cmd, note = build_varci(slug, params, label)
    else:
        cmd, note = build_discrete(slug, function, region, params, label)
    return [slug, cmd, note]


# ------------------------------------------------------------- verification

# The distribution maths lives in statfns.py so that every adapter -- Excel, R,
# Minitab, Rguroo, SPSS, Desmos -- verifies against ONE implementation.
from statfns import (_phi, _phi_inv, _t_inv, _chisq_inv_rt,   # noqa: E402
                     _f_inv_rt, _pmf)


def _direct_ci(function, region, params):
    """The ch8 answer, computed from the lesson's own words - no R involved."""
    f = lambda key: float(params[key])
    z = lambda c: _phi_inv(1 - (1 - c) / 2.0)
    if function == "invt":
        a, df = f("area"), f("df")
        if region in ("lt", "le", "left"):
            return _t_inv(a, df)
        if region in ("gt", "ge", "right"):
            return _t_inv(1 - a, df)
        if region in ("two", "twotail", "outside"):
            return _t_inv(1 - a / 2.0, df)
        return _t_inv(1 - (1 - a) / 2.0, df)          # between / conf
    if function == "diff2":
        return f("a") - f("b")
    if function == "ratio2":
        return f("a") / f("b")
    if function == "moe2z":
        return z(f("c")) * math.sqrt(f("sigma1") ** 2 / f("n1")
                                     + f("sigma2") ** 2 / f("n2"))
    if function == "moe2t":
        n1, n2, s1, s2 = f("n1"), f("n2"), f("s1"), f("s2")
        if (params.get("pooled") or "no").lower() in ("yes", "true", "1"):
            df = n1 + n2 - 2
            sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df
            rad = math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
        else:
            df = min(n1 - 1, n2 - 1)
            rad = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
        return _t_inv(1 - (1 - f("c")) / 2.0, df) * rad
    if function == "moe2prop":
        p1, p2 = f("p1"), f("p2")
        return z(f("c")) * math.sqrt(p1 * (1 - p1) / f("n1")
                                     + p2 * (1 - p2) / f("n2"))
    if function == "fcrit":
        return _f_inv_rt(f("area"), f("df1"), f("df2"))
    if function == "varratio":
        ratio = (f("var1") / f("var2") if "var1" in params
                 else f("sd1") ** 2 / f("sd2") ** 2)
        c = f("c")
        area = ((1 - c) / 2.0 if (params.get("side") or "lower").lower() == "lower"
                else 1 - (1 - c) / 2.0)
        v = ratio / _f_inv_rt(area, f("n1") - 1, f("n2") - 1)
        return math.sqrt(v) if (params.get("sd") or "").lower() in ("yes", "true", "1") else v
    if function == "pointest":
        return f("x") / f("n")
    if function == "propmoe":
        ph = f("p")
        return z(f("c")) * math.sqrt(ph * (1 - ph) / f("n"))
    if function == "minn":
        ph = f("p")
        return float(math.ceil(ph * (1 - ph) * (z(f("c")) / f("E")) ** 2))
    if function == "minnmean":
        return float(math.ceil((z(f("c")) * f("sigma") / f("E")) ** 2))
    if function == "chisqcrit":
        return _chisq_inv_rt(f("area"), f("df"))
    if function == "moe":
        c, n = f("c"), f("n")
        if "sigma" in params:
            return z(c) * f("sigma") / math.sqrt(n)
        return _t_inv(1 - (1 - c) / 2.0, n - 1) * f("s") / math.sqrt(n)
    if function == "meanci":
        xb = f("xbar")
        sign = -1.0 if (params.get("side") or "lower").lower() == "lower" else 1.0
        if "E" in params:
            return xb + sign * f("E")
        c, n = f("c"), f("n")
        e = (z(c) * f("sigma") / math.sqrt(n) if "sigma" in params
             else _t_inv(1 - (1 - c) / 2.0, n - 1) * f("s") / math.sqrt(n))
        return xb + sign * e
    # varci
    n, c = f("n"), f("c")
    s2 = f("s") ** 2 if "s" in params else f("s2")
    side = (params.get("side") or "lower").lower()
    area = (1 - c) / 2.0 if side == "lower" else 1 - (1 - c) / 2.0
    v = (n - 1) * s2 / _chisq_inv_rt(area, n - 1)
    return math.sqrt(v) if (params.get("sd") or "").lower() in ("yes", "true", "1") else v


def _direct(function, region, params):
    f = lambda key: float(params[key])
    if function in CI:
        return _direct_ci(function, region, params)
    if function in COUNTING:
        n = int(f("n"))
        count = (math.comb(n, int(f("r"))) if function == "combination" else
                 math.perm(n, int(f("r"))) if function == "permutation" else
                 math.factorial(n))
        return float(params["favorable"]) / count if "favorable" in params else float(count)
    if function in ("factorial_expr", "multinomial", "counting"):
        # Verified through make_excel_csv's independent computation, so the R command
        # and the Excel formula are checked against ONE arithmetic, not two that could
        # drift apart. A disagreement between the tools then cannot survive.
        import make_excel_csv as _XL
        return _XL._direct(function, region, params)
    if function == "special_permutation":
        d = 1
        for g in params["groups"].replace("|", ",").split(","):
            if g.strip():
                d *= math.factorial(int(g))
        return math.factorial(int(f("n"))) / d
    if function == "normal":
        std = "mean" not in params
        m = 0.0 if std else f("mean")
        s = 1.0 if std else f("sd")
        if region in ("between", "outside"):
            inner = _phi((f("hi") - m) / s) - _phi((f("lo") - m) / s)
            return inner if region == "between" else 1 - inner
        z = (f("x") - m) / s
        return 1 - _phi(z) if region in ("gt", "ge") else _phi(z)
    if function == "norminv":
        std = "mean" not in params
        m = 0.0 if std else f("mean")
        s = 1.0 if std else f("sd")
        return m + s * _phi_inv(f("area"))
    args = ((f("n"), f("p")) if function == "binomial" else
            (f("mean"),) if function == "poisson" else (f("n"), f("k"), f("N")))
    x = int(float(params["x"]))
    cdf = lambda k: sum(_pmf(function, i, args) for i in range(0, max(k, -1) + 1))
    if region == "eq":
        return _pmf(function, x, args)
    if region == "le":
        return cdf(x)
    if region == "lt":
        return cdf(x - 1)
    if region == "ge":
        return 1 - cdf(x - 1)
    return 1 - cdf(x)


def _from_r(cmd):
    """Evaluate the generated R command with R's own semantics."""
    env = {
        "pnorm": lambda q, mean=0.0, sd=1.0: _phi((q - mean) / sd),
        "qnorm": lambda p, mean=0.0, sd=1.0: mean + sd * _phi_inv(p),
        "dbinom": lambda x, size, prob: _pmf("binomial", int(x), (size, prob)),
        "pbinom": lambda q, size, prob: sum(_pmf("binomial", i, (size, prob))
                                            for i in range(int(q) + 1)),
        "dpois": lambda x, lambda_=None, **kw: _pmf("poisson", int(x),
                                                    (kw.get("lambda_", lambda_),)),
        "ppois": lambda q, lambda_=None, **kw: sum(
            _pmf("poisson", i, (kw.get("lambda_", lambda_),)) for i in range(int(q) + 1)),
        "choose": lambda n, k: float(math.comb(int(n), int(k))),
        # VECTORISED, like R's own factorial(): factorial(c(1,4,2,2)) returns four
        # values, which prod() then multiplies. A scalar-only version silently failed
        # the 4.5.10 method-2 command.
        "factorial": lambda n: (tuple(float(math.factorial(int(v))) for v in n)
                                if isinstance(n, (tuple, list))
                                else float(math.factorial(int(n)))),
        "dhyper": lambda x, m, n, k: _pmf("hypergeometric", int(x), (k, m, m + n)),
        "phyper": lambda q, m, n, k: sum(_pmf("hypergeometric", i, (k, m, m + n))
                                         for i in range(int(q) + 1)),
        # ch8. R's q* functions take the area to the LEFT unless lower.tail=FALSE.
        "qt": lambda p, df, lower_tail=True: _t_inv(p if lower_tail else 1 - p, df),
        "qchisq": lambda p, df, lower_tail=True: (
            _chisq_inv_rt(1 - p, df) if lower_tail else _chisq_inv_rt(p, df)),
        # ch9. Same lower.tail convention as qchisq: the F table prints the
        # area to the RIGHT, so the command says so rather than 1 - area.
        "qf": lambda p, df1, df2, lower_tail=True: (
            _f_inv_rt(1 - p, df1, df2) if lower_tail else _f_inv_rt(p, df1, df2)),
        "min": min, "max": max,
        "sqrt": math.sqrt,
        "ceiling": lambda v: float(math.ceil(v)),
        # R's vector constructor and product, needed by the 4.5.10/4.5.11 method-2
        # command factorial(9)/prod(factorial(c(1,4,2,2))).
        "c": lambda *xs: tuple(xs),
        "prod": lambda *xs: float(math.prod(
            v for x in xs for v in (x if isinstance(x, (tuple, list)) else (x,)))),
        "TRUE": True, "FALSE": False,
    }
    # `lower.tail` is not a legal Python keyword; `^` is R's power, `**` is Python's.
    # A long command is SPLIT ACROSS LINES with `name <- value` intermediates (chapter 9's
    # two-sample t and two-proportion margins), because the capture is a fixed-width crop
    # and a long line is silently clipped. Run the lines in order, bind each assignment,
    # and return the last value -- which is the one the console prints.
    out = None
    for line in cmd.splitlines():
        line = line.strip()
        if not line:
            continue
        expr = (line.replace("lambda=", "lambda_=")
                    .replace("lower.tail=", "lower_tail=")
                    .replace("^", "**"))
        name = None
        if "<-" in expr:
            name, expr = (part.strip() for part in expr.split("<-", 1))
        out = eval(expr, {"__builtins__": {}}, env)
        if name:
            env[name] = out
    return out


def verify(specs, rows):
    problems, notes = [], []
    by_slug = {r[0]: r for r in rows}
    for s in specs:
        slug = (s.get("slug") or "").strip()
        row = by_slug.get(slug)
        if row is None:
            continue
        function = (s.get("function") or "").strip().lower()
        region = (s.get("region") or "").strip().lower()
        params = parse_params(s.get("params"), slug)
        try:
            a = _direct(function, region, params)
            b = _from_r(row[1])
        except Exception as exc:                     # noqa: BLE001
            problems.append(f"{slug}: could not verify ({exc})")
            continue
        if abs(a - b) > max(abs(a) * 1e-9, 1e-12):
            problems.append(f"{slug}: REGION MISMATCH -- the lesson's region means {a:.10g} "
                            f"but `{row[1]}` computes {b:.10g}")
            continue
        exp = (s.get("expected") or "").strip()
        if exp:
            try:
                want = float(exp)
            except ValueError:
                notes.append(f"{slug}: expected {exp!r} is not a number")
                continue
            # An integer answer must match EXACTLY: a 0.5% band on 4121 is +/-20,
            # which hid the 4118-vs-4121 table/technology gap in 8.4.5.
            # A counting function is only an INTEGER answer while it is a count.
            # With favorable= it is 1/count -- a probability, and 4.4.5's is 2.76e-06,
            # which no exact-match rule can survive.
            integral = (function in ("minn", "minnmean")
                        or (function in COUNTING and "favorable" not in params))
            tol = 0.0 if integral else max(abs(a) * 5e-3, 5e-4)
            if abs(a - want) > tol:
                notes.append(f"{slug}: expected {exp} but the region computes {a:.7f}")
    return problems, notes


# ------------------------------------------------------------------- driver

BAT = """@echo off
REM ============================================================================
REM  Capture REAL RStudio console screenshots for Chapter {nn}. Double-click me.
REM  Needs a posit.cloud account. Generated by make_r_csv.py.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/3] Installing tools (first time only)...
python -m pip install --quiet playwright pillow
python -m playwright install chromium

echo.
echo [2/3] A browser opens and STAYS open.
echo       a) Sign in to posit.cloud if needed.
echo       b) OPEN your RStudio project so the console is showing, then press Enter here.
echo.
python r_capture.py {csv} --headed
if errorlevel 1 (
    echo.
    echo *** The capture failed - see above. Widgets NOT rebuilt.
    pause
    exit /b 1
)

echo.
echo [3/3] Rebuilding the Chapter {nn} widgets...
python {build}

echo.
echo Done. Now CHECK THE PICTURES:  python make_contact_sheet.py {n} output
pause
"""

BAT_NO_BUILD = """@echo off
REM ============================================================================
REM  Capture REAL RStudio console screenshots for Chapter {nn}. Double-click me.
REM  Needs a posit.cloud account. Generated by make_r_csv.py.
REM  Capture only -- {build} does not exist yet, so no widgets are rebuilt.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/2] Installing tools (first time only)...
python -m pip install --quiet playwright pillow
python -m playwright install chromium

echo.
echo [2/2] A browser opens and STAYS open.
echo       a) Sign in to posit.cloud if needed.
echo       b) OPEN your RStudio project so the console is showing, then press Enter here.
echo.
python r_capture.py {csv} --headed
if errorlevel 1 (
    echo.
    echo *** The capture failed - see above.
    pause
    exit /b 1
)


echo.
echo Done. Now CHECK THE PICTURES:  python make_contact_sheet.py {n} output
pause
"""


def read_spec(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("slug") or "").strip()]
    if not rows:
        raise SpecError(f"{path}: no rows")
    return rows


def print_functions():
    print(__doc__.split("WHAT IT GETS RIGHT")[0].rstrip())
    print("\nFUNCTIONS AND THEIR params KEYS")
    print("-" * 74)
    print("  normal          one bound : x, mean, sd   (drop mean/sd for standard z)")
    print("                  two bounds: lo, hi, mean, sd")
    print("                  regions   : lt le gt ge between outside")
    print("                  profiles  : z x cc xbar phat  (affects the note wording only)")
    print("  norminv         area, mean, sd            (drop mean/sd for standard z)")
    for fam, s in DISCRETE.items():
        print("  %-15s %s" % (fam, ", ".join(s["keys"])))
        print("  %-15s regions: eq lt le gt ge   (lt/ge shift the boundary by 1)" % "")
    print()
    print("  COUNTING (no region)")
    print("  %-15s n, r   (+ favorable= for a probability)" % "combination")
    print("  %-15s n, r   (+ favorable=)   written as n!/(n-r)!, R has no nPr" % "permutation")
    print("  %-15s n      (+ favorable=)" % "factorial")
    print()
    print("  CONFIDENCE INTERVALS (ch8). No region except invt.")
    print("  %-15s area, df" % "invt")
    print("  %-15s regions: left right two between conf" % "")
    print("  %-15s c, n, and EXACTLY ONE of sigma= (z) or s= (t)" % "moe")
    print("  %-15s xbar, c, side=lower|upper, one of E= | sigma= | s=" % "meanci")
    print("  %-15s (+ n= unless E= is given outright)" % "")
    print("  %-15s c, p, n" % "propmoe")
    print("  %-15s x, n                     p-hat = x/n" % "pointest")
    print("  %-15s p, c, E                  proportion; ceiling()" % "minn")
    print("  %-15s sigma, c, E              mean; ceiling()" % "minnmean")
    print("  %-15s area, df                 area is to the RIGHT" % "chisqcrit")
    print("  %-15s n, c, side=lower|upper, one of s2= or s=" % "varci")
    print("  %-15s add sd=yes for a standard-deviation interval" % "")
    print()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--bat", metavar="NN", help="also write Capture R Ch<NN>.bat")
    ap.add_argument("--build", metavar="SCRIPT", help="builder the .bat calls")
    ap.add_argument("--functions", action="store_true")
    args = ap.parse_args()

    if args.functions or not args.spec:
        print_functions()
        return 0 if args.functions else 2

    try:
        specs = read_spec(args.spec)
    except (SpecError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    rows, errors, seen = [], [], set()
    for s in specs:
        slug = (s.get("slug") or "").strip()
        if slug in seen:
            errors.append(f"{slug}: duplicate slug")
            continue
        seen.add(slug)
        try:
            rows.append(build_row(s))
        except SpecError as e:
            errors.append(str(e))
    if errors:
        print(f"{len(errors)} problem(s) in {args.spec}:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1

    problems, notes = verify(specs, rows)
    if problems:
        print(f"{len(problems)} region/command problem(s):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1
    print(f"verified {len(rows)} command(s): every region agrees with its command")
    for n in notes:
        print(f"  note: {n}")

    m = re.search(r"(\d+)", os.path.basename(args.spec))
    nn = (args.bat or (m.group(1) if m else "")).zfill(2)
    out = args.out or f"r_ch{nn}.csv"

    def field(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ',"\n') else v

    with open(out, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(HEADER) + "\n")
        for r in rows:
            # the house files quote the command column even when it holds no comma
            fh.write("%s,%s,%s\n" % (r[0], '"%s"' % r[1].replace('"', '""'), field(r[2])))
    print(f"wrote {out}  ({len(rows)} rows)")

    if args.bat:
        name = f"Capture R Ch{nn} (double-click me).bat"
        build = args.build or f"build_ch{nn}_otech.py"
        # A chapter is often captured before its widget builder exists. Calling a script
        # that is not there ends a good run on a traceback, which reads as a failure.
        tmpl = BAT if os.path.exists(build) else BAT_NO_BUILD
        with open(name, "w", newline="\r\n", encoding="ascii") as fh:
            fh.write(tmpl.format(nn=nn, n=int(nn), csv=os.path.basename(out), build=build))
        print(f"wrote {name}  " + ("" if tmpl is BAT
                                   else f"(capture only - {build} does not exist yet)"))

    print("\nNext: run it on Windows, sign in to posit.cloud, then CHECK THE PICTURES.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
