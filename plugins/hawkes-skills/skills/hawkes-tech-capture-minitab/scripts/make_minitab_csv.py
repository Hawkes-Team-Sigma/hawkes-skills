#!/usr/bin/env python3
r"""
make_minitab_csv.py -- turn a chapter's QUESTION SPEC into the Minitab capture CSV.

    python make_minitab_csv.py spec_ch06.csv          -> minitab_capture_ch06.csv
    python make_minitab_csv.py spec_ch06.csv -o minitab_capture_ch6.csv
    python make_minitab_csv.py --functions

Reads the SAME spec file as make_excel_csv.py and make_r_csv.py, so a chapter is
described once and every tool builds from it.

Output columns: slug, function, distribution, params, value, value2
  function      Probability Density Function | Cumulative Distribution Function
                | Inverse Cumulative Distribution Function
  distribution  Normal | Binomial | Poisson | Hypergeometric
  params        the dialog fields, `Name=value` joined by `;`
  value         the number typed into "A single value"
  value2        set ONLY for a between / two-tail example. When it is present the
                driver types BOTH bounds into worksheet column C1 and switches the
                dialog to "A column of values", because Minitab's single-value box
                rejects two numbers.

WHAT IT GETS RIGHT SO YOU DO NOT HAVE TO
----------------------------------------
Minitab has no "upper tail" option -- the dialog only ever returns P(X <= value).
So the REGION never changes the dialog; it changes the arithmetic you do afterwards,
and the widget text states it:
    right tail   1 - P(value)
    between      P(upper) - P(lower)
    two tails    P(lower) + (1 - P(upper))
This script still needs the region, because a discrete lower bound has to shift:
`P(X >= 4)` is captured as P(X <= 3). Continuous bounds are not shifted.
"""

import argparse
import csv
import math
import os
import re
import sys
from decimal import Decimal, InvalidOperation

PDF = "Probability Density Function"
CDF = "Cumulative Distribution Function"
INV = "Inverse Cumulative Distribution Function"
HEADER = ["slug", "function", "distribution", "params", "value", "value2"]
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")
REGIONS = ["lt", "le", "gt", "ge", "eq", "between", "outside"]

DISCRETE = {
    "binomial":       {"dist": "Binomial", "keys": ["x", "n", "p"]},
    "poisson":        {"dist": "Poisson", "keys": ["x", "mean"]},
    "hypergeometric": {"dist": "Hypergeometric", "keys": ["x", "n", "k", "N"]},
}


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


def build_row(spec):
    slug = (spec.get("slug") or "").strip()
    if not SLUG_RE.match(slug):
        raise SpecError(f"{slug or '(blank)'}: slug should look like ex_6_2_10a")
    function = (spec.get("function") or "").strip().lower()
    region = (spec.get("region") or "").strip().lower()
    params = parse_params(spec.get("params"), slug)
    if region and region not in REGIONS + ["inv"]:
        raise SpecError(f"{slug}: unknown region {region!r}")

    if function == "normal":
        std = "mean" not in params
        mean = "0" if std else params["mean"]
        sd = "1" if std else params["sd"]
        p = "Mean=%s;Standard deviation=%s" % (mean, sd)
        if region in ("between", "outside"):
            lo, hi = need(params, ["lo", "hi"], slug, f"region {region}")
            return [slug, CDF, "Normal", p, lo, hi]
        if region == "eq":
            raise SpecError(f"{slug}: a continuous normal has no P(X = x)")
        (x,) = need(params, ["x"], slug, "a one-bound normal")
        return [slug, CDF, "Normal", p, x, ""]

    if function == "norminv":
        std = "mean" not in params
        mean = "0" if std else params["mean"]
        sd = "1" if std else params["sd"]
        (area,) = need(params, ["area"], slug, "an inverse normal")
        return [slug, INV, "Normal", "Mean=%s;Standard deviation=%s" % (mean, sd), area, ""]

    if function in DISCRETE:
        spec_d = DISCRETE[function]
        if region in ("between", "outside"):
            raise SpecError(f"{slug}: {function} between/outside is not one dialog - split the row")
        if region not in ("eq", "lt", "le", "gt", "ge"):
            raise SpecError(f"{slug}: region {region!r} not valid for {function}")
        vals = need(params, spec_d["keys"], slug, function)
        x = vals[0]
        if region in ("lt", "ge"):
            x = shift_down(x, slug)
        if function == "binomial":
            _, n, p = vals
            fields = "Number of trials=%s;Event probability=%s" % (n, p)
        elif function == "poisson":
            _, mean = vals
            fields = "Mean=%s" % mean
        else:
            _, draws, k, N = vals
            fields = ("Population size=%s;Event count in population=%s;Sample size=%s"
                      % (N, k, draws))
        return [slug, PDF if region == "eq" else CDF, spec_d["dist"], fields, x, ""]

    raise SpecError(f"{slug}: unknown function {function!r}")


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


