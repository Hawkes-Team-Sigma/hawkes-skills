"""The empirical rule: the percentage of a bell-shaped distribution between two values
(BEG 3.2, DBS 4.2, DIS 4.2).

Spec (one entry per question in the spec file):
  {"topic": "empirical_rule",
   "mu": "C", "sd": "D",   # the columns that hold the mean and the standard deviation
   "lo": "E", "hi": "F",   # the two values the question asks between, OR
   "x": "E", "side": "right",   # one value and the side asked for: right (greater than,
                                # at least) or left (less than, no more than)
   "set": "var"}           # optional; the first Set otherwise

For one tail, the RIGHT answer is half the rule's percentage added to or taken from 50%;
the WRONG answers are the rule's percentage itself, both tails together (100% minus it),
and the other side of the value.

The rule gives approximately 68%, 95% and 99.7% within 1, 2 and 3 standard deviations of
the mean. The RIGHT answer is the rule's percentage. The misconceptions are WRONG
answers: the rule's percentage for another number of standard deviations, and the
normal-table area (68.27%, 95.45%, 99.73%), which the question does not ask for.

The rule's conditions (hawkes-beg-authoring-rules 8.0b): the stem states the data are
bell-shaped, and each value is a whole number (1, 2 or 3) of standard deviations from
the mean. Either one failing is an ERROR.
"""
import math
import re
from decimal import Decimal

from qrender import col_index, col_letter, given_fields  # noqa: F401

FAMILY = {'er': 'percentage from the empirical rule'}
RULE = {1: 68, 2: 95, 3: 99.7}


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    return 'er' if 'empirical rule' in t or 'percentage' in t else None


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('−', '-').strip())


def _get(q, row, spec, key):
    sn = spec.get('set') or next(iter(q.sets))
    return _num(q.cell(sn, spec[key], row))


def _k(q, row, spec):
    mu, sd = _get(q, row, spec, 'mu'), _get(q, row, spec, 'sd')
    if 'x' in spec:
        z = (_get(q, row, spec, 'x') - mu) / sd
        return abs(z), abs(z)
    return (mu - _get(q, row, spec, 'lo')) / sd, (_get(q, row, spec, 'hi') - mu) / sd


def _tail(q, row, spec):
    """(right answer, z) for a one-tail question."""
    z = (_get(q, row, spec, 'x') - _get(q, row, spec, 'mu')) / _get(q, row, spec, 'sd')
    k = round(abs(z))
    half = RULE.get(k, 0) / 2
    small = (spec['side'] == 'right') == (z > 0)
    return (50 - half if small else 50 + half), z


def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def quantities(q, row, spec):
    k1, k2 = _k(q, row, spec)
    k = round(k2)
    Q = {}

    def add(name, kind, value, label, fb=False):
        Q[name] = {'family': 'er', 'kind': kind, 'value': Decimal(repr(float(value))), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    if 'x' in spec and k in RULE:
        right, z = _tail(q, row, spec)
        add('tail', 'right', right, 'the empirical rule percentage on one side')
        add('tail_within', 'wrong', RULE[k], 'the percentage within that many standard deviations', fb=True)
        add('tail_both', 'wrong', 100 - RULE[k], 'both tails together', fb=True)
        add('tail_other', 'wrong', 100 - right, 'the other side of the value', fb=True)
        add('table', 'wrong', 100 * (1 - _phi(z)) if spec['side'] == 'right' else 100 * _phi(z),
            'the normal-table area in place of the empirical rule')
        return Q
    if k in RULE:
        add('rule', 'right', RULE[k], 'the empirical rule percentage')
        for j, p in RULE.items():
            if j != k:
                add('rule_%d' % j, 'wrong', p, 'the empirical rule percentage for %d standard deviation%s'
                    % (j, '' if j == 1 else 's'), fb=True)
    add('table', 'wrong', 100 * (_phi(k2) - _phi(-k1)), 'the normal-table area in place of the empirical rule')
    Q['table']['tags'].add('precision')  # a rounding slip, not a wrong method
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def check_version(q, row, spec):
    out = []
    k1, k2 = _k(q, row, spec)
    for name, k in ((('the value', k1),) if 'x' in spec else (('the lower value', k1), ('the upper value', k2))):
        if abs(k - round(k)) > 1e-9 or round(k) not in RULE:
            out.append(('ERROR', 'er-not-whole-k', 'data',
                        'the empirical rule needs whole numbers of standard deviations, but %s is %.4f standard '
                        'deviations from the mean.' % (name, k)))
    stem = ' '.join(q.render(f, row) for f in given_fields(q))
    if not re.search(r'bell[- ]shaped|approximately normal|normally distributed|normal distribution', stem, re.I):
        out.append(('ERROR', 'er-no-shape', 'stem', 'the stem never says the data are bell-shaped, so the empirical rule '
                    'does not apply.'))
    return out


def load(q, row, spec):
    """Every version asks for one percentage from whole-number standard deviations."""
    if 'x' in spec:
        return {}
    k1, k2 = _k(q, row, spec)
    return {'symmetric interval': abs(k1 - k2) < 1e-9}
