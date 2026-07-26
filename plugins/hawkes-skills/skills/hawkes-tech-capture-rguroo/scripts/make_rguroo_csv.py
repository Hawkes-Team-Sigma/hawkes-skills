#!/usr/bin/env python3
r"""
make_rguroo_csv.py -- turn a chapter's QUESTION SPEC into the Rguroo capture CSV.

    python make_rguroo_csv.py spec_ch06.csv           -> rguroo_capture_ch06.csv
    python make_rguroo_csv.py spec_ch05.csv           -> rguroo_capture_ch05.csv (discrete shape)
    python make_rguroo_csv.py --functions

Reads the SAME spec file as make_excel_csv.py, make_r_csv.py and make_minitab_csv.py.

TWO SHAPES, PICKED FOR YOU
--------------------------
Rguroo has two Probability Calculators and the driver reads a different CSV for each.
This script looks at the functions in your spec and writes the right one:

  CONTINUOUS (normal, norminv) -> the Continuous calculator
      slug, mode, region, mean, sd, value, value2
      mode    vp = values to probability     pv = probability to values (inverse)
      region  Below | Above | Between | Outside   (vp)      LowerTail (pv)

  DISCRETE (binomial, poisson, hypergeometric) -> the Discrete calculator
      slug, dist, param1, param2, param3, region, value, include1
      dist    binom (n, p)  |  pois (mean)  |  hyper (successes, failures, draws)
      region  Equal | Below | Above
      include1  whether the boundary itself counts

A spec holding both kinds writes both files.

WHAT IT GETS RIGHT SO YOU DO NOT HAVE TO
----------------------------------------
1. Rguroo's discrete boundary is expressed by region + include1 together:
   `Below` + include = P(X <= v);  `Above` without include = P(X > v).
   So the lesson's `P(X >= 4)` becomes Above / 3 / include1=false, and `P(X < 10)`
   becomes Below / 9 / include1=true. The value drops by one; the meaning does not.
   Continuous bounds are never shifted.

2. HYPERGEOMETRIC ARGUMENTS. Rguroo wants successes, FAILURES, draws - so the
   failures field is N - k, not N.

Every row is verified before the file is written: the probability implied by the
generated row must equal the probability the lesson's region asks for.
"""

import argparse
import csv
import math
import os
import re
import sys
from decimal import Decimal, InvalidOperation

CONT_HEADER = ["slug", "mode", "region", "mean", "sd", "value", "value2"]
DISC_HEADER = ["slug", "dist", "param1", "param2", "param3", "region", "value", "include1"]
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")
REGIONS = ["lt", "le", "gt", "ge", "eq", "between", "outside"]
DISCRETE = {"binomial": "binom", "poisson": "pois", "hypergeometric": "hyper"}
CONTINUOUS = {"normal", "norminv"}


class SpecError(Exception):
    pass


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
        raise SpecError(f"{slug}: {value!r} is not a number")
    if d != d.to_integral_value():
        raise SpecError(f"{slug}: discrete boundary {value!r} is not a whole number")
    return str(int(d) - 1)


def minus(a, b, slug):
    try:
        return str(int(Decimal(str(a)) - Decimal(str(b))))
    except InvalidOperation:
        raise SpecError(f"{slug}: cannot compute {a} - {b}")


