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

REGIONS = ["lt", "le", "gt", "ge", "eq", "between", "outside"]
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

HEADER = ["slug", "label1", "val1", "label2", "val2", "label3", "val3",
          "label4", "val4", "result_label", "formula"]

SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")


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


BUILDERS = ({"normal", "norminv", "special_permutation"}
            | set(DISCRETE) | set(COUNTING))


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
        pairs, formula, result = build_normal(slug, region, profile, params, label)
    elif function == "norminv":
        pairs, formula, result = build_norminv(slug, region, params, label)
    elif function in COUNTING:
        pairs, formula, result = build_counting(slug, function, params, label)
    elif function == "special_permutation":
        pairs, formula, result = build_special_permutation(slug, params, label)
    else:
        pairs, formula, result = build_discrete(slug, function, region, params, label)

    if len(pairs) > 4:
        raise SpecError(f"{slug}: {len(pairs)} inputs, but Excel's parameter form holds 4")

    # Optional per-example input-label overrides, positionally.
    overrides = [s.strip() for s in (spec.get("labels") or "").split(";")]
    if len(overrides) > len(pairs) and any(o for o in overrides[len(pairs):]):
        raise SpecError(f"{slug}: {len(overrides)} label overrides but only "
                        f"{len(pairs)} inputs")
    pairs = [(overrides[i] or lab, val) if i < len(overrides) else (lab, val)
             for i, (lab, val) in enumerate(pairs)]

    return [slug] + pack(pairs) + [result, formula]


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

def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _phi_inv(p):
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if _phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _pmf(family, k, args):
    if family == "binomial":
        n, p = args
        return math.comb(int(n), int(k)) * p ** k * (1 - p) ** (int(n) - int(k))
    if family == "poisson":
        (mu,) = args
        return math.exp(-mu) * mu ** k / math.factorial(int(k))
    n, kk, N = args           # hypergeometric: draws, pop successes, pop size
    n, kk, N = int(n), int(kk), int(N)
    if k > kk or (n - k) > (N - kk):
        return 0.0
    return math.comb(kk, int(k)) * math.comb(N - kk, n - int(k)) / math.comb(N, n)


def _direct(function, region, params):
    """Probability implied by the region AS THE LESSON WRITES IT."""
    f = lambda key: float(params[key])
    if function in COUNTING:
        n = int(f("n"))
        count = (math.comb(n, int(f("r"))) if function == "combination" else
                 math.perm(n, int(f("r"))) if function == "permutation" else
                 math.factorial(n))
        return float(params["favorable"]) / count if "favorable" in params else float(count)
    if function == "special_permutation":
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


_XLFN = {"NORM.S.DIST": "_x_nsd", "NORM.DIST": "_x_nd", "NORM.S.INV": "_x_nsi",
         "NORM.INV": "_x_ni", "BINOM.DIST": "_x_bd", "POISSON.DIST": "_x_pd",
         "HYPGEOM.DIST": "_x_hd", "COMBIN": "_x_cb", "PERMUT": "_x_pm",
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
        "True": True, "False": False,
    }
    e = formula.lstrip("=")
    for name, fn in _XLFN.items():
        e = e.replace(name, fn)
    for i in (4, 3, 2, 1):
        if i <= len(vals):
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
            # Loose: the spec's expected is usually the lesson's rounded answer.
            if abs(a - want) > max(abs(a) * 5e-3, 5e-4):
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
    print(f"  {'':15} add favorable=1 to any of the first three to get a")
    print(f"  {'':15} probability instead of a count: =B3/PERMUT(B1,B2)")
    print()


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="the question spec CSV")
    ap.add_argument("-o", "--out", help="output CSV (default functions_ch<NN>.csv)")
    ap.add_argument("--bat", metavar="NN", help="also write Capture Excel Ch<NN>.bat")
    ap.add_argument("--build", metavar="SCRIPT",
                    help="widget builder the .bat calls (default build_ch<NN>_otech.py). "
                         "Existing chapters are unpadded, e.g. build_ch6_otech.py")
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

    last = len(HEADER) - 1
    with open(out, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(HEADER) + "\n")
        for r in rows:
            fh.write(",".join(field(c, i == last) for i, c in enumerate(r)) + "\n")
    print(f"wrote {out}  ({len(rows)} rows)")

    if args.bat:
        name = f"Capture Excel Ch{nn} (double-click me).bat"
        build = args.build or f"build_ch{nn}_otech.py"
        with open(name, "w", newline="\r\n", encoding="ascii") as fh:
            fh.write(BAT.format(nn=nn, n=int(nn), csv=os.path.basename(out), build=build))
        print(f"wrote {name}  (rebuilds with {build})")

    print("\nNext: run it on Windows with desktop Excel, then CHECK THE PICTURES.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
