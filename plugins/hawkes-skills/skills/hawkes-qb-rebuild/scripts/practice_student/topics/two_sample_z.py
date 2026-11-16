"""Confidence interval for the difference between two population means, independent
samples, population standard deviations KNOWN (BEG 9.1, DBS 11.1, DIS 12.1).

Built 2026-11-04 from scrape_check/ci_two.py (CMLARGE), which reproduces every live
BEG3 9.1 key (PCN1-12) by the routes below.

Spec (one entry per question in the spec file):
  {"topic": "two_sample_z_ci",
   "n1": "A", "x1": "B", "s1": "C", "n2": "D", "x2": "E", "s2": "F",   # columns; s = sigma
   "raw1": "A:K", "raw2": "L:X",        # in place of n/x when the data are raw lists
   "cl": "G",                           # 95, 0.95 or "95%"; or "alpha": "G" (0.05)
   "z99": "2.576",                      # optional: 99% table value; "2.575" (DBS, DIS) or "both"; BEG default 2.576
   "either_order": true,                # optional: x2bar - x1bar (and its interval) is also correct (9.1.PCN1, PCN5)
   "set": "VAR"}                        # optional; the first Set otherwise
Columns that a question does not have (a point-estimate-only question has no sigma or
confidence level) are simply left out; the quantities that need them are then skipped.

RIGHT routes: technology (exact z), the table z (1.645, 1.96, 2.575 as in the book's
table; 2.576, the BEG house value since 2026-10-20), each with the exact standard error.
WRONG answers: real misconceptions (one-tail z, the means subtracted in reverse, the
standard deviations used where the variances belong, the two standard errors added, the
sample sizes swapped, the standard error used as the margin of error).
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

from qrender import col_index, col_letter, asked_places  # noqa: F401

FAMILY = {
    'diff': 'point estimate', 'z': 'critical value', 'se': 'standard error',
    'me': 'margin of error', 'ci': 'confidence interval', 'alpha': 'significance level',
    'half': 'area in one tail', 'm1': 'mean of sample 1', 'm2': 'mean of sample 2',
}

TEXT_FAMILY = [
    ('ci', r'construct the|confidence interval for|lower endpoint|endpoints of'),
    ('me', r'margin of error|^\s*E\s*='),
    ('se', r'standard error|^\s*σ\s*x̄'),
    ('z', r'critical (z-)?value|^\s*z[\s_]*0?\.\d+\s*=|z\s*α/2'),
    ('diff', r'point estimate|^\s*x̄\s*1\s*-\s*x̄\s*2\s*='),
]

# The book's table of critical values (BEG3 Table 9.1.1 / 8.1); 2.575 at 99 %.
ZTABLE = {0.70: 1.04, 0.75: 1.15, 0.80: 1.28, 0.85: 1.44, 0.88: 1.555, 0.90: 1.645, 0.92: 1.75,
          0.95: 1.96, 0.96: 2.05, 0.98: 2.33, 0.99: 2.575, 0.995: 2.81, 0.998: 3.08, 0.999: 3.27}
ZALT = {0.99: 2.576}          # BEG house value (author, 2026-10-20); DBS and DIS keep 2.575


def family_of_text(question, prefix):
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, prefix.strip(), re.I | re.M):
            return fam
    q = question.strip()
    last = q.split('\n')[-1] if q else ''
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, last, re.I):
            return fam
    return None


def D(x):
    return Decimal(repr(float(x)))


def r2(x):
    return float(Decimal(repr(float(x))).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _num(v):
    s = str(v).replace('{,}', '').replace(',', '').replace('%', '').replace('$', '').replace('−', '-').strip()
    return float(s)


def inputs(q, row, spec):
    """(n1, x1, s1, n2, x2, s2, cl); any value the question does not carry is None."""
    sn = spec.get('set') or next(iter(q.sets))

    def c(k):
        return _num(q.cell(sn, spec[k], row)) if spec.get(k) else None

    if spec.get('raw1'):
        def rng(r):
            a, b = r.split(':')
            vals = [q.cell(sn, col_letter(i), row) for i in range(col_index(a), col_index(b) + 1)]
            return [_num(v) for v in vals if str(v).strip() != '']
        d1, d2 = rng(spec['raw1']), rng(spec['raw2'])
        n1, n2 = len(d1), len(d2)
        x1, x2 = sum(d1) / n1, sum(d2) / n2
    else:
        n1, x1, n2, x2 = c('n1'), c('x1'), c('n2'), c('x2')
    s1, s2 = c('s1'), c('s2')
    if spec.get('alpha'):
        cl = 1 - c('alpha')
    else:
        cl = c('cl')
        if cl is not None and cl > 1:
            cl /= 100
    return n1, x1, s1, n2, x2, s2, cl


def _table(cl):
    k = round(cl, 3)
    return ZTABLE.get(k, r2(stats.norm.ppf(1 - (1 - cl) / 2)))


_cache = {}


def quantities(q, row, spec):
    # keyed by the file, not id(q): Python reuses an id once a question is freed, so a batch run handed one
    # question another's cached answers (BEG 2e 8.5.26 got PCN12b's interval, 2026-11-16)
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    n1, x1, s1, n2, x2, s2, cl = inputs(q, row, spec)
    Q = {}

    def add(name, fam, kind, value, label, tags=(), fb=False, route=None):
        value = tuple(D(v) for v in value) if isinstance(value, tuple) else D(value)
        Q[name] = {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(tags),
                   'feedback_expected': fb}
        if route:
            Q[name]['route'] = route

    d = None
    if x1 is not None and x2 is not None:
        d = x1 - x2
        add('m1', 'm1', 'right', x1, 'the mean of sample 1')
        add('m2', 'm2', 'right', x2, 'the mean of sample 2')
        add('diff', 'diff', 'right', d, 'the point estimate')
        if spec.get('either_order'):
            add('diff_rev', 'diff', 'right', -d, 'the means subtracted in the other order (accepted)')
        else:
            add('diff_rev', 'diff', 'wrong', -d, 'the means subtracted in the reverse order', fb=True)
    se = None
    if None not in (n1, n2, s1, s2):
        se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
        add('se', 'se', 'right', se, 'the standard error')
        add('se_sd', 'se', 'wrong', math.sqrt(s1 / n1 + s2 / n2), 'the standard deviations in place of the variances', fb=True)
        add('se_sq', 'se', 'wrong', se ** 2, 'the standard error without the square root')
        add('se_add', 'se', 'wrong', s1 / math.sqrt(n1) + s2 / math.sqrt(n2), 'the two standard errors added')
        add('se_swap', 'se', 'wrong', math.sqrt(s1 ** 2 / n2 + s2 ** 2 / n1), 'the sample sizes swapped')
    if cl is not None:
        a = 1 - cl
        add('alpha', 'alpha', 'right', a, 'alpha')
        add('half', 'half', 'right', a / 2, 'alpha / 2')
        ztech = stats.norm.ppf(1 - a / 2)
        # BEG uses 2.576 at 99% (house rule 2026-10-20); DBS and DIS keep 2.575: spec "z99": "2.575"
        z99 = spec.get('z99', '2.576')
        tval = ZALT[round(cl, 3)] if (round(cl, 3) in ZALT and z99 == '2.576') else _table(cl)
        routes = [('tbl', tval, 'the table z-value', ('table',)),
                  ('tech', ztech, 'technology', ('tech',))]
        if z99 == 'both' and round(cl, 3) in ZALT:
            routes.insert(1, ('tbl2', ZALT[round(cl, 3)], 'the table z-value 2.576', ('table',)))
        for rn, zv, lab, tags in routes:
            add(f'z_{rn}', 'z', 'right', zv, f'the critical value from {lab}', tags, route={'z': D(zv)})
            if se is not None:
                me = zv * se
                add(f'me_{rn}', 'me', 'right', me, f'the margin of error with {lab}', tags,
                    route={'z': D(zv), 'me': D(me)})
                if d is not None:
                    add(f'ci_{rn}', 'ci', 'right', (d - me, d + me), f'the interval with {lab}', tags,
                        route={'z': D(zv), 'me': D(me)})
        z0 = routes[0][1]
        one = r2(stats.norm.ppf(1 - a)) if round(1 - a, 3) not in ZTABLE else None
        one = stats.norm.ppf(1 - a) if one is None else one
        add('z_onetail', 'z', 'wrong', one, 'the one-tail z-value (alpha in place of alpha / 2)', fb=True)
        if se is not None:
            add('me_onetail', 'me', 'wrong', one * se, 'the margin of error with the one-tail z-value', fb=True)
            add('me_sd', 'me', 'wrong', z0 * math.sqrt(s1 / n1 + s2 / n2), 'the margin of error with the standard deviations in place of the variances', fb=True)
            add('me_add', 'me', 'wrong', z0 * (s1 / math.sqrt(n1) + s2 / math.sqrt(n2)), 'the margin of error with the two standard errors added')
            if d is not None:
                for nm, m, lab in (('onetail', one * se, 'the one-tail z-value'),
                                   ('sd', z0 * math.sqrt(s1 / n1 + s2 / n2), 'the standard deviations in place of the variances')):
                    add(f'ci_{nm}', 'ci', 'wrong', (d - m, d + m), f'the interval with {lab}', fb=True)
                if spec.get('either_order'):
                    # the other subtraction order is a valid interval (9.1.PCN5); each route's reversed interval
                    for rn, zv, lab, tags in routes:
                        add(f'ci_rev_{rn}', 'ci', 'right', (-d - zv * se, -d + zv * se),
                            f'the interval for the other subtraction order with {lab} (accepted)', tags,
                            route={'z': D(zv), 'me': D(zv * se)})
                else:
                    add('ci_rev', 'ci', 'wrong', (-d - z0 * se, -d + z0 * se), 'the interval around the means subtracted in reverse order', fb=True)
                add('ci_se', 'ci', 'wrong', (d - se, d + se), 'the standard error used as the margin of error')
    _cache[key] = Q
    return Q


def restrict(Q, text):
    """A Step-By-Step step that shows the z-value or margin of error it uses only accepts
    the matching route."""
    nums = re.findall(r'[-−]?\d+\.\d{2,}', text)
    if re.search(r'read the (z|standard normal) table|from the table', text, re.I):
        rights = [n for n, it in Q.items() if it['kind'] == 'right' and it.get('route')]
        keep = {n for n in rights if 'table' in Q[n]['tags']}
        return {n: (dict(it, kind='other') if n in rights and n not in keep else it) for n, it in Q.items()}
    for key in ('z', 'me'):
        withr = [n for n, it in Q.items() if it['kind'] == 'right' and it.get('route') and key in it['route']]
        pinned = {n for n in withr if any(abs(Q[n]['route'][key]) == abs(Decimal(x.replace('−', '-'))) for x in nums)}
        if pinned:
            return {n: (dict(it, kind='other') if n in withr and n not in pinned else it) for n, it in Q.items()}
    return Q


def check_choice(q, row, unit, spec, lab):
    return None                     # 9.1 code-based questions have no interpretation screens


def check_version(q, row, spec):
    out = []
    try:
        n1, x1, s1, n2, x2, s2, cl = inputs(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the inputs.', str(e))]
    for nm, v in (('n1', n1), ('n2', n2)):
        if v is not None and (v != int(v) or v < 2):
            out.append(('ERROR', 'data', 'data', f'{nm} is not a whole number of at least 2.', str(v)))
    for nm, v in (('sigma1', s1), ('sigma2', s2)):
        if v is not None and v <= 0:
            out.append(('ERROR', 'data', 'data', f'{nm} is not above zero.', str(v)))
    if cl is not None and not 0 < cl < 1:
        out.append(('ERROR', 'data', 'data', 'the confidence level is not between 0 and 1.', str(cl)))
    t = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row)
    # BEG 9.1 requirements: sigma known; each population normal or each n at least 30
    if s1 is not None and not re.search(r'population standard deviation|σ', t, re.I):
        out.append(('WARN', 'sigma-known', 'stem', 'the stem does not say the population standard deviations are known.'))
    # the requirement belongs to the interval: a point-estimate-only question has no sigma and no level
    builds_interval = s1 is not None or cl is not None
    if builds_interval and None not in (n1, n2) and min(n1, n2) < 30 and not re.search(r'normal', t, re.I):
        out.append(('ERROR', 'condition', 'stem', 'a sample has fewer than 30 values and the stem does not say the population is normal.',
                    f'n1 = {n1:g}, n2 = {n2:g}'))
    if re.search(r'mean difference', t, re.I):
        out.append(('WARN', 'paired-wording', 'stem', '"mean difference" is the wording for paired data; these are independent samples.'))
    return out


def load(q, row, spec):
    if spec.get('raw1'):
        n1, x1, s1, n2, x2, s2, cl = inputs(q, row, spec)
        return {'number of data values in sample 1': n1, 'number of data values in sample 2': n2}
    return {}