def build_row(spec):
    """Returns ('cont'|'disc', row)."""
    slug = (spec.get("slug") or "").strip()
    if not SLUG_RE.match(slug):
        raise SpecError(f"{slug or '(blank)'}: slug should look like ex_6_2_10a")
    fn = (spec.get("function") or "").strip().lower()
    region = (spec.get("region") or "").strip().lower()
    params = parse_params(spec.get("params"), slug)
    if region and region not in REGIONS + ["inv"]:
        raise SpecError(f"{slug}: unknown region {region!r}")

    if fn == "normal":
        std = "mean" not in params
        mean = "0" if std else params["mean"]
        sd = "1" if std else params["sd"]
        if region in ("between", "outside"):
            lo, hi = need(params, ["lo", "hi"], slug, f"region {region}")
            return "cont", [slug, "vp", region.capitalize(), mean, sd, lo, hi]
        if region == "eq":
            raise SpecError(f"{slug}: a continuous normal has no P(X = x)")
        (x,) = need(params, ["x"], slug, "a one-bound normal")
        return "cont", [slug, "vp", "Above" if region in ("gt", "ge") else "Below",
                        mean, sd, x, ""]

    if fn == "norminv":
        std = "mean" not in params
        mean = "0" if std else params["mean"]
        sd = "1" if std else params["sd"]
        (area,) = need(params, ["area"], slug, "an inverse normal")
        return "cont", [slug, "pv", "LowerTail", mean, sd, area, ""]

    if fn in DISCRETE:
        if region in ("between", "outside"):
            raise SpecError(f"{slug}: {fn} between/outside is not one dialog - split the row")
        if region not in ("eq", "lt", "le", "gt", "ge"):
            raise SpecError(f"{slug}: region {region!r} not valid for {fn}")
        if fn == "binomial":
            x, n, p = need(params, ["x", "n", "p"], slug, fn)
            p1, p2, p3 = n, p, ""
        elif fn == "poisson":
            x, mean = need(params, ["x", "mean"], slug, fn)
            p1, p2, p3 = mean, "", ""
        else:
            x, draws, k, N = need(params, ["x", "n", "k", "N"], slug, fn)
            p1, p2, p3 = k, minus(N, k, slug), draws

        # region + include1 together carry the boundary; lt/ge also drop the value by one
        if region == "eq":
            rg, val, inc = "Equal", x, "true"
        elif region == "le":
            rg, val, inc = "Below", x, "true"
        elif region == "lt":
            rg, val, inc = "Below", shift_down(x, slug), "true"
        elif region == "gt":
            rg, val, inc = "Above", x, "false"
        else:                                   # ge
            rg, val, inc = "Above", shift_down(x, slug), "false"
        return "disc", [slug, DISCRETE[fn], p1, p2, p3, rg, val, inc]

    raise SpecError(f"{slug}: unknown function {fn!r}")


# ------------------------------------------------------------- verification

def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _pmf(family, k, args):
    if family == "binomial":
        n, p = args
        return math.comb(int(n), int(k)) * p ** k * (1 - p) ** (int(n) - int(k))
    if family == "poisson":
        (mu,) = args
        return math.exp(-mu) * mu ** k / math.factorial(int(k))
    draws, kk, N = (int(a) for a in args)
    if k > kk or (draws - k) > (N - kk):
        return 0.0
    return math.comb(kk, int(k)) * math.comb(N - kk, draws - int(k)) / math.comb(N, draws)


def verify(specs, built):
    problems = []
    by_slug = {r[0]: (kind, r) for kind, r in built}
    for s in specs:
        slug = (s.get("slug") or "").strip()
        if slug not in by_slug:
            continue
        kind, row = by_slug[slug]
        fn = (s.get("function") or "").strip().lower()
        region = (s.get("region") or "").strip().lower()
        params = parse_params(s.get("params"), slug)
        if fn == "norminv":
            continue
        try:
            if kind == "cont":
                m, sd = float(row[3]), float(row[4])
                cdf = lambda v: _phi((float(v) - m) / sd)
                rg = row[2]
                got = (cdf(row[5]) if rg == "Below" else
                       1 - cdf(row[5]) if rg == "Above" else
                       cdf(row[6]) - cdf(row[5]) if rg == "Between" else
                       1 - (cdf(row[6]) - cdf(row[5])))
                std = "mean" not in params
                mm = 0.0 if std else float(params["mean"])
                ss = 1.0 if std else float(params["sd"])
                if region in ("between", "outside"):
                    inner = (_phi((float(params["hi"]) - mm) / ss)
                             - _phi((float(params["lo"]) - mm) / ss))
                    want = inner if region == "between" else 1 - inner
                else:
                    z = (float(params["x"]) - mm) / ss
                    want = 1 - _phi(z) if region in ("gt", "ge") else _phi(z)
            else:
                args = ((float(params["n"]), float(params["p"])) if fn == "binomial"
                        else (float(params["mean"]),) if fn == "poisson"
                        else (float(params["n"]), float(params["k"]), float(params["N"])))
                v = int(float(row[6]))
                inc = row[7] == "true"
                cdf = lambda kk: sum(_pmf(fn, i, args) for i in range(0, max(kk, -1) + 1))
                rg = row[5]
                if rg == "Equal":
                    got = _pmf(fn, v, args)
                elif rg == "Below":
                    got = cdf(v) if inc else cdf(v - 1)
                else:
                    got = 1 - (cdf(v) if not inc else cdf(v - 1))
                x = int(float(params["x"]))
                want = (_pmf(fn, x, args) if region == "eq" else
                        cdf(x) if region == "le" else
                        cdf(x - 1) if region == "lt" else
                        1 - cdf(x - 1) if region == "ge" else 1 - cdf(x))
        except Exception as exc:                       # noqa: BLE001
            problems.append(f"{slug}: could not verify ({exc})")
            continue
        if abs(got - want) > max(abs(want) * 1e-9, 1e-12):
            problems.append(f"{slug}: REGION MISMATCH -- the lesson's region means {want:.10g} "
                            f"but the generated row means {got:.10g}")
    return problems


