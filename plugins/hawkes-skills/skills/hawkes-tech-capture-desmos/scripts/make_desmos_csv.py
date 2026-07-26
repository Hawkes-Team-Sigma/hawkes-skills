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
import os
import re
import sys

HEADER = ["slug", "graph", "actions", "xmin", "xmax", "ymin", "ymax", "pw", "vh", "note"]
PW = "560"
WAIT = "wait:1600"
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")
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


def _phi_inv(p):
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def build_row(spec):
    slug = (spec.get("slug") or "").strip()
    if not SLUG_RE.match(slug):
        raise SpecError(f"{slug or '(blank)'}: slug should look like ex_6_2_10a")
    fn = (spec.get("function") or "").strip().lower()
    region = (spec.get("region") or "").strip().lower()
    profile = (spec.get("profile") or "").strip().lower()
    label = (spec.get("label") or "").strip()
    p = parse_params(spec.get("params"), slug)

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
    ap.add_argument("--skip-unsupported", action="store_true",
                    help="skip discrete/data rows instead of failing")
    args = ap.parse_args()
    if not args.spec:
        print(__doc__)
        return 2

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
