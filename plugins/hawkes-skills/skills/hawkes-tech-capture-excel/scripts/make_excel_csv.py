#!/usr/bin/env python3
r"""
make_excel_csv.py -- turn a chapter's QUESTION SPEC into a ready-to-run Excel capture CSV.

This is the production step that used to be hand-typing. You describe each example the way
the lesson states it -- function, region, the numbers -- and this writes the correct
`functions_ch<NN>.csv` for `excel_func_shots.py`, plus the double-click .bat.

    python make_excel_csv.py spec_ch06.csv                 -> functions_ch06.csv
    python make_excel_csv.py spec_ch06.csv --bat 06        -> ...and the .bat
    python make_excel_csv.py spec_ch06.csv -o out.csv
    python make_excel_csv.py --functions                   -> list what it knows

WHY THIS EXISTS
---------------
Two things are easy to get wrong by hand and impossible to get wrong here:

1. REGION -> FORMULA. A right tail is a complement. Writing the bare CDF for `P(z >= -1.37)`
   is how Example 6.2.10b shipped as 0.0853 instead of 0.9147. You state the region; the
   formula is derived.

2. DISCRETE BOUNDARIES. Excel's BINOM.DIST/POISSON.DIST/HYPGEOM.DIST cumulative is always
   P(X <= k). So the lesson's `P(X >= 4)` must become `1 - P(X <= 3)` -- the number in the
   worksheet is 3, but the label still reads `P(X >= 4)`. This shifts it for you.
   Continuous distributions are NOT shifted (P(X < a) == P(X <= a)).

SPEC FORMAT  (spec_ch<NN>.csv)
------------------------------
    slug,function,region,profile,params,expected,label,labels

    slug      ex_6_2_10b            filename; ex_<chapter>_<section>_<item>[letter]
    function  normal | norminv | binomial | poisson | hypergeometric
    region    lt | le | gt | ge | eq | between | outside
    profile   normal only -- how the quantity is named (see --functions):
              z | x | xbar | phat | cc      (blank = inferred: z if no mean/sd given)
    params    key=value;key=value  -- see --functions for each function's keys
    expected  the answer at full precision. Not written to the CSV (excel_func_shots.py
              has no expected column yet) but REQUIRED here so it is recorded, and used
              by --check.
    label     optional. Overrides the auto-generated result_label. Needed for norminv
              ("z-value", "x value (60th pct)") and for any wording the lesson fixes
              ("two tails").
    labels    optional. Semicolon-separated overrides for the INPUT labels shown in
              column A, in order. Use when the lesson names an input its own way, e.g.
              `area to left (one tail)` instead of the default `area to the left`.
              Give as many as you want to change; leave an entry blank to keep the
              default for that position.

Values are carried through as WRITTEN -- `0.9000` stays `0.9000`. Never float-converted.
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

# How a normal-family quantity is named in the worksheet and in the label.
#   single  : labels when one bound is given
#   pair    : labels for the two bounds (between / outside)
#   tail    : labels appended after the bounds (mean/sd equivalents)
#   var     : the symbol used in the result label
PROFILES = {
    "z":    {"single": ["z"], "pair": ["z1 (lower)", "z2 (upper)"], "tail": [], "var": "z"},
    "x":    {"single": ["x"], "pair": ["lower (x1)", "upper (x2)"],
             "tail": ["mean", "standard deviation"], "var": "X"},
    "cc":   {"single": ["x (cc)"], "pair": ["lower (cc)", "upper (cc)"],
             "tail": ["mean", "standard deviation"], "var": "X"},
    "xbar": {"single": ["sample mean (x-bar)"], "pair": ["lower bound", "upper bound"],
             "tail": ["pop. mean (mu)", "standard error"], "var": "X-bar"},
    "phat": {"single": ["sample prop (p-hat)"], "pair": ["lower bound", "upper bound"],
             "tail": ["pop. proportion (p)", "standard error"], "var": "p-hat"},
}

# Counting (ch4). No region: a count is a count. An optional `favorable` turns the count
# into a probability -- P(exact batting order) = 1/PERMUT(9,9) - which is how the lesson
# states 4.4.5 and 4.4.6.
COUNTING = {
    "combination": {"fn": "COMBIN", "keys": ["n", "r"],
                    "labels": ["n (group size)", "r (chosen)"]},
    "permutation": {"fn": "PERMUT", "keys": ["n", "r"],
                    "labels": ["n (group size)", "r (chosen)"]},
    "factorial":   {"fn": "FACT", "keys": ["n"], "labels": ["n"]},
}

# Discrete families: Excel's cumulative is P(X <= k), so lt/ge need the boundary shifted.
DISCRETE = {
    "binomial": {
        "fn": "BINOM.DIST",
        "keys": ["x", "n", "p"],
        "labels": ["x (successes)", "n (trials)", "p (success prob)"],
    },
    "poisson": {
        "fn": "POISSON.DIST",
        "keys": ["x", "mean"],
        "labels": ["x (successes)", "mean (lambda)"],
    },
    "hypergeometric": {
        "fn": "HYPGEOM.DIST",
        "keys": ["x", "n", "k", "N"],
        "labels": ["x (sample successes)", "n (sample size)",
                   "k (pop successes)", "N (pop size)"],
    },
}

# The first 11 columns are the format chapters 3-8 shipped with and must not move.
# step1/step2 are APPENDED for staged examples (chapter 9's two-sample t); they are
# empty for every other row, and a reader that stops at column 11 is unaffected.
HEADER = ["slug", "label1", "val1", "label2", "val2", "label3", "val3",
          "label4", "val4", "result_label", "formula",
          "step1_label", "step1_formula", "step2_label", "step2_formula"]
FORMULA_COLS = {10, 12, 14}

# The trailing `_m2` is the SECOND EXCEL METHOD for the same example. The widget
# builders read <slug>.png as method 1 and <slug>_m2.png as method 2 and offer them
# as a labelled toggle (see build_ch03_otech.py's xl_tabs / xl_caps). Before this was
# allowed here, an _m2 row failed slug validation, so the two ch3 _m2 captures were
# hand-written straight into a functions CSV -- bypassing the region/formula
# cross-check that is the whole reason this generator exists.
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?(_m2)?$")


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
    """k -> k-1 for a discrete boundary, preserving how the number was written."""
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        raise SpecError(f"{slug}: {value!r} is not a number, cannot shift the boundary")
    if d != d.to_integral_value():
        raise SpecError(f"{slug}: discrete boundary {value!r} is not a whole number")
    return str(int(d) - 1)


def pack(pairs):
    """[(label, value)] -> the 8 label/val cells, padded."""
    cells = []
    for i in range(4):
        if i < len(pairs):
            cells += [pairs[i][0], pairs[i][1]]
        else:
            cells += ["", ""]
    return cells


# --------------------------------------------------------------- normal cdf

def build_normal(slug, region, profile, params, label):
    std = "mean" not in params and "sd" not in params
    if not profile:
        profile = "z" if std else "x"
    if profile not in PROFILES:
        raise SpecError(f"{slug}: unknown profile {profile!r} "
                        f"(one of {', '.join(PROFILES)})")
    p = PROFILES[profile]
    if profile == "z" and not std:
        raise SpecError(f"{slug}: profile 'z' is the standard normal - drop mean/sd, "
                        f"or use profile 'x'")
    if profile != "z" and std:
        raise SpecError(f"{slug}: profile {profile!r} needs mean= and sd=")

    fn = "NORM.S.DIST" if std else "NORM.DIST"

    if region in ("between", "outside"):
        lo, hi = need(params, ["lo", "hi"], slug, f"region {region}")
        pairs = [(p["pair"][0], lo), (p["pair"][1], hi)]
        if std:
            inner = f"={fn}(B2,TRUE)-{fn}(B1,TRUE)"
        else:
            mean, sd = need(params, ["mean", "sd"], slug, "a non-standard normal")
            pairs += [(p["tail"][0], mean), (p["tail"][1], sd)]
            inner = f"={fn}(B2,B3,B4,TRUE)-{fn}(B1,B3,B4,TRUE)"
        if region == "outside":
            formula = "=1-(" + inner[1:] + ")"
            auto = f"P({p['var']} < {lo} or {p['var']} > {hi})"
        else:
            formula = inner
            auto = f"P({lo} < {p['var']} < {hi})"
        return pairs, formula, label or auto

    if region == "eq":
        raise SpecError(f"{slug}: a continuous normal has no P(X = x); "
                        f"use lt/le/gt/ge/between/outside")
    if region not in SYM:
        raise SpecError(f"{slug}: region {region!r} not valid for a normal")

    (x,) = need(params, ["x"], slug, "a one-bound normal")
    pairs = [(p["single"][0], x)]
    if std:
        core = f"{fn}(B1,TRUE)"
    else:
        mean, sd = need(params, ["mean", "sd"], slug, "a non-standard normal")
        pairs += [(p["tail"][0], mean), (p["tail"][1], sd)]
        core = f"{fn}(B1,B2,B3,TRUE)"
    # Continuous: no boundary shift. lt/le are the same area; gt/ge are the complement.
    right = region in ("gt", "ge")
    formula = ("=1-" if right else "=") + core
    auto = f"P({p['var']} {SYM[region]} {x})"
    return pairs, formula, label or auto


# ------------------------------------------------------------ inverse normal

def build_norminv(slug, region, params, label):
    if region not in ("", "inv", "le", "lt"):
        raise SpecError(f"{slug}: norminv takes no region (area is always to the left)")
    std = "mean" not in params and "sd" not in params
    (area,) = need(params, ["area"], slug, "an inverse normal")
    if std:
        pairs = [("area to the left", area)]
        formula = "=NORM.S.INV(B1)"
    else:
        mean, sd = need(params, ["mean", "sd"], slug, "a non-standard inverse normal")
        pairs = [("area to the left", area), ("mean", mean), ("standard deviation", sd)]
        formula = "=NORM.INV(B1,B2,B3)"
    if not label:
        raise SpecError(f"{slug}: norminv needs an explicit label "
                        f"(e.g. 'z-value', 'x value (60th pct)') - "
                        f"there is no sensible automatic wording")
    return pairs, formula, label


# ---------------------------------------------------------------- discrete

def build_discrete(slug, family, region, params, label):
    spec = DISCRETE[family]
    fn = spec["fn"]
    if region in ("between", "outside"):
        raise SpecError(f"{slug}: {family} between/outside is not a single formula - "
                        f"split it into two rows, or use the data form")
    if region not in ("eq", "lt", "le", "gt", "ge"):
        raise SpecError(f"{slug}: region {region!r} not valid for {family}")

    vals = need(params, spec["keys"], slug, family)
    x_display = vals[0]

    # Excel's cumulative is P(X <= k). Shift the boundary so the label stays true
    # to the lesson: P(X < 10) -> P(X <= 9);  P(X >= 4) -> 1 - P(X <= 3).
    if region in ("lt", "ge"):
        vals[0] = shift_down(x_display, slug)

    cum = "FALSE" if region == "eq" else "TRUE"
    refs = ",".join(f"B{i}" for i in range(1, len(vals) + 1))
    core = f"{fn}({refs},{cum})"
    complement = region in ("gt", "ge")
    formula = ("=1-" if complement else "=") + core

    pairs = list(zip(spec["labels"], vals))
    auto = (f"P(X = {x_display})" if region == "eq"
            else f"P(X {SYM[region]} {x_display})")
    return pairs, formula, label or auto


# ------------------------------------------------------------------- driver

def build_moe(slug, params, label):
    """Margin of error for a confidence interval on a mean (chapter 8.1 and 8.3).

    Excel has a function for each case, and the book names them itself:
        sigma KNOWN     =CONFIDENCE.NORM(alpha, sigma, n)
        sigma UNKNOWN   =CONFIDENCE.T(alpha, s, n)
    Which one applies is decided by whether the spec gives `sigma` or `s`, so the caller
    states what the lesson states rather than picking a formula.

    NOTE the spec carries the CONFIDENCE LEVEL c, because that is what the question gives
    ("a 99% confidence interval"). Excel wants alpha = 1 - c, and the worksheet shows the
    subtraction so a reader can see where it came from."""
    known = "sigma" in params
    if known == ("s" in params):
        raise SpecError(f"{slug}: give exactly one of sigma= (known) or s= (unknown)")
    sd_key = "sigma" if known else "s"
    c, sd, n = need(params, ["c", sd_key, "n"], slug, "a margin of error")
    fn = "CONFIDENCE.NORM" if known else "CONFIDENCE.T"
    pairs = [("confidence level (c)", c),
             ("standard deviation" if known else "sample std dev (s)", sd),
             ("n (sample size)", n)]
    return pairs, "=%s(1-B1,B2,B3)" % fn, label or "margin of error (E)"


def build_meanci(slug, params, label):
    """One endpoint of a confidence interval for a MEAN: xbar -/+ E.

    E comes from CONFIDENCE.NORM (sigma known) or CONFIDENCE.T (s unknown), the same
    switch as build_moe. `side=lower|upper`. If the lesson hands you E directly rather
    than sigma/s -- as 8.1.2 does -- pass E= and the formula is just the subtraction."""
    xbar, c = need(params, ["xbar", "c"], slug, "a confidence interval for a mean")
    side = (params.get("side") or "lower").lower()
    if side not in ("lower", "upper"):
        raise SpecError(f"{slug}: side must be lower or upper, got {side!r}")
    op = "-" if side == "lower" else "+"

    if "E" in params:                       # margin of error given outright
        pairs = [("sample mean (x-bar)", xbar), ("margin of error (E)", params["E"])]
        return pairs, "=B1%sB2" % op, label or "%s endpoint" % side

    known = "sigma" in params
    if known == ("s" in params):
        raise SpecError(f"{slug}: give exactly one of sigma=, s= or E=")
    sd_key = "sigma" if known else "s"
    n = need(params, ["n"], slug, "a confidence interval")[0]
    fn = "CONFIDENCE.NORM" if known else "CONFIDENCE.T"
    pairs = [("sample mean (x-bar)", xbar), ("confidence level (c)", c),
             ("standard deviation" if known else "sample std dev (s)", params[sd_key]),
             ("n (sample size)", n)]
    return (pairs, "=B1%s%s(1-B2,B3,B4)" % (op, fn), label or "%s endpoint" % side)


def build_minn_mean(slug, params, label):
    """Minimum sample size for a MEAN: n = (z*sigma/E)^2, rounded up.

    Same table-vs-technology caveat as build_minn: z is squared, so a 2-dp critical
    value can move the integer."""
    sigma, c, e = need(params, ["sigma", "c", "E"], slug, "a minimum sample size")
    pairs = [("population std dev (sigma)", sigma), ("confidence level (c)", c),
             ("margin of error (E)", e)]
    return (pairs, "=ROUNDUP((NORM.S.INV(1-(1-B2)/2)*B1/B3)^2,0)",
            label or "minimum sample size (n)")


def build_chisqcrit(slug, params, label):
    """Critical chi-square value, stated the way every table prints it: area to the RIGHT."""
    a, df = need(params, ["area", "df"], slug, "a chi-square critical value")
    return ([("area to the right", a), ("df", df)],
            "=CHISQ.INV.RT(B1,B2)", label or "chi-square critical value")


def build_varci(slug, params, label):
    """One endpoint of a confidence interval for a VARIANCE (or standard deviation).

        lower = (n-1)s^2 / chi^2_(alpha/2)        upper = (n-1)s^2 / chi^2_(1-alpha/2)

    The chi-square distribution is not symmetric, so the two critical values are found
    separately -- that is why this is one endpoint per row rather than one formula for the
    whole interval. `side=lower|upper`, and `sd=yes` wraps it in SQRT for a standard
    deviation interval.

    METHOD NOTE for 8.5.4: the book uses df = 70 because 74 is not printed in its table,
    while Excel uses the true df = 74. That is a coarser approximation than the 2-dp
    critical values elsewhere in the chapter, and it moves the endpoints by about 5%."""
    if ("s2" in params) == ("s" in params):
        raise SpecError(f"{slug}: give exactly one of s2= (variance) or s= (std dev)")
    from_sd = "s" in params
    n, c = need(params, ["n", "c"], slug, "a variance interval")
    stat = params["s"] if from_sd else params["s2"]
    side = (params.get("side") or "lower").lower()
    if side not in ("lower", "upper"):
        raise SpecError(f"{slug}: side must be lower or upper, got {side!r}")
    # area to the RIGHT of the critical value we want
    tail = "(1-B3)/2" if side == "lower" else "1-(1-B3)/2"
    # 8.5.5 states s, not s^2. Square it IN the formula so the worksheet shows the
    # number the lesson gives rather than a value the reader has to derive.
    num = "(B1-1)*B2^2" if from_sd else "(B1-1)*B2"
    core = "%s/CHISQ.INV.RT(%s,B1-1)" % (num, tail)
    as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
    formula = "=SQRT(%s)" % core if as_sd else "=" + core
    what = "standard deviation" if as_sd else "variance"
    return ([("n (sample size)", n),
             ("sample std dev (s)" if from_sd else "sample variance (s^2)", stat),
             ("confidence level (c)", c)],
            formula, label or "%s endpoint, %s" % (side, what))


def build_propmoe(slug, params, label):
    """Margin of error for a PROPORTION: E = z * sqrt(p(1-p)/n).

    Excel has no dedicated function, but CONFIDENCE.NORM takes a standard deviation, and
    sqrt(p(1-p)) is exactly that for a proportion. This is the form the Function Finder
    documents: =CONFIDENCE.NORM(alpha, SQRT(p*(1-p)), n)."""
    c, p, n = need(params, ["c", "p", "n"], slug, "a proportion margin of error")
    pairs = [("confidence level (c)", c), ("sample proportion (p-hat)", p),
             ("n (sample size)", n)]
    return pairs, "=CONFIDENCE.NORM(1-B1,SQRT(B2*(1-B2)),B3)", label or "margin of error (E)"


def build_pointest(slug, params, label):
    """Point estimate for a proportion: p-hat = x / n."""
    x, n = need(params, ["x", "n"], slug, "a point estimate")
    return ([("x (successes)", x), ("n (sample size)", n)],
            "=B1/B2", label or "point estimate (p-hat)")


def build_minn(slug, params, label):
    """Minimum sample size for a proportion: n = p(1-p)(z/E)^2, ALWAYS rounded UP.

    Rounding up is not cosmetic -- a sample of 4117.6 does not exist, and rounding down
    would miss the requested margin of error. ROUNDUP is part of the answer.

    THE TABLE AND THE TECHNOLOGY GIVE DIFFERENT INTEGERS HERE, and that is expected.
    The book solves with a critical value read off a 2-dp table; Excel uses the exact one.
    Because z is squared and the result rounded UP, that small difference moves the answer
    a whole unit:

        8.4.5   table z=2.575    -> 4118  (book)      exact z=2.575829 -> 4121  (Excel)
        8.4.6a  table z=1.44     -> 383   (book)      exact z=1.439531 -> 382   (Excel)

    Note 8.4.6a goes DOWN, not up. `expected` in the spec carries the TECHNOLOGY value, per
    the house rounding rule, and the widget carries a method-disagreement note explaining
    the two routes - the same convention hawkes-qb-method-blocks uses. Do not "fix" the
    spec back to the book's number."""
    p, c, e = need(params, ["p", "c", "E"], slug, "a minimum sample size")
    pairs = [("estimated proportion (p)", p), ("confidence level (c)", c),
             ("margin of error (E)", e)]
    return (pairs,
            "=ROUNDUP(B1*(1-B1)*(NORM.S.INV(1-(1-B2)/2)/B3)^2,0)",
            label or "minimum sample size (n)")


