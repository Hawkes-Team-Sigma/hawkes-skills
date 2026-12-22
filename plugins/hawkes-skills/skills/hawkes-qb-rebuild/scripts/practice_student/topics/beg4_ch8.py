"""BEG 4e Chapter 8 calculators (8.1 mean with sigma known and the sample size for a mean, 8.2 the
t-distribution, 8.3 mean with sigma unknown, 8.4 proportion and the sample size for a proportion,
8.5 variance and standard deviation), built for the 2026-11-21 Chapter 8 gate folder.

Book method (BEG3 Chapter 8, pdftotext of "BEG3 Chapter 8 Confidence Intervals.pdf" and the BEG3
Appendix tables; BEG4 uses 2.576 for 99%, Hala 2026-11-06):
  z, table      0.80 1.28, 0.90 1.645, 0.95 1.96, 0.98 2.33, 0.99 2.576; any other level: the
                two-place z whose 4-place cumulative area is closest to 1 - alpha/2 (85%: 1.44).
  z, technology the exact z.
  t, table      the BEG3 t-table (Appendix C): rows 1-32, 34, 36, 38, 40, 45, 50, 55, 60, 70, 80, 90,
                100, 120, 200, 300, 400, 500, 750, 1000; "if the number of degrees of freedom you
                desire is not listed ... use the entry for the next smaller number" (BEG3 8.2).
                Printed to three places; t is reported to three places (BEG3 8.2 rounding rule).
  t, technology the exact t with df = n - 1.
  chi-square    BEG3 Table G through variance_ci (closest printed row, the mean of the two rows
                when exactly halfway; BEG3 8.5).
  E = z sigma / sqrt(n); E = t s / sqrt(n); E = z sqrt(p-hat(1 - p-hat) / n); x-bar -/+ E; p-hat -/+ E.
  Sample size n = (z sigma / E)^2 and n = p-hat(1 - p-hat)(z / E)^2 (0.5 when no estimate is known),
  "always round up to the next larger whole number" (BEG3 8.1, 8.4).
  Variance: (n - 1)s^2 / chi^2_(alpha/2) < sigma^2 < (n - 1)s^2 / chi^2_(1 - alpha/2); the
  standard deviation interval is the square root of each endpoint (BEG3 8.5).
  Conditions: sigma known and (normal population or n >= 30) -> z; sigma unknown and (normal or
  n >= 30) -> t (8.2/8.3); n p-hat >= 10 and n(1 - p-hat) >= 10 (8.4); chi-square needs an
  approximately normal population at any n (8.5).
Hand route (hawkes-qb-tech-answers, "Confidence-interval questions"): the table critical value,
full precision everywhere else; technology: the exact critical value. Both are right routes.

Every value is worked out from the version's own inputs (x-bar, sigma, s, n, the data list, the
level, E, the interval shown), never from the key columns. An input is a cell column ("B") or a
literal: a number (12) or a string that starts with "=" ("=4.2").

Free-response topics (right routes and real misconceptions as wrong routes)
  ch8_me_z        {"n", "sigma", "cl"}                    E = z sigma / sqrt(n)            8.1.TB5-8
  ch8_me_t        {"n", "s", "cl"}                        E = t s / sqrt(n), df = n - 1    8.3.TB9, TB10
  ch8_se_clt      {"n", "sigma"}                          sigma / sqrt(n) (+ MC Part 1)    8.1.TB32
  ch8_ci_z        {"xbar", "sigma", "n", "cl", "mc"}      x-bar, x-bar -/+ z sigma/sqrt(n) 8.1.RD2, TB17-24
  ch8_n_mean      {"sigma", "E", "cl", "n2", "E2"}        n = (z sigma / E)^2 rounded up   8.1.RD1
  ch8_t_crit      {"data", "cl", "mc"}                    df and the critical t            8.2.RD1, RD2
  ch8_ci_t_data   {"data", "cl"}                          the t interval from raw data     8.3.RD1
  ch8_ci_parts    {"lo", "hi", "cl", "s"}                 x-bar and E read off an interval 8.3.TB21-22
  ch8_n_prop      {"cl", "E", "p2"}                       n with 0.5, rounded up           8.4.CQ3
  ch8_prop_ci_pct {"p", "E", "mc"}                        p-hat -/+ E in percent           8.4.RD1, RD2
  ch8_sd_ci       {"n", "s", "cl", "target": "sd", "limit"}  variance_ci's routes          8.5.CQ5, RD1
Multiple-choice topics judge every choice true or false in every version from the inputs and
the choice text (concept wording is judged from the text plus the cells); see check_choice.
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

from .gate_common import D, cell, render_safe
from .beg4_poisson_normal import _judge, _part
from . import variance_ci

TOPIC_NAMES = (
    # free response (with their multiple-choice screens)
    'ch8_me_z', 'ch8_me_t', 'ch8_se_clt', 'ch8_ci_z', 'ch8_n_mean', 'ch8_t_crit', 'ch8_ci_t_data', 'ch8_ci_parts',
    'ch8_n_prop', 'ch8_prop_ci_pct', 'ch8_sd_ci',
    # multiple choice only
    'ch8_width_n', 'ch8_width_cl', 'ch8_ci_interpret', 'ch8_sigma_compare', 'ch8_plan_narrower',
    'ch8_cl_meaning', 'ch8_change_claim', 'ch8_t_tails', 'ch8_t_crit_df', 'ch8_t_vs_z_df', 'ch8_t_vs_z_small', 'ch8_t_tails_prob',
    'ch8_t_table', 'ch8_which_dist', 'ch8_df_free', 'ch8_df_free2', 'ch8_t_cond_shape', 'ch8_t_cond_sample',
    'ch8_summary_error', 'ch8_two_intervals', 'ch8_reports', 'ch8_prop_point_conf', 'ch8_prop_majority',
    'ch8_n_formula', 'ch8_prop_conditions', 'ch8_s2_small_n', 'ch8_var_ci_why', 'ch8_df_count',
    'ch8_sd_interpret', 'ch8_sd_compare', 'ch8_chi_conditions', 'ch8_chi_two_crit')
FAMILY = {'me': 'margin of error', 'se': 'standard deviation of the sample means', 'mean': 'point estimate',
          'ci': 'confidence interval', 'n': 'sample size', 'df': 'degrees of freedom', 'crit': 'critical value'}
F = False


# --- numbers and tables --------------------------------------------------------------------

def fd(x):
    """An exact Decimal of a float (numpy floats included)."""
    return x if isinstance(x, Decimal) else Decimal(repr(float(x)))


def r(v, dp):
    v = fd(v)
    return v.quantize(Decimal(1).scaleb(-dp), ROUND_HALF_UP)


def num(s):
    s = str(s).replace('{,}', '').replace('−', '-').replace('−', '-')
    m = re.search(r'-?\d[\d,]*(?:\.\d+)?', s)
    return D(m.group(0).replace(',', '')) if m else None


def same(shown, v):
    """A shown number agrees with a value when the value rounds to it at the places shown."""
    if shown is None:
        return False
    e = shown.as_tuple().exponent
    return r(v, max(0, -e)) == shown


def level(x):
    """A confidence level as a decimal: 95, 0.95, '95%'."""
    x = float(num(x))
    return x / 100 if x > 1 else x


Z_TABLE = {0.80: '1.28', 0.90: '1.645', 0.95: '1.96', 0.98: '2.33', 0.99: '2.576'}


def z_cum_table(p):
    z = stats.norm.ppf(p)
    best = None
    for zz in (math.floor(z * 100) / 100, math.ceil(z * 100) / 100):
        d = abs(round(stats.norm.cdf(zz), 4) - p)
        if best is None or d < best[0] - 1e-12:
            best = (d, zz)
    return Decimal('%.2f' % best[1])


def z_tab(cl):
    for k, v in Z_TABLE.items():
        if abs(k - cl) < 1e-9:
            return Decimal(v)
    return z_cum_table(1 - (1 - cl) / 2)


def z_tech(cl):
    return fd((stats.norm.isf((1 - cl) / 2)))


def z_one_tail_tab(cl):
    """z for alpha (alpha not halved): the two-sided table at level 1 - 2 alpha, else the cumulative table."""
    a = 1 - cl
    return z_tab(1 - 2 * a) if 1 - 2 * a > 0 else z_cum_table(1 - a)


T_ROWS = list(range(1, 33)) + [34, 36, 38, 40, 45, 50, 55, 60, 70, 80, 90, 100, 120, 200, 300, 400, 500, 750, 1000]


def t_row(df):
    return df if df in T_ROWS else max(x for x in T_ROWS if x < df)


def t_tab(df, area):
    """The BEG3 t-table value (area to the right), next smaller printed row."""
    return r(stats.t.isf(area, t_row(df)), 3)


def t_tech(df, area):
    return fd((stats.t.isf(area, df)))


def sqrt(v):
    return D(v).sqrt()


def ceil(v):
    """Round up to the next whole number; a value that is a whole number to 9 places stays."""
    return Decimal(math.ceil(round(float(v), 9)))


# --- inputs ----------------------------------------------------------------------------------

def val(q, row, spec, key):
    v = spec[key]
    if isinstance(v, (int, float)):
        return D(repr(v))
    if isinstance(v, str) and v.startswith('='):
        return D(v[1:])
    return num(cell(q, row, spec, key))


def txt(q, row, spec, key):
    v = spec[key]
    if isinstance(v, str) and v.startswith('='):
        return v[1:]
    s = str(cell(q, row, spec, key) or '')
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).replace('&rsquo;', '’').replace('&apos;', "'").strip()


def data_values(q, row, spec):
    """The second column of the data table the student sees (the first is the row label).
    spec 'data' is a Set column holding the table HTML, or "stem": the data table in the question statement,
    built one expression per cell (house rule, BEG3 8.5.PCN10 2026-11-16), each cell rendered for this version."""
    if spec.get('data') == 'stem':
        st = q.d.get('questionStatement') or ''
        m = re.search(r'<table[^>]*class="[^"]*\bdata-table\b[^"]*"[^>]*>.*?<tbody>(.*?)</tbody>', st, re.S)
        if spec.get('group'):
            # two data tables in the stem (8.2.RD2 calves, E3 2026-12-05): the version's group (a Set cell)
            # picks the table whose title names it
            g = str(txt(q, row, spec, 'group')).strip().lower()
            tabs = re.findall(r'<p id="qbx-(\w+)-title"[^>]*>(.*?)</p>\s*<table[^>]*>.*?<tbody>(.*?)</tbody>', st, re.S)
            hit = [b for _, title, b in tabs if re.search(r'\b%s\b' % re.escape(g), re.sub(r'<[^>]+>', '', title).lower())]
            if len(hit) != 1:
                return []
            m = re.match(r'(.*)', hit[0], re.S)
        out = []
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m.group(1) if m else '', re.S):
            tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
            if tds:
                v = q.render(tds[-1], row).replace('−', '-').replace('█', '')
                v = re.sub(r'\s+', '', v)
                if v:
                    out.append(D(v))
        return out
    html = str(cell(q, row, spec, 'data') or '')
    body = re.search(r'<tbody>(.*?)</tbody>', html, re.S)
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', body.group(1) if body else html, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        if not tds:
            continue
        c = tds[-1].replace('&#x2212;', '-').replace('−', '-').replace('&minus;', '-')
        v = re.sub(r'<[^>]+>', '', c).replace(' ', '').strip()
        if v:
            out.append(D(v))
    return out


def stem(q, row):
    return re.sub(r'\s+', ' ', render_safe(q, (q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row))


def _q(name, fam, kind, value, label, tags=(), degenerate=False):
    conv = lambda x: Decimal(x) if isinstance(x, int) else fd(x)
    value = tuple(conv(x) for x in value) if isinstance(value, tuple) else conv(value)
    return name, {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(tags),
                  'feedback_expected': False, 'degenerate': degenerate}


def family_of_text(question, prefix):
    return None


# --- shared routes ---------------------------------------------------------------------------

# Technology-route twins of the listed mistakes must carry their own feedback (8.1 walk GRADING-2, 2026-12-05;
# as variance_ci does): a twin that reaches only the general feedback is reported by the practice student.
TWIN_FB = {'ci_nsqrt_tech', 'ci_nodiv_tech', 'me_nsqrt_tech', 'me_nodiv_tech', 'n_down_tech', 'n_nosq_tech', 'n_alpha_tech'}


def _fb_twins(items):
    return [(nm, dict(it, feedback_expected=True) if nm in TWIN_FB else it) for nm, it in items]


def ci_routes(xb, sd, n, crits, extra_wrong=()):
    """crits: [(name, value, label)] right critical values. Wrong: no critical value, n for sqrt(n), not
    divided by sqrt(n), endpoints swapped, plus extra_wrong [(name, value, label)] critical-value mistakes."""
    se = sd / sqrt(n)
    out = []
    for nm, c, lab in crits:
        e = c * se
        out += [_q('ci_' + nm, 'ci', 'right', (xb - e, xb + e), 'the interval with ' + lab, (nm,)),
                _q('me_' + nm, 'me', 'right', e, 'the margin of error with ' + lab, (nm,)),
                _q('ci_swap_' + nm, 'ci', 'wrong', (xb + e, xb - e), 'the endpoints swapped (%s)' % lab),
                _q('ci_nsqrt_' + nm, 'ci', 'wrong', (xb - c * sd / n, xb + c * sd / n), 'n in place of sqrt(n) (%s)' % lab),
                _q('ci_nodiv_' + nm, 'ci', 'wrong', (xb - c * sd, xb + c * sd), 'the standard deviation not divided by sqrt(n) (%s)' % lab),
                _q('me_nsqrt_' + nm, 'me', 'wrong', c * sd / n, 'n in place of sqrt(n) (%s)' % lab),
                _q('me_nodiv_' + nm, 'me', 'wrong', c * sd, 'not divided by sqrt(n) (%s)' % lab)]
    out += [_q('ci_noz', 'ci', 'wrong', (xb - se, xb + se), 'no critical value (the standard error alone)'),
            _q('me_noz', 'me', 'wrong', se, 'no critical value (the standard error alone)')]
    for nm, c, lab in extra_wrong:
        e = c * se
        out += [_q('ci_' + nm, 'ci', 'wrong', (xb - e, xb + e), lab),
                _q('me_' + nm, 'me', 'wrong', e, lab)]
    return _fb_twins(out)


def z_crits(cl):
    return [('table', z_tab(cl), 'the table z'), ('tech', z_tech(cl), 'the exact z (technology)')]


def z_alpha_wrong(cl):
    a = 1 - cl
    return [('alpha_tbl', z_one_tail_tab(cl), 'z for alpha, not alpha/2 (table)'),
            ('alpha_tech', fd((stats.norm.isf(a))), 'z for alpha, not alpha/2 (technology)')]


def t_crits(df, cl):
    a = 1 - cl
    return [('table', t_tab(df, a / 2), 'the table t (df = n - 1)'), ('tech', t_tech(df, a / 2), 'the exact t (technology)')]


def t_wrong(n, cl):
    a = 1 - cl
    df = n - 1
    return [('z_tbl', z_tab(cl), 'z in place of t'),
            ('alpha_tbl', t_tab(df, a), 't for alpha, not alpha/2 (table)'),
            ('alpha_tech', t_tech(df, a), 't for alpha, not alpha/2 (technology)'),
            ('dfn_tbl', t_tab(n, a / 2), 'n degrees of freedom in place of n - 1 (table)')]


def _mean_sd(d):
    n = len(d)
    xb = sum(d) / n
    sd = (sum((x - xb) ** 2 for x in d) / (n - 1)).sqrt()
    return n, xb, sd


def n_mean_routes(sigma, E, cl):
    out = []
    for nm, z, lab in z_crits(cl):
        v = (z * sigma / E) ** 2
        # n_round is 'degenerate' where nearest and up give the same whole number: no other answer exists to
        # tell them apart (practice_student exact-equality exemption, BEG4 Ch5 walk 5.1-T1, 2026-12-05)
        out += [_q('n_' + nm, 'n', 'right', ceil(v), 'n = (z sigma / E)^2 rounded up, ' + lab, (nm,)),
                _q('n_round_' + nm, 'n', 'wrong', r(v, 0), 'rounded to the nearest whole number, not up (%s)' % lab, degenerate=True),
                _q('n_down_' + nm, 'n', 'wrong', Decimal(math.floor(v)), 'rounded down (%s)' % lab),
                _q('n_nosq_' + nm, 'n', 'wrong', ceil(z * sigma / E), 'z sigma / E not squared (%s)' % lab),
                _q('n_esq_' + nm, 'n', 'wrong', ceil(z ** 2 * sigma / E ** 2), 'sigma not squared (%s)' % lab)]
    for nm, z, lab in z_alpha_wrong(cl):
        out.append(_q('n_' + nm, 'n', 'wrong', ceil((z * sigma / E) ** 2), lab))
    return _fb_twins(out)


def n_prop_routes(cl, E, p=Decimal('0.5')):
    out = []
    for nm, z, lab in z_crits(cl):
        v = p * (1 - p) * (z / E) ** 2
        out += [_q('n_' + nm, 'n', 'right', ceil(v), 'n = p(1 - p)(z / E)^2 rounded up, ' + lab, (nm,)),
                _q('n_round_' + nm, 'n', 'wrong', r(v, 0), 'rounded to the nearest whole number, not up (%s)' % lab, degenerate=True),
                _q('n_down_' + nm, 'n', 'wrong', Decimal(math.floor(v)), 'rounded down (%s)' % lab),
                _q('n_p_' + nm, 'n', 'wrong', ceil(p * (z / E) ** 2), 'p-hat in place of p-hat(1 - p-hat) (%s)' % lab),
                _q('n_nosq_' + nm, 'n', 'wrong', ceil(p * (1 - p) * z / E), 'z / E not squared (%s)' % lab),
                _q('n_pct_' + nm, 'n', 'wrong', ceil(p * (1 - p) * (z / (100 * E)) ** 2), 'E as a percentage, not a decimal (%s)' % lab)]
    for nm, z, lab in z_alpha_wrong(cl):
        out.append(_q('n_' + nm, 'n', 'wrong', ceil(p * (1 - p) * (z / E) ** 2), lab))
    return out


def _pct_level(s):
    return level(re.search(r'(\d+(?:\.\d+)?)\s*%', s).group(1))


# --- free response ---------------------------------------------------------------------------

def quantities(q, row, spec):
    t = spec['topic']
    v = lambda k: val(q, row, spec, k)
    if t == 'ch8_me_z':
        n, sigma, cl = v('n'), v('sigma'), level(v('cl'))
        return dict(ci_routes(D(0), sigma, n, z_crits(cl), z_alpha_wrong(cl)))
    if t == 'ch8_me_t':
        # 2026-12-21, 8.3.TB9/TB10: the table t (next smaller printed row) and the exact t; wrong: z for t,
        # t for alpha, n degrees of freedom, the standard error alone, n for sqrt(n), not divided by sqrt(n)
        n, s, cl = int(v('n')), v('s'), level(v('cl'))
        return dict(ci_routes(D(0), s, n, t_crits(n - 1, cl), t_wrong(n, cl)))
    if t == 'ch8_se_clt':
        n, sigma = v('n'), v('sigma')
        return dict([_q('se', 'se', 'right', sigma / sqrt(n), 'sigma / sqrt(n)'),
                     _q('se_n', 'se', 'wrong', sigma / n, 'sigma / n'),
                     _q('se_root', 'se', 'wrong', sigma * sqrt(n), 'sigma times sqrt(n)'),
                     _q('se_sigma', 'se', 'wrong', sigma, 'sigma itself'),
                     _q('se_var', 'se', 'wrong', sigma ** 2 / n, 'sigma squared over n (the variance of x-bar)')])
    if t == 'ch8_ci_z':
        xb, sigma, n, cl = v('xbar'), v('sigma'), v('n'), level(v('cl'))
        out = ci_routes(xb, sigma, n, z_crits(cl), z_alpha_wrong(cl))
        out += [_q('mean', 'mean', 'right', xb, 'the sample mean x-bar'),
                _q('mean_sigma', 'mean', 'wrong', sigma, 'the standard deviation in place of the mean'),
                _q('mean_n', 'mean', 'wrong', n, 'the sample size in place of the mean')]
        return dict(out)
    if t == 'ch8_n_mean':
        return dict(n_mean_routes(v('sigma'), v('E'), level(v('cl'))))
    if t == 'ch8_t_crit':
        d = data_values(q, row, spec)
        n, cl = len(d), level(v('cl'))
        a = 1 - cl
        df = n - 1
        out = [_q('df', 'df', 'right', df, 'df = n - 1'), _q('df_n', 'df', 'wrong', n, 'n in place of n - 1'),
               _q('df_n2', 'df', 'wrong', n - 2, 'n - 2')]
        for nm, c, lab in t_crits(df, cl):
            out.append(_q('crit_' + nm, 'crit', 'right', c, 'the critical t: ' + lab, (nm,)))
        out += [_q('crit_z', 'crit', 'wrong', z_tab(cl), 'the critical z in place of t'),
                _q('crit_alpha', 'crit', 'wrong', t_tab(df, a), 't for alpha, not alpha/2'),
                _q('crit_alpha_tech', 'crit', 'wrong', t_tech(df, a), 't for alpha, not alpha/2 (technology)'),
                _q('crit_dfn', 'crit', 'wrong', t_tab(n, a / 2), 'n degrees of freedom in place of n - 1'),
                _q('crit_dfn_tech', 'crit', 'wrong', t_tech(n, a / 2), 'n degrees of freedom in place of n - 1 (technology)'),
                _q('crit_neg', 'crit', 'wrong', -t_tab(df, a / 2), 'the left-tail t (negative sign)')]
        return dict(out)
    if t == 'ch8_ci_t_data':
        n, xb, sd = _mean_sd(data_values(q, row, spec))
        cl = level(v('cl'))
        return dict(ci_routes(xb, sd, n, t_crits(n - 1, cl), t_wrong(n, cl)))
    if t == 'ch8_ci_parts':
        lo, hi = v('lo'), v('hi')
        return dict([_q('mean', 'mean', 'right', (lo + hi) / 2, 'the midpoint (lower + upper) / 2'),
                     _q('mean_me', 'mean', 'wrong', (hi - lo) / 2, 'half the width (the margin of error)'),
                     _q('mean_lo', 'mean', 'wrong', lo, 'the lower endpoint'),
                     _q('mean_hi', 'mean', 'wrong', hi, 'the upper endpoint'),
                     _q('me', 'me', 'right', (hi - lo) / 2, 'half the width (upper - lower) / 2'),
                     _q('me_width', 'me', 'wrong', hi - lo, 'the whole width'),
                     _q('me_mid', 'me', 'wrong', (lo + hi) / 2, 'the midpoint in place of the margin of error')])
    if t == 'ch8_n_prop':
        return dict(n_prop_routes(level(v('cl')), _decimal_E(v('E'))))
    if t == 'ch8_prop_ci_pct':
        p, E = _prop_pE(q, row, spec)
        out = [_q('ci', 'ci', 'right', (p - E, p + E), 'p-hat -/+ E'),
               _q('ci_half', 'ci', 'wrong', (p - E / 2, p + E / 2), 'p-hat -/+ E/2 (the margin of error halved)'),
               _q('ci_swap', 'ci', 'wrong', (p + E, p - E), 'the endpoints swapped'),
               _q('ci_twice', 'ci', 'wrong', (p - 2 * E, p + 2 * E), 'p-hat -/+ 2E')]
        if 'p_other' in spec:
            po, Eo = val(q, row, spec, 'p_other'), val(q, row, spec, 'E_other')
            out.append(_q('ci_other', 'ci', 'wrong', (po - Eo, po + Eo), 'the interval for the other group'))
        return dict(out)
    if t == 'ch8_sd_ci':
        Q = dict(variance_ci.quantities(q, row, spec))
        # n used as the degrees of freedom in BOTH places (the numerator and the table row). variance_ci tests each
        # alone; together they can round to the key (8.5.CQ5 versions 3 and 6, walk 2026-12-19).
        n, var, cl = variance_ci.inputs(q, row, spec)
        a = 1 - cl
        num = float(n * var)
        sides = [(variance_ci.table_value(n, a / 2)[0], variance_ci.table_value(n, 1 - a / 2)[0]),
                 (stats.chi2.isf(a / 2, n), stats.chi2.isf(1 - a / 2, n))]
        for nm, (R, L) in zip(('ci_n_both', 'ci_n_both_tech'), sides):
            Q.update([_q(nm, 'ci', 'wrong', (math.sqrt(num / float(R)), math.sqrt(num / float(L))),
                         'n used as the degrees of freedom in the numerator and the critical values')])
        return Q
    return {}


def _decimal_E(E):
    return E / 100 if E >= 1 else E


def _prop_pE(q, row, spec):
    return val(q, row, spec, 'p'), val(q, row, spec, 'E')


def restrict(Q, text):
    return Q


# --- per-version checks of the numbers the stem shows -------------------------------------------

def _sd_interval(n, s, cl):
    """(table, technology) standard deviation intervals."""
    a = 1 - cl
    df = int(n) - 1
    v = float(df * s * s)
    tR, tL = variance_ci.table_value(df, a / 2)[0], variance_ci.table_value(df, 1 - a / 2)[0]
    xR, xL = stats.chi2.isf(a / 2, df), stats.chi2.isf(1 - a / 2, df)
    tb = (math.sqrt(v / float(tR)), math.sqrt(v / float(tL)))
    te = (math.sqrt(v / xR), math.sqrt(v / xL))
    return tb, te


def _interval_ok(lo, hi, routes):
    return any(same(lo, a) and same(hi, b) for a, b in routes)


def check_version(q, row, spec):
    t = spec['topic']
    v = lambda k: val(q, row, spec, k)
    out = []
    if t in ('ch8_ci_z', 'ch8_me_t'):
        n = v('n')
        st = stem(q, row)
        if n < 30 and not re.search(r'normal', st, re.I):
            out.append(('ERROR', 'condition', 'stem', 'n is below 30 and the stem does not say the population is normal.', 'n = %s' % n))
    if t in ('ch8_t_crit', 'ch8_ci_t_data'):
        d = data_values(q, row, spec)
        if len(d) < 2:
            out.append(('ERROR', 'data', 'stem', 'the calculator could not read the data table.', str(len(d))))
        elif 'n_stated' in spec and v('n_stated') != len(d):
            out.append(('ERROR', 'data-count', 'stem', 'the stem names a different number of values from the table.',
                        '%s stated, %d in the table' % (v('n_stated'), len(d))))
    if t == 'ch8_sd_ci':
        # variance_ci reads the ask from the stem; these questions ask in Part 1, so the target is checked there
        out += [f for f in variance_ci.check_version(q, row, spec) if f[1] != 'target']
        ask = render_safe(q, (q.steps[0].get('questionStatement') or '') if q.steps else '', row)
        if not re.search(r'population standard deviation', ask, re.I):
            out.append(('WARN', 'target', 'Part 1', 'Part 1 does not ask for the interval for the population standard deviation.'))
    if t == 'ch8_cl_meaning':
        if not same(v('center'), (v('lo') + v('hi')) / 2):
            out.append(('ERROR', 'center-cell', 'stem', 'the center quoted in Part 2 is not the midpoint of the interval.',
                        '%s vs %s' % (v('center'), (v('lo') + v('hi')) / 2)))
    if t == 'ch8_t_vs_z_df':
        cl = level(v('cl'))
        for dk, tk in zip(spec['dfs'], spec['ts']):
            df = int(num(q.cell(spec.get('set') or next(iter(q.sets)), dk, row)))
            tv = num(q.cell(spec.get('set') or next(iter(q.sets)), tk, row))
            if tv != t_tab(df, (1 - cl) / 2):
                out.append(('ERROR', 't-cell', 'solution', 'a critical t in the cells is not the table value.',
                            'df %s: %s vs %s' % (df, tv, t_tab(df, (1 - cl) / 2))))
        if v('z') != z_tab(cl):
            # the exact z to three places (the t-table's last row) is the right number, but not the z-table value
            lv = 'WARN' if same(v('z'), z_tech(cl)) else 'ERROR'
            out.append((lv, 'z-cell', 'stem', 'the critical z shown is not the z-table value of the book (BEG3 8.1 table: 0.98 gives 2.33).',
                        '%s vs %s' % (v('z'), z_tab(cl))))
    if t == 'ch8_t_vs_z_small':
        cl, n = level(v('cl')), v('n')
        if v('df') != n - 1 or v('t') != t_tab(int(n) - 1, (1 - cl) / 2):
            out.append(('ERROR', 'crit-cells', 'solution', 'the df or critical t in the cells do not follow from n and the level.',
                        'df %s t %s z %s vs %s %s %s' % (v('df'), v('t'), v('z'), n - 1, t_tab(int(n) - 1, (1 - cl) / 2), z_tab(cl))))
    if t == 'ch8_t_vs_z_small' and v('z') != z_tab(level(v('cl'))):
        lv = 'WARN' if same(v('z'), z_tech(level(v('cl')))) else 'ERROR'
        out.append((lv, 'z-cell', 'solution', 'the critical z in the cells is not the z-table value of the book (BEG3 8.1 table: 0.98 gives 2.33).',
                    '%s vs %s' % (v('z'), z_tab(level(v('cl'))))))
    if t == 'ch8_t_table':
        cl = 1 - float(v('area2'))
        for dk, tk in (('df1', 't1'), ('df2', 't2')):
            if v(tk) != t_tab(int(v(dk)), (1 - cl) / 2):
                out.append(('ERROR', 't-cell', 'solution', 'a t value in the cells is not the table value.',
                            'df %s: %s vs %s' % (v(dk), v(tk), t_tab(int(v(dk)), (1 - cl) / 2))))
    if t == 'ch8_ci_parts' and 's' in spec:
        n, cl, s = v('n'), level(v('cl')), v('s')
        E = (v('hi') - v('lo')) / 2
        if not same(r(E, 2), t_tab(int(n) - 1, (1 - cl) / 2) * s / sqrt(n)) and not same(r(E, 2), t_tech(int(n) - 1, (1 - cl) / 2) * s / sqrt(n)):
            out.append(('ERROR', 'interval-cells', 'stem', 'the interval is not x-bar -/+ t s / sqrt(n) for the n and s in Part 4.',
                        'E %s vs %s' % (E, r(t_tab(int(n) - 1, (1 - cl) / 2) * s / sqrt(n), 4))))
    if t == 'ch8_prop_majority':
        p, n, cl = v('p') / 100, v('n'), level(v('cl'))
        se = sqrt(p * (1 - p) / n)
        routes = [(p - z * se, p + z * se) for _, z, _ in z_crits(cl)]
        if not _interval_ok(v('lo'), v('hi'), routes):
            out.append(('ERROR', 'interval-cells', 'stem', 'the interval shown is not p-hat -/+ z sqrt(p-hat(1 - p-hat)/n).',
                        '(%s, %s) vs (%s, %s)' % (v('lo'), v('hi'), r(routes[0][0], 4), r(routes[0][1], 4))))
    if t == 'ch8_prop_ci_pct' and spec.get('mc') == 'tiktok':
        st = stem(q, row)
        m = re.search(r'Adults ages 18 to 29 \(([\d,]+) surveyed\): (\d+) % use TikTok daily, plus or minus ([\d.]+) percentage', st)
        if not m or D(m.group(2)) != v('p') or D(m.group(3)) != v('E'):
            out.append(('ERROR', 'stem-numbers', 'stem', 'the stem does not show the p-hat and E the calculator uses.', st[-300:]))
    if t in ('ch8_sd_interpret',):
        tb, te = _sd_interval(v('n'), v('s'), level(v('cl')))
        if not _interval_ok(v('lo'), v('hi'), [tb, te]):
            out.append(('ERROR', 'interval-cells', 'stem', 'the interval shown is not the chi-square interval for these n, s and level.',
                        '(%s, %s) vs (%.4f, %.4f)' % (v('lo'), v('hi'), tb[0], tb[1])))
    if t == 'ch8_sd_compare':
        cl = level(v('cl'))
        for side in ('a', 'b'):
            tb, te = _sd_interval(v('n_' + side), v('s_' + side), cl)
            if not _interval_ok(v('lo_' + side), v('hi_' + side), [tb, te]):
                out.append(('ERROR', 'interval-cells', 'stem', 'an interval shown is not the chi-square interval for its n, s and level.',
                            '%s: (%s, %s) vs (%.4f, %.4f)' % (side.upper(), v('lo_' + side), v('hi_' + side), tb[0], tb[1])))
    if t == 'ch8_chi_two_crit':
        n, cl = int(v('n')), level(v('cl'))
        a = 1 - cl
        R, L = variance_ci.table_value(n - 1, a / 2)[0], variance_ci.table_value(n - 1, 1 - a / 2)[0]
        if v('df') != n - 1 or v('R') != R or v('L') != L:
            out.append(('ERROR', 'crit-cells', 'stem', 'the df or chi-square critical values in the stem are not the table values.',
                        'df %s, %s and %s vs %s, %s and %s' % (v('df'), v('L'), v('R'), n - 1, L, R)))
    if t == 'ch8_prop_conditions':
        n, x = v('n'), v('x')
        if v('phat') and not same(v('phat'), x / n):
            out.append(('ERROR', 'phat-cell', 'solution', 'p-hat in the cells is not x / n.', '%s vs %s' % (v('phat'), x / n)))
    return out


# --- multiple choice ------------------------------------------------------------------------------

def _clean(s):
    s = s.replace('⁢', ' ').replace('⁡', ' ').replace('\xa0', ' ').replace('’', "'").replace('‘', "'")
    return re.sub(r'\s+', ' ', s).strip()


def _choices(q, row, unit):
    return [(_clean(render_safe(q, a.get('text') or '', row)), (a.get('credit') or 0) >= 100) for a in unit.get('answers') or []]


def _rules(rules):
    def truth(s):
        for pat, res in rules:
            m = re.search(pat, s, re.I)
            if m:
                return res(m) if callable(res) else res
        return None
    return truth


def _n(s):
    return num(s)


def _ci_tuple(q, row, spec):
    t = spec['topic']
    v = lambda k: val(q, row, spec, k)
    if t == 'ch8_ci_z':
        xb, sigma, n, cl = v('xbar'), v('sigma'), v('n'), level(v('cl'))
        return [(xb - c * sigma / sqrt(n), xb + c * sigma / sqrt(n)) for _, c, _ in z_crits(cl)]
    if t == 'ch8_ci_t_data':
        n, xb, sd = _mean_sd(data_values(q, row, spec))
        cl = level(v('cl'))
        return [(xb - c * sd / sqrt(n), xb + c * sd / sqrt(n)) for _, c, _ in t_crits(n - 1, cl)]
    return []


def _shown_interval(rt, dp):
    """The interval the student reports: every route rounded to the asked places."""
    return {(r(a, dp), r(b, dp)) for a, b in rt}


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    part = _part(unit, q)
    v = lambda k: val(q, row, spec, k)
    ch = _choices(q, row, unit)
    out = []

    # ---------------- 8.1 ----------------
    if t == 'ch8_width_n':
        rules = [[(r'^It decreases because the margin of error, E, shrinks as the value of n increases', True),
                  (r'^It (increases|decreases) because', F)],
                 [(r'^A larger sample size makes us more certain of our results, requiring less wiggle room', True),
                  (r'^A larger sample size makes us', F),
                  # 8.1.CQ1 Part 2 wording of 2026-11-21 (final review should-fix: no idiom)
                  (r'^A larger sample size gives a more precise estimate, so the confidence interval needs a smaller margin of error', True),
                  (r'^A larger sample size gives a (more|less) precise estimate', F)]]
        return _judge(ch, _rules(rules[part]), 'sigma known, n increases')
    if t == 'ch8_width_cl':
        rules = [[(r'^The increase in confidence results in a wider interval because the z-value is larger', True),
                  (r'^The increase in confidence results in', F)],
                 [(r'^We must include more of the distribution', True), (r'^We must (include|shift)', F)]]
        return _judge(ch, _rules(rules[part]), '95% to 99%')
    if t == 'ch8_ci_interpret':
        cl, lo, hi = v('cl'), v('lo'), v('hi')
        rules = [(r'should result in (?:about )?(\d+) out of 100 confidence intervals containing the actual mean', lambda m: D(m.group(1)) == cl),
                 (r'^We are ([\d.]+) % confident that the true mean .* is between ([\d.]*\d) and ([\d.]*\d)',
                  lambda m: D(m.group(1)) == cl and D(m.group(2)) == lo and D(m.group(3)) == hi),
                 (r'^There is a [\d.]+ % probability', F)]
        return _judge(ch, _rules(rules), '%s%% interval (%s, %s)' % (cl, lo, hi))
    if t == 'ch8_sigma_compare':
        g1, g2, s1, s2 = txt(q, row, spec, 'g1'), txt(q, row, spec, 'g2'), v('s1'), v('s2')
        wider = g1 if s1 > s2 else g2 if s2 > s1 else None
        if part == 0:
            rules = [(r'^The interval for (.+?), because its larger standard deviation makes the margin of error larger',
                      lambda m: m.group(1) == wider),
                     (r'^The interval for (.+?), because its smaller standard deviation makes the margin of error larger', F),
                     (r'^Neither interval, because both use the same sample size', wider is None),
                     (r'makes the critical value larger', F)]
        else:
            rules = [(r'vary more from one .* to the next, so its sample means vary more', True),
                     (r'are larger values, so its interval', F), (r'population mean for that .* is more likely', F),
                     (r'fall outside the interval', F)]
        return _judge(ch, _rules(rules), '%s sigma %s, %s sigma %s' % (g1, s1, g2, s2))
    if t == 'ch8_plan_narrower':
        n, cl, n_up = v('n'), v('cl'), v('n_up')
        if part == 0:
            rules = [(r'^Increase the sample size from (\d+) to (\d+)', lambda m: D(m.group(1)) == n and D(m.group(2)) > n),
                     (r'^Increase the level of confidence from (\d+) % to (\d+) %', lambda m: D(m.group(2)) < D(m.group(1))),
                     (r'^Decrease the sample size from (\d+) to (\d+)', lambda m: D(m.group(2)) > D(m.group(1))),
                     (r'^Include a broader group .* vary more', F)]
            return _judge(ch, _rules(rules), 'n %s, %s%%' % (n, cl))
        ratio = sqrt(n / n_up)
        rules = [(r'becomes half as large', ratio == Decimal('0.5')), (r'becomes one-fourth as large', ratio == Decimal('0.25')),
                 (r'becomes twice as large', ratio == 2), (r'stays the same', ratio == 1)]
        return _judge(ch, _rules(rules), 'E scales by sqrt(%s / %s) = %s' % (n, n_up, r(ratio, 4)))
    if t == 'ch8_cl_meaning':
        cl, lo, hi = v('cl'), v('lo'), v('hi')
        if part == 0:
            rules = [(r'^If many samples of this size were taken, about ([\d.]+) % of the resulting intervals would contain the population mean',
                      lambda m: D(m.group(1)) == cl),
                     # 8.1.CQ6 choice 2 of 2026-12-05 (8.1 walk #12): no interval numbers in the wrong choice
                     (r'^There is a [\d.]+ % probability that (?:the population mean|this interval contains the population mean)', F),
                     (r'^About [\d.]+ % of all .* (?:have values|use|set out|buy|throw out) between', F),
                     (r'% of the sample means would be between', F)]
        else:
            rules = [(r'^The claim is not supported, because the population mean could fall anywhere in the interval', True),
                     (r'^The claim is supported', F), (r'more likely to be near an endpoint', F)]
        return _judge(ch, _rules(rules), '%s%% interval (%s, %s)' % (cl, lo, hi))
    if t == 'ch8_n_mean':
        n2, E2, cl, sigma, E = v('n2'), v('E2'), level(v('cl')), v('sigma'), v('E')
        need2 = [ceil((z * sigma / E2) ** 2) for _, z, _ in z_crits(cl)]
        need1 = [ceil((z * sigma / E) ** 2) for _, z, _ in z_crits(cl)]
        ok2 = all(x <= n2 for x in need2)
        short = all(x > n2 for x in need1)
        rules = [(r'^Accept a margin of error of ([\d.]+) points? and keep the ([\d.]+) % level of confidence',
                  lambda m: D(m.group(1)) == E2 and level(m.group(2)) == cl and ok2 and short),
                 (r'^Keep the margin of error and raise the level of confidence', F),
                 # 8.1.RD1 choice 2 since the 8.1/8.2 finish walk (item 17, Hala 2026-12-15): a lower level is right only
                 # when, by every z route, the sample it needs at the original E fits the reports available
                 (r'^Keep the margin of error and lower the level of confidence to ([\d.]+) ?%',
                  lambda m: level(m.group(1)) < cl and all(ceil((z * sigma / E) ** 2) <= n2 for _, z, _ in z_crits(level(m.group(1))))),
                 (r'use a smaller standard deviation than', F),
                 (r'^Keep the plan and report the estimate as within ([\d.]+) points? of the true mean',
                  lambda m: not short and D(m.group(1)) == E)]
        return _judge(ch, _rules(rules), 'n needed %s for E = %s; %s for E = %s; %s available' % (need1[0], E, need2[0], E2, n2))
    if t == 'ch8_ci_z':
        mc = spec.get('mc')
        dp = int(spec.get('dp', 1))
        shown = _shown_interval(_ci_tuple(q, row, spec), dp)
        if mc == 'national':
            mu0 = v('mu0')
            below = all(b < mu0 for _, b in shown)
            above = all(a > mu0 for a, _ in shown)
            inside = all(a <= mu0 <= b for a, b in shown)
            xb = v('xbar')
            rules = [(r'^Offer the workshop, because the entire interval is below the national mean', below),
                     (r'^Wait and collect more scores, because the interval includes the national mean', inside),
                     (r'^Do not offer the workshop, because the entire interval is above the national mean', above),
                     (r'any confidence interval might miss the population mean', F),
                     (r'^Offer the workshop, because the sample mean is below', F if inside or above else None),
                     (r'^Do not offer the workshop, because the sample mean is above', F if inside or below else None)]
            if not (below or above or inside):
                return [('ERROR', 'route-split', 'the table and technology intervals lead to different decisions.', str(shown))]
            return _judge(ch, _rules(rules), 'interval %s vs national mean %s' % (sorted(shown)[0], mu0))
        if mc == 'interpret':
            cl = v('cl')

            def ends(m):
                return (D(m.group(2)), D(m.group(3))) in shown and D(m.group(1)) == cl
            rules = [(r'^We are ([\d.]+) % confident that the true population mean .* between \$ ([\d.,]+) and \$ ([\d.,]+)', ends),
                     (r'^There is a [\d.]+ % probability', F),
                     (r'^[\d.]+ % of all', F),
                     (r'confident that the sample mean', F),
                     # 8.1.TB17-24 Part 3 choice 4 of 2026-12-05 (8.1 walk #1): confidence put on the point estimate
                     (r'^We are [\d.]+ % confident that the true population mean (?:(?!between).)* is \$ ?[\d.,]+ per', F)]
            return _judge(ch, _rules(rules), 'interval %s' % sorted(shown))
        return None
    if t == 'ch8_change_claim':
        prev, lo, hi = v('prev'), v('lo'), v('hi')
        inside, above = lo <= prev <= hi, lo > prev
        if part == 0:
            rules = [(r"^No, because last \w+'s mean is inside the interval", inside),
                     (r"^Yes, because the entire interval is above last \w+'s mean", above),
                     (r'^Yes, because most of the interval is above', F),
                     (r'^Yes, because the center of the interval is above', F),
                     (r'^Yes, because (?:only )?the upper endpoint is above', F),   # 'only': 8.1.TB31 2026-12-05 (8.1 walk #2)
                     (r'^No, because a confidence interval is only an estimate', F),
                     (r'sample mean could differ from the population mean', F)]
        else:
            rules = [(r'^Report that an increase is possible, but the interval also allows no increase or a decrease', inside),
                     (r'^Report an increase, and give the range of increases that the interval allows', above),
                     (r'^Report an increase equal to the distance', F), (r'^Report an increase as large as', F),
                     (r'^Report a decrease', F), (r'^Report that no increase is shown, because any interval could miss', F),
                     (r'^Report that an increase is possible but not shown, because the interval is wide', F)]
        return _judge(ch, _rules(rules), 'previous mean %s, interval (%s, %s)' % (prev, lo, hi))
    if t == 'ch8_se_clt':
        rules = [(r'^The standard deviation of the sampling distribution of sample means is \( ?σ sqrt\( ?n ?\) ?\)', True),
                 (r'^The sample standard deviation, s, is', F),
                 (r'is normal, so σ replaces', F),
                 (r'^The mean of the sampling distribution of sample means is', F),   # 8.1.TB32 choice 3 of 2026-12-05 (#29)
                 (r'^The standard deviation of the sampling distribution of sample means is \( ?σ n ?\)', F)]
        return _judge(ch, _rules(rules), 'CLT: sigma_x-bar = sigma / sqrt(n)')

    # ---------------- 8.2 ----------------
    if t == 'ch8_t_tails':
        rules = [(r'^The uncertainty from estimating the standard deviation from a small sample', True),
                 (r'^The uncertainty from estimating', F)]
        return _judge(ch, _rules(rules), 'heavier tails')
    if t == 'ch8_t_crit_df':
        larger = 'larger for lower' in txt(q, row, spec, 'dir')
        smaller = 'smaller with progressively higher' in txt(q, row, spec, 'dir')
        if larger == smaller:
            return [('ERROR', 'cannot-read-scenario', 'the calculator could not tell which way the stem runs.', txt(q, row, spec, 'dir'))]
        rules = [(r'^They provide a (larger|smaller) margin of error to (?:capture|contain) (more|less) of the distribution since the estimate of the population standard deviation is (less|more) reliable',
                  lambda m: larger and m.groups() == ('larger', 'more', 'less')),
                 (r'^The estimate for the population standard deviation becomes (more|less) reliable, allowing a (smaller|larger) margin of error',
                  lambda m: smaller and m.groups() == ('more', 'smaller')),
                 # 8.2.CQ2 Part 1 wording of 2026-12-05 (8.2 walk): fewer df -> s is a less reliable estimate of sigma,
                 # so the critical value and E are larger at the same level; the center of every t-distribution is 0;
                 # the level of confidence is the student's choice, not set by the df
                 (r'^They give a (larger|smaller) margin of error for the same level of confidence, since the estimate of the population standard deviation is (less|more) reliable',
                  lambda m: larger and m.groups() == ('larger', 'less')),
                 (r'center of the t-distribution moves (?:farther from|closer to) 0', F),
                 (r'degrees of freedom call for a (?:higher|lower) level of confidence', F),
                 (r'^The level of confidence becomes (?:lower|higher) with (?:more|fewer) degrees of freedom', F)]
        return _judge(ch, _rules(rules), 'fewer df' if larger else 'more df')
    if t == 'ch8_t_vs_z_df':
        # 8.2.TB29 (was CQ3; 8.2 walk 2026-12-05): Part 1 is judged from the version's own df list, the table t
        # for each df and the critical z at the stem's level (falling = every t smaller than the one before
        # and still above z; the t at 30 df is never z)
        cl = level(v('cl'))
        sid = spec.get('set') or next(iter(q.sets))
        dfs = [int(num(q.cell(sid, k, row))) for k in spec['dfs']]
        tvs = [t_tab(df, (1 - cl) / 2) for df in dfs]
        zv = z_tab(cl)
        falls = all(a > b for a, b in zip(tvs, tvs[1:])) and all(x > zv for x in tvs)
        rises = all(a < b for a, b in zip(tvs, tvs[1:]))
        t30 = t_tab(30, (1 - cl) / 2)
        rules = [[(r'^It decreases and (?:gets closer to|approaches) the critical z-value', falls), (r'^It increases', rises),
                  (r'closer to 0|approaches 0', F), (r'until 30 degrees of freedom', t30 == zv)],
                 [(r's estimates σ more reliably, so the tails (?:get|become) thinner and the curve approaches the standard normal', True),
                  (r'level of confidence increases', F),
                  # the tail area alpha is 1 - c, fixed by the level of confidence, not by the df
                  (r'area in the two tails, α, decreases', F),
                  (r'tails get fatter|t-distribution has more area in its tails', F), (r'sample mean gets closer', F)]]
        return _judge(ch, _rules(rules[part]), 'df %s: t %s, z %s' % (', '.join(map(str, dfs)), ', '.join(map(str, tvs)), zv))
    if t == 'ch8_t_vs_z_small':
        cl, n = v('cl'), v('n')
        tv, zv = t_tab(int(n) - 1, (1 - level(cl)) / 2), z_tab(level(cl))
        if part == 0:
            rules = [(r'^The critical t-value is larger, because (?:the t-distribution.s|its) (?:fatter tails account|extra area in the tails accounts) for estimating σ with s', tv > zv),
                     (r'^The critical t-value is smaller', F), (r'only used when the sample size is less than 30', F),
                     (r'higher level of confidence than a z-interval', F)]
        else:
            rules = [(r'^The interval would be too narrow and would contain the population mean less often than ([\d.]+) % of the time',
                      lambda m: D(m.group(1)) == cl and tv > zv),
                     (r'^The interval would be too wide', F), (r'would be shifted', F), (r'would be unchanged', F)]
        return _judge(ch, _rules(rules), 't %s vs z %s' % (tv, zv))
    if t == 'ch8_t_crit':
        d = data_values(q, row, spec)
        n, cl = len(d), level(v('cl'))
        tv, zv = t_tab(n - 1, (1 - cl) / 2), z_tab(cl)
        sigma_unknown = bool(re.search(r'standard deviation, σ, is unknown', _clean(stem(q, row))))
        if spec.get('mc') == 'sleep':
            pct = r(100 * (tv / zv - 1), 0)
            rules = [(r'^It is too narrow; with only (\d+) patients, the critical t-value makes the interval about (\d+) % wider',
                      lambda m: D(m.group(1)) == n and D(m.group(2)) == pct and tv > zv),
                     (r'^It is correct; the critical z-value is fine', F), (r'^It is too wide', F),
                     # 8.2.RD1 Part 3 choice 2 of 2026-12-05 (8.2 walk): normal values do not make z right when the
                     # stem says sigma is unknown (the book: sigma unknown -> t)
                     (r'^It is correct; the critical z-value can be used because the values are approximately normally distributed',
                      not sigma_unknown),
                     (r'changes only the center', F)]
            return _judge(ch, _rules(rules), 't %s vs z %s: %s%% wider' % (tv, zv, pct))
        if spec.get('mc') == 'chicks':
            n2 = v('n2')
            big, small = max(n, n2), min(n, n2)
            t_big, t_small = t_tab(int(big) - 1, (1 - cl) / 2), t_tab(int(small) - 1, (1 - cl) / 2)
            R = r'^(?:Raise|Repeat the (?:trial|study) with) '
            rules = [(R + r'(\d+) (?:chicks|calves); a smaller critical value and a smaller standard error(?: of the mean)? give a narrower interval',
                      lambda m: D(m.group(1)) == big and t_big < t_small),
                     # 8.2.RD2 Part 3 wording of 2026-12-05 (8.2 walk): the larger plan has the smaller t (more df)
                     # and the smaller s / sqrt(n)
                     (R + r'(\d+) (?:chicks|calves); the critical value and the standard error(?: of the mean)? are both smaller',
                      lambda m: D(m.group(1)) == big and t_big < t_small),
                     (R + r'\d+ (?:chicks|calves); the critical value is the same', F),
                     (R + r'\d+ (?:chicks|calves); the sample size does not affect the width', F),
                     (R + r'\d+ (?:chicks|calves); a larger sample gives a larger critical value', F),
                     (r'critical value (?:equals|would (?:then )?equal) the critical z-value', t_big == zv)]
            return _judge(ch, _rules(rules), 'n %s or %s (df %s: t %s; df %s: t %s)' % (small, big, int(small) - 1, t_small, int(big) - 1, t_big))
        return None
    if t == 'ch8_t_tails_prob':
        # 8.2.TB28 (E4, 2026-12-05; BEG4 Exercise 28): P(|T| > c) with the version's df against P(|Z| > c),
        # and how P(|T| > c) moves as the df grow (checked over df .. df + 500, limit P(|Z| > c))
        df, c = int(v('df')), float(v('c'))
        pt = lambda k: 2 * stats.t.sf(c, k)
        pz = 2 * stats.norm.sf(c)
        seq = [pt(k) for k in range(df, df + 501)]
        falls = all(a > b for a, b in zip(seq, seq[1:])) and seq[-1] > pz and seq[-1] - pz < 1e-3
        rises = all(a < b for a, b in zip(seq, seq[1:]))
        if part == 0:
            rules = [(r'^It is larger under the t-distribution, because the t-distribution has more area in its tails', pt(df) > pz),
                     # smaller under t: false in the data; the reason (larger critical values) argues the other way
                     (r'^It is smaller under the t-distribution', pt(df) < pz and False),
                     (r'^It is the same, because both distributions are symmetric', abs(pt(df) - pz) < 1e-12),
                     (r'^It is larger under the standard normal distribution', pz > pt(df))]
        else:
            rules = [(r'^It decreases and approaches the probability under the standard normal distribution', falls),
                     (r'^It increases', rises),
                     (r'^It stays the same', F),
                     (r'^It decreases and approaches 0', falls and pz < 1e-12)]
        return _judge(ch, _rules(rules), 'df %d, c %s: P(|T|>c) %.4f, P(|Z|>c) %.4f' % (df, c, pt(df), pz))
    if t == 'ch8_t_table':
        df1, df2 = v('df1'), v('df2')
        cl = 100 * (1 - v('area2'))
        if part == 0:
            rules = [(r'^They are the same value, because the level of confidence is the area between', True),
                     (r'^They are the same value, because the degrees of freedom alone', F),
                     (r'^They are different values', F)]
        elif part == 1:
            rules = [(r'^The value for (\d+) degrees of freedom is larger, because fewer degrees of freedom give more area in the tails',
                      lambda m: D(m.group(1)) == min(df1, df2)),
                     (r'^The value for \d+ degrees of freedom is larger, because more degrees of freedom', F),
                     (r'^The two values are equal', F)]
        else:
            rules = [(r'^It is the critical z-value for a level of confidence of ([\d.]+) %, because at infinitely many degrees of freedom',
                      lambda m: D(m.group(1)) == v('cl_inf') and same(v('z_inf'), z_tech(level(m.group(1))))),
                     (r'^It is the critical t-value for a sample of size 30', F),
                     (r'every t-distribution, whatever its degrees of freedom', F)]
        return _judge(ch, _rules(rules), 'df %s and %s at %s%%' % (df1, df2, cl))
    if t == 'ch8_which_dist':
        n = v('n')
        known = txt(q, row, spec, 'sigma').lower().startswith('known')
        normal = 'normal' in txt(q, row, spec, 'shape').lower()
        ok = normal or n >= 30
        pick = ('z' if known else 't') if ok else 'none'
        if part == 0:
            rules = [(r'^Neither distribution; a more advanced method is needed', pick == 'none'),
                     (r'^The Student.s t-distribution', pick == 't'), (r'^The standard normal distribution', pick == 'z')]
        else:
            rules = [(r'^The population is not normally distributed, and the sample is not sufficiently large', not ok),
                     (r'^The population standard deviation is unknown, and the population is normally distributed or the sample is sufficiently large',
                      ok and not known),
                     (r'^The population standard deviation is known, and the population is normally distributed or the sample is sufficiently large',
                      ok and known),
                     (r'whatever the shape of the population', F),
                     # 8.2.TB30 Part 2 choices of 2026-12-05 (8.2 walk): each names one condition as if it settled the
                     # choice alone; the book's rule needs sigma (known or not) AND (normal or n >= 30), so each is false
                     (r'^The population is not normally distributed, so neither distribution can be used whatever the sample size', F),
                     (r'^The population standard deviation is (?:known|unknown), so the .* is used whatever the shape and the sample size', F),
                     (r'^The sample is large, so the standard normal distribution is used whatever the population standard deviation', F),
                     (r'^The population is normally distributed, so the standard normal distribution is used whatever the population standard deviation', F),
                     # a skewed population is not why t is used (t is used because sigma is unknown)
                     (r'^The population is skewed, so the Student.s t-distribution is used', F)]
        return _judge(ch, _rules(rules), 'n %s, sigma %s, %s' % (n, 'known' if known else 'unknown', 'normal' if normal else 'not normal'))

    # ---------------- 8.3 ----------------
    if t == 'ch8_df_free':
        n, df = v('n'), v('df')
        ok = df == n - 1
        rules = [(r'^σ is estimated (?:from the sample and based on the sample mean|by the sample standard deviation, which is computed from the sample mean)\. So (\d+) of the deviations from the mean can vary freely, and the last must bring their sum to zero',
                  lambda m: D(m.group(1)) == n - 1 and ok),
                 (r'tossed out', F), (r'most extreme of the \d+ .* be removed', F), (r'^σ is known in this case', F),
                 (r'^σ is estimated (?:from the sample and based on the sample mean|by the sample standard deviation, which is computed from the sample mean)\. One degree of freedom is used to estimate the mean, leaving (\d+) to estimate the variability',
                  lambda m: D(m.group(1)) == n - 1 and ok)]
        return _judge(ch, _rules(rules), 'n %s, df %s' % (n, df))
    if t == 'ch8_df_free2':
        n, df = v('n'), v('df')
        if part == 0:
            rules = [(r'^The [\w-]+ (lowest|highest)', F), (r'^The fact that one of the \d+ .* is removed before σ is estimated', F),
                     (r'^The fact that σ is estimated from (\d+) .*?, (\d+) of which have deviations that vary freely',
                      lambda m: D(m.group(1)) == n and D(m.group(2)) == n - 1 and df == n - 1),
                     (r'all of which have deviations that vary freely', F)]
        else:
            rules = [(r'^The interval is wider to account for the uncertainty', True), (r'^The interval (is narrower|is shifted|remains)', F)]
        return _judge(ch, _rules(rules), 'n %s, df %s' % (n, df))
    if t == 'ch8_t_cond_shape':
        n = v('n')
        desc = txt(q, row, spec, 'desc').lower()
        pop_normal = bool(re.search(r'(?:records|studies) .* approximately normally distributed', desc))
        bad = bool(re.search(r'skew|outlier|far above|far below|very high values', desc)) and not re.search(r'no outliers', desc) \
            or bool(re.search(r'strongly skewed', desc))
        good_data = bool(re.search(r'roughly symmetric|no outliers|no strong skew', desc)) and not re.search(r'strongly skewed', desc)
        met = n >= 30 or pop_normal or good_data
        if not (bad or good_data or pop_normal):
            return [('ERROR', 'cannot-read-scenario', 'the calculator could not read the shape of the data.', desc)]
        if part == 0:
            rules = [(r'^Yes, the conditions are met', met), (r'^No, the conditions are not met', not met)]
        else:
            rules = [(r'^The sample is small, but the data show no strong skewness or outliers, so an approximately normal population is reasonable',
                      n < 30 and good_data),
                     (r'^The sample is small, so the Student.s t-distribution cannot be used', F),
                     (r'^The sample is a simple random sample, so the conditions are met', F),
                     (r'^A simple random sample is the only condition that must be checked', F),
                     (r'^The population standard deviation is unknown, so the Student.s t-distribution cannot be used', F),
                     (r'^The sample is small, and the data are strongly skewed or have an outlier', n < 30 and bad and not pop_normal),
                     (r'(?:heavier|fatter) tails of the Student.s t-distribution allow|extra area in the tails of the Student.s t-distribution allows', F),
                     (r'^The sample is sufficiently large, so the skewness in the data does not matter', n >= 30),
                     (r'cannot be used, whatever the sample size', F),
                     (r'^The population is approximately normally distributed, so the condition is met for any sample size', pop_normal),
                     # 8.3.CQ3 Part 2 wording of 2026-11-21 (final review should-fix: balanced choice lengths)
                     (r'^The data show no strong skewness or outliers, so a normal population is reasonable', n < 30 and good_data),
                     (r'^The sample is sufficiently large, so the condition is met even though the data are skewed', n >= 30),
                     (r'^The population is approximately normal, so any sample size meets the condition', pop_normal)]
        return _judge(ch, _rules(rules), 'n %s, %s' % (n, desc[:60]))
    if t == 'ch8_t_cond_sample':
        how = (txt(q, row, spec, 'how') + ' ' + txt(q, row, spec, 'where')).lower()
        rand = bool(re.search(r'random', how))
        self_sel = bool(re.search(r'chose to', how))
        conv = not rand and not self_sel
        if part == 0:
            rules = [(r'^Yes, the conditions are met', rand), (r'^No, the conditions are not met', not rand)]
        else:
            rules = [(r'^The sample was selected at random, and the data show no strong skewness or outliers', rand),
                     (r'^Only part of the population was surveyed', F),
                     (r'^The sample is small, so the Student.s t-distribution cannot be used', F),
                     (r'^The sample was chosen for convenience', conv),
                     (r'^The people in the sample chose to respond', self_sel),
                     # 8.3.CQ4 Part 2 wording of 2026-12-18 (8.3 walk fix batch): the self-selected sample is the
                     # key only where the stem says those sampled chose to respond; a random sample alone does not
                     # meet the conditions (the data must also show no strong skewness or outliers, or n >= 30), and
                     # an unknown sigma is exactly when the t-distribution is used
                     (r'^Those surveyed chose to respond, so the sample may not be representative', self_sel),
                     (r'^A simple random sample is the only condition that must be checked', F),
                     (r'^The population standard deviation is unknown, so the Student.s t-distribution cannot be used', F),
                     (r'^The sample is large enough, so the way it was collected does not matter', F),
                     (r'^The data show no strong skewness or outliers, so the conditions are met', F)]
        return _judge(ch, _rules(rules), how[:70])
    if t == 'ch8_summary_error':
        st = stem(q, row)
        m = re.search(r'summarizes the result: “(.*?)”', st)
        s = m.group(1) if m else ''
        if re.search(r'probability that the mean', s):
            kind = 'prob'
        elif re.search(r'of all samples of the same size', s):
            kind = 'samples'
        elif re.search(r'confident that the (?:population )?mean', s):  # 8.3.CQ5 v4/v8 wording of 2026-11-21
            kind = 'none'
        elif re.search(r'% of all .* have', s):
            kind = 'indiv'
        else:
            return [('ERROR', 'cannot-read-scenario', 'the calculator could not classify the summary.', s)]
        cl, lo, hi = v('cl'), v('lo'), v('hi')
        if part == 0:
            rules = [(r'^No, the summary is not correct', kind != 'none'), (r'^Yes, the summary is correct', kind == 'none')]
        elif part == 1:
            # 'individual values': 8.3.CQ5 Part 2 wording of 2026-12-18 (8.3 walk round 2)
            rules = [(r'^The summary describes (?:the values of individuals|individual values)', kind == 'indiv'),
                     # 'calculated': 8.3.CQ5 Part 2 wording of 2026-12-18 (8.3 walk fix batch)
                     (r'^The summary gives a probability for one (?:calculated )?interval', kind == 'prob'),
                     (r'^The summary describes sample means', kind == 'samples'),
                     # 8.3.CQ5 v4/v8 choice of 2026-12-18: 'There is no error' holds only for a correct summary,
                     # and the reason after it must hold too: a summary that gives a probability for the
                     # interval is the 'prob' kind, so both halves never hold together
                     (r'^There is no error; the summary gives (?:the|a) probability', kind == 'none' and kind == 'prob'),
                     (r'^There is no error; the summary is a correct interpretation', kind == 'none'),
                     (r'^There is no error', kind == 'none')]
        else:
            rules = [(r'^We are ([\d.]+) % confident that the mean .* is between ([\d.]+) and ([\d.]+)',
                      lambda m: D(m.group(1)) == cl and D(m.group(2)) == lo and D(m.group(3)) == hi),
                     (r'^(?:If many samples of the same size were (?:taken|selected), about|About) ([\d.]+) % of (?:(?:the )?intervals (?:built|constructed) this way would contain|such intervals contain) the (?:population )?mean.*?; (?:this sample gave the interval from|the interval from this sample is from|this sample.s interval is from|this sample gives) ([\d.]+) to ([\d.]+)',
                      lambda m: D(m.group(1)) == cl and D(m.group(2)) == lo and D(m.group(3)) == hi),
                     (r'^[\d.]+ % of all', F), (r'^There is a [\d.]+ % probability', F)]
        return _judge(ch, _rules(rules), 'summary is %s' % kind)
    if t == 'ch8_ci_t_data':
        d = data_values(q, row, spec)
        if part == 0:
            out_ = _outliers(d)
            rules = [(r'^Yes; the penguins are a random sample, and the data show no strong skewness or outliers', not out_),
                     (r'^No; the sample has fewer than 30', F), (r'so no other condition needs to be checked', F)]
            return _judge(ch, _rules(rules), 'IQR outliers: %s' % (out_ or 'none'))
        if spec.get('mc') == 'fish':
            st = stem(q, row)
            m = (re.search(r'group of (\d+) adult .*? fish equal to ([\d.]+) ?% of its body mass each day, and it orders fish once a week', st)
                 # 8.3.RD1 wording of 2026-11-21 (final review, Hala 'Approve all'): long-term budget for a habitat
                 or re.search(r'habitat that holds (\d+) birds\. .*? fish equal to ([\d.]+) ?% of its body mass each day, and the budget is set by the week', st))
            if not m:
                return [('ERROR', 'cannot-read-scenario', 'the calculator could not read the group size and the feeding rate.', st[:300])]
            k, pct = D(m.group(1)), D(m.group(2))
            shown = _shown_interval(_ci_tuple(q, row, spec), 1)
            kg = {_up(b * pct / 100 * k * 7 / 1000, 1) for _, b in shown}
            rules = [(r'^([\d.]+) kilograms', lambda m: D(m.group(1)) in kg)]
            return _judge(ch, _rules(rules), 'upper endpoint x %s%% x %s x 7 days, rounded up: %s kg' % (pct, k, sorted(kg)))
        return None
    if t == 'ch8_two_intervals':
        lo1, hi1, lo2, hi2 = v('lo1'), v('hi1'), v('lo2'), v('hi2')
        n1, N = v('n1'), v('N')
        narrow_all = (hi2 - lo2) < (hi1 - lo1)
        if part == 0:
            rules = [(r'^The interval from all (\d+) waits, because it is narrower', lambda m: D(m.group(1)) == N and narrow_all),
                     (r'^Both are equally precise', F), (r'^The interval from the (\d+) waits, because its wider range', F)]
        elif part == 1:
            rules = [(r'^The mean waiting time between eruptions', True), (r'^The range of waiting times', F),
                     (r'^The waiting time that each tour group', F)]
        elif part == 2:
            best = hi2 if narrow_all else hi1
            rules = [(r'^([\d.]+) minutes', lambda m: D(m.group(1)) == best)]
        else:
            k = v('k')
            pct = r(100 * k / N, 0)
            rules = [(r'^No; the interval is for the mean, and about (\d+) % of the waits are longer than ([\d.]+) minutes',
                      lambda m: D(m.group(1)) == pct and D(m.group(2)) == hi2 and pct > 10),
                     # 8.3.RD2 Part 4 wording of 2026-11-21 (the share of long waits is not shown to the student)
                     (r'^No; the interval estimates the mean wait, and individual waits vary far more than the interval', pct > 10),
                     (r'^Yes; the company is [\d.]+ % confident', F), (r'^Yes; the interval comes from all', F),
                     # 8.3.RD2 Part 4 choice 4 of 2026-12-18 (8.3 walk fix batch): the level of confidence is the
                     # share of intervals from the method that contain the mean; it says nothing about the share
                     # of single waits beyond the upper endpoint
                     (r'^No; the company is only [\d.]+ % confident, so about [\d.]+ % of groups would wait longer', F)]
        return _judge(ch, _rules(rules), '(%s, %s) from %s vs (%s, %s) from %s' % (lo1, hi1, n1, lo2, hi2, N))
    if t == 'ch8_ci_parts':
        if part == 2:
            rules = [(r'^No, because the margin of error also depends on the sample standard deviation', True), (r'^Yes, because', F),
                     # 8.3.TB21-22 Part 3 choice 4 of 2026-12-18 (8.3 walk fix batch): with s known, n follows from
                     # E = t s / sqrt(n) (Part 4 does exactly that), so 'never' is false
                     (r'^No, because a sample size can never be found from a margin of error', F)]
            return _judge(ch, _rules(rules), 'n cannot be found without s')
        if part == 3:
            s, cl, E = v('s'), level(v('cl')), (v('hi') - v('lo')) / 2

            def plaus(m):
                n = D(m.group(1))
                es = [r(c * s / sqrt(n), 2) for c in (t_tab(int(n) - 1, (1 - cl) / 2), t_tech(int(n) - 1, (1 - cl) / 2))]
                return r(E, 2) in es
            return _judge(ch, _rules([(r'^(\d+)$', plaus)]), 'E %s with s %s' % (r(E, 2), s))
        return None
    if t == 'ch8_reports':
        ni, cli, loi, hii = v('n_i'), v('cl_i'), v('lo_i'), v('hi_i')
        nii, clii, loii, hiii = v('n_ii'), v('cl_ii'), v('lo_ii'), v('hi_ii')
        w = {'i': hii - loi, 'ii': hiii - loii}
        cls = {'i': cli, 'ii': clii}
        narrow = min(w, key=w.get)
        higher = max(cls, key=cls.get)
        if part == 0:
            rules = [(r'^Report (i+), because its interval is narrower', lambda m: m.group(1) == narrow),
                     (r'^Report i+, because it uses the higher level of confidence', F),
                     (r'^Report i+, because its wider interval is more likely', F),
                     # 8.3.TB23-24 Parts 1 and 2 choices of 2026-12-18 (8.3 walk fix batch): the level of confidence
                     # is chosen, not set by the sample size, and a smaller sample gives a wider interval, not a
                     # narrower one
                     (r'^Report i+, because its larger sample gives it a higher level of confidence', F)]
        elif part == 1:
            rules = [(r'^Report (i+), because its method uses the higher level of confidence', lambda m: m.group(1) == higher),
                     (r'^Report i+, because its interval is narrower', F),
                     (r'^Report i+, because its larger sample gives it a higher level of confidence', F),
                     (r'^Report i+, because its smaller sample makes its interval narrower', F)]
        elif part == 2:
            up = {'i': hii, 'ii': hiii}[narrow]
            rules = [(r'^\$ ([\d.,]+)$', lambda m: D(m.group(1).replace(',', '')) == up)]
        else:
            moe = v('moe')
            rules = [(r'^No, because it is far larger than the monthly increases themselves', moe > 10 * max(hii, hiii)),
                     (r'^Yes, because', F),
                     # 8.3.TB23-24 Part 4 choice 4 of 2026-12-18: a margin of error is in the units of the mean
                     # (dollars here), not a percentage
                     (r'^No, because a margin of error is always given as a percentage', F)]
        return _judge(ch, _rules(rules), 'i: %s%% (%s, %s); ii: %s%% (%s, %s)' % (cli, loi, hii, clii, loii, hiii))

    # ---------------- 8.4 ----------------
    if t == 'ch8_prop_point_conf':
        rules = [(r'confidence should refer to the interval', True), (r'inaccurate to apply a level of confidence to a point estimate', True),
                 (r'impossible to achieve', F), (r'large enough percentage of the total', F),
                 # 8.4 walk 2026-12-18: the level of confidence is never the sample proportion
                 (r'^The level of confidence should be [\d.]+ ?%, the same as the sample proportion', F)]
        return _judge(ch, _rules(rules), 'confidence belongs to an interval')
    if t == 'ch8_prop_majority':
        lo, hi = v('lo'), v('hi')
        st = stem(q, row)
        # first names only and 'does not settle the question' since the 8.4 walk of 2026-12-18
        mp = re.search(r'(\w+ \w)\. cites the sample proportion', st) or re.search(r'(\w+) cites the sample proportion', st)
        mc_ = (re.search(r'(\w+ \w)\. says it.s too close to call', st)
               or re.search(r'(\w+) says the poll does not settle the question', st))
        if not (mp and mc_):
            return [('ERROR', 'cannot-read-scenario', 'the calculator could not read who says what.', st[:300])]
        proof, close = mp.group(1), mc_.group(1)
        spans = lo < Decimal('0.5') < hi
        p = v('p')
        # 8.4.CQ2 wording of 2026-11-21: names keep their period; 'we cannot conclude that there is'
        rules = [(r'^(\w+ \w)\.? is correct; since the interval contains values (above|below) 50 ?%, we (?:can.t say for certain|cannot conclude that) there is (no )?a? ?majority',
                  lambda m: m.group(1) == close and spans and (m.group(2) == 'above') == (p < 50)),
                 (r'^(\w+(?: \w)?)\.? is correct; since p \^ = ([\d.]+) ?%, it proves', F),
                 (r'^(\w+) is correct; the interval contains values (above|below) 50 ?%, so we cannot conclude most (oppose|favor) it',
                  lambda m: m.group(1) == close and spans and (m.group(2) == 'above') == (p < 50)
                  and (m.group(2) == 'above') == (m.group(3) == 'oppose')),
                 (r'^(\w+) is correct; a poll can never show a majority', F),
                 (r'^(\w+ \w)\.? is correct; since the interval contains values (above|below) 50 ?%, we cannot conclude that most adults (oppose|favor) the policy',
                  lambda m: m.group(1) == close and spans and (m.group(2) == 'above') == (p < 50)
                  and (m.group(2) == 'above') == (m.group(3) == 'oppose')),
                 (r'^Neither is correct', F), (r'^It(?:.s| is) impossible to determine', F), (r'^Neither claim can be evaluated', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s); %s = proof, %s = too close' % (lo, hi, proof, close))
    if t == 'ch8_n_prop':
        if any(re.search(r'^It gives the largest sample size', c) for c, _ in ch):
            rules = [(r'^It gives the largest sample size', True), (r'^It is the most likely value', F), (r'as small as possible', F),
                     (r'^It is halfway between 0 and 1, so it gives an average sample size', F)]
            return _judge(ch, _rules(rules), 'p(1 - p) is largest at 0.5')
        p2 = v('p2')
        cl, E = level(v('cl')), _decimal_E(v('E'))
        n1 = ceil(Decimal('0.25') * (z_tab(cl) / E) ** 2)
        n2 = ceil(p2 * (1 - p2) * (z_tab(cl) / E) ** 2)
        rules = [(r'^The minimum sample size decreases', n2 < n1), (r'^The minimum sample size increases', n2 > n1),
                 (r'^The minimum sample size stays the same', n2 == n1)]
        return _judge(ch, _rules(rules), 'n %s with 0.5, %s with %s' % (n1, n2, p2))
    if t == 'ch8_prop_ci_pct':
        p, E = _prop_pE(q, row, spec)
        lo = p - E
        if spec.get('mc') == 'tiktok':
            mn = v('minimum')
            if any(re.search(r'^The interval for ', c) for c, _ in ch):   # Part 1 since the swap of 2026-12-18
                rules = [(r'^The interval for adults ages 18 to 29, because it describes her customers', True),
                         (r'^The interval for all adults', F), (r'because a wider interval is more precise', F)]
            else:
                rules = [(r'^Yes; the entire interval for her customers is at or above her minimum', lo >= mn),
                         (r'^No; the interval for her customers includes values below her minimum', lo < mn),
                         (r'^No; only about a quarter of all adults', F),
                         (r'^Yes; the upper endpoint of the interval for her customers is above her minimum', F),
                         (r'^No; the interval includes values below one half', F if lo >= mn else None),
                         (r'^Yes; the point estimate for her customers is above her minimum', F),
                         # 8.4 walk 2026-12-18: wrong only while the reason is false
                         (r'^Yes; the interval for all adults is at or above her minimum',
                          F if D(str(spec['p_other'])) - D(str(spec['E_other']).lstrip('=')) < mn else None),
                         (r'^No; the point estimate for her customers is below her minimum', F if p >= mn else None)]
            return _judge(ch, _rules(rules), 'interval (%s, %s) vs minimum %s%%' % (lo, p + E, mn))
        if spec.get('mc') == 'teens':
            st = stem(q, row)
            m = re.search(r'Among them, (\d+) % use YouTube, (\d+) % use Snapchat, and (\d+) % use Instagram', st)
            if not m:
                return [('ERROR', 'cannot-read-scenario', 'the calculator could not read the three estimates.', st[:300])]
            yt, sc, ig = (D(x) for x in m.groups())
            overlap = abs(sc - ig) < 2 * E
            if part == 1:
                rules = [(r'^No; the intervals overlap almost completely', overlap), (r'^Yes; \d+ % is greater than', F),
                         (r'^Yes; both endpoints of the Snapchat interval are higher', F),
                         (r'^No; the estimate for Snapchat is lower than the estimate for Instagram', F if sc > ig else None)]
            elif re.search(r'at least (\d+) ?% of its eighth graders', st):   # Part 3 since 2026-12-18
                T = D(re.search(r'at least (\d+) ?% of its eighth graders', st).group(1))
                rules = [(r'^No; the interval for YouTube includes values below (\d+) ?%', lambda m: D(m.group(1)) == T and yt - E < T),
                         (r'^Yes; the entire interval for YouTube is at or above (\d+) ?%', lambda m: D(m.group(1)) == T and yt - E >= T),
                         (r'^Yes; the point estimate of \d+ ?% ', F), (r'^Yes; the upper endpoint of the interval for YouTube', F),
                         (r'^No; a margin of error of [\d.]+ points is too large for any decision', F),
                         (r'^No; the interval for YouTube is [\d.]+ points wide, too wide to decide', F),
                         (r'^No; the Snapchat and Instagram intervals overlap, so no platform can be chosen', F)]
            else:
                rules = [(r'^YouTube; its entire interval is well above one half', yt - E > 50),
                         (r'^Snapchat; it(?: has the higher estimate|s estimate is higher than the estimate for Instagram)', F),
                         (r'^Instagram; the upper endpoint of its interval is close to one half', F if ig + E <= 50 else None)]
            return _judge(ch, _rules(rules), 'YouTube %s, Snapchat %s, Instagram %s, E %s' % (yt, sc, ig, E))
        return None
    if t == 'ch8_n_formula':
        k = v('k')
        if part == 0:
            rules = [(r'^n = p \^ \(1 − p \^\) \(\(z α / 2 E\)\) 2$', True), (r'^n = ', F)]
        elif part == 1:
            rules = [(r'^\(1 (\d+)\)$', F), (r'^(\d+)$', lambda m: D(m.group(1)) == k * k)]
        else:
            rules = [(r'^The margin of error depends on the square root of n', True), (r'^The critical value grows', F),
                     (r'^A larger sample always changes', F), (r'^The margin of error depends on the square of n', F)]
        return _judge(ch, _rules(rules), 'E scaled by 1/%s' % k)
    if t == 'ch8_prop_conditions':
        n, x = v('n'), v('x')
        succ, fail = x, n - x
        met = succ >= 10 and fail >= 10
        if part == 0:
            rules = [(r'^No, the conditions are not met', not met), (r'^Yes, the conditions are met', met)]
        elif part == 1:
            rules = [(r'^The sample has too few successes', succ < 10), (r'^The sample has too few failures', fail < 10),
                     (r'^The sample has enough successes and enough failures', met),
                     (r'^The sample size is large, so the conditions are met', F),
                     (r'^The sample is a simple random sample, so the conditions are met', F),
                     # BEG4 Exercise 28's 'why check the conditions' question (8.4 walk 2026-12-18)
                     (r'^They make the sampling distribution of p \^ approximately normal', True),
                     (r'^They make sure the sample is a simple random sample', F),
                     (r'^They make sure the sample proportion equals the population proportion', F),
                     (r'^They make the margin of error as small as possible', F)]
        else:
            rules = [(r'^Collect a larger sample', not met), (r'^Construct the interval only after collecting a larger sample', not met),
                     (r'^Construct the interval from the current sample', met), (r'^Construct the confidence interval for the population proportion', met),
                     (r'^Construct the interval anyway', F), (r'Student.s t-distribution', F)]
        return _judge(ch, _rules(rules), '%s successes, %s failures' % (succ, fail))

    # ---------------- 8.5 ----------------
    if t == 'ch8_s2_small_n':
        rules = [[(r'^When n is small, even one large deviation will have a proportionally larger effect', True),
                  (r'^When n is small, even one large deviation will have a proportionally smaller', F),
                  (r'poor sampling techniques', F), (r'biased estimator', F)],
                 [(r'more reliable (?:if we increase the sample size|as the sample size increases)', True),
                  (r'more reliable (?:if we decrease|as the sample size decreases)', F),
                  (r'^Nothing can be done', F), (r'^The estimate is reliable for any sample size', F),
                  (r'should be (?:thrown out|removed)', F)]]
        return _judge(ch, _rules(rules[part]), 's^2 varies a lot for small n')
    if t == 'ch8_var_ci_why':
        rules = [(r'is not centered around the respective estimate', True), (r'is based o(?:ff|n) an asymmetric distribution', True),
                 (r'does not take sample size into consideration', F), (r'^Only confidence intervals for a mean or proportion', F)]
        return _judge(ch, _rules(rules), 'chi-square is not symmetric')
    if t == 'ch8_df_count':
        df = v('df')
        when = txt(q, row, spec, 'when').lower()
        count = df + 1 if when == 'after' else df + 2

        def stated(m):
            return D(m.group(1)) == count and m.group(2).lower() == when and D(m.group(3)) == df
        rules = [(r'^There were (\d+) \w+ (after|before) the exclusion, and df = (\d+) because the variance estimate uses n\s*.\s*1 degrees of freedom', stated),
                 (r'^There were (\d+) \w+ (after|before) the exclusion, and df = (\d+) because the variance estimate uses (\d+) observations, and the degrees of freedom are one fewer',
                  lambda m: stated(m) and D(m.group(4)) == df + 1),
                 (r'^There were (\d+) \w+ (after|before) the exclusion, and df = (\d+) because the variance uses (\d+) observations and has one fewer degree of freedom',
                  lambda m: stated(m) and D(m.group(4)) == df + 1),
                 (r'^There were (\d+) \w+ (after|before) the exclusion, and df = (\d+) because the estimate of the variance uses n\s*.\s*1 degrees of freedom', stated),
                 (r'the same number of degrees of freedom as the number of observations', F),
                 (r'two degrees of freedom are lost', F), (r'depend on the number of days', F),
                 (r'the degrees of freedom count the (?:\d+ )?days measured', F)]
        return _judge(ch, _rules(rules), 'df %s, count %s %s the exclusion' % (df, count, when))
    if t == 'ch8_sd_interpret':
        cl, lo, hi = v('cl'), v('lo'), v('hi')
        if part == 0:
            rules = [(r'^The manager can be ([\d.]+) % confident that the standard deviation of the .* is between ([\d.]+) and ([\d.]+)',
                      lambda m: D(m.group(1)) == cl and D(m.group(2)) == lo and D(m.group(3)) == hi),
                     (r'^About [\d.]+ % of all', F), (r'probability that the sample standard deviation', F),
                     (r'confident that the population variance', F)]
            return _judge(ch, _rules(rules), '%s%% interval (%s, %s)' % (cl, lo, hi))
        n, s = v('n'), v('s')
        w0 = _sd_interval(n, s, level(cl))[1]
        if part == 1:
            w1 = _sd_interval(n, s, level(v('cl2')))[1]
            wider = (w1[1] - w1[0]) > (w0[1] - w0[0])
            rules = [(r'^It would be wider', wider), (r'^It would be narrower', not wider), (r'same width', F)]
            return _judge(ch, _rules(rules), '%s%% to %s%%' % (cl, v('cl2')))
        w1 = _sd_interval(v('n2'), s, level(cl))[1]
        narrower = (w1[1] - w1[0]) < (w0[1] - w0[0])
        rules = [(r'^It would be narrower', narrower), (r'^It would be wider', not narrower), (r'same width', F)]
        return _judge(ch, _rules(rules), 'n %s to %s' % (n, v('n2')))
    if t == 'ch8_sd_ci':
        lim = v('limit')
        n, s, cl = variance_ci.inputs(q, row, spec)
        tb, te = _sd_interval(n, fd(math.sqrt(s)), cl)
        ivs = {(r(a, 2), r(b, 2)) for a, b in (tb, te)}
        below = all(b < lim for _, b in ivs)
        above = all(a > lim for a, _ in ivs)
        inside = all(a <= lim <= b for a, b in ivs)
        if not (below or above or inside):
            return [('ERROR', 'route-split', 'the table and technology intervals lead to different decisions.', str(ivs))]
        if spec.get('mc') == 'contract':
            rules = [(r'^Sign the contract, because the entire interval is below', below),
                     (r'^Collect a larger sample before signing the contract, because the interval includes', inside),
                     (r'^Adjust the process .* because the entire interval is above', above),
                     (r'because the sample is too small(?: to trust)?', F),
                     (r'^Sign the contract, because the sample standard deviation is below', F),
                     (r'^Sign the contract, because the lower endpoint is close', F)]
        else:
            rules = [(r'^Book the open-air patio, because the entire interval is below', below),
                     (r'^Book the venue with indoor space, because the interval includes', inside),
                     (r'^Book the venue with indoor space, because the entire interval is above', above),
                     (r'these years are too few to trust', F),
                     (r'^Book the open-air patio, because the interval includes', F),
                     (r'^Book the open-air patio, because the lower endpoint', F)]
        return _judge(ch, _rules(rules), 'interval %s vs limit %s' % (sorted(ivs), lim))
    if t == 'ch8_sd_compare':
        cl = level(v('cl'))
        A = _sd_interval(v('n_a'), v('s_a'), cl)[0]
        B = _sd_interval(v('n_b'), v('s_b'), cl)[0]
        na, nb = txt(q, row, spec, 'name_a'), txt(q, row, spec, 'name_b')
        if A[1] < B[0]:
            better = na
        elif B[1] < A[0]:
            better = nb
        else:
            better = None
        if spec.get('mc') == 'machine':
            rules = [(r'^Buy (Machine \w), because it fills .* more consistently', lambda m: m.group(1) == better),
                     (r'^Collect larger samples from both machines before deciding', better is None),
                     (r'^Buy either machine', F)]
        else:
            rules = [(r'^Hold the festival in (.+?), because its July 4 high temperature is more predictable', lambda m: m.group(1) == better),
                     (r'^Choose between the two cities on other grounds', better is None)]
        return _judge(ch, _rules(rules), '%s (%.2f, %.2f) vs %s (%.2f, %.2f)' % (na, A[0], A[1], nb, B[0], B[1]))
    if t == 'ch8_chi_conditions':
        normal = bool(re.search(r'symmetric and bell-shaped|approximately normal', txt(q, row, spec, 'shape'), re.I))
        if part == 0:
            rules = [(r'^No, because the population (?:is not approximately normal, whatever the size of the sample|does not appear to be approximately normal)', not normal),
                     (r'^Yes, because the sample is random and the population appears to be approximately normal', normal),
                     (r'^Yes, because the sample is large enough', F), (r'^Yes, because the sample was randomly selected', F),
                     (r'^Yes, because the sample variance is unbiased', F), (r'^No, because the sample is too small', F)]
        else:
            rules = [(r'^The Central Limit Theorem applies to sample means, but the chi-square distribution requires', True),
                     (r'^A larger sample makes the sample variance a biased', F), (r'never approaches a normal distribution', F)]
        return _judge(ch, _rules(rules), 'n %s, %s' % (v('n'), 'normal' if normal else 'not normal'))
    if t == 'ch8_chi_two_crit':
        n, cl = int(v('n')), level(v('cl'))
        a = 1 - cl
        R = variance_ci.table_value(n - 1, a / 2)[0]
        if part == 0:
            rules = [(r'^The chi-square distribution is not symmetric, so the two critical values must be found separately', True),
                     (r'^The two critical values give the margin of error', F),
                     (r'^The left critical value is the negative', F), (r'^One critical value is for the population variance', F),
                     (r'use different degrees of freedom', F)]
        else:
            rules = [(r'^([\d.]+)$', lambda m: D(m.group(1)) == R),
                     (r'^χ ([\d.]+) 2 = ([\d.]+)$', lambda m: abs(float(m.group(1)) - a / 2) < 1e-9 and D(m.group(2)) == R),
                     (r'^The mean of the two critical values', F)]
        return _judge(ch, _rules(rules), 'df %s, chi-square(alpha/2) = %s' % (n - 1, R))
    return None


def _up(v, dp):
    q = Decimal(1).scaleb(-dp)
    x = fd(v)
    y = x.quantize(q, rounding='ROUND_CEILING')
    return y


def _outliers(d):
    """Values beyond the 1.5 IQR fences (BEG3 3.3 quartiles: the medians of the lower and upper halves)."""
    s = sorted(d)
    n = len(s)

    def med(x):
        k = len(x)
        return x[k // 2] if k % 2 else (x[k // 2 - 1] + x[k // 2]) / 2
    lo_half, hi_half = s[:n // 2], s[(n + 1) // 2:]
    q1, q3 = med(lo_half), med(hi_half)
    iqr = q3 - q1
    return [x for x in s if x < q1 - Decimal('1.5') * iqr or x > q3 + Decimal('1.5') * iqr]
