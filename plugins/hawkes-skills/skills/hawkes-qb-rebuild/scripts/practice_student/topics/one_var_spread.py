"""Measures of dispersion for one data set: sample variance, sample standard deviation,
range, and the population versions (BEG 3.2, DBS 4.2, DIS 4.2).

Spec (one entry per question in the spec file):
  {"topic": "one_var_spread",
   "data": "A:G",          # the columns that hold the data values
   "set": "var"}           # optional; the first Set otherwise

Every route gives the same value here (the book's formula and every technology), so
the RIGHT answer per quantity is one value; technology only shows more digits. Known
misconceptions are WRONG answers: dividing by n in place of n - 1 (and the reverse for a
population question), the sum of squared deviations not divided, the variance in place
of the standard deviation, the mean absolute deviation, squaring the data values in place
of their deviations, and the range subtracted in reverse.
"""
import math
import re
from decimal import Decimal

from qrender import col_index, col_letter, shown_data  # noqa: F401

FAMILY = {'var': 'sample variance', 'sd': 'sample standard deviation', 'range': 'range',
          'pvar': 'population variance', 'psd': 'population standard deviation', 'mean': 'mean'}

TEXT_FAMILY = [
    ('pvar', r'population variance'),
    ('psd', r'population standard deviation'),
    ('var', r'sample variance|\bvariance\b'),
    ('sd', r'sample standard deviation|standard deviation'),
    ('range', r'\brange\b'),
    ('mean', r'\bmean\b'),
]


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, t):
            return fam
    return None


def D(x):
    return Decimal(repr(float(x)))


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('−', '-').replace('{', '').replace('}', '').strip())


def data(q, row, spec):
    sn = spec.get('set') or next(iter(q.sets))
    a, b = spec['data'].split(':')
    return [_num(q.cell(sn, col_letter(i), row)) for i in range(col_index(a), col_index(b) + 1)]


_cache = {}


def quantities(q, row, spec):
    key = (id(q), row)
    if key in _cache:
        return _cache[key]
    x = data(q, row, spec)
    n = len(x)
    m = sum(x) / n
    ss = sum((v - m) ** 2 for v in x)
    Q = {}

    def add(name, fam, kind, value, label, fb=False):
        Q[name] = {'family': fam, 'kind': kind, 'value': D(value), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    add('var', 'var', 'right', ss / (n - 1), 'the sample variance')
    add('var_n', 'var', 'wrong', ss / n, 'the variance divided by n (the population variance)', fb=True)
    add('var_ss', 'var', 'wrong', ss, 'the sum of the squared deviations, not divided', fb=True)
    add('var_raw', 'var', 'wrong', sum(v * v for v in x) / (n - 1), 'the squared data values in place of the squared deviations')
    add('sd', 'sd', 'right', math.sqrt(ss / (n - 1)), 'the sample standard deviation')
    add('sd_var', 'sd', 'wrong', ss / (n - 1), 'the sample variance (no square root)', fb=True)
    add('sd_n', 'sd', 'wrong', math.sqrt(ss / n), 'the standard deviation divided by n (the population value)', fb=True)
    add('sd_mad', 'sd', 'wrong', sum(abs(v - m) for v in x) / n, 'the mean absolute deviation', fb=True)
    add('range', 'range', 'right', max(x) - min(x), 'the range')
    add('range_rev', 'range', 'wrong', min(x) - max(x), 'the range subtracted in reverse', fb=True)
    add('range_sum', 'range', 'wrong', max(x) + min(x), 'the largest plus the smallest value')
    add('pvar', 'pvar', 'right', ss / n, 'the population variance')
    add('pvar_s', 'pvar', 'wrong', ss / (n - 1), 'the variance divided by n - 1 (the sample variance)', fb=True)
    add('psd', 'psd', 'right', math.sqrt(ss / n), 'the population standard deviation')
    add('psd_s', 'psd', 'wrong', math.sqrt(ss / (n - 1)), 'the standard deviation divided by n - 1 (the sample value)', fb=True)
    add('mean', 'mean', 'right', m, 'the mean')
    _cache[key] = Q
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def _shown(q, row):
    return shown_data(q, row)


def check_version(q, row, spec):
    """A version whose sample variance and standard deviation round to the same value lets
    a student who forgets the square root be graded right."""
    out = []
    shown = [_num(t) for t in _shown(q, row)]
    x = data(q, row, spec)
    if shown and sorted(shown) != sorted(x):
        out.append(('ERROR', 'data-not-shown', 'stem',
                    'the data table does not show the data the answers are worked out from.',
                    f'it shows {len(shown)} values, the answers use {len(x)}'))
    Q = quantities(q, row, spec)
    v, s = Q['var']['value'], Q['sd']['value']
    for p in (0, 1, 2):
        qv = Decimal(1).scaleb(-p)
        if round(v, p) == round(s, p) and v != 0:
            out.append(('WARN', 'var-equals-sd', 'data',
                        'the sample variance and standard deviation are equal at %d decimal places, so the '
                        'missing square root cannot be told apart.' % p, f'{v.quantize(qv)} and {s.quantize(qv)}'))
            break
    return out


def load(q, row, spec):
    """What makes one version more work than another (see check_load in the practice student)."""
    x = data(q, row, spec)
    n = len(x)
    m = sum(x) / n
    return {'number of data values': n,
            'mean is a whole number': abs(m - round(m)) < 1e-9}
