"""Critical values and inverse normal: FINDZ (z for an area, a score for a percentile, the
standard deviation from a percentile) and FINDT (t for an area and degrees of freedom).

No role search: each template states its inputs in fixed words, read here directly."""
import math
import re

from scipy import stats

import cilib
from harness import numbers, rhu

EXES = ['FINDZ', 'FINDT']
ROLES = []
OPTIONAL = []
CONTEXT = {}

N = stats.norm


def source(seed):
    return cilib.all_text(seed)


def prepare(i, seed):
    return {}


def plausible(i):
    return True


def score(i, seed):
    return 0


def z_area_table(p):
    """The table route for an inverse lookup: the two-place z whose table area is closest."""
    z = N.ppf(p)
    best = None
    for zz in (math.floor(z * 100) / 100, math.ceil(z * 100) / 100):
        a = rhu(N.cdf(zz), 4)
        d = abs(a - p)
        if best is None or d < best[0] - 1e-12:
            best = (d, zz)
    return best[1]


def zq(p, route):
    if route == 'tech':
        return N.ppf(p)
    if route in ('table', 'sym'):
        return z_area_table(p)
    return -z_area_table(1 - p)          # 'mirror': the table read on the other side, sign flipped


def num(s):
    return float(s.replace(',', ''))


def findz(seed, route):
    t = cilib.all_text(seed)
    tl = t.lower()
    if 'half the area' in tl:
        return (0.0,)
    m = re.search(r'such that (\d*\.?\d+) of the area lies (to the left of|to the right of|between)', tl)
    if m:
        a = float(m.group(1))
        if m.group(2) == 'to the left of':
            return (zq(a, route),)
        if m.group(2) == 'to the right of':
            return (zq(1 - a, route),)
        return (zq((1 + a) / 2, route),)
    m = re.search(r'mean of ([\d.,]+)[^.]*?(?:and )?(\d+(?:\.\d+)?)\s*(?:%|percent) of the scores are (above|below) ([\d.,]+)', tl)
    if m and 'standard deviation' in tl:
        mu, p, side, x = num(m.group(1)), float(m.group(2)) / 100, m.group(3), num(m.group(4))
        z = zq(1 - p if side == 'above' else p, route)
        return ((x - mu) / z,)
    m = re.search(r'mean of ([\d.,]+)[^.]*?standard deviation of ([\d.,]+)', tl)
    if not m:
        return None
    mu, sd = num(m.group(1)), num(m.group(2))
    x = lambda p: mu + zq(p, route) * sd
    m2 = re.search(r'top (\d+(?:\.\d+)?)\s*%.*minimum score required for (?!an? [a-f] grade)', tl, re.S)
    if m2:
        return (x(1 - float(m2.group(1)) / 100),)
    m2 = re.search(r'separate the top (\d+(?:\.\d+)?)\s*% and the bottom (\d+(?:\.\d+)?)\s*%', tl)
    if m2:
        if route == 'sym':                 # one table z used on both sides: mean -/+ z sd
            z = z_area_table(1 - float(m2.group(1)) / 100)
            return (mu - z * sd, mu + z * sd)
        return (x(float(m2.group(2)) / 100), x(1 - float(m2.group(1)) / 100))
    m2 = re.search(r'(minimum score|maximum score|numerical limits) (?:required )?for an? ([a-f]) grade', tl)
    if m2:
        line = re.search(r'\n\s*' + m2.group(2) + r':([^\n]*)', tl)
        if not line:
            return None
        L = line.group(1)
        lo = hi = None
        a = re.search(r'^\s*top (\d+(?:\.\d+)?)\s*%', L)
        if a:
            lo = x(1 - float(a.group(1)) / 100)
        a = re.search(r'below the top (\d+(?:\.\d+)?)\s*% and above the bottom (\d+(?:\.\d+)?)\s*%', L)
        if a:
            lo, hi = x(float(a.group(2)) / 100), x(1 - float(a.group(1)) / 100)
        a = re.search(r'^\s*bottom (\d+(?:\.\d+)?)\s*%', L)
        if a:
            hi = x(float(a.group(1)) / 100)
        if m2.group(1) == 'minimum score':
            return (lo,) if lo is not None else None
        if m2.group(1) == 'maximum score':
            return (hi,) if hi is not None else None
        return (lo, hi) if lo is not None and hi is not None else None
    return None


def findt(seed, p, route):
    stem = (seed['parts'][0]['q'] or '').lower()
    m = re.search(r'degrees of freedom equals (\d+)', cilib.part_text(p).lower())
    if not m:
        return None
    df = int(m.group(1))
    q = lambda a: stats.t.ppf(a, df)
    m = re.search(r'(\d*\.\d+) of the area under the curve is to the (right|left) of t', stem)
    if m:
        a = float(m.group(1))
        v = q(1 - a) if m.group(2) == 'right' else q(a)
    else:
        m = re.search(r'between - \| t \| and \| t \| equals (\d*\.\d+)', stem)
        if m:
            v = q((1 + float(m.group(1))) / 2)
        else:
            m = re.search(r'left of - \| t \| plus the area to the right of \| t \| equals (\d*\.\d+)', stem)
            if not m:
                return None
            v = q(1 - float(m.group(1)) / 2)
    return (v,)


def grade(i, seed):
    out = []
    exe = seed.get('_exe')
    for p in seed['parts']:
        key = p['key']
        if key.startswith('Display') or 'graph' in cilib.part_text(p).lower():
            out.append(('skip', 'graph part'))
            continue
        if exe == 'FINDT':
            v = findt(seed, p, 'tech')
            cands = {'tech': v}
        else:
            v = findz(seed, 'tech')
            cands = {'tech': v, 'table': findz(seed, 'table'), 'mirrored table': findz(seed, 'mirror'),
                     'symmetric table': findz(seed, 'sym')}
        if v is None:
            out.append(('skip', 'not read: ' + cilib.all_text(seed)[:80]))
            continue
        out.append(cilib.judge(cands, key))
    return out
