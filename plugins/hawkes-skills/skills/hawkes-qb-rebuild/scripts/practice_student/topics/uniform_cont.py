"""The continuous uniform distribution on [a, b] (DIS 4e 8.1, Formula box p. 389 and
Example 8.1.1): mean (a + b)/2, standard deviation (b - a)/sqrt(12), and a probability as
the area of a rectangle, (width of the sub-interval)/(b - a).

Spec, mean and standard deviation (one question, two parts):
  {"topic": "uniform_mean_sd", "a": "C", "b": "D", "unit": "B"}
Spec, a probability:
  {"topic": "uniform_prob", "a": "B", "b": "C", "x1": "E", ["x2": "F",]
   "event": "lt" | "gt" | "between" | "outside", "unit": "D", "rel": "L"}
   rel: optional column holding the = / approximately sign printed before the answer.

Inputs are read from the cells the stem prints, and check_version confirms the stem
really prints them. Every route (formula by hand, any technology) gives the same value,
so there is one RIGHT answer per quantity. WRONG answers are real misconceptions:
  mean: a + b not halved, the width b - a, half the width, the standard deviation
  sd:   width/12, the variance (b - a)^2/12, (a + b)/sqrt(12), half the width, width/sqrt(12)
        with the root left off the width, sqrt of the width over 12
  probability: the other side, the threshold over the width (no subtraction), over the
        upper bound in place of the width, the density 1/(b - a), the middle piece when the
        outside is asked (and the reverse), one tail only, the two tails multiplied.
"""
import re
from decimal import Decimal

from qrender import given_fields, settings, boxes
from .gate_common import D, dcell, cell, render_safe, is_half, stray_numbers, answer_findings, genfb_findings, rq, numbers

TOPIC_NAMES = ('uniform_mean_sd', 'uniform_prob')
FAMILY = {'mean': 'mean of the uniform distribution', 'sd': 'standard deviation of the uniform distribution',
          'p': 'uniform probability'}
SQ12 = Decimal(12).sqrt()


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    if 'standard deviation' in t:
        return 'sd'
    if 'mean' in t:
        return 'mean'
    if 'probability' in t:
        return 'p'
    return None


def _inputs(q, row, spec):
    a, b = dcell(q, row, spec, 'a'), dcell(q, row, spec, 'b')
    x1 = dcell(q, row, spec, 'x1') if 'x1' in spec else None
    x2 = dcell(q, row, spec, 'x2') if 'x2' in spec else None
    return a, b, x1, x2


def _right_p(spec, a, b, x1, x2):
    w = b - a
    ev = spec['event']
    if ev == 'lt':
        return (x1 - a) / w
    if ev == 'gt':
        return (b - x1) / w
    if ev == 'between':
        return (x2 - x1) / w
    return 1 - (x2 - x1) / w


