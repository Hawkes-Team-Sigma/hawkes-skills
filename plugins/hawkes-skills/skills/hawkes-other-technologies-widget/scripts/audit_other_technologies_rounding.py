#!/usr/bin/env python3
"""Audit Other Technologies widgets for the table-vs-technology rounding bug.

Every widget shows a technology answer in the prompt headline, the sr-only
summary, and each panel's Result line. That answer MUST equal the tool's
full-precision value rounded HALF-UP to the display precision -- not the
table-rounded value. This script recomputes each widget's answer straight from
the Excel formula embedded in its own steps (the ground truth the student would
type), rounds half-up, and flags any file whose displayed answer disagrees.

It found (and this repo has fixed) Example_5.2.6: shown 0.6562, correct 0.6563.

Usage:
    python3 audit_other_technologies_rounding.py <dir-of-widgets> [more dirs...]
    # default dir: current directory, searched recursively for
    #   Example_*_other_technologies_inline.html
Exit code 0 = all good; 1 = at least one mismatch (CI-friendly).
"""
import re, sys, glob, os, html, math
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_HALF_UP
from statistics import NormalDist


def comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def binom(k, n, p_str, cum):
    p = Fr(p_str); q = 1 - p
    pmf = lambda i: comb(n, i) * p**i * q**(n - i)
    return sum(pmf(i) for i in range(k + 1)) if cum else pmf(k)


def hyp(k, ns, Ks, Npop, cum):          # Excel: HYPGEOM.DIST(sample_s, n_sample, pop_s, n_pop, cum)
    pmf = lambda i: Fr(comb(Ks, i) * comb(Npop - Ks, ns - i), comb(Npop, ns))
    return sum(pmf(i) for i in range(k + 1)) if cum else pmf(k)


def pois(k, lam, cum):
    lam = float(lam)
    pmf = lambda i: math.exp(-lam) * lam**i / math.factorial(i)
    return sum(pmf(i) for i in range(k + 1)) if cum else pmf(k)


def phi(x, mu=0.0, sig=1.0):   return NormalDist(float(mu), float(sig)).cdf(float(x))
def invphi(p, mu=0.0, sig=1.0): return NormalDist(float(mu), float(sig)).inv_cdf(float(p))


def _args(s): return [a.strip() for a in s.split(',')]


def eval_call(name, argstr):
    a = _args(argstr); n = name.upper()
    if n == 'BINOM.DIST':   return binom(int(a[0]), int(a[1]), a[2], a[3].upper() == 'TRUE')
    if n == 'POISSON.DIST': return pois(int(a[0]), a[1], a[2].upper() == 'TRUE')
    if n == 'HYPGEOM.DIST': return hyp(int(a[0]), int(a[1]), int(a[2]), int(a[3]), a[4].upper() == 'TRUE')
    if n == 'NORM.S.DIST':  return phi(a[0])
    if n == 'NORM.DIST':    return phi(a[0], a[1], a[2])
    if n == 'NORM.S.INV':   return invphi(a[0])
    if n == 'NORM.INV':     return invphi(a[0], a[1], a[2])
    raise ValueError('unknown function ' + name)


def _find_calls(f):
    out = []
    for m in re.finditer(r'([A-Z][A-Z.]+)\(', f):
        start = m.end(); depth = 1; j = start
        while depth:
            if f[j] == '(': depth += 1
            elif f[j] == ')': depth -= 1
            j += 1
        out.append((m.group(1), f[start:j - 1]))
    return out


def eval_excel_formula(f):
    """Handle the observed shapes: =F(..), =1-F(..), =F1(..)-F2(..), =1-(F1(..)-F2(..))."""
    f = f.lstrip('=').replace(' ', '')
    vals = [eval_call(n, a) for n, a in _find_calls(f)]
    lead1 = f.startswith('1-')
    if len(vals) == 1: return (1 - vals[0]) if lead1 else vals[0]
    if len(vals) == 2:
        diff = vals[0] - vals[1]
        return (1 - diff) if lead1 else diff
    raise ValueError('unexpected formula shape: ' + f)


def round_half_up(value, dp):
    d = (Decimal(value.numerator) / Decimal(value.denominator)) if isinstance(value, Fr) \
        else Decimal(repr(float(value)))
    return d.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)


def audit_file(path):
    t = re.sub(r'data:image/[^"]+', '', open(path, encoding='utf-8', errors='replace').read())
    kbds = [html.unescape(re.sub(r'<[^>]+>', '', k)).strip()
            for k in re.findall(r'<span class="kbd">(.*?)</span>', t, re.S)]
    formula = next((k for k in kbds if k.startswith('=')), None)
    pm = re.search(r'<p class="prompt">.*?<b>(.*?)</b>', t, re.S)
    if not pm:
        return ('SKIP', 'no <b> answer in prompt', None, None)
    disp = html.unescape(re.sub(r'<[^>]+>', '', pm.group(1))).strip()
    dm = re.search(r'(-?\d*\.?\d+)\s*$', disp)
    if not dm:
        return ('SKIP', 'no numeric answer in prompt', None, None)
    dispnum = dm.group(1); dp = len(dispnum.split('.')[1]) if '.' in dispnum else 0
    if not formula:
        return ('SKIP', 'no Excel formula found', dispnum, None)
    try:
        correct = round_half_up(eval_excel_formula(formula), dp)
    except Exception as e:
        return ('ERROR', str(e), dispnum, None)
    shown = Decimal(dispnum).quantize(Decimal(1).scaleb(-dp))
    ok = shown == correct
    return ('OK' if ok else 'MISMATCH', formula, dispnum, str(correct))


def main(argv):
    targets = argv[1:] or ['.']
    files = []
    for d in targets:
        files += glob.glob(os.path.join(d, '**', 'Example_*_other_technologies_inline.html'),
                           recursive=True) if os.path.isdir(d) else [d]
    files = sorted(set(files))
    bad = 0
    print(f"Auditing {len(files)} widget(s)\n")
    for f in files:
        status, info, shown, correct = audit_file(f)
        name = os.path.basename(f).replace('_other_technologies_inline.html', '')
        if status == 'MISMATCH':
            bad += 1
            print(f"  MISMATCH  {name}: shown {shown} -> should be {correct}   [{info}]")
        elif status in ('ERROR', 'SKIP'):
            print(f"  {status:8s}  {name}: {info}")
    print(f"\n{'FAIL' if bad else 'PASS'}: {bad} mismatch(es).")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
