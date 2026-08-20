#!/usr/bin/env python3
r"""
make_minitab_ch04_csv.py -- generate the Chapter 4 (counting) Minitab capture spec.

    python make_minitab_ch04_csv.py                 # writes minitab_desc_ch04.csv
    python make_minitab_ch04_csv.py --show          # print, write nothing

WHY A THIRD MINITAB GENERATOR (playbook s11 / s11b)
---------------------------------------------------
There are now three, and each exists because the DIALOG is different:

    make_minitab_csv.py        Calc > Probability Distributions   (ch5/6/7)
    make_minitab_desc_csv.py   Stat > Descriptive Statistics      (ch3)
                               + Calc > Calculator, from ch3's EX list
    THIS FILE                  Calc > Calculator, from spec_ch04.csv

The ch3 generator reads `build_ch03_otech.py`'s EX table, which chapter 4 does not
have -- chapter 4 is driven by the shared `spec_ch04.csv` that also feeds Excel, R,
Desmos, SPSS and Rguroo. So this is the ch3 generator's shape with the chapter 4
source, rather than a fork of its innards.

MINITAB IS NATIVE FOR ALL THREE OPERATIONS, verified against Minitab's own pages
(support.minitab.com, Calc > Calculator > arithmetic calculator functions):

    FACTORIAL(number of items)                     FACTORIAL(6) = 720, and 0! = 1
    COMBINATIONS(number of items, number to choose) COMBINATIONS(10,3) = 120
    PERMUTATIONS(number of items, number to choose) PERMUTATIONS(10,3) = 720

Note the names are PLURAL. Only Excel and Minitab have a native permutation in the
whole eight-tool set -- R, JMP and SPSS all build it by hand, and SPSS has none of
the three.

NO METHOD 2. Minitab has no multinomial-coefficient function, so 4.5.10 and 4.5.11
show the factorial chain only.

NO INPUT COLUMNS. Every value here is a constant, so the `cols` field is empty and
the Calculator writes its answer into C1 of an empty worksheet. That is the one
thing in this file that no existing row exercises -- every ch3 Calculator row fills
data columns first. The .bat runs 4.5.4c on its own first for that reason, and
because FACTORIAL(65) is 8.25e90 and Minitab documents no upper bound.
"""
import argparse
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import make_excel_csv as XL  # noqa: E402  (term grammar + the independent value)

SPEC = os.path.join(HERE, "spec_ch04.csv")
OUT = os.path.join(HERE, "minitab_desc_ch04.csv")
HEADER = ["slug", "num", "path", "cols", "stats", "exprs", "shot", "expect",
          "bigdata", "format", "note"]

# A value smaller than this is wider than a default Minitab column, so the
# worksheet elides it to `0.00000051...` and NOTHING catches that -- the value
# check reads the cell, not the pixels. Such a row asks for Minitab's own
# Column Format > Exponential, which renders it as 5.13967E-07 and fits.
# Only 4.5.8 (2.76e-06) and 4.6.2b (5.14e-07) are affected in chapter 4.
TINY = 1e-4


def _F(x):
    return "FACTORIAL(%s)" % x


def _term(kind, args):
    if kind == "lit":
        return str(args[0])
    if kind == "comb":
        return "COMBINATIONS(%d,%d)" % args
    if kind == "perm":
        return "PERMUTATIONS(%d,%d)" % args
    return _F(args[0])


def expression(slug, fn, p):
    """The Minitab Calculator expression for one spec row."""
    if fn == "factorial_expr":
        n, r = p["n"], p.get("r")
        raw = (p.get("over") or "").strip()
        if not raw:
            return _F(n)
        terms = []
        for t in raw.replace("|", ",").split(","):
            t = t.strip()
            if not t:
                continue
            low = t.lower().replace(" ", "")
            terms.append(_F(r if low == "r"
                            else "%s-%s" % (n, r) if low == "n-r" else t))
        return "%s/%s" % (_F(n),
                          terms[0] if len(terms) == 1 else "(%s)" % "*".join(terms))

    if fn == "permutation":
        return "PERMUTATIONS(%s,%s)" % (p["n"], p["r"])
    if fn == "combination":
        return "COMBINATIONS(%s,%s)" % (p["n"], p["r"])
    if fn == "factorial":
        return _F(p["n"])

    if fn == "special_permutation":
        gs = [g.strip() for g in p["groups"].replace("|", ",").split(",") if g.strip()]
        return "%s/(%s)" % (_F(p["n"]), "*".join(_F(g) for g in gs))

    if fn == "counting":
        op_n, num = XL._counting_terms(p.get("num"), slug, "num")
        e = op_n.join(_term(k, a) for k, a in num)
        raw_den = p.get("den")
        if not raw_den:
            return e
        op_d, den = XL._counting_terms(raw_den, slug, "den")
        d = op_d.join(_term(k, a) for k, a in den)
        if len(num) > 1:
            e = "(%s)" % e
        return "%s/(%s)" % (e, d) if len(den) > 1 else "%s/%s" % (e, d)

    raise SystemExit("%s: make_minitab_ch04_csv does not know function %r"
                     % (slug, fn))


