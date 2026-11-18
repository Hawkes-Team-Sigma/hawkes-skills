"""One-sample confidence intervals in DIS 4e Chapter 10 (10.2 mean with sigma known, 10.3 mean
with sigma unknown, 10.4 proportion and the sample size for a proportion), worked from the
numbers the student sees, version by version. Written 2026-11-17 for the ATU content gate
(DIS 4e 10.2.Bonus1-2, 10.3.Bonus1-3, 10.4.Bonus1-3).

Topics (registered by TOPIC_NAMES) and their spec entries (columns of the question's Set):
  g3_dis4_mean_z   {"n", "xbar", "sigma", "cl"}
  g3_dis4_mean_t   {"n", "xbar", "s", "cl"}  or  {"data": "AJ", "n": "B", "cl"} for raw data
                   ("data" is the cell holding the data table the student sees; "n" is then
                   the count named in the stem, checked against the table)
  g3_dis4_prop_ci  {"n", "x", "cl"} with "complement": true when the stem gives the count of
                   the OTHER outcome (x = n - that count)
  g3_dis4_prop_n   {"p", "cl", "E"}
  optional "set": the Set's name (the first Set otherwise)

BOOK ROUTES (DIS 4e, checked against the chapter and Appendix A, 2026-11-17)
  z, table      Table 10.2.1 / Appendix A "Critical Values": 0.80 1.28, 0.90 1.645, 0.95 1.96,
                0.98 2.33, 0.99 2.575. Any other level (85%): Table A/B read to two places
                (the z whose cumulative area is closest to 1 - alpha/2).
  z, technology the exact z (TI-84 invNorm, Excel NORM.S.INV ...), and the same rounded to the
                three places the critical-value step asks for (what the student typed in Step 1).
  t, table      Table D, "Area to the Right of the Critical Value" only: t0.200 t0.100 t0.050
                t0.025 t0.010 t0.005; rows df 1-30, 40, 50, 60, 70, 80, 90, 100, 120, infinity.
                A df that is not printed uses the next smaller printed row. Every printed value
                equals the exact t rounded to three places (checked, all 234 cells).
  t, technology the exact t with n - 1 degrees of freedom.
  sample size   always rounded UP (book: "Always round up").
A later step that does not tell the student to keep full precision also accepts the student's
honest use of the rounded answer of an earlier step (route tagged 'rounded earlier answer');
where the step says "Use full precision ... not the rounded answers", that route is not judged.
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

from qrender import boxes, settings, accepts, round_half_up, asked_places, col_index, col_letter, mathml_to_text, html_to_text  # noqa: F401


def _render_spaced(q, raw, row):
    """Like Question.render, but with a space after every MathML token, so a fraction's numerator and
    denominator (97.333333 over 5) do not run together into one number (97.3333335)."""
    def ex(m):
        e = q.expr.get(int(m.group(1)))
        if e is None:
            return ' '
        mm = e.get('mathml') or ''
        if not mm:
            return ' ' + q._sub_vars(e.get('value') or '', row, []) + ' '
        mm = re.sub(r'</(mn|mi|mo|mtext)>', r' </\1>', q._sub_vars(mm, row, []))
        return ' ' + mathml_to_text(mm) + ' '
    s = re.sub(r'@Expression\[(\d+)\]', ex, raw)
    return html_to_text(q._sub_vars(s, row, []))

TOPIC_NAMES = ('g3_dis4_mean_z', 'g3_dis4_mean_t', 'g3_dis4_prop_ci', 'g3_dis4_prop_n')

FAMILY = {
    'crit': 'critical value', 'me': 'margin of error', 'ci': 'confidence interval',
    'phat': 'point estimate of the proportion', 'n': 'sample size', 'mean': 'sample mean',
    'sd': 'sample standard deviation',
}

TEXT_FAMILY = [
    ('crit', r'critical value'),
    ('me', r'margin of error'),
    ('n', r'how large a sample|minimum sample size'),
    ('mean', r'sample mean'),
    ('sd', r'sample standard deviation'),
    ('phat', r'estimate the proportion|sample proportion'),
    ('ci', r'construct|confidence interval|lower endpoint'),
]


def family_of_text(question, prefix):
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, question or '', re.I):
            return fam
    return None


# --- book tables ---------------------------------------------------------------------------

Z_TABLE = {0.80: Decimal('1.28'), 0.90: Decimal('1.645'), 0.95: Decimal('1.96'),
           0.98: Decimal('2.33'), 0.99: Decimal('2.575')}

T_AREAS = (0.2, 0.1, 0.05, 0.025, 0.01, 0.005)
INF = 10 ** 9
# DIS 4e Appendix A, Table D (pdftotext of "DIS4 Appendix A.pdf"), area to the right
TABLE_D = {
    1: ('1.376', '3.078', '6.314', '12.706', '31.821', '63.657'),
    2: ('1.061', '1.886', '2.920', '4.303', '6.965', '9.925'),
    3: ('0.978', '1.638', '2.353', '3.182', '4.541', '5.841'),
    4: ('0.941', '1.533', '2.132', '2.776', '3.747', '4.604'),
    5: ('0.920', '1.476', '2.015', '2.571', '3.365', '4.032'),
    6: ('0.906', '1.440', '1.943', '2.447', '3.143', '3.707'),
    7: ('0.896', '1.415', '1.895', '2.365', '2.998', '3.499'),
    8: ('0.889', '1.397', '1.860', '2.306', '2.896', '3.355'),
    9: ('0.883', '1.383', '1.833', '2.262', '2.821', '3.250'),
    10: ('0.879', '1.372', '1.812', '2.228', '2.764', '3.169'),
    11: ('0.876', '1.363', '1.796', '2.201', '2.718', '3.106'),
    12: ('0.873', '1.356', '1.782', '2.179', '2.681', '3.055'),
    13: ('0.870', '1.350', '1.771', '2.160', '2.650', '3.012'),
    14: ('0.868', '1.345', '1.761', '2.145', '2.624', '2.977'),
    15: ('0.866', '1.341', '1.753', '2.131', '2.602', '2.947'),
    16: ('0.865', '1.337', '1.746', '2.120', '2.583', '2.921'),
    17: ('0.863', '1.333', '1.740', '2.110', '2.567', '2.898'),
    18: ('0.862', '1.330', '1.734', '2.101', '2.552', '2.878'),
    19: ('0.861', '1.328', '1.729', '2.093', '2.539', '2.861'),
    20: ('0.860', '1.325', '1.725', '2.086', '2.528', '2.845'),
    21: ('0.859', '1.323', '1.721', '2.080', '2.518', '2.831'),
    22: ('0.858', '1.321', '1.717', '2.074', '2.508', '2.819'),
    23: ('0.858', '1.319', '1.714', '2.069', '2.500', '2.807'),
    24: ('0.857', '1.318', '1.711', '2.064', '2.492', '2.797'),
    25: ('0.856', '1.316', '1.708', '2.060', '2.485', '2.787'),
    26: ('0.856', '1.315', '1.706', '2.056', '2.479', '2.779'),
    27: ('0.855', '1.314', '1.703', '2.052', '2.473', '2.771'),
    28: ('0.855', '1.313', '1.701', '2.048', '2.467', '2.763'),
    29: ('0.854', '1.311', '1.699', '2.045', '2.462', '2.756'),
    30: ('0.854', '1.310', '1.697', '2.042', '2.457', '2.750'),
    40: ('0.851', '1.303', '1.684', '2.021', '2.423', '2.704'),
    50: ('0.849', '1.299', '1.676', '2.009', '2.403', '2.678'),
    60: ('0.848', '1.296', '1.671', '2.000', '2.390', '2.660'),
    70: ('0.847', '1.294', '1.667', '1.994', '2.381', '2.648'),
    80: ('0.846', '1.292', '1.664', '1.990', '2.374', '2.639'),
    90: ('0.846', '1.291', '1.662', '1.987', '2.368', '2.632'),
    100: ('0.845', '1.290', '1.660', '1.984', '2.364', '2.626'),
    120: ('0.845', '1.289', '1.658', '1.980', '2.358', '2.617'),
    INF: ('0.842', '1.282', '1.645', '1.96', '2.326', '2.576'),
}


def t_row(df):
    """The printed row the book route uses: df itself, or the next smaller printed row."""
    if df in TABLE_D:
        return df
    return max(r for r in TABLE_D if r < df)


def t_table(df, area):
    """Table D value, or None when the area is not a column of the table."""
    for i, a in enumerate(T_AREAS):
        if abs(a - area) < 1e-9:
            return Decimal(TABLE_D[t_row(df)][i])
    return None


def z_cum_table(p):
    """Tables A/B route: the two-place z whose printed cumulative area (4 places) is closest to p."""
    z = stats.norm.ppf(p)
    best = None
    for zz in (math.floor(z * 100) / 100, math.ceil(z * 100) / 100):
        a = round(stats.norm.cdf(zz), 4)
        d = abs(a - p)
        if best is None or d < best[0] - 1e-12:
            best = (d, zz)
    return Decimal('%.2f' % best[1])


def z_table(cl):
    for k, v in Z_TABLE.items():
        if abs(k - cl) < 1e-9:
            return v
    return z_cum_table(1 - (1 - cl) / 2)


def z_one_tail_table(alpha):
    """Table route for z_alpha (alpha NOT halved): the two-sided table at level 1 - 2 alpha, else Table A/B."""
    lvl = 1 - 2 * alpha
    for k, v in Z_TABLE.items():
        if abs(k - lvl) < 1e-9:
            return v
    return z_cum_table(1 - alpha)


# --- inputs ------------------------------------------------------------------------------------

def D(x):
    if isinstance(x, Decimal):
        return x
    if isinstance(x, int):
        return Decimal(x)
    return Decimal(repr(float(x)))


def r(x, p):
    return D(x).quantize(Decimal(1).scaleb(-p), rounding=ROUND_HALF_UP)


def _num(v):
    s = str(v).replace('{,}', '').replace(',', '').replace('%', '').replace('−', '-').replace('\\minus', '-').strip()
    s = s.replace('{', '').replace('}', '')
    return float(s)


def _setname(q, spec):
    return spec.get('set') or next(iter(q.sets))


def data_values(q, row, spec):
    html = str(q.cell(_setname(q, spec), spec['data'], row) or '')
    # one value per cell; a negative is <mo>&#x2212;</mo><mn>6</mn> (the house form), so read the whole cell
    cells = re.findall(r'<td[^>]*>(.*?)</td>', html, re.S)
    vals = []
    for c in cells:
        c = c.replace('&#x2212;', '-').replace('−', '-').replace('&minus;', '-')
        v = re.sub(r'<[^>]+>', '', c).replace(' ', '').strip()
        if v:
            vals.append(v)
    return [_num(v) for v in vals]


def inputs(q, row, spec):
    sn = _setname(q, spec)

    def c(k):
        return _num(q.cell(sn, spec[k], row))
    t = spec['topic']
    out = {}
    cl = c('cl')
    out['cl'] = cl / 100 if cl > 1 else cl
    if t in ('g3_dis4_mean_z', 'g3_dis4_mean_t'):
        if spec.get('data'):
            d = data_values(q, row, spec)
            out['data'] = d
            out['n'] = len(d)
            out['n_stated'] = int(round(c('n'))) if spec.get('n') else None
            out['xbar'] = sum(d) / len(d)
            out['ss'] = sum((v - out['xbar']) ** 2 for v in d)
            out['sd'] = math.sqrt(out['ss'] / (len(d) - 1))
        else:
            out['n'] = int(round(c('n')))
            out['xbar'] = c('xbar')
            out['sd'] = c('sigma') if t == 'g3_dis4_mean_z' else c('s')
    elif t == 'g3_dis4_prop_ci':
        n = int(round(c('n')))
        x = int(round(c('x')))
        out['n'], out['given'] = n, x
        out['x'] = n - x if spec.get('complement') else x
    elif t == 'g3_dis4_prop_n':
        out['p'] = c('p')
        out['E'] = c('E')
    return out


# --- quantities ----------------------------------------------------------------------------------

_cache = {}


def _crit_routes(cl):
    a = 1 - cl
    zt = stats.norm.isf(a / 2)
    return a, zt


def quantities(q, row, spec):
    key = (getattr(q, 'path', id(q)), row, spec.get('topic'))
    if key in _cache:
        return _cache[key]
    I = inputs(q, row, spec)
    t = spec['topic']
    cl = I['cl']
    a = 1 - cl
    Q = {}

    def add(name, fam, kind, value, label, tags=(), fb=False):
        value = tuple(D(v) for v in value) if isinstance(value, tuple) else D(value)
        Q[name] = {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(tags),
                   'feedback_expected': fb}

    if t in ('g3_dis4_mean_z', 'g3_dis4_prop_ci', 'g3_dis4_prop_n'):
        ztb = z_table(cl)
        zte = stats.norm.isf(a / 2)
        crit = [('tbl', float(ztb), 'the table z'), ('tech', zte, 'technology'), ('tech3', float(r(zte, 3)), 'technology rounded to three places')]
        add('crit_tbl', 'crit', 'right', ztb, 'the critical value from the table', ('table',))
        add('crit_tech', 'crit', 'right', zte, 'the critical value with technology', ('tech',))
        za_tb, za_te = z_one_tail_table(a), stats.norm.isf(a)
        add('crit_alpha_tbl', 'crit', 'wrong', za_tb, 'z for alpha, not alpha/2 (table)', fb=True)
        add('crit_alpha_tech', 'crit', 'wrong', za_te, 'z for alpha, not alpha/2 (technology; the same mistake from the other route)', fb=True)
        add('crit_neg_tbl', 'crit', 'wrong', -ztb, 'the left-tail z (negative sign), table value', fb=True)
        add('crit_neg_tech', 'crit', 'wrong', -zte, 'the left-tail z (negative sign), technology value (the same mistake from the other route)', fb=True)
        add('crit_half', 'crit', 'wrong', a / 2, 'the tail area alpha/2 reported in place of z')
        add('crit_center', 'crit', 'wrong', stats.norm.ppf(0.5 + a / 2), 'z for a centre area of alpha/2 (Table C read with alpha/2)')
    else:
        n = I['n']
        df = n - 1
        ttb = t_table(df, a / 2)
        tte = stats.t.isf(a / 2, df)
        crit = [('tech', tte, 'technology')]
        if ttb is not None:
            crit.insert(0, ('tbl', float(ttb), 'the t table'))
            add('crit_tbl', 'crit', 'right', ttb, 'the critical value from Table D (df = n - 1)', ('table',))
        add('crit_tech', 'crit', 'right', tte, 'the critical value with technology (df = n - 1)', ('tech',))
        for nm, d2, lab in (('dfm2', n - 2, 'n - 2 degrees of freedom'), ('dfn', n, 'n in place of n - 1')):
            if d2 >= 1:
                tv = t_table(d2, a / 2)
                if tv is not None:
                    add('crit_%s_tbl' % nm, 'crit', 'wrong', tv, lab + ' (table)', fb=True)
                add('crit_%s_tech' % nm, 'crit', 'wrong', stats.t.isf(a / 2, d2), lab + ' (technology)', fb=True)
        tv = t_table(df, a)
        if tv is not None:
            add('crit_alpha_tbl', 'crit', 'wrong', tv, 'alpha not divided by 2 (table)', fb=True)
        add('crit_alpha_tech', 'crit', 'wrong', stats.t.isf(a, df), 'alpha not divided by 2 (technology)', fb=True)
        add('crit_z', 'crit', 'wrong', z_table(cl), 'the z value in place of t')
        add('crit_neg', 'crit', 'wrong', -(ttb if ttb is not None else tte), 'the left-tail t (negative sign)')

    if t in ('g3_dis4_mean_z', 'g3_dis4_mean_t'):
        n, xb, sd = I['n'], I['xbar'], I['sd']
        se = sd / math.sqrt(n)
        if 'data' in I:
            add('mean', 'mean', 'right', xb, 'the sample mean')
            add('mean_sum', 'mean', 'wrong', sum(I['data']), 'the sum, not divided by n', fb=True)
            add('mean_nm1', 'mean', 'wrong', sum(I['data']) / (n - 1), 'the sum divided by n - 1', fb=True)
            d = I['data']
            add('mean_subtract', 'mean', 'wrong', (d[0] - sum(d[1:])) / n, 'the values subtracted (x1 - x2 - ...) and divided by n', fb=True)
            add('sd', 'sd', 'right', sd, 'the sample standard deviation (n - 1)')
            add('sd_pop', 'sd', 'wrong', math.sqrt(I['ss'] / n), 'n in place of n - 1 (population standard deviation)', fb=True)
            add('sd_np1', 'sd', 'wrong', math.sqrt(I['ss'] / (n + 1)), 'n + 1 in place of n - 1', fb=True)
            add('sd_var', 'sd', 'wrong', I['ss'] / (n - 1), 'the sample variance (no square root)', fb=True)
        for rn, cv, lab in crit:
            e = cv * se
            tags = ('table',) if rn == 'tbl' else ('tech',)
            add('me_' + rn, 'me', 'right', e, 'the margin of error with ' + lab, tags)
            add('ci_' + rn, 'ci', 'right', (xb - e, xb + e), 'the interval with ' + lab, tags)
            Q['me_' + rn]['route'] = {'crit': D(cv)}
            Q['ci_' + rn]['route'] = {'crit': D(cv), 'me': D(e)}
        add('me_noz', 'me', 'wrong', se, 'no critical value (the standard deviation over sqrt(n) alone)', fb=True)
        for rn, cv, lab in crit[:2]:
            other = '' if rn == crit[0][0] else ' (the same mistake from the other route)'
            src = ' [' + lab + ']'
            add('me_nosqrt_' + rn, 'me', 'wrong', cv * sd / n, 'n in place of sqrt(n)' + src + other, fb=True)
            add('me_nodiv_' + rn, 'me', 'wrong', cv * sd, 'not divided by sqrt(n)' + src + other, fb=True)
            add('me_xbar_' + rn, 'me', 'wrong', cv * xb / math.sqrt(n), 'the mean in place of the standard deviation' + src + other, fb=True)
            if t == 'g3_dis4_mean_z':      # the 10.2 mistake: the given sigma treated as a variance
                add('me_sqrtsd_' + rn, 'me', 'wrong', cv * math.sqrt(sd) / math.sqrt(n), 'sqrt(sigma), sigma treated as a variance' + src + other, fb=True)
            e = cv * se
            add('ci_swap_' + rn, 'ci', 'wrong', (xb + e, xb - e), 'the endpoints swapped' + src + other, fb=True)
            add('ci_sign_' + rn, 'ci', 'wrong', (-(xb - e), xb + e), 'a sign error in the lower endpoint (E - mean)' + src + other, fb=True)
            add('ci_sd_' + rn, 'ci', 'wrong', (sd - e, sd + e), 'the standard deviation in place of the mean' + src + other, fb=True)
            if 'data' not in I:
                add('ci_n_' + rn, 'ci', 'wrong', (n - e, n + e), 'the sample size in place of the mean' + src + other, fb=True)
        if t == 'g3_dis4_mean_z':
            for rn, cv, lab in (('tbl', float(z_one_tail_table(a)), 'table'), ('tech', stats.norm.isf(a), 'technology')):
                add('me_alpha_' + rn, 'me', 'wrong', cv * se, 'z for alpha, not alpha/2 (%s)' % lab, fb=True)
            # an earlier step's critical-value mistake carried into the interval is not modelled for the
            # interval step: that step already marked it wrong, and the one-place interval hides it
        else:
            df = n - 1
            add('me_z', 'me', 'wrong', float(z_table(cl)) * se, 'z in place of t')
            tv = t_table(df, a)
            add('me_alpha', 'me', 'wrong', float(tv if tv is not None else stats.t.isf(a, df)) * se, 'alpha not divided by 2')

    if t == 'g3_dis4_prop_ci':
        n, x = I['n'], I['x']
        p = x / n
        se = math.sqrt(p * (1 - p) / n)
        add('phat', 'phat', 'right', p, 'the sample proportion x/n')
        add('phat_comp', 'phat', 'wrong', 1 - p, 'the proportion of the other outcome', fb=True)
        if n - x:
            add('phat_x_over_other', 'phat', 'wrong', x / (n - x), 'x divided by the other count', fb=True)
        if x:
            add('phat_other_over_x', 'phat', 'wrong', (n - x) / x, 'the other count divided by x', fb=True)
            add('phat_n_over_x', 'phat', 'wrong', n / x, 'n divided by x (fraction upside down)', fb=True)
        for rn, cv, lab in crit:
            e = cv * se
            tags = ('table',) if rn == 'tbl' else ('tech',)
            add('me_' + rn, 'me', 'right', e, 'the margin of error with ' + lab + ' and the full-precision p-hat', tags)
            add('ci_' + rn, 'ci', 'right', (p - e, p + e), 'the interval with ' + lab, tags)
        for rn, cv, lab in crit[:2]:
            other = '' if rn == crit[0][0] else ' (the same mistake from the other route)'
            src = ' [' + lab + ']'
            add('me_plus_' + rn, 'me', 'wrong', cv * math.sqrt(p * (1 + p) / n), 'p(1 + p) in place of p(1 - p)' + src + other, fb=True)
            e = cv * se
            add('ci_swap_' + rn, 'ci', 'wrong', (p + e, p - e), 'the endpoints swapped' + src + other, fb=True)
            add('ci_sign_' + rn, 'ci', 'wrong', (-(p - e), p + e), 'a sign error in the lower endpoint' + src + other, fb=True)
            add('ci_crit_' + rn, 'ci', 'wrong', (p - cv, p + cv), 'the critical value in place of the margin of error' + src + other, fb=True)
        add('me_noz', 'me', 'wrong', se, 'no critical value (the standard error alone)', fb=True)
        add('ci_se', 'ci', 'wrong', (p - se, p + se), 'the standard error in place of the margin of error', fb=True)
        for rn, cv, lab in (('tbl', float(z_one_tail_table(a)), 'table'), ('tech', stats.norm.isf(a), 'technology')):
            add('me_alpha_' + rn, 'me', 'wrong', cv * se, 'z for alpha, not alpha/2 (%s)' % lab
                + ('' if rn == 'tbl' else ' (the same mistake from the other route)'), fb=True)

    if t == 'g3_dis4_prop_n':
        p, E = I['p'], I['E']

        def need(z, pp=p, e2=None, sq=True):
            num = (z ** 2 if sq else z) * pp * (1 - pp)
            return num / (E ** 2 if e2 is None else e2)

        def up(v):
            return math.ceil(round(v, 9))
        for rn, cv, lab in crit:
            add('n_' + rn, 'n', 'right', up(need(cv)), 'the sample size with ' + lab + ', rounded up', ('table',) if rn == 'tbl' else ('tech',))
        for rn, cv, lab in crit[:2]:
            other = '' if rn == 'tbl' else ' (the same mistake from the other route)'
            src = ' [' + lab + ']'
            add('n_half_' + rn, 'n', 'wrong', up(need(cv, pp=0.5)), '0.5 in place of the earlier estimate' + src + other, fb=True)
            add('n_zsq_' + rn, 'n', 'wrong', up(need(cv, sq=False)), 'z not squared' + src + other, fb=True)
            add('n_esq_' + rn, 'n', 'wrong', up(need(cv, e2=E)), 'E not squared' + src + other, fb=True)
            add('n_round_' + rn, 'n', 'wrong', int(round(need(cv))), 'rounded to the nearest whole number, not up' + src)
        for rn, cv, lab in (('tbl', float(z_one_tail_table(a)), 'table'), ('tech', stats.norm.isf(a), 'technology')):
            add('n_alpha_' + rn, 'n', 'wrong', up(need(cv)), 'z for alpha, not alpha/2 (%s)' % lab
                + ('' if rn == 'tbl' else ' (the same mistake from the other route)'), fb=True)
    _mark_expected_feedback(q, row, Q)
    _cache[key] = Q
    return Q


def _mistake_class(name):
    return re.sub(r'_(tbl|tech|tech3|x)$', '', name)


def _mark_expected_feedback(q, row, Q):
    """A mistake is expected to get its own feedback when the question stores that mistake (from any
    route) in this version: then the same mistake made from the other route (table vs technology)
    should land on a stored answer too. Mistakes the question does not list at all are only checked
    for credit, not for feedback."""
    stored = set()
    for st in q.steps:
        if st.get('answerType') != 'freeResponse':
            continue
        fam = family_of_text(q.render(st.get('questionStatement') or '', row), '')
        for ans in st.get('answers') or []:
            if (ans.get('credit') or 0) >= 100:
                continue
            vals = [q.value(b, row) for b in boxes(ans)]
            if any(v is None for v in vals):
                continue
            da, tol = settings(st, ans)
            for name, it in Q.items():
                if it['family'] != fam or it['kind'] != 'wrong':
                    continue
                v = it['value'] if isinstance(it['value'], tuple) else (it['value'],)
                if len(v) == len(vals) and all(accepts(round_half_up(x, da), y, da, tol) for x, y in zip(v, vals)):
                    stored.add(_mistake_class(name))
    for name, it in Q.items():
        if it['kind'] == 'wrong':
            it['feedback_expected'] = _mistake_class(name) in stored


def _full_precision(text):
    return bool(re.search(r'full precision', text or '', re.I))


def extra(q, row, spec, unit):
    """Routes that use the ROUNDED answer of an earlier step. They are right where the step does
    not ask for full precision (the student honestly carries the answer typed earlier) and are
    not judged where it does ("Use full precision ..., not the rounded answers")."""
    text = q.render(unit.get('questionStatement') or '', row)
    kind = 'other' if _full_precision(text) else 'right'
    why = (' (rounded earlier answer; this step asks for full precision, so not judged)' if kind == 'other'
           else ' (rounded earlier answer; this step does not ask for full precision)')
    I = inputs(q, row, spec)
    t = spec['topic']
    a = 1 - I['cl']
    out = {}

    def add(name, fam, value, label):
        value = tuple(D(v) for v in value) if isinstance(value, tuple) else D(value)
        out[name] = {'family': fam, 'kind': kind, 'value': value, 'label': label + why, 'tags': {'rounded-prior'},
                     'feedback_expected': False}
    places = step_places(q)
    if t == 'g3_dis4_prop_ci':
        n = I['n']
        pp = places.get('phat', 3)
        p = float(r(I['x'] / n, pp))
        for rn, cv in (('tbl', float(z_table(I['cl']))), ('tech', stats.norm.isf(a / 2))):
            e = cv * math.sqrt(p * (1 - p) / n)
            add('me_rp_' + rn, 'me', e, 'the margin of error with p-hat rounded to %d places (Step 1) and the %s z' % (pp, 'table' if rn == 'tbl' else 'technology'))
            add('ci_rp_' + rn, 'ci', (p - e, p + e), 'the interval with p-hat rounded to %d places' % pp)
            if 'me' in places:
                pf = I['x'] / n
                er = float(r(cv * math.sqrt(pf * (1 - pf) / n), places['me']))
                add('ci_rpe_' + rn, 'ci', (p - er, p + er), 'the interval with the rounded p-hat and the rounded margin of error')
    if t in ('g3_dis4_mean_z', 'g3_dis4_mean_t'):
        n = I['n']
        if 'data' in I:
            xr = float(r(I['xbar'], places.get('mean', 1)))
            ss_r = sum((v - xr) ** 2 for v in I['data'])
            add('sd_rp', 'sd', math.sqrt(ss_r / (n - 1)), 'the standard deviation from the mean rounded to %d place(s)' % places.get('mean', 1))
            sr = float(r(I['sd'], places.get('sd', 1)))
            df = n - 1
            for rn, cv in (('tbl', t_table(df, a / 2)), ('tech', stats.t.isf(a / 2, df))):
                if cv is None:
                    continue
                e = float(cv) * sr / math.sqrt(n)
                add('me_rp_' + rn, 'me', e, 'the margin of error with s rounded to %d place(s) (Step 2), %s' % (places.get('sd', 1), 'table t' if rn == 'tbl' else 'technology t'))
                add('ci_rp_' + rn, 'ci', (xr - e, xr + e), 'the interval with the rounded mean and the rounded s')
        if 'me' in places:
            for rn, it in quantities(q, row, spec).items():
                if rn.startswith('me_') and it['kind'] == 'right':
                    er = float(r(it['value'], places['me']))
                    xr = float(r(I['xbar'], places['mean'])) if 'mean' in places else I['xbar']
                    add('ci_rpe_' + rn[3:], 'ci', (xr - er, xr + er), 'the interval with the margin of error rounded to %d places' % places['me'])
    return out


def step_places(q):
    """Places each step asks for, by family (from version 1's wording)."""
    out = {}
    for st in q.steps:
        t = q.render(st.get('questionStatement') or '', 0)
        f = family_of_text(t, '')
        p = asked_places(t)
        if f and isinstance(p, int):
            out.setdefault(f, p)
    return out


# --- multiple choice -------------------------------------------------------------------------

def check_choice(q, row, unit, spec, lab):
    return None


# --- per-version checks ---------------------------------------------------------------------------

NUMRE = re.compile(r'(?<![\w.])\d+(?:\.\d+)?')


def _nums(text):
    return [Decimal(m) for m in NUMRE.findall(text.replace('{,}', '').replace(',', ''))]


def _known_values(q, row, spec):
    """Every legitimate number a Solution may print, at full precision."""
    I = inputs(q, row, spec)
    vals = []
    for k in ('cl', 'n', 'xbar', 'sd', 'x', 'given', 'p', 'E', 'ss', 'n_stated'):
        if I.get(k) is not None:
            vals.append(float(I[k]))
    vals += I.get('data', [])
    cl = I['cl']
    a = 1 - cl
    vals += [cl * 100, a, a / 2, 1 - a / 2]
    for it in quantities(q, row, spec).values():
        if it['kind'] == 'right':
            v = it['value'] if isinstance(it['value'], tuple) else (it['value'],)
            vals += [float(x) for x in v]
        for k, v in (it.get('route') or {}).items():
            vals.append(float(v))
    t = spec['topic']
    if t == 'g3_dis4_prop_ci':
        p = I['x'] / I['n']
        vals += [p, 1 - p, p * (1 - p), math.sqrt(p * (1 - p) / I['n']), I['n'] - I['x']]
    if t == 'g3_dis4_prop_n':
        p = I['p']
        for z in (float(z_table(cl)), stats.norm.isf(a / 2), float(r(stats.norm.isf(a / 2), 3))):
            vals += [z ** 2, z ** 2 * p * (1 - p) / I['E'] ** 2]
        vals += [p * (1 - p), I['E'] ** 2, 1 - p]
    if t in ('g3_dis4_mean_z', 'g3_dis4_mean_t'):
        vals += [I['n'] - 1, I['sd'] / math.sqrt(I['n']), math.sqrt(I['n'])]
        if 'data' in I:
            vals += [sum(I['data']), I['sd'] ** 2]
            xr = float(r(I['xbar'], 1))
            vals.append(sum((v - xr) ** 2 for v in I['data']))
        for k, it in extra(q, row, spec, {'questionStatement': ''}).items():
            v = it['value'] if isinstance(it['value'], tuple) else (it['value'],)
            vals += [float(x) for x in v]
    return vals


def _matches(num, vals):
    s = str(num)
    k = len(s.split('.')[1]) if '.' in s else 0
    for v in vals:
        av = abs(D(v))
        if r(av, k) == num:
            return True
        # a value printed truncated (cut off, not rounded) is still the same value
        if k >= 4 and abs(av - num) < Decimal(1).scaleb(-k):
            return True
    return False


TBL_CAPTION = re.compile(r'row for (\d+) degrees of freedom and the column for an upper tail area of (\d+(?:\.\d+)?):\s*(\d+(?:\.\d+)?)')


def _check_t_table(html, df, half, tbl, where):
    out = []
    m = re.search(r'<table[^>]*solutionContentTable[^>]*>(.*?)</table>', html, re.S)
    if not m:
        return out
    t = m.group(1)
    cap = TBL_CAPTION.search(re.sub(r'<[^>]+>', '', t))
    if cap:
        cdf, carea, cval = int(cap.group(1)), Decimal(cap.group(2)), Decimal(cap.group(3))
        if cdf != df:
            out.append(('ERROR', 'table-caption-df', where, 'the t-table caption names the row for %d degrees of freedom; df = n - 1 = %d.' % (cdf, df), 'caption df %d, df %d' % (cdf, df)))
        if abs(float(carea) - half) > 1e-9:
            out.append(('ERROR', 'table-caption-area', where, 'the t-table caption names the wrong upper-tail column.', 'caption %s, alpha/2 %s' % (carea, half)))
        if tbl is not None and cval != tbl:
            out.append(('ERROR', 'table-caption-value', where, 'the t-table caption quotes a value that is not the book value.', 'caption %s, Table D %s' % (cval, tbl)))
    def plain(x):
        return re.sub(r'<[^>]+>', '', x).strip()
    head_row = re.search(r'<thead>(.*?)</thead>', t, re.S)
    heads = [plain(h) for h in re.findall(r'<th[^>]*>(.*?)</th>', head_row.group(1) if head_row else '', re.S)]
    heads = ['df'] + [h for h in heads if re.fullmatch(r'\d*\.\d+', h)]     # the area columns, in order
    rows = [(plain(lab), cells) for lab, cells in re.findall(r'<tr>\s*<th scope="row"[^>]*>(.*?)</th>(.*?)</tr>', t, re.S)]
    rows = [(lab, cells) for lab, cells in rows if lab.isdigit()]
    shown = set()
    for lab, cells in rows:
        dfr = int(lab)
        shown.add(dfr)
        tds = [(attr, plain(val)) for attr, val in re.findall(r'<td([^>]*)>(.*?)</td>', cells, re.S)]
        for (attr, val), h in zip(tds, heads[1:]):
            area = float(h)
            book = t_table(dfr, area) if dfr in TABLE_D else None
            if book is not None and Decimal(val.strip()) != book:
                out.append(('ERROR', 'table-cell', where, 'a t-table cell does not match DIS4 Table D.', 'df %d, area %s: %s vs book %s' % (dfr, h, val, book)))
            if 'mark' in attr:
                if dfr != df or abs(area - half) > 1e-9:
                    out.append(('ERROR', 'table-highlight', where,
                                'the highlighted t-table cell is not the cell the student needs.',
                                'highlighted df %d, area %s (%s); needed df %d, area %s (%s)' % (dfr, h, val.strip(), df, round(half, 6), tbl)))
    if df in TABLE_D and rows and df not in shown:
        out.append(('ERROR', 'table-row-missing', where, 'the t-table excerpt does not show the row the student needs.', 'df %d' % df))
    return out


def check_version(q, row, spec):
    out = []
    try:
        I = inputs(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the inputs.', str(e))]
    t = spec['topic']
    cl = I['cl']
    a = 1 - cl
    head = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row)
    # --- conditions (DIS 4e 10.2-10.4)
    if t in ('g3_dis4_mean_z', 'g3_dis4_mean_t'):
        if I['n'] <= 30 and not re.search(r'normal', head, re.I):
            out.append(('ERROR', 'condition', 'stem', 'n is 30 or less and the stem does not say the population is approximately normal.', 'n = %d' % I['n']))
        if 'data' in I and I.get('n_stated') is not None and I['n_stated'] != I['n']:
            out.append(('ERROR', 'data-count', 'stem', 'the stem names a different number of values than the data table shows.', '%s vs %d' % (I['n_stated'], I['n'])))
    if t == 'g3_dis4_mean_t':
        df = I['n'] - 1
        if df not in TABLE_D:
            out.append(('NOTE', 'df-not-printed', 'data', 'df = %d is not a printed row of Table D; the table route uses row %d.' % (df, t_row(df))))
        if t_table(df, a / 2) is None:
            out.append(('WARN', 'no-table-column', 'data', 'alpha/2 = %g is not a column of Table D, so there is no table route.' % (a / 2)))
    if t == 'g3_dis4_prop_ci':
        n, x = I['n'], I['x']
        if x < 10 or n - x < 10:
            out.append(('ERROR', 'condition', 'stem', 'n p-hat or n(1 - p-hat) is below 10 (DIS 4e 10.4).', 'x = %d, n - x = %d' % (x, n - x)))
    if min(abs(cl - k) for k in (0.80, 0.85, 0.90, 0.95, 0.98, 0.99)) > 1e-9:
        out.append(('WARN', 'level', 'stem', 'an unusual confidence level.', str(cl)))

    # --- what the screens print
    Q = quantities(q, row, spec)
    known = _known_values(q, row, spec)
    tb = Q.get('crit_tbl', {}).get('value')
    for st in q.steps:
        where = 'Part %s' % st.get('step', q.steps.index(st) + 1)
        for fld in ('hint', 'solution'):
            raw = st.get(fld) or ''
            if not raw:
                continue
            # the t-table excerpt is checked cell by cell below; the words around it are checked here
            plain = re.sub(r'<table[^>]*solutionContentTable.*?</table>', ' ', q._sub_vars(raw, row, []), flags=re.S)
            # the number-line figure: its labels must be the interval the key accepts and the point estimate
            for svg in re.findall(r'<svg.*?</svg>', plain, re.S):
                labels = [Decimal(x) for x in re.findall(r'<text[^>]*>\s*([-−]?\d+(?:\.\d+)?)\s*</text>', svg)]
                if labels and t == 'g3_dis4_prop_ci':
                    k = len(str(labels[0]).split('.')[1]) if '.' in str(labels[0]) else 0
                    pe = r(I['x'] / I['n'], k)
                    ok_iv = [tuple(r(v, k) for v in it['value']) for it in Q.values() if it['family'] == 'ci' and it['kind'] == 'right']
                    ends = tuple(sorted(x for x in labels if x != pe)) if len(labels) == 3 else None
                    if pe not in labels or ends not in ok_iv:
                        out.append(('ERROR', 'figure-labels', '%s %s' % (where, fld),
                                    'the number-line figure labels are not the interval and the sample proportion.',
                                    'labels %s; p-hat %s; intervals %s' % (', '.join(map(str, labels)), pe, ', '.join('(%s, %s)' % iv for iv in ok_iv))))
            plain = re.sub(r'<svg.*?</svg>', ' ', plain, flags=re.S)
            txt = re.sub(r'\s+', ' ', _render_spaced(q, plain, row))
            # numbers with three or more places are worked values: each must be one a legitimate route gives
            for m in re.finditer(r'(?<![\w.])(\d+\.\d{3,})(?![\d])', txt):
                v = Decimal(m.group(1))
                if not _matches(v, known):
                    out.append(('WARN', 'printed-value', '%s %s' % (where, fld),
                                'prints a worked value no legitimate route gives.',
                                '%s in "...%s..."' % (v, txt[max(0, m.start() - 60):m.end() + 20])))
            if t == 'g3_dis4_mean_t':
                df = I['n'] - 1
                for m in re.finditer(r'(\d+) degrees of freedom', txt):
                    if int(m.group(1)) != df:
                        out.append(('ERROR', 'df-text', '%s %s' % (where, fld), 'names %s degrees of freedom; df = n - 1 = %d.' % (m.group(1), df)))
                for m in re.finditer(r'upper tail area of (\d+(?:\.\d+)?)', txt):
                    if abs(float(m.group(1)) - a / 2) > 1e-9:
                        out.append(('ERROR', 'area-text', '%s %s' % (where, fld), 'names an upper tail area of %s; alpha/2 = %g.' % (m.group(1), a / 2)))
                m = re.search(r'critical t-value, t α / 2, is (\d+(?:\.\d+)?)', txt)
                if m and tb is not None and Decimal(m.group(1)) != tb:
                    out.append(('ERROR', 'crit-text', '%s %s' % (where, fld), 'quotes t = %s; Table D gives %s.' % (m.group(1), tb)))
                if re.search(r'two tails', txt, re.I) and fld == 'solution':
                    out.append(('ERROR', 'two-tail-claim', '%s %s' % (where, fld),
                                'says the t table can be read with the two-tail area alpha; DIS4 Table D has only '
                                '"Area to the Right" columns, and reading column alpha gives t for alpha, not alpha/2.',
                                'column %g gives %s, the answer is %s' % (a, t_table(I['n'] - 1, a) if t_table(I['n'] - 1, a) is not None else 'no column', tb)))
                sub = q._sub_vars(raw, row, [])
                out += _check_t_table(sub, df, a / 2, tb, '%s %s' % (where, fld))
            if t in ('g3_dis4_mean_z', 'g3_dis4_prop_ci', 'g3_dis4_prop_n'):
                for m in re.finditer(r'z α / 2 = (\d+(?:\.\d+)?)|z (\d+(?:\.\d+)?) = (\d+(?:\.\d+)?)|critical value z (\d+(?:\.\d+)?)', txt):
                    if m.group(1):
                        val = Decimal(m.group(1))
                        if val not in (r(Q['crit_tbl']['value'], len(m.group(1).split('.')[1])), Q['crit_tbl']['value'],
                                       r(Q['crit_tech']['value'], len(m.group(1).split('.')[1]))):
                            out.append(('ERROR', 'crit-text', '%s %s' % (where, fld), 'quotes z = %s, which no route gives.' % val))
                    if m.group(2) and abs(float(m.group(2)) - a / 2) > 1e-9 and abs(float(m.group(2)) - a) > 1e-9:
                        out.append(('ERROR', 'area-text', '%s %s' % (where, fld), 'names z for area %s; alpha/2 = %g.' % (m.group(2), a / 2)))
                    if m.group(4) and abs(float(m.group(4)) - a / 2) > 1e-9:
                        out.append(('ERROR', 'area-text', '%s %s' % (where, fld), 'names z for area %s; alpha/2 = %g.' % (m.group(4), a / 2)))

    # --- the stored answers themselves: every 100% answer is a named route, no wrong answer is a right one,
    # no two wrong answers share a value, and each wrong answer is a modelled mistake
    for st in q.steps:
        if st.get('answerType') != 'freeResponse':
            continue
        where = 'Part %s' % st.get('step', q.steps.index(st) + 1)
        text = q.render(st.get('questionStatement') or '', row)
        fam = family_of_text(text, '')
        QQ = dict(Q)
        QQ.update(extra(q, row, spec, st))
        rights = [it for it in QQ.values() if it['family'] == fam and it['kind'] in ('right', 'other')]
        wrongs = {k: it for k, it in QQ.items() if it['family'] == fam and it['kind'] == 'wrong'}
        seen = {}
        for i, ans in enumerate(st.get('answers') or []):
            vals = [q.value(b, row) for b in boxes(ans)]
            if any(v is None for v in vals):
                continue
            da, tol = settings(st, ans)
            credit = ans.get('credit') or 0

            def same(it):
                v = it['value'] if isinstance(it['value'], tuple) else (it['value'],)
                return len(v) == len(vals) and all(accepts(round_half_up(x, da), y, da, tol) for x, y in zip(v, vals))
            hit_r = [it for it in rights if same(it) and it['kind'] == 'right']
            hit_o = [it for it in rights if same(it)]
            if credit >= 100 and not hit_r:
                if hit_o:
                    out.append(('NOTE', 'key-is-rounded-route', where, 'a 100%% answer (answer %d) is only the rounded-earlier-answer route (%s).'
                                % (i + 1, hit_o[0]['label']), ', '.join(map(str, vals))))
                else:
                    out.append(('ERROR', 'key-not-a-route', where, 'a 100%% answer (answer %d) is not the value of any legitimate route.' % (i + 1),
                                ', '.join(map(str, vals))))
            if credit < 100:
                if hit_r:
                    out.append(('ERROR', 'wrong-answer-is-right', where, 'wrong answer %d equals a legitimate route (%s).' % (i + 1, hit_r[0]['label']),
                                ', '.join(map(str, vals))))
                keyv = tuple(round_half_up(v, da) for v in vals)
                fb = re.sub(r'\s+', ' ', q.render(ans.get('explainError') or '', row)).strip()
                if keyv in seen and seen[keyv][1] != fb:
                    out.append(('ERROR', 'duplicate-wrong', where, 'wrong answers %d and %d have the same value with different feedback, '
                                'so one of the two explanations is never shown.' % (seen[keyv][0] + 1, i + 1), ', '.join(map(str, vals))))
                seen.setdefault(keyv, (i, fb))
                if not any(same(it) for it in wrongs.values()) and not hit_r:
                    out.append(('NOTE', 'unmodelled-wrong', where, 'wrong answer %d is not one of the modelled mistakes; check its feedback by hand.' % (i + 1),
                                ', '.join(map(str, vals))))
    return out


def load(q, row, spec):
    if spec.get('data'):
        return {'number of data values': len(data_values(q, row, spec))}
    return {}