def build_invt(slug, region, params, label):
    """Critical t-value. Chapter 8.2 states the area five different ways; Excel has only
    two functions, so the region decides which one and what to feed it.

      T.INV(p, df)      the value with area p to its LEFT
      T.INV.2T(a, df)   the POSITIVE value with total area a in the two tails

    The lesson's wording is preserved in the label - "area to the right 0.10" stays that,
    even though Excel is handed 0.90."""
    df, = need(params, ["df"], slug, "a t critical value")
    pairs = []
    if region in ("lt", "le", "left"):
        (a,) = need(params, ["area"], slug, "an area to the left")
        pairs = [("area to the left", a), ("df", df)]
        formula, auto = "=T.INV(B1,B2)", "t with area %s to the left" % a
    elif region in ("gt", "ge", "right"):
        (a,) = need(params, ["area"], slug, "an area to the right")
        pairs = [("area to the right", a), ("df", df)]
        # Excel's T.INV is left-tailed, so hand it the complement
        formula, auto = "=T.INV(1-B1,B2)", "t with area %s to the right" % a
    elif region in ("two", "twotail", "outside"):
        (a,) = need(params, ["area"], slug, "a two-tail area")
        pairs = [("area in two tails", a), ("df", df)]
        formula, auto = "=T.INV.2T(B1,B2)", "t for %s in two tails" % a
    elif region in ("between", "conf"):
        # area BETWEEN -t and t, i.e. a confidence level; the tails hold 1 - c
        (c,) = need(params, ["area"], slug, "an area between -t and t")
        pairs = [("area between -t and t", c), ("df", df)]
        formula = "=T.INV.2T(1-B1,B2)"
        auto = ("critical t for a %s confidence interval" % c if region == "conf"
                else "t with %s between -t and t" % c)
    else:
        raise SpecError(f"{slug}: region {region!r} not valid for invt "
                        f"(use left, right, two, between or conf)")
    return pairs, formula, label or auto