def _expect(want):
    r"""The expected value as a PLAIN DECIMAL. Never scientific notation.

    minitab_desc_capture.check_values() pulls numbers out of this field with
    `-?\d+(?:\.\d+)?`, which has no exponent support: it reads "2.755731922e-06"
    as the two separate tokens "2.755731922" and "-06", then demands the pane
    contain the MANTISSA. The worksheet holds 0.0000027557, so the row aborts and
    no screenshot is taken at all.

    That is exactly how 4.5.8 and 4.6.2b failed on the first run -- the only two
    rows small enough for %g to switch to an exponent.
    """
    if abs(want - round(want)) < 1e-9 and abs(want) >= 1:
        return "%d" % round(want)
    # Enough places to keep 10 significant figures for the smallest value here
    # (5.1e-07 needs 16), then trim the trailing zeros %f pads with.
    s = "%.16f" % want
    return s.rstrip("0").rstrip(".") if "." in s else s


def num_of(slug):
    parts = slug.split("_")[1:]
    return "%s.%s.%s" % (parts[0], parts[1], parts[2])


def build():
    rows = []
    for r in csv.DictReader(io.open(SPEC, encoding="utf-8-sig")):
        slug = (r.get("slug") or "").strip()
        if not slug:
            continue
        fn = (r.get("function") or "").strip().lower()
        p = XL.parse_params(r.get("params"), slug)
        expr = expression(slug, fn, p)
        if "favorable" in p:
            expr = "%s/%s" % (p["favorable"], expr)

        # The expected value is COMPUTED, never copied from the spec's text column:
        # a hand-typed number in a capture spec is one that can silently disagree
        # with the panel printed beside the picture.
        want = XL._direct(fn, (r.get("region") or "").strip().lower(), p)
        expect = _expect(want)

        fmt = "exponential" if 0 < abs(want) < TINY else ""
        note = ("Calculator dialog with the expression visible, then the WORKSHEET "
                "showing C1 = %s. The Calculator stores to a column and prints "
                "nothing, so the output shot is the DATA pane, not the output pane."
                % expect)
        if fmt:
            note += (" C1 is set to Exponential first: at %s the value is wider "
                     "than a default column and Minitab would elide it." % expect)
        rows.append([slug, num_of(slug), "calculator", "", "",
                     "C1=" + expr, "worksheet", expect, "", fmt, note])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    rows = build()

    # Prove each expression against the independent value before writing anything.
    bad = []
    for row in rows:
        e = row[5][3:]                      # strip the "C1=" the driver needs
        try:
            got = XL._from_formula("=" + e.replace("FACTORIAL", "FACT")
                                          .replace("COMBINATIONS", "COMBIN")
                                          .replace("PERMUTATIONS", "PERMUT"), [])
        except Exception as exc:            # noqa: BLE001
            bad.append("%s: could not verify (%s)" % (row[0], exc))
            continue
        want = float(row[7])
        if abs(got - want) > max(abs(want) * 1e-9, 1e-12):
            bad.append("%s: expression gives %.10g but the spec says %s"
                       % (row[0], got, row[7]))
    if bad:
        print("%d problem(s):" % len(bad))
        for b in bad:
            print("  " + b)
        return 1
    print("verified %d expression(s): each one computes the value it claims" % len(rows))

    if a.show:
        for r in rows:
            print("  %-12s %-70s = %s" % (r[0], r[5], r[7]))
        return 0

    with io.open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print("wrote %s  (%d rows)" % (os.path.basename(OUT), len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
