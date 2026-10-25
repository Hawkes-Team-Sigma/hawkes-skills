"""The coefficient of variation of two data sets, and which set has the larger (or smaller)
spread (BEG 3.2, DBS 4.2).

Spec (one entry per question in the spec file):
  {"topic": "two_set_cv",
   "a": "B:O",             # the columns that hold Data Set A
   "b": "P:Z",             # the columns that hold Data Set B
   "set": "var"}           # optional; the first Set otherwise

Every route gives the same CV: the book's formula, CV = s / x-bar * 100%, and every
technology, which only shows the mean and the standard deviation to more or fewer places.
The misconceptions are WRONG answers: the mean divided by the standard deviation, the
population standard deviation, the ratio not multiplied by 100, and the CV worked from a
mean and standard deviation rounded to one decimal place before dividing.

The coefficient of variation needs ratio data (hawkes-beg-authoring-rules 8.0a): a value
below zero, or a mean that is not above zero, is an ERROR.
"""
import math
import re
from decimal import Decimal

from qrender import col_index, col_letter, shown_data  # noqa: F401

FAMILY = {'cv2': 'coefficient of variation of each data set'}


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    if 'coefficient of variation' in t or re.search(r'\bcv\b', t):
        return 'cv2'
    return None


def D(x):
    return Decimal(repr(float(x)))


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('−', '-').replace('{', '').replace('}', '').strip())


def _set(q, row, spec, which):
    sn = spec.get('set') or next(iter(q.sets))
    a, b = spec[which].split(':')
    return [_num(q.cell(sn, col_letter(i), row)) for i in range(col_index(a), col_index(b) + 1)]


def _stats(x):
    n = len(x)
    m = sum(x) / n
    ss = sum((v - m) ** 2 for v in x)
    return n, m, math.sqrt(ss / (n - 1)), math.sqrt(ss / n)


_cache = {}


def quantities(q, row, spec):
    key = (id(q), row)
    if key in _cache:
        return _cache[key]
    A, B = _stats(_set(q, row, spec, 'a')), _stats(_set(q, row, spec, 'b'))
    Q = {}

    def addt(name, kind, f, label, fb=False):
        Q[name] = {'family': 'cv2', 'kind': kind, 'value': (D(f(*A)), D(f(*B))), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    addt('cv', 'right', lambda n, m, s, p: 100 * s / m, 'the coefficients of variation')
    addt('cv_rev', 'wrong', lambda n, m, s, p: 100 * m / s, 'the mean divided by the standard deviation', fb=True)
    addt('cv_pop', 'wrong', lambda n, m, s, p: 100 * p / m, 'the coefficients of variation with the population standard deviation', fb=True)
    addt('cv_frac', 'wrong', lambda n, m, s, p: s / m, 'the ratio not multiplied by 100', fb=True)
    addt('cv_rounded', 'wrong', lambda n, m, s, p: 100 * round(s, 1) / round(m, 1),
         'the coefficients of variation from a mean and standard deviation rounded to one decimal place', fb=True)
    _cache[key] = Q
    return Q


def check_choice(q, row, unit, spec, lab):
    """Which data set has the larger (or smaller) spread: the keyed choice must be the set
    with the larger (or smaller) coefficient of variation."""
    ans = unit.get('answers') or []
    texts = [q.render(a.get('text') or '', row).strip() for a in ans]
    if not any(re.fullmatch(r'Data Set [AB]', t) for t in texts):
        return None
    ask = q.render(unit.get('questionStatement') or '', row).lower()
    larger = 'larger' in ask
    if not larger and 'smaller' not in ask:
        return [('WARN', 'spread-ask-unclear', 'the part does not say larger or smaller spread.')]
    cvA, cvB = quantities(q, row, spec)['cv']['value']
    if cvA == cvB:
        return [('ERROR', 'cv-tie', 'the two coefficients of variation are equal, so neither set has the larger spread.')]
    want = 'Data Set A' if (cvA > cvB) == larger else 'Data Set B'
    keyed = [t for t, a in zip(texts, ans) if (a.get('credit') or 0) >= 100]
    out = []
    if keyed != [want]:
        out.append(('ERROR', 'wrong-key', 'the keyed choice is not the set with the %s coefficient of variation.'
                    % ('larger' if larger else 'smaller'), f'key {keyed}, CVs {cvA:.4f} and {cvB:.4f}'))
    if round(cvA, 1) == round(cvB, 1):
        out.append(('WARN', 'cv-tie-rounded', 'the two coefficients of variation are equal at one decimal place, '
                    'so a student comparing the rounded answers cannot decide.'))
    return out


def check_version(q, row, spec):
    out = []
    a, b = _set(q, row, spec, 'a'), _set(q, row, spec, 'b')
    shown = [_num(t) for t in shown_data(q, row)]
    if shown and sorted(shown) != sorted(a + b):
        out.append(('ERROR', 'data-not-shown', 'stem',
                    'the data tables do not show the data the answers are worked out from.',
                    f'they show {len(shown)} values, the answers use {len(a) + len(b)}'))
    for name, x in (('Data Set A', a), ('Data Set B', b)):
        if min(x) < 0 or sum(x) <= 0:
            out.append(('ERROR', 'cv-not-ratio', 'data',
                        'the coefficient of variation needs ratio data, but %s has a value below zero or a mean '
                        'that is not above zero.' % name, f'smallest value {min(x)}'))
    return out


def load(q, row, spec):
    """What makes one version more work than another (see check_load in the practice student)."""
    return {'number of data values in Data Set A': len(_set(q, row, spec, 'a')),
            'number of data values in Data Set B': len(_set(q, row, spec, 'b'))}