def build_counting(slug, family, params, label):
    """COMBIN / PERMUT / FACT, optionally as a probability via `favorable`."""
    spec = COUNTING[family]
    vals = need(params, spec["keys"], slug, family)
    pairs = list(zip(spec["labels"], vals))
    refs = ",".join("B%d" % (i + 1) for i in range(len(vals)))
    core = "%s(%s)" % (spec["fn"], refs)

    fav = params.get("favorable")
    if fav is None:
        auto = {"combination": "number of combinations",
                "permutation": "number of permutations",
                "factorial": "number of arrangements"}[family]
        return pairs, "=" + core, label or auto

    pairs.append(("favorable outcomes", fav))
    return (pairs, "=B%d/%s" % (len(pairs), core),
            label or "probability")


def build_special_permutation(slug, params, label):
    """Arrangements of a word with repeated letters: n! / (a! b! c! ...)."""
    (n,) = need(params, ["n"], slug, "a special permutation")
    raw = params.get("groups")
    if not raw:
        raise SpecError(f"{slug}: special_permutation needs groups=1,4,2,2 "
                        f"(the size of each repeated group)")
    groups = [g.strip() for g in raw.replace("|", ",").split(",") if g.strip()]
    try:
        if sum(int(g) for g in groups) != int(float(n)):
            raise SpecError(f"{slug}: groups {groups} sum to "
                            f"{sum(int(g) for g in groups)}, not n={n}")
    except ValueError:
        raise SpecError(f"{slug}: groups must be whole numbers, got {groups}")
    # The group sizes are the word's own structure rather than separate inputs, and a word
    # like TENNESSEE has four of them - more than the four cells the parameter form holds.
    # Writing them literally into the formula keeps any number of groups working, and the
    # screenshot then shows the whole calculation instead of hiding it behind cell refs.
    denom = "*".join("FACT(%s)" % g for g in groups)
    pairs = [("n (total items)", n)]
    return pairs, "=FACT(B1)/(%s)" % denom, label or "number of arrangements"


# Arguments are separated by `|`, NOT by a comma: the spec is a CSV, and a comma
# inside params silently splits the row into the wrong columns. Pipes are already
# the house separator for multi-valued params (see special_permutation's groups=).
# A comma is still accepted for anything hand-written outside a CSV.
_CT_TERM = re.compile(r"^(comb|perm|fact)\s*:\s*([\d\s,|]+)$", re.I)
_CT_XL = {"comb": "COMBIN", "perm": "PERMUT", "fact": "FACT"}
_CT_ARGS = {"comb": 2, "perm": 2, "fact": 1}


def _counting_terms(raw, slug, what):
    """Parse `comb:12,10+comb:12,11` into ('+', [('comb',(12,10)), ...]).

    A term is comb:n,r | perm:n,r | fact:n | a bare whole number. Terms are joined
    by `+` OR by `*`, never both in one list -- mixing them would make the
    precedence a silent judgement call, and section 4.6 never needs it.
    """
    raw = (raw or "").strip()
    if not raw:
        raise SpecError(f"{slug}: {what} is empty")
    if "+" in raw and "*" in raw:
        raise SpecError(f"{slug}: {what}={raw!r} mixes + and *. Split the example into "
                        f"steps, or state one operator -- this refuses to guess the "
                        f"precedence.")
    op = "+" if "+" in raw else "*"
    out = []
    for p in [x.strip() for x in raw.replace("*", "+").split("+") if x.strip()]:
        m = _CT_TERM.match(p)
        if not m:
            if re.match(r"^\d+$", p):
                out.append(("lit", (int(p),)))
                continue
            raise SpecError(f"{slug}: {what} term {p!r} is not comb:n|r / perm:n|r / "
                            f"fact:n / a whole number")
        kind = m.group(1).lower()
        args = tuple(int(x) for x in m.group(2).replace("|", ",").split(",")
                     if x.strip())
        if len(args) != _CT_ARGS[kind]:
            raise SpecError(f"{slug}: {what} term {p!r} takes {_CT_ARGS[kind]} "
                            f"argument(s), got {len(args)}")
        if kind in ("comb", "perm") and args[1] > args[0]:
            raise SpecError(f"{slug}: {what} term {p!r} has r > n")
        out.append((kind, args))
    return op, out


def _ct_formula(op, terms):
    bits = []
    for kind, args in terms:
        bits.append(str(args[0]) if kind == "lit"
                    else "%s(%s)" % (_CT_XL[kind], ",".join(str(a) for a in args)))
    return op.join(bits)


def _ct_value(op, terms):
    vals = []
    for kind, args in terms:
        vals.append(float(args[0]) if kind == "lit" else
                    float(math.comb(*args)) if kind == "comb" else
                    float(math.perm(*args)) if kind == "perm" else
                    float(math.factorial(args[0])))
    if op == "+":
        return sum(vals)
    out = 1.0
    for v in vals:
        out *= v
    return out


