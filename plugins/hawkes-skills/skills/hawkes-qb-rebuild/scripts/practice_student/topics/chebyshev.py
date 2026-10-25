"""Chebyshev's Theorem: the minimum percentage of data values between two values the same
number of standard deviations either side of the mean (BEG 3.2, DBS 4.2, DIS 4.2).

Spec (one entry per question in the spec file):
  {"topic": "chebyshev",
   "mu": "E", "sd": "F",   # the columns that hold the mean and the standard deviation
   "lo": "G", "hi": "H",   # the two values
   "set": "var"}           # optional; the first Set otherwise

The theorem works for ANY distribution: at least (1 - 1/k^2) * 100% of the data values
lie within k standard deviations of the mean, for k greater than 1. The RIGHT answer is
that minimum. The misconceptions are WRONG answers: the empirical rule's percentage, 1/k^2
not subtracted from 1, and k not squared (1 - 1/k).

The theorem's conditions (hawkes-beg-authoring-rules 8.0b): k is greater than 1, the two
values are the same number of standard deviations from the mean, and the question asks
for a minimum ("minimum", "at least"). Any of these failing is an ERROR.
"""
import re
from decimal import Decimal

from qrender import given_fields  # noqa: F401

FAMILY = {'cheb': "minimum percentage from Chebyshev's Theorem"}
EMPIRICAL = {1: 68, 2: 95, 3: 99.7}


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    return 'cheb' if 'chebyshev' in t or 'percentage' in t else None


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('−', '-').strip())


def _get(q, row, spec, key):
    sn = spec.get('set') or next(iter(q.sets))
    return _num(q.cell(sn, spec[key], row))


def _k(q, row, spec):
    mu, sd = _get(q, row, spec, 'mu'), _get(q, row, spec, 'sd')
    return (mu - _get(q, row, spec, 'lo')) / sd, (_get(q, row, spec, 'hi') - mu) / sd


def quantities(q, row, spec):
    k1, k = _k(q, row, spec)
    Q = {}

    def add(name, kind, value, label, fb=False):
        Q[name] = {'family': 'cheb', 'kind': kind, 'value': Decimal(repr(float(value))), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    if k > 1:
        add('cheb', 'right', (1 - 1 / k ** 2) * 100, "the minimum percentage from Chebyshev's Theorem")
        add('cheb_inv', 'wrong', 100 / k ** 2, '1/k^2 not subtracted from 1', fb=True)
        add('cheb_lin', 'wrong', (1 - 1 / k) * 100, 'k not squared', fb=True)
    if round(k) in EMPIRICAL and abs(k - round(k)) < 1e-9:
        add('cheb_er', 'wrong', EMPIRICAL[round(k)], "the empirical rule's percentage", fb=True)
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def check_version(q, row, spec):
    out = []
    k1, k2 = _k(q, row, spec)
    if abs(k1 - k2) > 1e-9:
        out.append(('ERROR', 'cheb-not-symmetric', 'data', 'the two values are not the same number of standard deviations '
                    'from the mean.', f'{k1:.4f} and {k2:.4f}'))
    if k2 <= 1:
        out.append(('ERROR', 'cheb-k', 'data', "Chebyshev's Theorem needs k greater than 1.", f'k = {k2:.4f}'))
    stem = ' '.join(q.render(f, row) for f in given_fields(q))
    if not re.search(r'\bminimum\b|\bat least\b', stem, re.I):
        out.append(('ERROR', 'cheb-not-minimum', 'stem', "Chebyshev's Theorem gives a minimum, but the question does not ask "
                    'for one.'))
    return out


def load(q, row, spec):
    """Every version applies the theorem once to whole-number k."""
    k1, k2 = _k(q, row, spec)
    return {'whole number of standard deviations': abs(k2 - round(k2)) < 1e-9}
