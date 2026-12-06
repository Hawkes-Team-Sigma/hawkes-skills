"""BEG 4e 5.3 (Poisson) and 6.2 / 6.5 (normal) calculators, built for the 2026-11-18 Elite folder.

Free response
  poisson_prob     {"topic": "poisson_prob", "lam": "A", "x": "B", "event": "eq|le|lt|ge"}
      P(X = x), P(X <= x), P(X < x), P(X >= x). Right routes: technology (exact pmf / cdf) and the
      table routes the BEG4 key accepts (the 4-dp table values added; for ">=" both 1 minus the
      values below x added, and the values from x up added). Wrong: each other event.
  normal_between   {"topic": "normal_between", "mu": "A", "sd": "B", "lo": "C", "hi": "D"}
      P(lo < X < hi). Right: technology (exact z) and the table (z to 2 dp, 4-dp areas
      subtracted). Wrong: areas added, the upper area alone, the upper z-score, 0.5.
      Step-By-Step: the lower z, each table area; the difference step that names the two table
      areas accepts only the table route (restrict).
Multiple choice (check_choice judges every choice true or false in every version)
  poisson_interpret {"lam": "D", "p": "E"}               5.3.CQ7: P(X = 0) read as "no" events
  poisson_requirement {"scenario": "D"}                   5.3.CQ8: the requirement the scenario breaks
  z_interpret      {"z": "E", "absz": "F", "above": "G", "below": "H", "sign": "K"}   6.2.CQ3/CQ6
  normalcdf_error  {"mu": "D", "sd": "E", "var": "F", "x": "G", "reported": "H", "correct": "I"}  6.2.CQ9
  z_rounding       {"mu": "D", "sd": "E", "x": "F", "z": "G", "zr": "H", "p": "I", "pr": "J"}       6.2.CQ10
  binom_normal     {"n": "A", "p": "B", "k": "D", "mean": "E", "sdv": "F", "cc": "G", "z": "H",
                    "area": "I", "approx": "J", "exact": "K"}                                 6.5.CQ2
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from .gate_common import D, dcell, cell

TOPIC_NAMES = ('poisson_prob', 'normal_between', 'poisson_interpret', 'poisson_requirement', 'z_interpret',
               'normalcdf_error', 'z_rounding', 'binom_normal')
FAMILY = {'p': 'probability', 'z_pair': 'lower and upper z-scores', 'z_lo': 'lower z-score', 'z_hi': 'upper z-score',
          'a_lo': 'area to the left of the lower z-score', 'a_hi': 'area to the left of the upper z-score'}
Q4 = Decimal('0.0001')


def r4(v):
    return D(repr(float(v)) if not isinstance(v, Decimal) else v).quantize(Q4, ROUND_HALF_UP)


def r2(v):
    return D(v).quantize(Decimal('0.01'), ROUND_HALF_UP)


def phi(z):
    return Decimal(repr(0.5 * (1 + math.erf(float(z) / math.sqrt(2)))))


def pmf(k, lam):
    lam = float(lam)
    return Decimal(repr(math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)))) if lam > 0 else Decimal(int(k == 0))


def family_of_text(question, prefix):
    return None


def check_version(q, row, spec):
    return []


def _q(name, fam, kind, value, label):
    value = tuple(D(v) for v in value) if isinstance(value, tuple) else D(value)
    return name, {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(),
                  'feedback_expected': False}


# --- free response ------------------------------------------------------------------------

def quantities(q, row, spec):
    t = spec['topic']
    if t == 'poisson_prob':
        lam, x = dcell(q, row, spec, 'lam'), int(dcell(q, row, spec, 'x'))
        p = [pmf(k, lam) for k in range(x + 80)]
        tb = [r4(v) for v in p]
        ev = {'eq': p[x], 'lt': sum(p[:x]), 'le': sum(p[:x + 1]), 'gt': 1 - sum(p[:x + 1]), 'ge': 1 - sum(p[:x])}
        names = {'eq': 'P(X = x)', 'lt': 'P(X < x)', 'le': 'P(X <= x)', 'gt': 'P(X > x)', 'ge': 'P(X >= x)'}
        want = spec['event']
        Q = dict(_q('tech_' + k, 'p', 'right' if k == want else 'wrong', v,
                    (names[k] + ' by technology') if k == want else names[k] + ' in place of ' + names[want])
                 for k, v in ev.items())
        # x = 0: P(X <= 0) is P(X = 0) by definition, not a mistake that happens to match (5.3.TB7-10 v2;
        # practice_student exempts exact equality only when marked, BEG4 Ch5 walk 5.1-T1, Hala 2026-12-05)
        for k in ev:
            Q['tech_' + k]['degenerate'] = x == 0 and {k, want} == {'eq', 'le'}
        if want == 'le':
            Q.update([_q('table_le', 'p', 'right', sum(tb[:x + 1]), 'P(X <= x) as the 4-dp table values added')])
        if want == 'lt':
            Q.update([_q('table_lt', 'p', 'right', sum(tb[:x]), 'P(X < x) as the 4-dp table values added')])
        if want == 'ge':
            Q.update([_q('table_ge_comp', 'p', 'right', 1 - sum(tb[:x]), '1 minus the 4-dp table values below x'),
                      _q('table_ge_up', 'p', 'right', sum(tb[x:]), 'the 4-dp table values from x up added')])
        return Q
    if t == 'normal_between':
        mu, sd, lo, hi = (dcell(q, row, spec, k) for k in ('mu', 'sd', 'lo', 'hi'))
        z1, z2 = (lo - mu) / sd, (hi - mu) / sd
        a1, a2 = r4(phi(r2(z1))), r4(phi(r2(z2)))
        return dict([
            _q('z_lo', 'z_lo', 'right', z1, 'the lower z-score (lo - mu)/sigma'),
            _q('z_hi', 'z_hi', 'right', z2, 'the upper z-score (hi - mu)/sigma'),
            _q('z_pair', 'z_pair', 'right', (z1, z2), 'the two z-scores'),
            _q('z_pair_swapped', 'z_pair', 'wrong', (z2, z1), 'the two z-scores in the wrong boxes'),
            _q('a_lo', 'a_lo', 'right', a1, 'the table area left of the lower z-score'),
            _q('a_lo_right', 'a_lo', 'wrong', 1 - a1, 'the area to the right of the lower z-score'),
            _q('a_hi', 'a_hi', 'right', a2, 'the table area left of the upper z-score'),
            _q('a_hi_right', 'a_hi', 'wrong', 1 - a2, 'the area to the right of the upper z-score'),
            _q('p_tech', 'p', 'right', phi(z2) - phi(z1), 'the area between by technology'),
            _q('p_table', 'p', 'right', a2 - a1, 'the table areas subtracted'),
            _q('p_sum', 'p', 'wrong', a2 + a1, 'the two table areas added'),
            _q('p_upper', 'p', 'wrong', a2, 'the area left of the upper z-score only'),
            _q('p_z', 'p', 'wrong', r2(z2), 'the upper z-score in place of a probability'),
            _q('p_half', 'p', 'wrong', Decimal('0.5'), '0.5, the endpoints not standardized'),
        ])
    return {}


def restrict(Q, text):
    if 'difference of the two cumulative areas' in text:
        return {k: v for k, v in Q.items() if k != 'p_tech'}
    return Q


# --- multiple choice ----------------------------------------------------------------------

def _choices(q, row, unit):
    out = []
    for a in unit.get('answers') or []:
        t = re.sub(r'\s+', ' ', q.render(a.get('text') or '', row)).strip()
        out.append((t, (a.get('credit') or 0) >= 100))
    return out


def _judge(choices, truth, what):
    """truth(text) -> True / False / None (cannot tell). Exactly the keyed choice must be true."""
    out = []
    for i, (t, keyed) in enumerate(choices):
        v = truth(t)
        if v is None:
            out.append(('ERROR', 'cannot-read-choice', 'the calculator could not judge choice %d (%s).' % (i + 1, what), t))
        elif keyed and not v:
            out.append(('ERROR', 'key-false', 'the keyed choice is false (%s).' % what, t))
        elif v and not keyed:
            out.append(('ERROR', 'unkeyed-true', 'a choice graded wrong is also true (%s).' % what, t))
    return out


def _part(unit, q):
    st = q.steps if hasattr(q, 'steps') else []
    return next((i for i, s in enumerate(st) if s is unit), 0)


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t in ('poisson_prob', 'normal_between'):
        return None
    ch = _choices(q, row, unit)
    part = _part(unit, q)
    out = []
    if t == 'poisson_interpret':
        lam, p = dcell(q, row, spec, 'lam'), dcell(q, row, spec, 'p')
        if r4(pmf(0, lam)) != p:
            out.append(('ERROR', 'value-wrong', 'the stated P(X = 0) is not e^(-lambda) rounded.', '%s vs %s' % (p, r4(pmf(0, lam)))))
        vals = {'no ': r4(pmf(0, lam)), 'exactly one': r4(pmf(1, lam)), 'at least one': r4(1 - pmf(0, lam))}

        def truth(s):
            if s.startswith('On average'):
                return D(lam) == p
            for k, v in vals.items():
                if ('probability that ' + k) in s:
                    return v == p
            return None
        return out + _judge(ch, truth, 'the value is P(X = 0)')
    if t == 'poisson_requirement':
        sc = cell(q, row, spec, 'scenario').lower()
        # "one goal often makes several more goals likely", "many more tickets arrive on Monday than on Friday": 5.3.CQ8
        # since the BEG4 Ch5 walk (2026-12-05)
        kinds = {'indep': r'shift|trigger|cascade|flock|group|infect|burst|cluster|more likely|makes several more',
                 'rate': r'busier|peak|pile|fall away|crowd|summer|winter|rush|lunchtime|overnight|more \w+ arrive on \w+ than on',
                 'count': r'length of time|depth|measured|anywhere in a range'}
        hit = [k for k, pat in kinds.items() if re.search(pat, sc)]
        if len(hit) != 1:
            return [('ERROR', 'cannot-read-scenario', 'the calculator could not tell which requirement the scenario breaks.', sc)]

        def truth(s):
            s = s.lower()
            if 'independent' in s:
                return hit[0] == 'indep'
            if 'remain constant' in s:
                return hit[0] == 'rate'
            if 'counts the number' in s:
                return hit[0] == 'count'
            if 'mean and variance are equal' in s:
                return False            # a property, not a requirement
            return None
        return _judge(ch, truth, 'the requirement broken: ' + hit[0])
    if t == 'z_interpret':
        z = dcell(q, row, spec, 'z')
        absz = dcell(q, row, spec, 'absz')
        sign = cell(q, row, spec, 'sign')
        above, below = cell(q, row, spec, 'above'), cell(q, row, spec, 'below')
        if abs(z) != absz or (sign.strip() == '') != (z > 0):
            out.append(('ERROR', 'z-cells', 'the z-score, its size and its sign cell disagree.', '%s %s %r' % (z, absz, sign)))
        if (above, below) != (('above', 'below') if z > 0 else ('below', 'above')):
            out.append(('ERROR', 'side-cells', 'the above/below cells do not match the sign of z.', '%s: %s/%s' % (z, above, below)))
        side = 'above' if z > 0 else 'below'

        def truth(s):
            # a unit after the value is joined by an invisible times (U+2062) when it is built into the expression
            m = re.search(r'is ([\d.]+)[\s⁢]+(standard deviations|.+?) (above|below) the mean', s)
            if 'times as large as the mean' in s:
                return False
            if not m:
                return None
            return D(m.group(1)) == absz and m.group(2) == 'standard deviations' and m.group(3) == side
        return out + _judge(ch, truth, 'z = %s' % z)
    if t == 'normalcdf_error':
        mu, sd, var, x = (dcell(q, row, spec, k) for k in ('mu', 'sd', 'var', 'x'))
        rep, cor = dcell(q, row, spec, 'reported'), dcell(q, row, spec, 'correct')
        if var != sd * sd:
            out.append(('ERROR', 'not-variance', 'the wrong entry is not the variance.', '%s vs %s' % (var, sd * sd)))
        if r4(phi((x - mu) / var)) != rep or r4(phi((x - mu) / sd)) != cor:
            out.append(('ERROR', 'values', 'the reported or correct value is not normalcdf with that entry.',
                        '%s/%s vs %s/%s' % (rep, cor, r4(phi((x - mu) / var)), r4(phi((x - mu) / sd)))))
        over = rep > cor
        if part == 0:
            def truth(s):
                if 'standard deviation, not the variance' in s:
                    return True
                if 'entries are correct' in s or 'wrong order' in s or 'should have been used instead' in s:
                    return False
                return None
            return out + _judge(ch, truth, 'the last entry is the variance')

        def truth(s):
            if 'overstated' in s:
                return over
            if 'understated' in s:
                return not over
            if 'no practical effect' in s or 'stays correct' in s:
                return rep == cor
            return None
        return out + _judge(ch, truth, 'reported %s vs correct %s' % (rep, cor))
    if t == 'z_rounding':
        mu, sd, x = (dcell(q, row, spec, k) for k in ('mu', 'sd', 'x'))
        z, zr, p, pr = (dcell(q, row, spec, k) for k in ('z', 'zr', 'p', 'pr'))
        if r2((x - mu) / sd) != z or z.quantize(Decimal('0.1'), ROUND_HALF_UP) != zr:
            out.append(('ERROR', 'z-cells', 'z or the rounded z does not follow from the data.', '%s %s' % (z, zr)))
        if r4(phi(z)) != p or r4(phi(zr)) != pr:
            out.append(('ERROR', 'areas', 'an area is not the table area at its z.', '%s %s' % (p, pr)))
        under = pr < p
        if part == 0:
            def truth(s):
                if 'rounded too soon' in s:
                    return zr != z
                if 'calculation is correct' in s:
                    return zr == z
                if 'nearest whole number' in s or 'subtracted from one' in s:
                    return False
                return None
            return out + _judge(ch, truth, 'z %s rounded to %s' % (z, zr))

        def truth(s):
            if 'understated' in s:
                return under
            if 'overstated' in s:
                return pr > p
            if 'no real effect' in s or 'stays correct' in s:
                return pr == p
            return None
        return out + _judge(ch, truth, 'rounded %s vs correct %s' % (pr, p))
    if t == 'binom_normal':
        n, p, k = int(dcell(q, row, spec, 'n')), dcell(q, row, spec, 'p'), int(dcell(q, row, spec, 'k'))
        mean, sdv, cc, z = (dcell(q, row, spec, c) for c in ('mean', 'sdv', 'cc', 'z'))
        area, approx, exact = (dcell(q, row, spec, c) for c in ('area', 'approx', 'exact'))
        m_true = n * p
        s_true = (m_true * (1 - p)).sqrt()
        if mean != r2(m_true) or sdv != r2(s_true) or cc != k - Decimal('0.5'):
            out.append(('ERROR', 'setup', 'np, sigma or the continuity correction does not follow from n, p, k.',
                        '%s %s %s' % (mean, sdv, cc)))
        if z != r2((cc - mean) / sdv) or area != r4(phi(z)) or approx != 1 - area:
            out.append(('ERROR', 'approx', 'z, its area or 1 - area does not follow.', '%s %s %s' % (z, area, approx)))
        ex = 1 - sum(Decimal(math.comb(n, j)) * p ** j * (1 - p) ** (n - j) for j in range(k))
        if exact != r4(ex):
            out.append(('ERROR', 'exact', 'the exact binomial value is not P(X >= k).', '%s vs %s' % (exact, r4(ex))))
        if part == 0:
            def truth(s):
                try:
                    return D(re.sub(r'[^\d.\-]', '', s)) == approx
                except Exception:
                    return None
            return out + _judge(ch, truth, 'the approximation is %s' % approx)

        def truth(s):
            if 'smaller than the exact' in s:
                return approx < exact
            if 'larger than the exact' in s:
                return approx > exact
            if 'about the same size' in s:
                return False if abs(approx - exact) >= Decimal('0.005') else None
            if 'should be discarded' in s:
                return False
            return None
        return out + _judge(ch, truth, 'approx %s vs exact %s' % (approx, exact))
    return None
