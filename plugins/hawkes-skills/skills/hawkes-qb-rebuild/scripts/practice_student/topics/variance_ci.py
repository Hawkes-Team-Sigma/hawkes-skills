"""Confidence interval for a population variance or standard deviation from n and s^2 (or s)
and a confidence level (BEG3 8.5, DBS2 9.4, DIS4 10.5).

Spec (one entry per question in the spec file):
  {"topic": "variance_ci",
   "n": "A",                     # the sample size column (or "n_value": 8 when every version has the same n)
   "s2": "B",                    # the sample variance column; or "s": "B" for a given standard deviation
   "cl": "D",                    # the confidence level: 95, 0.95 or "95%"
   "target": "variance",         # or "sd": the interval asked for
   "set": "VAR"}                 # optional; the first Set otherwise

The question's screens are found by what they ask (alpha/2 and 1 - alpha/2, the degrees of
freedom, the two critical values, the interval); each is graded at the step's own
DecimalAccuracy by the practice student.

RIGHT routes:
  technology   the exact chi-square critical values with n - 1 degrees of freedom;
  table        BEG3 Table G: rows 1-30, then 40 to 100 by 10, three decimals. A df not printed
               uses the closest printed row; exactly halfway between two rows, the mean of the
               two rows' printed values (BEG3 8.5, Examples 8.5.4 and 8.5.5).
WRONG answers (real mistakes): n in place of n - 1; alpha in place of alpha/2; on a halfway df,
one row alone (higher or lower); a df not printed and not halfway, the farther row; a df that is
printed, the row for df = n; the endpoints swapped; for a variance interval, square roots taken
(the standard deviation interval); for a standard deviation interval, no square root (the
variance interval) and s in place of s^2.

Rebuilt 2026-11-15 in the hawkes-skills source (the first copy, 2026-11-14, lived only in the
plugin cache and was lost on a refresh).
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

FAMILY = {
    'half': 'alpha/2 and 1 - alpha/2', 'df': 'degrees of freedom', 'crit': 'critical values',
    'ci': 'confidence interval', 'vci': 'confidence interval for the variance (a step of a standard deviation question)', 'n': 'sample size', 's': 'sample standard deviation', 's2': 'sample variance',
}

PREFIX_FAMILY = [
    ('vci', r'σ\s*2|σ²'),          # a step that asks for the variance interval (its box label is '< σ² <')
    ('ci', r'lower endpoint|upper endpoint'),
    ('half', r'α\s*/\s*2\s*=|alpha\s*/\s*2'),
    ('crit', r'χ'),
    ('df', r'd\s*f\s*='),
    ('n', r'^\s*n\s*=\s*$'),
    ('s2', r'^\s*s\s*2\s*=\s*$'),
    ('s', r'^\s*s\s*=\s*$'),
]
TEXT_FAMILY = [
    ('half', r'find\s+α\s*/\s*2|α\s*/\s*2\s+and\s+1\s*[−-]\s*α\s*/\s*2'),
    ('df', r'number of degrees of freedom'),
    ('crit', r'find the critical values|critical values\s+χ'),
    ('ci', r'confidence interval|substitute|endpoint'),
]

BOOK_DF = list(range(1, 31)) + list(range(40, 101, 10))


def family_of_text(question, prefix):
    for fam, pat in PREFIX_FAMILY:
        if re.search(pat, prefix or '', re.I):
            return fam
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, question or '', re.I):
            return fam
    return None


def D(x):
    return Decimal(repr(float(x))) if not isinstance(x, Decimal) else x


def r3(x):
    return Decimal(str(x)).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)


def _num(v):
    s = str(v).replace('{,}', '').replace(',', '').replace('%', '').replace('−', '-').strip()
    return float(s)


def inputs(q, row, spec):
    """(n, s^2, confidence level as a decimal)."""
    sn = spec.get('set') or next(iter(q.sets))

    def c(k):
        if str(spec[k]).startswith('='):          # a literal: the same value in every version
            return _num(spec[k][1:])
        return _num(q.cell(sn, spec[k], row))
    n = int(spec['n_value']) if spec.get('n_value') else int(round(c('n')))     # n_value: the same n in every version
    var = c('s2') if spec.get('s2') else c('s') ** 2
    cl = c('cl')
    if cl > 1:
        cl /= 100
    return n, var, cl


def tab(df, area):
    """The book's printed value: the chi-square value with `area` to its right, three decimals."""
    return r3(stats.chi2.isf(area, df))