def quantities(q, row, spec):
    a, b, x1, x2 = _inputs(q, row, spec)
    w = b - a
    Q = {}

    def add(name, fam, kind, value, label, fb=False):
        Q[name] = {'family': fam, 'kind': kind, 'value': D(value), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    if spec['topic'] == 'uniform_mean_sd':
        add('mean', 'mean', 'right', (a + b) / 2, 'the mean (a + b)/2')
        add('mean_sum', 'mean', 'wrong', a + b, 'a + b not divided by 2', True)
        add('mean_width', 'mean', 'wrong', w, 'the width b - a in place of the midpoint', True)
        add('mean_half', 'mean', 'wrong', w / 2, 'half the width (b - a)/2', True)
        add('mean_sd', 'mean', 'wrong', w / SQ12, 'the standard deviation in place of the mean')
        add('sd', 'sd', 'right', w / SQ12, 'the standard deviation (b - a)/sqrt(12)')
        add('sd_12', 'sd', 'wrong', w / 12, 'the width divided by 12, not by sqrt(12)', True)
        add('sd_var', 'sd', 'wrong', w * w / 12, 'the variance (b - a)^2/12', True)
        add('sd_sum', 'sd', 'wrong', (a + b) / SQ12, '(a + b)/sqrt(12), the sum in place of the width', True)
        add('sd_half', 'sd', 'wrong', w / 2, 'half the width')
        add('sd_rootw', 'sd', 'wrong', (w / 12).sqrt(), 'sqrt((b - a)/12), the width not squared')
        return Q
    ev = spec['event']
    r = _right_p(spec, a, b, x1, x2)
    add('p', 'p', 'right', r, 'the uniform probability (sub-interval width)/(b - a)')
    add('p_density', 'p', 'wrong', 1 / w, 'the height 1/(b - a) of the density, not the area')
    if ev in ('lt', 'gt'):
        other = 1 - r
        add('p_other', 'p', 'wrong', other, 'the other side of the threshold', True)
        add('p_x_over_w', 'p', 'wrong', x1 / w, 'the threshold over the width, the lower bound not subtracted', True)
        num = (x1 - a) if ev == 'lt' else (b - x1)
        add('p_over_b', 'p', 'wrong', num / b, 'divided by the upper bound in place of the width', True)
        add('p_x_over_b', 'p', 'wrong', x1 / b, 'the threshold over the upper bound')
    elif ev == 'between':
        add('p_below_hi', 'p', 'wrong', (x2 - a) / w, 'below the upper value only', True)
        add('p_above_lo', 'p', 'wrong', (b - x1) / w, 'above the lower value only', True)
        add('p_over_b', 'p', 'wrong', (x2 - x1) / b, 'divided by the upper bound in place of the width', True)
        add('p_outside', 'p', 'wrong', 1 - r, 'outside the two values (the complement)')
    else:
        mid = (x2 - x1) / w
        lo, hi = (x1 - a) / w, (b - x2) / w
        add('p_middle', 'p', 'wrong', mid, 'the middle piece, not the outside', True)
        add('p_lo', 'p', 'wrong', lo, 'the lower tail only', True)
        add('p_hi', 'p', 'wrong', hi, 'the upper tail only', True)
        add('p_times', 'p', 'wrong', lo * hi, 'the two tails multiplied (and in place of or)')
        add('p_over_b', 'p', 'wrong', 1 - (x2 - x1) / b, 'the middle over the upper bound, then from 1')
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def _fmt(v):
    v = D(v).normalize()
    return format(v, 'f')


def _stem(q, row):
    return ' '.join(q.render(f, row) for f in [q.d.get('questionHeader')] + given_fields(q) if f)


def check_version(q, row, spec):
    out = []
    a, b, x1, x2 = _inputs(q, row, spec)
    unit = (cell(q, row, spec, 'unit') or '').strip() if 'unit' in spec else ''
    stem = _stem(q, row)
    flat = re.sub(r'\s+', ' ', stem)
    # a cell over 9,999 is written 54{,}000 (house rule) and shows as 54,000: compare digits only. The cell
    # values are read by D(), which already drops the {,}.
    flat = re.sub(r'(?<=\d)(?:\{,\}|,)(?=\d{3}(?!\d))', '', flat)
    if a >= b:
        out.append(('ERROR', 'unif-ab', 'data', 'the lower bound is not below the upper bound.', '%s, %s' % (a, b)))
    pat = r'between %s %s and %s %s' % (re.escape(_fmt(a)), re.escape(unit), re.escape(_fmt(b)), re.escape(unit))
    if not re.search(pat, flat):
        out.append(('ERROR', 'unif-stem-ab', 'stem', 'the stem does not print the interval the calculator used.',
                    'expected "between %s %s and %s %s"' % (_fmt(a), unit, _fmt(b), unit)))
    if spec['topic'] == 'uniform_prob':
        ev = spec['event']
        for x in (x1, x2):
            if x is not None and not (a < x < b):
                out.append(('ERROR', 'unif-x-outside', 'data', 'a threshold lies outside the interval.', str(x)))
        if x2 is not None and not x1 < x2:
            out.append(('ERROR', 'unif-x-order', 'data', 'the two values are not in order.', '%s, %s' % (x1, x2)))
        want = {'lt': r'less than %s %s' % (re.escape(_fmt(x1)), re.escape(unit)),
                'gt': r'more than %s %s' % (re.escape(_fmt(x1)), re.escape(unit)),
                'between': r'between %s %s and %s %s' % (re.escape(_fmt(x1)), re.escape(unit), re.escape(_fmt(x2 or 0)), re.escape(unit)),
                'outside': r'less than %s %s or more than %s %s' % (re.escape(_fmt(x1)), re.escape(unit), re.escape(_fmt(x2 or 0)), re.escape(unit))}[ev]
        if not re.search(want, flat):
            out.append(('ERROR', 'unif-stem-event', 'stem', 'the stem does not ask for the event the calculator used.',
                        'expected "%s"' % want.replace('\\', '')))
        r = _right_p(spec, a, b, x1, x2)
        if is_half(r, 4):
            out.append(('WARN', 'rounding-boundary', 'Part 1', 'the exact answer lies on the four-place rounding boundary; '
                        'half up gives the key, but a student or tool that rounds half to even or cuts off the digit '
                        'is graded wrong.', '%s exactly, key %s' % (_fmt(r), rq(r, 4))))
        if 'rel' in spec:
            rel = (cell(q, row, spec, 'rel') or '').strip()
            exact = rq(r, 4) == r
            if exact and rel not in ('=',):
                out.append(('WARN', 'rel-sign', 'Solution', 'the answer is exact but the Solution prints an '
                            'approximately-equal sign.', '%s %s' % (rel, _fmt(r))))
            if not exact and rel == '=':
                out.append(('ERROR', 'rel-sign', 'Solution', 'the answer is rounded but the Solution prints "=".',
                            '%s rounds to %s' % (_fmt(r), rq(r, 4))))
        st = q.steps[0]
        sol = render_safe(q, st.get('solution'), row)
        allowed = [a, b, x1, x2 or a, 1, rq(r, 4), r, b - a]
        bad = stray_numbers(sol, allowed)
        if bad:
            out.append(('ERROR', 'sol-number', 'Part 1 solution', 'the Solution prints a number that no step of '
                        'this version produces.', ', '.join(map(str, bad))))
        if rq(r, 4) not in numbers(sol[-200:]):
            out.append(('ERROR', 'sol-answer', 'Part 1 solution', 'the Solution does not end on the computed answer.',
                        str(rq(r, 4))))
    else:
        mean, sd = (a + b) / 2, (b - a) / SQ12
        for lab, st, val, dp, allowed in (('Part 1', q.steps[0], mean, None, [a, b, a + b, 2]),
                                          ('Part 2', q.steps[1], sd, 4, [a, b, b - a, 12])):
            sol = render_safe(q, st.get('solution'), row)
            da = int(str((st.get('metadata') or {}).get('DecimalAccuracy') or 6))
            shown = rq(val, dp) if dp is not None else val
            if dp is None and val != val.to_integral_value() and da == 0:
                out.append(('ERROR', 'mean-da', lab, 'the mean has decimals but the step grades to a whole number.',
                            _fmt(val)))
            allowed = allowed + [shown]
            bad = stray_numbers(sol, allowed)
            if bad:
                out.append(('ERROR', 'sol-number', lab + ' solution', 'the Solution prints a number that no step of '
                            'this version produces.', ', '.join(map(str, bad))))
            if D(shown) not in numbers(sol[-160:]):
                out.append(('ERROR', 'sol-answer', lab + ' solution', 'the Solution does not end on the computed answer.',
                            _fmt(shown)))
            if dp and is_half(val, dp):
                out.append(('WARN', 'rounding-boundary', lab, 'the exact answer lies on the rounding boundary.', _fmt(val)))
    out += answer_findings(q, row)
    if row == 0:
        out += genfb_findings(q)
    return out


def load(q, row, spec):
    return {}