def build_counting_expr(slug, params, label):
    r"""SECTION 4.6: a SUM or PRODUCT of counting numbers, optionally as a ratio.

    NOT `build_counting`. That name was already taken by the 4.5 single-COMBIN/PERMUT
    builder above, and defining this one lower in the file silently shadowed it -- so
    every 4.5 row started calling this with four arguments and died. The chapter-level
    regression missed it because ch05-ch09 have no counting rows at all.

    Section 4.5 asks for one combination or one permutation, which `combination`
    and `permutation` already cover. Section 4.6 combines them, and every example
    is one of these shapes:

        4.6.1a  num=comb:12|10+comb:12|11+comb:12|12        "at least 10 of 12"
        4.6.1b  num=comb:12|11  den=comb:12|10+comb:12|11+comb:12|12
        4.6.2a  num=perm:36|3+perm:36|4+perm:36|5           "3 to 5 characters"
        4.6.3   num=comb:9|3*comb:5|2*comb:4|2              FCP over combinations
        4.6.4c  num=comb:8|2*comb:9|2*comb:7|2  den=comb:24|6

    So ONE family with `num` and an optional `den` covers the section, rather than
    a counting_sum, a counting_product and a counting_ratio that would each need
    their own verifier.

    NO INPUT CELLS. Three terms of two arguments is six numbers, past the four the
    parameter form holds -- the same wall build_special_permutation hit -- so the
    terms are written into the formula, where the reader wants to see them anyway.
    """
    op_n, num = _counting_terms(params.get("num"), slug, "num")
    fn = _ct_formula(op_n, num)
    raw_den = params.get("den")
    if raw_den:
        op_d, den = _counting_terms(raw_den, slug, "den")
        fd = _ct_formula(op_d, den)
        # Parenthesise whenever the part is compound: a bare a*b*c/d+e would bind
        # wrong, and a sum in the denominator always must be wrapped.
        if len(num) > 1:
            fn = "(%s)" % fn
        if len(den) > 1:
            fd = "(%s)" % fd
        return [], "=%s/%s" % (fn, fd), label or "probability"
    return [], "=" + fn, label or "number of ways"


def build_multinomial(slug, params, label):
    r"""Excel's native function for a SPECIAL PERMUTATION: n! / (a! b! c! ...).

    MULTINOMIAL "returns the ratio of the factorial of a sum of values to the
    product of factorials" (Microsoft), which is exactly the special-permutation
    formula -- so =MULTINOMIAL(1,4,2,2) is 9!/(1!4!2!2!) = 3780.

        n=9;groups=1|4|2|2   ->  =MULTINOMIAL(1,4,2,2)

    THE ARGUMENTS ARE THE GROUP SIZES, NOT n. Excel infers n as their sum. That is
    precisely why this is the SECOND method and build_special_permutation stays the
    first: the FACT chain keeps n and the whole 9!/(...) structure on screen, and
    this shows the one-function route. The two are captured as <slug>.png and
    <slug>_m2.png and the widget offers them as a toggle.

    NO INPUT ROWS AT ALL. The first cut wrote `n (total items)` into B1, but the
    formula never references it -- a dangling input that implies n is fed to the
    function when Excel is really deriving it. The worksheet therefore carries only
    the answer row, and the panel's STEPS say that n is accounted for automatically.

    The group sizes go straight into the formula rather than into B-cells, for the
    same reason build_special_permutation does it: a word like TENNESSEE has four
    groups, more than the four cells the parameter form holds.
    """
    (n,) = need(params, ["n"], slug, "a multinomial")
    raw = params.get("groups")
    if not raw:
        raise SpecError(f"{slug}: multinomial needs groups=1|4|2|2 "
                        f"(the size of each repeated group)")
    groups = [g.strip() for g in raw.replace("|", ",").split(",") if g.strip()]
    try:
        total = sum(int(g) for g in groups)
    except ValueError:
        raise SpecError(f"{slug}: groups must be whole numbers, got {groups}")
    if total != int(float(n)):
        raise SpecError(f"{slug}: groups {groups} sum to {total}, not n={n}. "
                        f"MULTINOMIAL infers n from the sum, so a mismatch would "
                        f"silently compute a different example.")
    return ([], "=MULTINOMIAL(%s)" % ",".join(groups),
            label or "number of arrangements")


def build_factorial_expr(slug, params, label):
    r"""A FACTORIAL EXPRESSION, written the way the book writes it: n! over a
    product of factorials.

    WHY THIS IS NOT build_counting. Example 4.5.4 is titled "Calculating Factorial
    Expressions" and it sits BEFORE permutations and combinations are defined in the
    lesson. Routing 65!/63! through `permutation` photographs it as PERMUT(65,2) --
    a function the student has not been taught yet, and one that deletes the very
    factorial they were asked to evaluate. Same for 6!/(2!(6-2)!) as COMBIN(6,2).
    So this family exists to keep the book's expression on screen.

        n=7                    ->  =FACT(B1)
        n=4;over=0             ->  =FACT(B1)/FACT(B2)
        n=65;over=63           ->  =FACT(B1)/FACT(B2)
        n=5;r=3;over=n-r       ->  =FACT(B1)/FACT(B1-B2)
        n=6;r=2;over=r|n-r     ->  =FACT(B1)/(FACT(B2)*FACT(B1-B2))

    The `n-r` token keeps the SUBTRACTION LIVE in the formula rather than
    precomputing it, so the formula bar shows the (5-3)! structure the book wrote
    instead of a bare FACT(2). Likewise over=0 keeps 0! visible, because "0! = 1"
    is the point part b is making.
    """
    (n,) = need(params, ["n"], slug, "a factorial expression")
    pairs = [("n", n)]
    r = params.get("r")
    if r is not None:
        pairs.append(("r", r))

    raw = (params.get("over") or "").strip()
    if not raw:
        return pairs, "=FACT(B1)", label or "number of arrangements"

    refs = []
    for t in raw.replace("|", ",").split(","):
        t = t.strip()
        if not t:
            continue
        low = t.lower().replace(" ", "")
        if low in ("r", "n-r") and r is None:
            raise SpecError(f"{slug}: over={raw!r} uses {low!r}, but no r= was given")
        if low == "r":
            refs.append("B2")
        elif low == "n-r":
            refs.append("B1-B2")
        else:
            try:
                int(float(t))
            except ValueError:
                raise SpecError(f"{slug}: over term {t!r} is not a whole number, "
                                f"'r' or 'n-r'")
            pairs.append(("m", t))
            refs.append("B%d" % len(pairs))

    denom = "*".join("FACT(%s)" % x for x in refs)
    if len(refs) > 1:
        denom = "(%s)" % denom
    return pairs, "=FACT(B1)/%s" % denom, label or "value of the expression"


# ------------------------------------------------------- chapter 9: two samples
#
# Every two-sample family below lays the worksheet out the SAME way:
#
#     B1 = sample 1 statistic     B2 = n1
#     B3 = sample 2 statistic     B4 = n2
#
# That uses all four input cells, so the CONFIDENCE LEVEL is written literally into
# the formula rather than into a fifth cell -- the same trade build_special_permutation
# makes for its group factorials. The level is therefore visible in the formula bar,
# which is where a reader looks for it anyway.


def _two_sample(slug, params, keys, what):
    """Pull (stat1, n1, stat2, n2) and validate the confidence level."""
    c, s1, n1, s2, n2 = need(params, ["c"] + keys, slug, what)
    try:
        cv = float(c)
    except ValueError:
        raise SpecError(f"{slug}: confidence level c={c!r} is not a number")
    if not 0.0 < cv < 1.0:
        raise SpecError(f"{slug}: confidence level c={c} must be between 0 and 1")
    return c, s1, n1, s2, n2


def build_diff2(slug, params, label):
    """Point estimate for the DIFFERENCE between two population parameters.

    9.1.1a (means) and the p-hat1 - p-hat2 step of 9.4.2 / 9.4.3 are the same
    subtraction; `of=` only changes what the worksheet calls the two inputs."""
    a, b = need(params, ["a", "b"], slug, "a two-sample point estimate")
    of = (params.get("of") or "mean").lower()
    NAMES = {"mean": ("sample 1 mean (x-bar1)", "sample 2 mean (x-bar2)",
                      "point estimate (x-bar1 - x-bar2)"),
             "proportion": ("sample 1 proportion (p-hat1)", "sample 2 proportion (p-hat2)",
                            "point estimate (p-hat1 - p-hat2)"),
             "paired": ("mean of y values", "mean of x values",
                        "point estimate (d-bar)")}
    if of not in NAMES:
        raise SpecError(f"{slug}: of={of!r} must be mean, proportion or paired")
    l1, l2, res = NAMES[of]
    return [(l1, a), (l2, b)], "=B1-B2", label or res