def verify(specs, rows):
    """Minitab's dialog always returns P(X <= value). Confirm the captured value(s)
    combine, by the region's own rule, back to the probability the lesson asks for."""
    problems = []
    by_slug = {r[0]: r for r in rows}
    for s in specs:
        slug = (s.get("slug") or "").strip()
        row = by_slug.get(slug)
        if row is None:
            continue
        fn = (s.get("function") or "").strip().lower()
        region = (s.get("region") or "").strip().lower()
        params = parse_params(s.get("params"), slug)
        if fn == "norminv":
            continue                                  # inverse: nothing to combine
        try:
            if fn == "normal":
                std = "mean" not in params
                m = 0.0 if std else float(params["mean"])
                sd = 1.0 if std else float(params["sd"])
                cdf = lambda v: _phi((float(v) - m) / sd)
                if region in ("between", "outside"):
                    inner = cdf(row[5]) - cdf(row[4])
                    got = inner if region == "between" else 1 - inner
                    want_inner = (_phi((float(params["hi"]) - m) / sd)
                                  - _phi((float(params["lo"]) - m) / sd))
                    want = want_inner if region == "between" else 1 - want_inner
                else:
                    base = cdf(row[4])
                    got = 1 - base if region in ("gt", "ge") else base
                    z = (float(params["x"]) - m) / sd
                    want = 1 - _phi(z) if region in ("gt", "ge") else _phi(z)
            else:
                args = ((float(params["n"]), float(params["p"])) if fn == "binomial"
                        else (float(params["mean"]),) if fn == "poisson"
                        else (float(params["n"]), float(params["k"]), float(params["N"])))
                k = int(float(row[4]))
                cdf = lambda kk: sum(_pmf(fn, i, args) for i in range(0, max(kk, -1) + 1))
                base = _pmf(fn, k, args) if row[1] == PDF else cdf(k)
                got = 1 - base if region in ("gt", "ge") else base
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
                            f"but the captured value combines to {got:.10g}")
    return problems


BAT = """@echo off
REM ============================================================================
REM  Capture REAL Minitab web screenshots for Chapter {nn}. Double-click me.
REM  Needs a Minitab web login. Generated by make_minitab_csv.py.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/3] Installing tools (first time only)...
python -m pip install --quiet playwright pillow
python -m playwright install chromium

echo.
echo [2/3] A browser opens. Sign in to Minitab web if asked, then watch.
echo.
python minitab_capture.py {csv} --headed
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
    print("                  two bounds: lo, hi, mean, sd  -> fills value AND value2")
    print("                  regions   : lt le gt ge between outside")
    print("  norminv         area, mean, sd")
    for fam, s in DISCRETE.items():
        print("  %-15s %s" % (fam, ", ".join(s["keys"])))
    print("  %-15s regions: eq lt le gt ge   (lt/ge shift the boundary by 1)" % "")
    print()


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

    problems = verify(specs, rows)
    if problems:
        print(f"{len(problems)} region problem(s):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1
    print(f"verified {len(rows)} row(s): every captured value combines back to the "
          f"lesson's probability")

    m = re.search(r"(\d+)", os.path.basename(args.spec))
    nn = (args.bat or (m.group(1) if m else "")).zfill(2)
    out = args.out or f"minitab_capture_ch{nn}.csv"

    def field(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ',"\n') else v

    with open(out, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(HEADER) + "\n")
        for r in rows:
            fh.write(",".join(field(c) for c in r) + "\n")
    print(f"wrote {out}  ({len(rows)} rows)")

    if args.bat:
        name = f"Capture Minitab Ch{nn} (double-click me).bat"
        with open(name, "w", newline="\r\n", encoding="ascii") as fh:
            fh.write(BAT.format(nn=nn, n=int(nn), csv=os.path.basename(out),
                                build=args.build or f"build_ch{nn}_otech.py"))
        print(f"wrote {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
