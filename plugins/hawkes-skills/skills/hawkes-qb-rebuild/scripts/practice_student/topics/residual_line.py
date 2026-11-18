"""The residual (error) of one case from a given regression line (DIS 4e 5.2, Table 5.2.1:
error = observed y - predicted y).

Spec:
  {"topic": "residual", "x": "G",
   "mistakes": ["reverse", "predicted", ...],   the wrong answers the question claims to
                                                catch with its own feedback
   "score_max": 100}                            optional: the response is a score out of this
The line (intercept, sign, slope) is read from the stem as the student sees it,
"y^ = b0 + b1x" or "y^ = b0 - b1x"; the data table is read from the stem; the case's x is
the spec column, and check_version confirms the stem names it. y is the table's y for that x.

RIGHT: y - (b0 + b1 x), kept at full accuracy and rounded once.
WRONG: predicted minus observed (reverse), the predicted value itself, the intercept left
out (y - b1 x), the slope's sign flipped, the slope term left out (y - b0), the predicted
value rounded to a whole number before subtracting (round_whole).
RISK (reported by check_version, not graded): the predicted value rounded to the key's
places before subtracting (a dollar amount rounded to cents), and a residual that lies
exactly on the key's rounding boundary.
"""
import re
from decimal import Decimal

from qrender import given_fields, settings, boxes, accepts, round_half_up, DATA_TABLE, TABLE_CELL, html_to_text
from .gate_common import D, dcell, cell, render_safe, is_half, stray_numbers, answer_findings, genfb_findings, rq, numbers

TOPIC_NAMES = ('residual',)
FAMILY = {'res': 'residual'}
LINE = re.compile(r'y\s*\^\s*=\s*([\d.]+)\s*([+\-−])\s*([\d.]+)\s*x')


def family_of_text(question, prefix):
    return 'res'


def _stem(q, row):
    return ' '.join(q.render(f, row) for f in given_fields(q))


def _inputs(q, row, spec):
    stem = _stem(q, row)
    m = LINE.search(stem)
    if not m:
        raise ValueError('no regression line in the stem: ' + stem[:200])
    b0 = D(m.group(1))
    b1 = D(m.group(3)) * (-1 if m.group(2) in '-−' else 1)
    # the table sits inside a Set cell, so fill the variables in first, then read its cells
    vals = []
    for f in given_fields(q):
        for t in DATA_TABLE.findall(q._sub_vars(f, row, [])):
            vals += [html_to_text(q.render(c, row)) for c in TABLE_CELL.findall(t)]
    nums = []
    for v in vals:
        try:
            nums.append(D(v))
        except Exception:
            pass
    n = len(nums) // 2
    xs, ys = nums[:n], nums[n:]
    x0 = dcell(q, row, spec, 'x')
    hits = [i for i, x in enumerate(xs) if x == x0]
    y = ys[hits[0]] if hits else None
    return b0, b1, xs, ys, x0, y, hits, stem


def quantities(q, row, spec):
    b0, b1, xs, ys, x0, y, hits, stem = _inputs(q, row, spec)
    if y is None:
        return {}
    yhat = b0 + b1 * x0
    fb = set(spec.get('mistakes') or [])
    Q = {}

    def add(name, kind, value, label):
        Q[name] = {'family': 'res', 'kind': kind, 'value': D(value), 'label': label, 'tags': set(),
                   'feedback_expected': name in fb}
    add('res', 'right', y - yhat, 'the residual y - y-hat at full accuracy')
    add('reverse', 'wrong', yhat - y, 'predicted minus observed (the order reversed)')
    add('predicted', 'wrong', yhat, 'the predicted value, not the residual')
    add('no_intercept', 'wrong', y - b1 * x0, 'the intercept left out of the predicted value')
    add('sign_flip', 'wrong', y - (b0 - b1 * x0), "the slope's sign flipped")
    add('no_slope', 'wrong', y - b0, 'the slope term left out')
    add('observed', 'wrong', y, 'the observed value, not the residual')
    if yhat != yhat.to_integral_value():
        add('round_whole', 'wrong', y - yhat.to_integral_value(rounding='ROUND_HALF_UP'),
            'the predicted value rounded to a whole number before subtracting')
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def check_version(q, row, spec):
    out = []
    b0, b1, xs, ys, x0, y, hits, stem = _inputs(q, row, spec)
    if len(hits) != 1:
        out.append(('ERROR', 'case-x', 'data', 'the case x is not exactly one column of the table.',
                    '%s found %d times' % (x0, len(hits))))
        return out
    if not re.search(r'is %s\b' % re.escape(str(x0)), stem):
        out.append(('ERROR', 'stem-x', 'stem', 'the stem does not name the case the calculator used.', str(x0)))
    yhat = b0 + b1 * x0
    e = y - yhat
    st = q.steps[0]
    key = [a for a in st.get('answers') or [] if (a.get('credit') or 0) >= 100][0]
    da, tol = settings(st, key)
    kv = q.value(boxes(key)[0], row)
    if is_half(e, da):
        out.append(('WARN', 'rounding-boundary', 'Part 1', 'the residual lies exactly on the rounding boundary at '
                    '%d place(s): half up gives the key, but rounding half to even, cutting off the digit, or a '
                    'binary floating-point result just under the half gives the other value, graded wrong.' % da,
                    'e = %s exactly; half up %s, the other way %s' % (e.normalize(), rq(e, da),
                                                                     rq(e, da) - Decimal(1).scaleb(-da) * (1 if e > 0 else -1))))
    if da > 0 and yhat != rq(yhat, da):
        e2 = y - rq(yhat, da)
        if kv is not None and not accepts(rq(e2, da), kv, da, tol):
            out.append(('WARN', 'premature-round', 'Part 1', 'rounding the predicted value to %d places first (a dollar '
                        'amount to the cent) gives a residual that is graded wrong.' % da,
                        'y-hat %s -> %s, residual %s, key %s' % (yhat.normalize(), rq(yhat, da), e2, kv)))
    smax = spec.get('score_max')
    if smax is not None:
        over = [v for v in ys + [yhat] if v > smax]
        if over:
            out.append(('WARN', 'realism', 'data', 'a score is above %s, which is not possible on a score out of %s unless '
                        'the stem says so.' % (smax, smax), ', '.join(sorted({str(v.normalize()) for v in over},
                                                                               key=lambda s: D(s)))))
    if spec.get('nonneg') and any(v < 0 for v in ys):
        out.append(('WARN', 'realism', 'data', 'a negative value for a quantity that cannot be negative.'))
    sol = render_safe(q, st.get('solution'), row)
    allowed = [b0, abs(b1), x0, y, yhat, rq(yhat, 2), rq(yhat, 4), abs(e), rq(abs(e), da), rq(abs(e), 4), 2]
    allowed += xs + ys
    bad = stray_numbers(sol, allowed)
    if bad:
        out.append(('ERROR', 'sol-number', 'Part 1 solution', 'the Solution prints a number that no step of this '
                    'version produces.', ', '.join(map(str, bad))))
    if rq(abs(e), da) not in numbers(sol[-120:]):
        out.append(('ERROR', 'sol-answer', 'Part 1 solution', 'the Solution does not end on the computed residual.',
                    str(rq(e, da))))
    out += answer_findings(q, row)
    if row == 0:
        out += genfb_findings(q)
    return out


def load(q, row, spec):
    b0, b1, xs, ys, x0, y, hits, stem = _inputs(q, row, spec)
    return {'number of data values': len(xs) + len(ys)}