def build_ratio2(slug, params, label):
    """Point estimate for the RATIO of two population variances or standard deviations
    (9.5.1a, and step 1 of 9.5.2 / 9.5.3). Sample 1 is the one with the LARGER
    statistic, which is the book's convention -- it keeps the ratio at or above 1."""
    a, b = need(params, ["a", "b"], slug, "a two-sample ratio")
    of = (params.get("of") or "variance").lower()
    NAMES = {"variance": ("sample 1 variance (s1^2)", "sample 2 variance (s2^2)",
                          "point estimate (s1^2 / s2^2)"),
             "sd": ("sample 1 std dev (s1)", "sample 2 std dev (s2)",
                    "point estimate (s1 / s2)")}
    if of not in NAMES:
        raise SpecError(f"{slug}: of={of!r} must be variance or sd")
    l1, l2, res = NAMES[of]
    return [(l1, a), (l2, b)], "=B1/B2", label or res


def build_moe2z(slug, params, label):
    """Margin of error, difference between two means, BOTH sigmas known (9.1).

        E = z_(alpha/2) * sqrt( sigma1^2/n1 + sigma2^2/n2 )

    THE BOOK AND EXCEL DISAGREE SLIGHTLY HERE, by design. Table 9.1.1 prints the
    critical z to two or three decimals (1.44 at 85%, 2.575 at 99%); Excel computes
    it exactly. The gap is well inside the generator's 0.5% band and becomes the
    widget's method-disagreement note -- do not 'fix' the spec back to the table."""
    c, sg1, n1, sg2, n2 = _two_sample(
        slug, params, ["sigma1", "n1", "sigma2", "n2"],
        "a two-sample margin of error (sigma known)")
    pairs = [("pop. 1 std dev (sigma1)", sg1), ("n1 (sample 1 size)", n1),
             ("pop. 2 std dev (sigma2)", sg2), ("n2 (sample 2 size)", n2)]
    formula = "=NORM.S.INV(1-(1-%s)/2)*SQRT(B1^2/B2+B3^2/B4)" % c
    return pairs, formula, label or "margin of error (E)"


def build_moe2t(slug, params, label):
    """Margin of error, difference between two means, sigma UNKNOWN (9.2).

    `pooled=yes` when the lesson assumes equal variances, otherwise unpooled.
    The two differ in the degrees of freedom as well as the radical:

        unpooled  df = min(n1-1, n2-1)      E = t*sqrt(s1^2/n1 + s2^2/n2)
        pooled    df = n1+n2-2              E = t*sqrt(Sp^2*(1/n1 + 1/n2))

    The unpooled df is the BOOK's conservative rule, not Welch's. A TI-84 uses
    Welch and so returns a narrower interval -- 9.2.2 says so explicitly, quoting
    (-12.1, -1.9) against the by-hand (-12.5, -1.5). This generator follows the
    book, because the worksheet is meant to reproduce the printed solution."""
    c, s1, n1, s2, n2 = _two_sample(
        slug, params, ["s1", "n1", "s2", "n2"],
        "a two-sample margin of error (sigma unknown)")
    pooled = (params.get("pooled") or "no").lower() in ("yes", "true", "1")
    pairs = [("sample 1 std dev (s1)", s1), ("n1 (sample 1 size)", n1),
             ("sample 2 std dev (s2)", s2), ("n2 (sample 2 size)", n2)]
    # STAGED, because the book stages it: "Because this is such a large formula, we
    # will calculate it in stages", then shows E = 2.750(1.995244)(0.365148). As ONE
    # expression the pooled case is 82 characters -- wider than the formula bar shows
    # and far longer than a student would type. Split, the longest piece is 42.
    # (Excel's Data Analysis ToolPak is no help here: it runs hypothesis TESTS, has no
    # two-sample confidence-interval tool, and needs raw data columns, while 9.2.2 and
    # 9.2.3 give only summary statistics.)
    crit = "=T.INV.2T(1-%s," % c
    if pooled:
        steps = [("critical t (two tails)", crit + "B2+B4-2)"),
                 ("pooled std dev (Sp)", "=SQRT(((B2-1)*B1^2+(B4-1)*B3^2)/(B2+B4-2))")]
        formula = "=B5*B6*SQRT(1/B2+1/B4)"
        what = "margin of error (E), pooled"
    else:
        steps = [("critical t (two tails)", crit + "MIN(B2-1,B4-1))")]
        formula = "=B5*SQRT(B1^2/B2+B3^2/B4)"
        what = "margin of error (E), unpooled"
    return pairs, formula, label or what, steps


def build_moe2prop(slug, params, label):
    """Margin of error, difference between two proportions (9.4).

        E = z_(alpha/2) * sqrt( p1(1-p1)/n1 + p2(1-p2)/n2 )

    The lesson computes each p-hat first (that is a `pointest` row of its own), so
    this takes the proportions rather than the success counts -- the worksheet then
    shows the same numbers the printed solution shows."""
    c, p1, n1, p2, n2 = _two_sample(
        slug, params, ["p1", "n1", "p2", "n2"],
        "a two-proportion margin of error")
    pairs = [("sample 1 proportion (p-hat1)", p1), ("n1 (sample 1 size)", n1),
             ("sample 2 proportion (p-hat2)", p2), ("n2 (sample 2 size)", n2)]
    formula = "=NORM.S.INV(1-(1-%s)/2)*SQRT(B1*(1-B1)/B2+B3*(1-B3)/B4)" % c
    return pairs, formula, label or "margin of error (E)"


def build_fcrit(slug, params, label):
    """Critical F value, stated the way the F table is printed and the way the text
    writes F_(alpha/2) and F_(1-alpha/2): by the area to its RIGHT (9.5.1b).

    So the LEFT critical value is area=0.975, not 0.025 -- state it as the lesson
    states it and F.INV.RT does the rest."""
    a, df1, df2 = need(params, ["area", "df1", "df2"], slug, "an F critical value")
    return ([("area to the right", a), ("df1 (numerator)", df1),
             ("df2 (denominator)", df2)],
            "=F.INV.RT(B1,B2,B3)", label or "F critical value")


def build_varratio(slug, params, label):
    """One endpoint of a confidence interval for the RATIO of two population
    variances (or standard deviations) -- 9.5.2 and 9.5.3.

        lower = (s1^2/s2^2) / F_(alpha/2)     upper = (s1^2/s2^2) / F_(1-alpha/2)

    The F distribution is not symmetric, so as with `varci` this is ONE SPEC ROW PER
    ENDPOINT (ex_9_5_2a lower, ex_9_5_2b upper) rather than one row for the interval.

    Give either var1=/var2= (variances) or sd1=/sd2= (standard deviations); `sd=yes`
    makes it a standard-deviation interval, wrapping the whole thing in SQRT.
    Sample 1 must be the one with the LARGER statistic, per the text."""
    by_var = "var1" in params or "var2" in params
    by_sd = "sd1" in params or "sd2" in params
    if by_var == by_sd:
        raise SpecError(f"{slug}: give either var1=/var2= or sd1=/sd2=, not both")
    keys = ["var1", "n1", "var2", "n2"] if by_var else ["sd1", "n1", "sd2", "n2"]
    c, st1, n1, st2, n2 = _two_sample(slug, params, keys, "a variance-ratio interval")

    side = (params.get("side") or "lower").lower()
    if side not in ("lower", "upper"):
        raise SpecError(f"{slug}: side must be lower or upper, got {side!r}")
    # area to the RIGHT of the critical value this endpoint needs
    tail = "(1-%s)/2" % c if side == "lower" else "1-(1-%s)/2" % c
    core = ("B1/B3" if by_var else "B1^2/B3^2") + "/F.INV.RT(%s,B2-1,B4-1)" % tail

    as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
    formula = "=SQRT(%s)" % core if as_sd else "=" + core
    what = "standard deviations" if as_sd else "variances"
    lab1 = "sample 1 variance (s1^2)" if by_var else "sample 1 std dev (s1)"
    lab2 = "sample 2 variance (s2^2)" if by_var else "sample 2 std dev (s2)"
    return ([(lab1, st1), ("n1 (sample 1 size)", n1),
             (lab2, st2), ("n2 (sample 2 size)", n2)],
            formula, label or "%s endpoint, ratio of %s" % (side, what))


BUILDERS = ({"normal", "norminv", "special_permutation", "factorial_expr", "multinomial", "counting", "invt", "moe", "propmoe", "pointest", "minn", "chisqcrit", "varci", "meanci", "minnmean",
             "diff2", "ratio2", "moe2z", "moe2t", "moe2prop",
             "fcrit", "varratio"}
            | set(DISCRETE) | set(COUNTING))


