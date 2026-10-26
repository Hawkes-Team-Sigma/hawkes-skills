"""Grouped data: the sample mean, variance and standard deviation of a frequency
distribution (BEG 3.2, DBS 4.2, DIS 4.2).

Spec (one entry per question in the spec file):
  {"topic": "grouped_spread",
   "lo": ["C", "F", ...],  # the columns that hold each class's lower limit
   "hi": ["D", "G", ...],  # ... upper limit
   "f":  ["E", "H", ...],  # ... frequency
   "set": "var"}           # optional; the first Set otherwise

Each class is represented by its midpoint, (lower + upper) / 2. Every route gives the same
value (the definition and the book's shortcut formula), so the RIGHT answer per quantity
is one value. The misconceptions are WRONG answers: the population versions (dividing by
n), the standard deviation for the variance and the reverse, a class limit in place of the
midpoint, and the square root of a rounded variance.
"""
import math
from decimal import Decimal, ROUND_HALF_UP

FAMILY = {'gmean': 'sample mean of grouped data', 'gvar': 'sample variance of grouped data',
          'gsd': 'sample standard deviation of grouped data'}


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    if 'variance' in t:
        return 'gvar'
    if 'standard deviation' in t:
        return 'gsd'
    if 'mean' in t:
        return 'gmean'
    return None


def _num(v):
    return float(str(v).replace(',', '').replace('−', '-').strip())


def _table(q, row, spec):
    sn = spec.get('set') or next(iter(q.sets))
    col = lambda c: _num(q.cell(sn, c, row))
    return [col(c) for c in spec['lo']], [col(c) for c in spec['hi']], [col(c) for c in spec['f']]


def _stats(xs, f):
    n = sum(f)
    m = sum(a * b for a, b in zip(f, xs)) / n
    ss = sum(fi * (x - m) ** 2 for fi, x in zip(f, xs))
    return n, m, ss


def quantities(q, row, spec):
    lo, hi, f = _table(q, row, spec)
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    n, m, ss = _stats(mid, f)
    _, mlo, sslo = _stats(lo, f)
    var, pvar = ss / (n - 1), ss / n
    Q = {}

    def add(name, fam, kind, value, label, fb=False):
        Q[name] = {'family': fam, 'kind': kind, 'value': Decimal(repr(float(value))), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    add('gmean', 'gmean', 'right', m, 'the sample mean')
    add('gmean_lo', 'gmean', 'wrong', mlo, 'the mean of the lower class limits in place of the midpoints')
    add('gvar', 'gvar', 'right', var, 'the sample variance')
    add('gvar_n', 'gvar', 'wrong', pvar, 'the variance divided by n (the population variance)', fb=True)
    add('gvar_sd', 'gvar', 'wrong', math.sqrt(var), 'the standard deviation in place of the variance', fb=True)
    add('gvar_lo', 'gvar', 'wrong', sslo / (n - 1), 'the lower class limits in place of the midpoints')
    add('gsd', 'gsd', 'right', math.sqrt(var), 'the sample standard deviation')
    add('gsd_var', 'gsd', 'wrong', var, 'the sample variance (no square root)', fb=True)
    add('gsd_n', 'gsd', 'wrong', math.sqrt(pvar), 'the population standard deviation')
    rv = float(Decimal(repr(var)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
    add('gsd_rounded', 'gsd', 'wrong', math.sqrt(rv), 'the square root of the rounded variance')
    Q['gsd_rounded']['tags'].add('precision')  # a rounding slip, not a wrong method
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def check_version(q, row, spec):
    out = []
    lo, hi, f = _table(q, row, spec)
    widths = {round(b - a, 9) for a, b in zip(lo, hi)}
    if len(widths) > 1:
        out.append(('WARN', 'class-width', 'data', 'the classes are not all the same width.', str(sorted(widths))))
    if any(lo[j + 1] <= hi[j] for j in range(len(lo) - 1)):
        out.append(('ERROR', 'class-overlap', 'data', 'two classes overlap.'))
    return out


def load(q, row, spec):
    """Every version has the same number of classes."""
    lo, hi, f = _table(q, row, spec)
    return {'number of classes': len(lo)}