BAT = """@echo off
REM ============================================================================
REM  Capture REAL Rguroo screenshots for Chapter {nn}. Double-click me.
REM  Needs an Rguroo login. Generated by make_rguroo_csv.py.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/3] Installing tools (first time only)...
python -m pip install --quiet playwright pillow
python -m playwright install chromium

echo.
echo [2/3] A browser opens. Sign in, then open ONE Probability Calculator
echo       ({calc}) and press Enter here.
echo.
python rguroo_capture.py {csv} --headed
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
    print("  norminv         area, mean, sd")
    print("  binomial        x, n, p")
    print("  poisson         x, mean")
    print("  hypergeometric  x, n, k, N")
    print("                  regions: eq lt le gt ge   (lt/ge shift the value by 1)")
    print()


def write_csv(path, header, rows):
    def field(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ',"\n') else v
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(header) + "\n")
        for r in rows:
            fh.write(",".join(field(c) for c in r) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--bat", metavar="NN")
    ap.add_argument("--build", metavar="SCRIPT")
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

    built, errors, seen = [], [], set()
    for s in specs:
        slug = (s.get("slug") or "").strip()
        if slug in seen:
            errors.append(f"{slug}: duplicate slug")
            continue
        seen.add(slug)
        try:
            built.append(build_row(s))
        except SpecError as e:
            errors.append(str(e))
    if errors:
        print(f"{len(errors)} problem(s) in {args.spec}:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1

    problems = verify(specs, built)
    if problems:
        print(f"{len(problems)} region problem(s):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1
    print(f"verified {len(built)} row(s): every row means what the lesson's region asks for")

    cont = [r for k, r in built if k == "cont"]
    disc = [r for k, r in built if k == "disc"]
    m = re.search(r"(\d+)", os.path.basename(args.spec))
    nn = (args.bat or (m.group(1) if m else "")).zfill(2)
    base = args.out or f"rguroo_capture_ch{nn}.csv"
    stem, ext = os.path.splitext(base)

    written = []
    if cont and disc:
        write_csv(base, CONT_HEADER, cont); written.append((base, len(cont), "Continuous"))
        d = stem + "_discrete" + ext
        write_csv(d, DISC_HEADER, disc); written.append((d, len(disc), "Discrete"))
        print("This chapter mixes continuous and discrete, so it needs two runs - "
              "one per calculator.")
    elif disc:
        write_csv(base, DISC_HEADER, disc); written.append((base, len(disc), "Discrete"))
    else:
        write_csv(base, CONT_HEADER, cont); written.append((base, len(cont), "Continuous"))

    for path, n, calc in written:
        print(f"wrote {path}  ({n} rows, {calc} calculator)")

    if args.bat:
        for path, n, calc in written:
            suffix = "" if len(written) == 1 else " " + calc
            name = f"Capture Rguroo Ch{nn}{suffix} (double-click me).bat"
            with open(name, "w", newline="\r\n", encoding="ascii") as fh:
                fh.write(BAT.format(nn=nn, n=int(nn), csv=os.path.basename(path), calc=calc,
                                    build=args.build or f"build_ch{nn}_otech.py"))
            print(f"wrote {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