def _unpack(built):
    """Builders return (pairs, formula, result) or, when the example is staged,
    (pairs, formula, result, steps). Normalise so build_row sees one shape."""
    return built if len(built) == 4 else (built[0], built[1], built[2], [])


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
        raise SpecError(f"{slug}: unknown region {region!r} "
                        f"(one of {', '.join(REGIONS)})")

    if function == "normal":
        pairs, formula, result, steps = _unpack(build_normal(slug, region, profile, params, label))
    elif function == "norminv":
        pairs, formula, result, steps = _unpack(build_norminv(slug, region, params, label))
    elif function == "diff2":
        pairs, formula, result, steps = _unpack(build_diff2(slug, params, label))
    elif function == "ratio2":
        pairs, formula, result, steps = _unpack(build_ratio2(slug, params, label))
    elif function == "moe2z":
        pairs, formula, result, steps = _unpack(build_moe2z(slug, params, label))
    elif function == "moe2t":
        pairs, formula, result, steps = _unpack(build_moe2t(slug, params, label))
    elif function == "moe2prop":
        pairs, formula, result, steps = _unpack(build_moe2prop(slug, params, label))
    elif function == "fcrit":
        pairs, formula, result, steps = _unpack(build_fcrit(slug, params, label))
    elif function == "varratio":
        pairs, formula, result, steps = _unpack(build_varratio(slug, params, label))
    elif function == "meanci":
        pairs, formula, result, steps = _unpack(build_meanci(slug, params, label))
    elif function == "minnmean":
        pairs, formula, result, steps = _unpack(build_minn_mean(slug, params, label))
    elif function == "chisqcrit":
        pairs, formula, result, steps = _unpack(build_chisqcrit(slug, params, label))
    elif function == "varci":
        pairs, formula, result, steps = _unpack(build_varci(slug, params, label))
    elif function == "propmoe":
        pairs, formula, result, steps = _unpack(build_propmoe(slug, params, label))
    elif function == "pointest":
        pairs, formula, result, steps = _unpack(build_pointest(slug, params, label))
    elif function == "minn":
        pairs, formula, result, steps = _unpack(build_minn(slug, params, label))
    elif function == "moe":
        pairs, formula, result, steps = _unpack(build_moe(slug, params, label))
    elif function == "invt":
        pairs, formula, result, steps = _unpack(build_invt(slug, region, params, label))
    elif function in COUNTING:
        pairs, formula, result, steps = _unpack(build_counting(slug, function, params, label))
    elif function == "special_permutation":
        pairs, formula, result, steps = _unpack(build_special_permutation(slug, params, label))
    elif function == "factorial_expr":
        pairs, formula, result, steps = _unpack(build_factorial_expr(slug, params, label))
    elif function == "multinomial":
        pairs, formula, result, steps = _unpack(build_multinomial(slug, params, label))
    elif function == "counting":
        pairs, formula, result, steps = _unpack(build_counting_expr(slug, params, label))
    else:
        pairs, formula, result, steps = _unpack(build_discrete(slug, function, region, params, label))

    if len(pairs) > 4:
        raise SpecError(f"{slug}: {len(pairs)} inputs, but Excel's parameter form holds 4")
    if len(steps) > 2:
        raise SpecError(f"{slug}: {len(steps)} staged steps, but only 2 fit "
                        f"(the inputs already use B1-B4, leaving B5 and B6)")

    # Optional per-example input-label overrides, positionally.
    overrides = [s.strip() for s in (spec.get("labels") or "").split(";")]
    if len(overrides) > len(pairs) and any(o for o in overrides[len(pairs):]):
        raise SpecError(f"{slug}: {len(overrides)} label overrides but only "
                        f"{len(pairs)} inputs")
    pairs = [(overrides[i] or lab, val) if i < len(overrides) else (lab, val)
             for i, (lab, val) in enumerate(pairs)]

    row = [slug] + pack(pairs) + [result, formula]
    # Staged rows carry up to two intermediates, written ABOVE the answer as B5/B6.
    # Trailing columns, so a spec with no staging produces the exact 11-column row
    # chapters 3-8 have always produced.
    for k in range(2):
        row += list(steps[k]) if k < len(steps) else ["", ""]
    return row


def read_spec(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("slug") or "").strip()]
    if not rows:
        raise SpecError(f"{path}: no rows")
    return rows


# ------------------------------------------------------------- verification
#
# The 6.2.10b guard, automated. For every row we compute the probability TWO
# independent ways and require they agree:
#
#   A. from the region as the LESSON states it -- P(X >= 4) summed directly
#   B. by evaluating the Excel formula this script generated
#
# A region error (bare CDF for a right tail) or a botched discrete boundary
# makes these disagree. Neither depends on an answer key, so this works for a
# function nobody has ever captured.

# The distribution maths lives in statfns.py so that every adapter -- Excel, R,
# Minitab, Rguroo, SPSS, Desmos -- verifies against ONE implementation.
from statfns import (_phi, _phi_inv, _t_cdf, _t_inv, _chisq_cdf,   # noqa: E402
                     _chisq_inv_rt, _f_cdf, _f_inv_rt, _pmf)