def table_value(df, area):
    """(value, how, rows): the closest printed row, or the mean of the two rows when exactly halfway."""
    if df in BOOK_DF:
        return tab(df, area), 'row', (df,)
    lo = max(r for r in BOOK_DF if r < df)
    hi = min(r for r in BOOK_DF if r > df)
    if df - lo == hi - df:
        return r3((tab(lo, area) + tab(hi, area)) / 2), 'half', (lo, hi)
    near = lo if df - lo < hi - df else hi
    far = hi if near == lo else lo
    return tab(near, area), 'near', (near, far)


_cache = {}


def quantities(q, row, spec):
    # keyed by the file, not id(q): Python reuses an id once a question is freed, so a batch run handed one
    # question another's cached answers (BEG 2e 8.5.26 got PCN12b's interval, 2026-11-16)
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    n, var, cl = inputs(q, row, spec)
    sd = spec.get('target') == 'sd'
    df = n - 1
    a = 1 - cl
    Q = {}

    def add(name, fam, kind, value, label, tags=(), fb=False):
        value = tuple(D(v) for v in value) if isinstance(value, tuple) else D(value)
        Q[name] = {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(tags),
                   'feedback_expected': fb}

    def ci(num, R, L, root=sd):
        lo, hi = float(num) / float(R), float(num) / float(L)
        return (math.sqrt(lo), math.sqrt(hi)) if root else (lo, hi)

    v = df * var
    # alpha/2 and 1 - alpha/2
    add('half', 'half', 'right', (a / 2, 1 - a / 2), 'alpha/2 and 1 - alpha/2')
    add('half_alpha', 'half', 'wrong', (a, 1 - a), 'alpha and 1 - alpha')
    # degrees of freedom
    add('df', 'df', 'right', df, 'the degrees of freedom, n - 1')
    add('df_n', 'df', 'wrong', n, 'the sample size in place of n - 1')
    # a data-set question's first steps (BEG3 8.5 case 10): the sample size, then s
    add('n', 'n', 'right', n, 'the sample size')
    add('n_df', 'n', 'wrong', df, 'the degrees of freedom in place of the sample size')
    add('s', 's', 'right', math.sqrt(var), 'the sample standard deviation')
    add('s2', 's2', 'right', var, 'the sample variance')
    # critical values (right-tail areas alpha/2 and 1 - alpha/2)
    xR, xL = stats.chi2.isf(a / 2, df), stats.chi2.isf(1 - a / 2, df)
    tR, how, rows = table_value(df, a / 2)
    tL = table_value(df, 1 - a / 2)[0]
    add('crit_tech', 'crit', 'right', (xR, xL), 'the critical values with technology', ('tech',))
    add('crit_tbl', 'crit', 'right', (tR, tL), 'the critical values from the table', ('table',))
    # the interval
    add('ci_tech', 'ci', 'right', ci(v, xR, xL), 'the interval with technology', ('tech',))
    add('ci_tbl', 'ci', 'right', ci(v, tR, tL), 'the interval with the table values', ('table',))
    if how == 'half':
        lo_r, hi_r = rows
        for nm, r in (('higher', hi_r), ('lower', lo_r)):
            R, L = tab(r, a / 2), tab(r, 1 - a / 2)
            add('crit_%s' % nm, 'crit', 'wrong', (R, L), 'the %s row alone, %d' % (nm, r))
            add('ci_%s' % nm, 'ci', 'wrong', ci(v, R, L), 'the %s row alone, %d' % (nm, r), fb=True)
    elif how == 'near':
        far = rows[1]
        R, L = tab(far, a / 2), tab(far, 1 - a / 2)
        add('crit_far', 'crit', 'wrong', (R, L), 'the farther row, %d' % far)
        add('ci_far', 'ci', 'wrong', ci(v, R, L), 'the farther row, %d' % far, fb=True)
    elif n in BOOK_DF:
        R, L = tab(n, a / 2), tab(n, 1 - a / 2)
        add('crit_dfn', 'crit', 'wrong', (R, L), 'the row for df = n')
        add('ci_dfn', 'ci', 'wrong', ci(v, R, L), 'the row for df = n', fb=True)
    add('vci_tech', 'vci', 'right', ci(v, xR, xL, root=False), 'the variance interval with technology', ('tech',))
    add('vci_tbl', 'vci', 'right', ci(v, tR, tL, root=False), 'the variance interval with the table values', ('table',))
    lo, hi = ci(v, tR, tL)
    add('ci_swap', 'ci', 'wrong', (hi, lo), 'the endpoints swapped', fb=True)
    add('ci_n', 'ci', 'wrong', ci(n * var, xR, xL), 'n in place of n - 1', fb=True)
    add('ci_alpha', 'ci', 'wrong', ci(v, stats.chi2.isf(a, df), stats.chi2.isf(1 - a, df)),
        'alpha in place of alpha/2', fb=True)
    if sd:
        add('ci_noroot', 'ci', 'wrong', ci(v, tR, tL, root=False), 'no square root (the variance interval)', fb=True)
        add('ci_s', 'ci', 'wrong', ci(df * math.sqrt(var), tR, tL), 's in place of s squared', fb=True)
    else:
        add('ci_root', 'ci', 'wrong', ci(v, tR, tL, root=True), 'square roots taken (the standard deviation interval)', fb=True)
    # THE SAME MISTAKE FROM THE OTHER ROUTE (live test, BEG3 8.5, 2026-11-16): a student who forgot the square root
    # after reading the table got only the general feedback, because the stored mistake held the technology
    # numbers. Each critical-value mistake above is worked from one route; its twin from the other route must
    # land on a listed mistake too. A twin that rounds to the same answer adds nothing and is skipped.
    tR_a, tL_a = table_value(df, a)[0], table_value(df, 1 - a)[0]
    tech_lo, tech_hi = ci(v, xR, xL)
    twins = [('ci_swap', (tech_hi, tech_lo)),
             ('ci_n', ci(n * var, tR, tL)),
             ('ci_alpha', ci(v, tR_a, tL_a))]
    if sd:
        twins += [('ci_noroot', ci(v, xR, xL, root=False)), ('ci_s', ci(df * math.sqrt(var), xR, xL))]
    else:
        twins += [('ci_root', ci(v, xR, xL, root=True))]
    for nm, val in twins:
        if nm in Q:
            src = Q[nm]
            add(nm + '_other', src['family'], 'wrong', val, src['label'] + ' (the same mistake from the other route)', fb=True)
    _cache[key] = Q
    return Q


def check_choice(q, row, unit, spec, lab):
    return None                     # 8.5 interval questions have no multiple-choice screens


def check_version(q, row, spec):
    out = []
    try:
        n, var, cl = inputs(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the inputs.', str(e))]
    if n < 2:
        out.append(('ERROR', 'data', 'data', 'the sample size is less than 2.', str(n)))
    if var <= 0:
        out.append(('ERROR', 'data', 'data', 'the sample variance is not above zero.', str(var)))
    if not 0 < cl < 1:
        out.append(('ERROR', 'data', 'data', 'the confidence level is not between 0 and 1.', str(cl)))
    t = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row)
    # the chi-square interval needs a normal population (BEG3 8.5)
    if not re.search(r'normal', t, re.I):
        out.append(('ERROR', 'condition', 'stem', 'the stem does not say the population is approximately normal.'))
    want = 'standard deviation' if spec.get('target') == 'sd' else 'variance'
    if not re.search(r'population %s' % want, t, re.I):
        out.append(('WARN', 'target', 'stem', 'the stem does not ask for the interval for the population %s.' % want))
    return out


def load(q, row, spec):
    return {}
