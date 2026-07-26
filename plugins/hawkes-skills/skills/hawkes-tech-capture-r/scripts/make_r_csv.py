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

REGIONS = ["lt", "le", "gt", "ge", "eq", "between", "outside"]
SYM = {"lt": "<", "le": "<=", "gt": ">", "ge": ">="}
VAR = {"z": "z", "x": "X", "cc": "X", "xbar": "X-bar", "phat": "p-hat"}
HEADER = ["slug", "cmd", "note"]
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")

DISCRETE = {
    "binomial":       {"d": "dbinom", "p": "pbinom", "keys": ["x", "n", "p"]},
    "poisson":        {"d": "dpois",  "p": "ppois",  "keys": ["x", "mean"]},
    "hypergeometric": {"d": "dhyper", "p": "phyper", "keys": ["x", "n", "k", "N"]},
}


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

    if region in ("between", "outside"):
        lo, hi = need(params, ["lo", "hi"], slug, f"region {region}")
        if not std:
            need(params, ["mean", "sd"], slug, "a non-standard normal")
        inner = "pnorm(%s%s) - pnorm(%s%s)" % (hi, tail, lo, tail)
        if region == "outside":
            return "1 - (%s)" % inner, label or "P(%s < %s or %s > %s)" % (var, lo, var, hi)
        return inner, label or "P(%s < %s < %s)" % (lo, var, hi)

    if region == "eq":
        raise SpecError(f"{slug}: a continuous normal has no P(X = x)")
    if region not in SYM:
        raise SpecError(f"{slug}: region {region!r} not valid for a normal")

    (x,) = need(params, ["x"], slug, "a one-bound normal")
    if not std:
        need(params, ["mean", "sd"], slug, "a non-standard normal")
    core = "pnorm(%s%s)" % (x, tail)
    if region in ("gt", "ge"):          # continuous: no shift, just the complement
        return "1 - " + core, label or "P(%s %s %s)" % (var, SYM[region], x)
    return core, label or "P(%s %s %s)" % (var, SYM[region], x)


def build_norminv(slug, params, label):
    std = "mean" not in params and "sd" not in params
    (area,) = need(params, ["area"], slug, "an inverse normal")
    if std:
        return "qnorm(%s)" % area, label or "z for area-left %s" % area
    mean, sd = need(params, ["mean", "sd"], slug, "a non-standard inverse normal")
    return "qnorm(%s, %s, %s)" % (area, mean, sd), label or "x for area-left %s" % area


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
        ctx = "k=%s N-k=%s n=%s" % (k, minus(N, k, slug), draws)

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


BUILDERS = {"normal", "norminv"} | set(DISCRETE)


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
    else:
        cmd, note = build_discrete(slug, function, region, params, label)
    return [slug, cmd, note]


# ------------------------------------------------------------- verification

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
    draws, kk, N = args
    draws, kk, N = int(draws), int(kk), int(N)
    if k > kk or (draws - k) > (N - kk):
        return 0.0
    return math.comb(kk, int(k)) * math.comb(N - kk, draws - int(k)) / math.comb(N, draws)


def _direct(function, region, params):
    f = lambda key: float(params[key])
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
        "dhyper": lambda x, m, n, k: _pmf("hypergeometric", int(x), (k, m, m + n)),
        "phyper": lambda q, m, n, k: sum(_pmf("hypergeometric", i, (k, m, m + n))
                                         for i in range(int(q) + 1)),
    }
    return eval(cmd.replace("lambda=", "lambda_="), {"__builtins__": {}}, env)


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
            if abs(a - want) > max(abs(a) * 5e-3, 5e-4):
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
        with open(name, "w", newline="\r\n", encoding="ascii") as fh:
            fh.write(BAT.format(nn=nn, n=int(nn), csv=os.path.basename(out),
                                build=args.build or f"build_ch{nn}_otech.py"))
        print(f"wrote {name}")

    print("\nNext: run it on Windows, sign in to posit.cloud, then CHECK THE PICTURES.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