def _direct(function, region, params):
    """Probability implied by the region AS THE LESSON WRITES IT."""
    f = lambda key: float(params[key])
    if function == "diff2":
        return float(params["a"]) - float(params["b"])
    if function == "ratio2":
        return float(params["a"]) / float(params["b"])
    if function == "moe2z":
        c = float(params["c"])
        s1, n1 = float(params["sigma1"]), float(params["n1"])
        s2, n2 = float(params["sigma2"]), float(params["n2"])
        return _phi_inv(1 - (1 - c) / 2.0) * math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
    if function == "moe2t":
        c = float(params["c"])
        s1, n1 = float(params["s1"]), float(params["n1"])
        s2, n2 = float(params["s2"]), float(params["n2"])
        if (params.get("pooled") or "no").lower() in ("yes", "true", "1"):
            df = n1 + n2 - 2
            sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df
            rad = math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
        else:
            df = min(n1 - 1, n2 - 1)
            rad = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
        return _t_inv(1 - (1 - c) / 2.0, df) * rad
    if function == "moe2prop":
        c = float(params["c"])
        p1, n1 = float(params["p1"]), float(params["n1"])
        p2, n2 = float(params["p2"]), float(params["n2"])
        return _phi_inv(1 - (1 - c) / 2.0) * math.sqrt(
            p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    if function == "fcrit":
        return _f_inv_rt(float(params["area"]), float(params["df1"]),
                         float(params["df2"]))
    if function == "varratio":
        c, n1, n2 = float(params["c"]), float(params["n1"]), float(params["n2"])
        if "var1" in params:
            ratio = float(params["var1"]) / float(params["var2"])
        else:
            ratio = float(params["sd1"]) ** 2 / float(params["sd2"]) ** 2
        side = (params.get("side") or "lower").lower()
        area = (1 - c) / 2.0 if side == "lower" else 1 - (1 - c) / 2.0
        v = ratio / _f_inv_rt(area, n1 - 1, n2 - 1)
        return math.sqrt(v) if (params.get("sd") or "").lower() in ("yes", "true", "1") else v
    if function == "meanci":
        xb = float(params["xbar"]); side = (params.get("side") or "lower").lower()
        sign = -1.0 if side == "lower" else 1.0
        if "E" in params:
            return xb + sign * float(params["E"])
        c, n = float(params["c"]), float(params["n"])
        if "sigma" in params:
            e = _phi_inv(1 - (1 - c) / 2.0) * float(params["sigma"]) / math.sqrt(n)
        else:
            e = _t_inv(1 - (1 - c) / 2.0, n - 1) * float(params["s"]) / math.sqrt(n)
        return xb + sign * e
    if function == "minnmean":
        sg, c, e = float(params["sigma"]), float(params["c"]), float(params["E"])
        return float(math.ceil((_phi_inv(1 - (1 - c) / 2.0) * sg / e) ** 2))
    if function == "chisqcrit":
        return _chisq_inv_rt(float(params["area"]), float(params["df"]))
    if function == "varci":
        n, c = float(params["n"]), float(params["c"])
        s2 = float(params["s"]) ** 2 if "s" in params else float(params["s2"])
        side = (params.get("side") or "lower").lower()
        area = (1 - c) / 2.0 if side == "lower" else 1 - (1 - c) / 2.0
        v = (n - 1) * s2 / _chisq_inv_rt(area, n - 1)
        return math.sqrt(v) if (params.get("sd") or "").lower() in ("yes","true","1") else v
    if function == "propmoe":
        c, ph, n = float(params["c"]), float(params["p"]), float(params["n"])
        return _phi_inv(1 - (1 - c) / 2.0) * math.sqrt(ph * (1 - ph) / n)
    if function == "pointest":
        return float(params["x"]) / float(params["n"])
    if function == "minn":
        ph, c, e = float(params["p"]), float(params["c"]), float(params["E"])
        z = _phi_inv(1 - (1 - c) / 2.0)
        return float(math.ceil(ph * (1 - ph) * (z / e) ** 2))
    if function == "moe":
        c, n = float(params["c"]), float(params["n"])
        if "sigma" in params:                     # z critical value
            return _phi_inv(1 - (1 - c) / 2.0) * float(params["sigma"]) / math.sqrt(n)
        return _t_inv(1 - (1 - c) / 2.0, n - 1) * float(params["s"]) / math.sqrt(n)
    if function == "invt":
        df, a = f("df"), f("area")
        if region in ("lt", "le", "left"):      return _t_inv(a, df)
        if region in ("gt", "ge", "right"):     return _t_inv(1 - a, df)
        if region in ("two", "twotail", "outside"):
            return _t_inv(1 - a / 2.0, df)
        return _t_inv(1 - (1 - a) / 2.0, df)    # between / conf
    if function in COUNTING:
        n = int(f("n"))
        count = (math.comb(n, int(f("r"))) if function == "combination" else
                 math.perm(n, int(f("r"))) if function == "permutation" else
                 math.factorial(n))
        return float(params["favorable"]) / count if "favorable" in params else float(count)
    if function == "counting":
        op_n, num = _counting_terms(params.get("num"), "spec", "num")
        v = _ct_value(op_n, num)
        if params.get("den"):
            op_d, den = _counting_terms(params["den"], "spec", "den")
            v /= _ct_value(op_d, den)
        return v
    if function == "factorial_expr":
        n = int(f("n"))
        d = 1
        for t in (params.get("over") or "").replace("|", ",").split(","):
            t = t.strip().lower().replace(" ", "")
            if not t:
                continue
            d *= math.factorial(int(f("r")) if t == "r" else
                                n - int(f("r")) if t == "n-r" else
                                int(float(t)))
        return float(math.factorial(n)) / d
    if function in ("special_permutation", "multinomial"):
        groups = [int(g) for g in params["groups"].replace("|", ",").split(",") if g.strip()]
        d = 1
        for g in groups:
            d *= math.factorial(g)
        return math.factorial(int(f("n"))) / d
    if function == "normal":
        std = "mean" not in params
        m = 0.0 if std else f("mean")
        s = 1.0 if std else f("sd")
        if region in ("between", "outside"):
            a = (f("lo") - m) / s
            b = (f("hi") - m) / s
            inner = _phi(b) - _phi(a)
            return inner if region == "between" else 1 - inner
        z = (f("x") - m) / s
        return 1 - _phi(z) if region in ("gt", "ge") else _phi(z)
    if function == "norminv":
        std = "mean" not in params
        m = 0.0 if std else f("mean")
        s = 1.0 if std else f("sd")
        return m + s * _phi_inv(f("area"))
    # Discrete. Upper tails are computed as complements of a LOW cumulative sum,
    # never by summing to a large cap -- Poisson with a big cap overflows.
    if function == "binomial":
        args = (f("n"), f("p"))
    elif function == "poisson":
        args = (f("mean"),)
    else:
        args = (f("n"), f("k"), f("N"))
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
    return 1 - cdf(x)          # gt


_XLFN = {"F.INV.RT": "_x_fir", "NORM.S.DIST": "_x_nsd", "NORM.DIST": "_x_nd", "NORM.S.INV": "_x_nsi",
         "NORM.INV": "_x_ni", "BINOM.DIST": "_x_bd", "POISSON.DIST": "_x_pd",
         "HYPGEOM.DIST": "_x_hd", "COMBIN": "_x_cb", "PERMUT": "_x_pm",
         "T.INV.2T": "_x_t2", "T.INV": "_x_ti",
         "CONFIDENCE.NORM": "_x_cn", "CONFIDENCE.T": "_x_ct",
         "CHISQ.INV.RT": "_x_ci",
         "MULTINOMIAL": "_x_mn",
         "FACT": "_x_ft"}


def _from_formula(formula, vals):
    """Evaluate the generated Excel formula with Excel's own semantics."""
    env = {
        "_x_nsd": lambda z, c: _phi(z),
        "_x_nd": lambda x, m, s, c: _phi((x - m) / s),
        "_x_nsi": lambda p: _phi_inv(p),
        "_x_ni": lambda p, m, s: m + s * _phi_inv(p),
        "_x_bd": lambda x, n, p, c: (sum(_pmf("binomial", k, (n, p))
                                         for k in range(int(x) + 1)) if c
                                     else _pmf("binomial", int(x), (n, p))),
        "_x_pd": lambda x, mu, c: (sum(_pmf("poisson", k, (mu,))
                                       for k in range(int(x) + 1)) if c
                                   else _pmf("poisson", int(x), (mu,))),
        "_x_hd": lambda x, n, k, N, c: (sum(_pmf("hypergeometric", i, (n, k, N))
                                            for i in range(int(x) + 1)) if c
                                        else _pmf("hypergeometric", int(x), (n, k, N))),
        "_x_cb": lambda n, r: float(math.comb(int(n), int(r))),
        "_x_pm": lambda n, r: float(math.perm(int(n), int(r))),
        "_x_ft": lambda n: float(math.factorial(int(n))),
        # MULTINOMIAL infers n from the SUM of its arguments: (a+b+c)!/(a!b!c!).
        "_x_mn": lambda *g: (float(math.factorial(int(sum(g))))
                             / math.prod(math.factorial(int(x)) for x in g)),
        "_x_ti": lambda p, df: _t_inv(p, df),
        "_x_t2": lambda a, df: _t_inv(1 - a / 2.0, df),
        "_x_cn": lambda a, sd, n: _phi_inv(1 - a / 2.0) * sd / math.sqrt(n),
        "_x_ct": lambda a, sd, n: _t_inv(1 - a / 2.0, n - 1) * sd / math.sqrt(n),
        "_x_fir": _f_inv_rt,
        "MIN": min, "MAX": max,
        "SQRT": math.sqrt,
        "ROUNDUP": lambda v, d: float(math.ceil(v)) if d == 0 else v,
        "_x_ci": _chisq_inv_rt,
        "True": True, "False": False,
    }
    e = formula.lstrip("=")
    for name, fn in _XLFN.items():
        e = e.replace(name, fn)
    # Excel raises with ^, Python with **. Do this AFTER the function names are swapped
    # so a caret inside a name could never be touched.
    e = e.replace("^", "**")
    # High index first so B1 can never be matched inside B5 -- \b already guards it,
    # but the ordering is the cheap belt to that braces.
    for i in range(len(vals), 0, -1):
        e = re.sub(rf"\bB{i}\b", vals[i - 1], e)
    e = e.replace("TRUE", "True").replace("FALSE", "False")
    return eval(e, {"__builtins__": {}}, env)


def verify(specs, rows):
    """Returns (problems, notes)."""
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
        vals = [row[2], row[4], row[6], row[8]]
        vals = [v for v in vals if v != ""]
        try:
            a = _direct(function, region, params)
            # A staged row's intermediates occupy B5 and B6, so evaluate them in order
            # and append each result before the final formula is checked. The final
            # answer is then verified through exactly the cells Excel will compute.
            for col in (12, 14):
                frm = row[col] if col < len(row) else ""
                if frm:
                    vals = vals + [repr(_from_formula(frm, vals))]
            b = _from_formula(row[10], vals)
        except Exception as exc:                       # noqa: BLE001
            problems.append(f"{slug}: could not verify ({exc})")
            continue
        if abs(a - b) > max(abs(a) * 1e-9, 1e-12):
            problems.append(
                f"{slug}: REGION MISMATCH -- '{row[9]}' means {a:.10g} but the "
                f"generated formula computes {b:.10g}")
            continue
        exp = (s.get("expected") or "").strip()
        if exp:
            try:
                want = float(exp)
            except ValueError:
                notes.append(f"{slug}: expected {exp!r} is not a number")
                continue
            # Loose by default: the spec's expected is usually the lesson's rounded
            # answer. But an INTEGER answer must match exactly -- a 0.5% band on 4121
            # is +/-20, which silently hid the 4118-vs-4121 disagreement between the
            # book's table z and Excel's exact z in 8.4.5.
            # A counting function is only an INTEGER answer while it is a count.
            # With favorable= it is 1/count -- a probability, and 4.4.5's is 2.76e-06,
            # which no exact-match rule can survive.
            # `counting` is a count only while it is not a ratio: a den= makes it a
            # probability (4.6.1b is 12/79), which no exact-match rule survives.
            integral = (function in ("minn", "minnmean", "factorial_expr",
                                     "special_permutation", "multinomial")
                        or (function == "counting" and "den" not in params)
                        or (function in COUNTING and "favorable" not in params))
            tol = 0.0 if integral else max(abs(a) * 5e-3, 5e-4)
            if abs(a - want) > tol:
                notes.append(f"{slug}: expected {exp} but the region computes "
                             f"{a:.7f} -- check the answer or the parameters")
    return problems, notes


BAT = """@echo off
REM ============================================================================
REM  Capture REAL Excel screenshots for Chapter {nn}. Double-click me.
REM  Requires Windows + desktop Excel. Generated by make_excel_csv.py.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/3] Installing tools (first time only)...
python -m pip install --quiet pywin32 pillow

echo.
echo [2/3] Excel opens and captures every Chapter {nn} example. Just watch.
echo.
python excel_func_shots.py {csv}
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


def print_functions():
    print(__doc__.split("SPEC FORMAT")[0].rstrip())
    print()
    print("FUNCTIONS AND THEIR params KEYS")
    print("-" * 74)
    print("  normal          one bound : x, mean, sd     (drop mean/sd for standard z)")
    print("                  two bounds: lo, hi, mean, sd")
    print("                  regions   : lt le gt ge between outside")
    print("                  profiles  : " + " ".join(PROFILES))
    for name, p in PROFILES.items():
        print(f"                     {name:5} {p['single'][0]!r}"
              + (f" + {p['tail']}" if p["tail"] else " (standard normal)"))
    print()
    print("  norminv         area, mean, sd              (drop mean/sd for standard z)")
    print("                  no region; label is REQUIRED")
    for fam, s in DISCRETE.items():
        print(f"  {fam:15} {', '.join(s['keys'])}")
        print(f"  {'':15} regions: eq lt le gt ge   (lt/ge shift the boundary by 1)")
    print()
    print("  COUNTING (no region - a count is a count)")
    for fam, s in COUNTING.items():
        print(f"  {fam:15} {', '.join(s['keys'])}")
    print(f"  {'special_permutation':15} n, groups=1|4|2|2   (pipes, not commas)")
    print(f"  {'counting':15} num=<terms>, optional den=<terms>   (section 4.6)")
    print(f"  {'':15} term: comb:n|r  perm:n|r  fact:n  or a whole number")
    print(f"  {'':15} PIPES inside a term - a comma would split the CSV row")
    print(f"  {'':15} terms joined by + OR by * (never both in one list)")
    print(f"  {'':15} num=comb:12|10+comb:12|11+comb:12|12   -> a sum")
    print(f"  {'':15} num=comb:9|3*comb:5|2*comb:4|2         -> a product")
    print(f"  {'':15} num=comb:12|11;den=comb:12|10+comb:12|11+comb:12|12")
    print(f"  {'':15} a den= makes it a probability, so it is NOT exact-matched")
    print(f"  {'multinomial':15} n, groups=1|4|2|2   -> =MULTINOMIAL(1,4,2,2)")
    print(f"  {'':15} Excel's native special permutation. Args are the GROUP")
    print(f"  {'':15} SIZES; n is inferred as their sum and never appears.")
    print(f"  {'':15} Capture as <slug>_m2 to offer it as Method 2 beside the")
    print(f"  {'':15} special_permutation FACT chain, which does show n.")
    print(f"  {'factorial_expr':15} n, optional r, optional over=<terms>")
    print(f"  {'':15} a term is a whole number, 'r' or 'n-r'; pipe-separated")
    print(f"  {'':15} n=65;over=63 -> =FACT(B1)/FACT(B2)")
    print(f"  {'':15} n=6;r=2;over=r|n-r -> =FACT(B1)/(FACT(B2)*FACT(B1-B2))")
    print(f"  {'':15} use this, NOT permutation/combination, when the lesson")
    print(f"  {'':15} has not defined nPr/nCr yet (e.g. Example 4.5.4)")
    print(f"  {'':15} add favorable=1 to any of the first three to get a")
    print(f"  {'':15} probability instead of a count: =B3/PERMUT(B1,B2)")
    print()
    print("  CONFIDENCE INTERVALS (ch8). No region except invt.")
    print(f"  {'invt':15} area, df")
    print(f"  {'':15} regions: left right two between conf")
    print(f"  {'moe':15} c, n, and EXACTLY ONE of sigma= (z) or s= (t)")
    print(f"  {'meanci':15} xbar, c, side=lower|upper, and one of E= | sigma= | s=")
    print(f"  {'':15} (+ n= unless E= is given outright)")
    print(f"  {'propmoe':15} c, p, n")
    print(f"  {'pointest':15} x, n                       p-hat = x/n")
    print(f"  {'minn':15} p, c, E                    proportion; ROUNDUP")
    print(f"  {'minnmean':15} sigma, c, E                mean; ROUNDUP")
    print(f"  {'chisqcrit':15} area, df                   area is to the RIGHT")
    print(f"  {'varci':15} n, c, side=lower|upper, and one of s2= or s=")
    print(f"  {'':15} add sd=yes for a standard-deviation interval")
    print()
    print()
    print("  TWO SAMPLES (ch9). No region on any of these.")
    print(f"  {'diff2':15} a, b, of=mean|proportion|paired      point estimate, a - b")
    print(f"  {'ratio2':15} a, b, of=variance|sd                point estimate, a / b")
    print(f"  {'moe2z':15} c, sigma1, n1, sigma2, n2           both sigmas KNOWN")
    print(f"  {'moe2t':15} c, s1, n1, s2, n2, pooled=yes|no    sigma UNKNOWN")
    print(f"  {'moe2prop':15} c, p1, n1, p2, n2")
    print(f"  {'fcrit':15} area (to the RIGHT), df1, df2")
    print(f"  {'varratio':15} c, n1, n2, side=lower|upper, and either")
    print(f"  {'':15}   var1=/var2= or sd1=/sd2=; add sd=yes for a std-dev ratio")
    print(f"  {'':15}   ONE ROW PER ENDPOINT -- the F distribution is not symmetric.")
    print(f"  {'':15}   Sample 1 is the one with the LARGER statistic.")
    print(f"  {'':15}   A PAIRED interval (9.3) is the one-sample `moe` with s=s_d.")


BAT_NO_BUILD = """@echo off
REM ============================================================================
REM  Capture REAL Excel screenshots for Chapter {nn}. Double-click me.
REM  Requires Windows + desktop Excel. Generated by make_excel_csv.py.
REM  Capture only -- {why}, so no widgets are rebuilt.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/2] Installing tools (first time only)...
python -m pip install --quiet pywin32 pillow

echo.
echo [2/2] Excel opens and captures every Chapter {nn} example. Just watch.
echo.
python excel_func_shots.py {csv}
if errorlevel 1 (
    echo.
    echo *** The capture failed - see above.
    pause
    exit /b 1
)

echo.
echo Done. Images are in excel_shots\\. Now CHECK THE PICTURES:
echo    python make_contact_sheet.py {n} output
pause
"""


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="the question spec CSV")
    ap.add_argument("-o", "--out", help="output CSV (default functions_ch<NN>.csv)")
    ap.add_argument("--bat", metavar="NN", help="also write Capture Excel Ch<NN>.bat")
    ap.add_argument("--build", metavar="SCRIPT",
                    help="widget builder the .bat calls (default build_ch<NN>_otech.py). "
                         "Existing chapters are unpadded, e.g. build_ch6_otech.py")
    ap.add_argument("--no-rebuild", action="store_true",
                    help="capture-only .bat: take the screenshots and STOP. Use when the "
                         "chapter is being confirmed one tool at a time and the other "
                         "tools' generators do not know the spec's functions yet, so a "
                         "rebuild would crash AFTER a good capture.")
    ap.add_argument("--functions", action="store_true", help="list known functions and exit")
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
        if not (s.get("expected") or "").strip():
            errors.append(f"{slug}: no expected value - record the answer, it is the only "
                          f"check this form has")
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
        print(f"{len(problems)} region/formula problem(s):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1
    print(f"verified {len(rows)} formula(s): every region agrees with its formula")
    for n in notes:
        print(f"  note: {n}")

    m = re.search(r"(\d+)", os.path.basename(args.spec))
    nn = (args.bat or (m.group(1) if m else "")).zfill(2)
    out = args.out or f"functions_ch{nn}.csv"

    # House style: the formula column is ALWAYS quoted (the existing chapter files
    # quote it even when it holds no comma), everything else only when it must be.
    def field(value, is_formula):
        v = str(value)
        if is_formula or any(c in v for c in ',"\n'):
            return '"' + v.replace('"', '""') + '"'
        return v

    with open(out, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(HEADER) + "\n")
        for r in rows:
            fh.write(",".join(field(c, i in FORMULA_COLS) for i, c in enumerate(r)) + "\n")
    print(f"wrote {out}  ({len(rows)} rows)")

    if args.bat:
        name = f"Capture Excel Ch{nn} (double-click me).bat"
        build = args.build or f"build_ch{nn}_otech.py"
        # A chapter can be captured long before its widget builder is written. Emitting a
        # call to a script that does not exist makes a good run end on a Python traceback,
        # which reads as "the capture failed". Leave the step out until the builder lands.
        missing = not os.path.exists(build)
        tmpl = BAT_NO_BUILD if (missing or args.no_rebuild) else BAT
        why = (f"{build} does not exist yet" if missing
               else "--no-rebuild was asked for (confirming one tool at a time)")
        with open(name, "w", newline="\r\n", encoding="ascii") as fh:
            fh.write(tmpl.format(nn=nn, n=int(nn), csv=os.path.basename(out),
                                 build=build, why=why))
        print(f"wrote {name}  " + (f"(rebuilds with {build})" if tmpl is BAT
                                   else f"(capture only - {why})"))

    print("\nNext: run it on Windows with desktop Excel, then CHECK THE PICTURES.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
