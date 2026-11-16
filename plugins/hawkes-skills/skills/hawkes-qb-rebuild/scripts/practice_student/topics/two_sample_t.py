"""Confidence interval for the difference between two population means, independent
samples, population standard deviations unknown (BEG 9.2, DBS 11.2, DIS 12.2).

Spec (one entry per question in the spec file):
  {"topic": "two_sample_t_ci",
   "n1": "A", "x1": "B", "s1": "C", "n2": "D", "x2": "E", "s2": "F",   # columns
   "raw1": "A:J", "raw2": "K:T",          # in place of n/x/s when the data are raw
   "cl": "G",                             # 95, 0.95 or "95%"
   "assume": "equal" | "unequal",         # optional; read from the stem when left out
   "set": "VAR"}                          # optional; the first Set otherwise

Every route a student may legitimately take is a RIGHT answer: the book's table method
(t read from the table to three places; for unequal variances the smaller of n1 - 1 and
n2 - 1 degrees of freedom), technology with the Welch degrees of freedom, Excel (which
drops the Welch degrees of freedom to a whole number), and a calculator used with the
smaller degrees of freedom. Known misconceptions are WRONG answers.
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

from qrender import col_index, col_letter, asked_places  # noqa: F401

FAMILY = {
    'diff': 'point estimate', 'df': 'degrees of freedom', 't': 'critical value',
    'se': 'standard error', 'me': 'margin of error', 'ci': 'confidence interval',
    'sp2': 'pooled sample variance', 'sp': 'pooled sample standard deviation',
    'alpha': 'significance level', 'half': 'area in one tail', 'stats': 'sample statistics',
}

TEXT_FAMILY = [
    ('ci', r'construct the|confidence interval for|lower endpoint|endpoints of'),
    ('me', r'margin of error|^\s*E\s*='),
    ('se', r'standard error|^\s*\u03c3\s*x\u0304'),
    ('t', r'critical (t-)?value|^\s*t[\s_]*0?\.\d+\s*=|t\s*\u03b1/2'),
    ('df', r'degrees of freedom:|number of degrees of freedom'),
    ('diff', r'point estimate|^\s*x\u0304\s*1\s*-\s*x\u0304\s*2\s*='),
    ('sp2', r'pooled (sample )?variance'),
]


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


def r3(x):
    return float(Decimal(repr(float(x))).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP))


def _num(v):
    s = str(v).replace('{,}', '').replace(',', '').replace('%', '').replace('$', '').strip()
    return float(s)


def inputs(q, row, spec):
    sn = spec.get('set') or next(iter(q.sets))

    def c(k):
        return _num(q.cell(sn, spec[k], row))

    if spec.get('raw1'):
        def rng(r):
            a, b = r.split(':')
            return [_num(q.cell(sn, col_letter(i), row)) for i in range(col_index(a), col_index(b) + 1)]
        d1, d2 = rng(spec['raw1']), rng(spec['raw2'])
        n1, n2 = len(d1), len(d2)
        x1, x2 = sum(d1) / n1, sum(d2) / n2
        s1 = math.sqrt(sum((v - x1) ** 2 for v in d1) / (n1 - 1))
        s2 = math.sqrt(sum((v - x2) ** 2 for v in d2) / (n2 - 1))
    else:
        n1, x1, s1, n2, x2, s2 = (c(k) for k in ('n1', 'x1', 's1', 'n2', 'x2', 's2'))
    cl = c('cl')
    if cl > 1:
        cl /= 100
    return n1, x1, s1, n2, x2, s2, cl


def assumption(q, row, spec):
    if spec.get('assume'):
        return spec['assume']
    t = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row).lower()
    if re.search(r'(variances|standard deviations)[^.]*\b(are|is)\s+(not equal|not the same|unequal|different)', t):
        return 'unequal'
    if re.search(r'(variances|standard deviations)[^.]*\b(are|is)\s+(approximately |assumed to be )?(equal|the same)', t):
        return 'equal'
    return None


_cache = {}


def quantities(q, row, spec):
    # keyed by the file, not id(q): Python reuses an id once a question is freed, so a batch run handed one
    # question another's cached answers (BEG 2e 8.5.26 got PCN12b's interval, 2026-11-16)
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    n1, x1, s1, n2, x2, s2, cl = inputs(q, row, spec)
    eq = assumption(q, row, spec) == 'equal'
    a = 1 - cl
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    dfp, dfc = n1 + n2 - 2, min(n1, n2) - 1
    dfw = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / dfp
    sp = math.sqrt(sp2)
    sep = sp * math.sqrt(1 / n1 + 1 / n2)
    seu = math.sqrt(v1 + v2)
    d = x1 - x2

    def t(df, area=a / 2):
        return stats.t.ppf(1 - area, df)

    z = stats.norm.ppf(1 - a / 2)
    Q = {}

    def add(name, fam, kind, value, label, tags=(), fb=False):
        if isinstance(value, tuple):
            value = tuple(D(v) for v in value)
        else:
            value = D(value)
        Q[name] = {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(tags),
                   'feedback_expected': fb}

    se = sep if eq else seu
    se_other = seu if eq else sep
    add('diff', 'diff', 'right', d, 'the point estimate')
    add('diff_rev', 'diff', 'wrong', -d, 'the means subtracted in the reverse order', fb=True)
    add('se', 'se', 'right', se, 'the standard error')
    add('se_other', 'se', 'wrong', se_other,
        'the standard error for unequal variances' if eq else 'the pooled standard error', fb=True)
    add('se_sq', 'se', 'wrong', se ** 2, 'the standard error without the square root')
    add('se_add', 'se', 'wrong', s1 / math.sqrt(n1) + s2 / math.sqrt(n2), 'the two standard errors added')
    add('sp2', 'sp2', 'right' if eq else 'wrong', sp2, 'the pooled sample variance')
    add('sp', 'sp', 'right' if eq else 'wrong', sp, 'the pooled sample standard deviation')
    add('alpha', 'alpha', 'right', a, 'alpha')
    add('half', 'half', 'right', a / 2, 'alpha / 2')

    # routes: (name, df, t-value, label, tags)
    if eq:
        routes = [('tbl', dfp, r3(t(dfp)), 'the table t-value (three decimal places)', ('table', 'pooled')),
                  ('tech', dfp, t(dfp), 'technology', ('tech', 'pooled'))]
        add('df', 'df', 'right', dfp, 'n1 + n2 - 2 degrees of freedom', ('pooled',))
        add('df_m1', 'df', 'wrong', n1 + n2 - 1, 'n1 + n2 - 1 degrees of freedom')
        add('df_c', 'df', 'wrong', dfc, 'the smaller of n1 - 1 and n2 - 1 degrees of freedom')
        wrong_df = [('dfc', dfc, 'the smaller of n1 - 1 and n2 - 1 degrees of freedom'),
                    ('dfm1', n1 + n2 - 1, 'n1 + n2 - 1 degrees of freedom')]
    else:
        routes = [('tbl', dfc, r3(t(dfc)), 'the table t-value with the smaller degrees of freedom', ('table', 'cons')),
                  ('consfull', dfc, t(dfc), 'technology with the smaller degrees of freedom', ('tech', 'cons')),
                  ('welch', dfw, t(dfw), 'technology with the Welch degrees of freedom (TI-84, R, Minitab, ...)', ('tech', 'welch')),
                  ('excel', math.floor(dfw), t(math.floor(dfw)), 'Excel (Welch degrees of freedom dropped to a whole number)', ('tech', 'welch', 'excel'))]
        add('df', 'df', 'right', dfc, 'the smaller of n1 - 1 and n2 - 1 degrees of freedom', ('cons',))
        add('df_w', 'df', 'right', dfw, 'the Welch degrees of freedom', ('welch',))
        add('df_p', 'df', 'wrong', dfp, 'n1 + n2 - 2 degrees of freedom (equal variances)')
        add('df_m1', 'df', 'wrong', n1 + n2 - 1, 'n1 + n2 - 1 degrees of freedom')
        wrong_df = [('dfp', dfp, 'n1 + n2 - 2 degrees of freedom (equal variances)')]

    for rn, df, tv, lab, tags in routes:
        me = tv * se
        add(f't_{rn}', 't', 'right', tv, f'the critical value from {lab}', tags)
        add(f'me_{rn}', 'me', 'right', me, f'the margin of error with {lab}', tags)
        add(f'ci_{rn}', 'ci', 'right', (d - me, d + me), f'the interval with {lab}', tags)
        for nm in (f't_{rn}', f'me_{rn}', f'ci_{rn}'):
            Q[nm]['route'] = {'df': df, 't': D(tv), 'me': D(me)}
    # misconceptions, built on the book route
    t0 = routes[0][2]
    for wn, wdf, wlab in wrong_df:
        tw = r3(t(wdf))
        add(f't_{wn}', 't', 'wrong', tw, f'the t-value for {wlab}')
        add(f'me_{wn}', 'me', 'wrong', tw * se, f'the margin of error with {wlab}')
        add(f'ci_{wn}', 'ci', 'wrong', (d - tw * se, d + tw * se), f'the interval with {wlab}')
    one = r3(t(routes[0][1], a))
    for nm, tv, lab in (('z', z, 'the z-value in place of the t-value'),
                        ('onetail', one, 'the one-tail t-value (alpha in place of alpha / 2)')):
        add(f't_{nm}', 't', 'wrong', tv, lab, fb=True)
        add(f'me_{nm}', 'me', 'wrong', tv * se, f'the margin of error with {lab}', fb=True)
        add(f'ci_{nm}', 'ci', 'wrong', (d - tv * se, d + tv * se), f'the interval with {lab}', fb=True)
    add('me_other', 'me', 'wrong', t0 * se_other,
        'the margin of error with the ' + ('unequal-variance' if eq else 'pooled') + ' standard error', fb=True)
    add('ci_other', 'ci', 'wrong', (d - t0 * se_other, d + t0 * se_other),
        'the interval with the ' + ('unequal-variance' if eq else 'pooled') + ' standard error', fb=True)
    add('ci_rev', 'ci', 'wrong', (-d - t0 * se, -d + t0 * se), 'the interval around the means subtracted in reverse order', fb=True)
    add('ci_se', 'ci', 'wrong', (d - se, d + se), 'the standard error used as the margin of error')
    _cache[key] = Q
    return Q


def restrict(Q, text):
    """A Step-By-Step step that names its method, or shows the degrees of freedom, the
    t-value or the margin of error it uses, only accepts the routes that match."""
    t = text.lower()
    keep_tag = None
    if re.search(r'smaller of', t):
        keep_tag = 'cons'
    elif re.search(r'welch', t):
        keep_tag = 'welch'
    if re.search(r'read the t table|from the t table', t):
        keep_tag = 'table'
    shown_df = {Decimal(m) for m in re.findall(r'(?:with|for|row for)\s+(\d+)\s+degrees of freedom|df\s*=\s*(\d+)(?!\.)', t) for m in m if m}
    nums = [m for m in re.findall(r'[-\u2212]?\d+\.\d{3,}', text)]

    def shows(v):
        for n in nums:
            k = len(n.split('.')[1])
            shown = abs(Decimal(n.replace('\u2212', '-')))
            if abs(abs(v) - shown) <= max(Decimal(5).scaleb(-k - 1), abs(v) * Decimal('1e-7')):
                return True
        return False

    def ok(it):
        r = it.get('route')
        if keep_tag and keep_tag not in it['tags']:
            return False
        if r is None:
            return True
        if shown_df and Decimal(str(r['df'])) not in shown_df:
            return False
        return True

    rights = [n for n, it in Q.items() if it['kind'] == 'right' and (it.get('route') or it['tags'])]
    keep = {n for n in rights if ok(Q[n])}
    # a shown t-value or margin of error pins the route further: exact first, then rounded
    for key in ('t', 'me'):
        withr = [n for n in keep if Q[n].get('route')]
        exact = {n for n in withr if any(abs(Q[n]['route'][key]) == abs(Decimal(x.replace('\u2212', '-'))) for x in nums)}
        pinned = exact or {n for n in withr if shows(Q[n]['route'][key])}
        if pinned:
            keep = pinned | {n for n in keep if not Q[n].get('route')}
            break
    if keep_tag is None and not shown_df and len(keep) == len(rights):
        return Q
    return {n: (dict(it, kind='other') if n in rights and n not in keep else it) for n, it in Q.items()}


# --- multiple choice: the interpretation --------------------------------------------------

def _interval_places(q):
    for st in q.steps:
        t = q.render(st.get('questionStatement') or '', 0).lower()
        if 'interval' in t and st.get('answerType') == 'freeResponse':
            p = asked_places(t)
            if isinstance(p, int):
                return p
    return 2


def _rounded_intervals(q, row, spec):
    p = _interval_places(q)
    Q = quantities(q, row, spec)
    q_ = Decimal(1).scaleb(-p) if p else Decimal(1)
    out = []
    for n, it in Q.items():
        if it['family'] == 'ci' and it['kind'] == 'right':
            out.append(tuple(v.quantize(q_, rounding=ROUND_HALF_UP) for v in it['value']))
    return out, p


NUMRE = re.compile(r'[-−]?\d[\d,]*(?:\.\d+)?')


def _nums(t):
    return [Decimal(x.replace(',', '').replace('−', '-')) for x in NUMRE.findall(t.replace('{,}', ','))]


def check_choice(q, row, unit, spec, lab):
    """Findings for a multiple-choice unit that interprets the interval."""
    ans = unit.get('answers') or []
    texts = [q.render(a.get('text') or '', row) for a in ans]
    if not any(re.search(r'confident|contains? (zero|0)|interval contains', t, re.I) for t in texts):
        return None                      # not an interpretation: the calculator does not judge it
    ivs, p = _rounded_intervals(q, row, spec)
    zero_in = {lo <= 0 <= hi for lo, hi in ivs}
    out = []
    if len(zero_in) > 1:
        out.append(('WARN', 'routes-disagree', 'the table route and technology disagree on whether the interval '
                    'contains zero, so a student who built the interval by hand reaches the other conclusion.',
                    ', '.join(f'({lo}, {hi})' for lo, hi in sorted(set(ivs)))))
        return out

    contains = zero_in.pop()
    sign = 0 if contains else (1 if ivs[0][0] > 0 else -1)

    def right(t):
        tl = t.lower()
        if re.search(r'^\s*(yes|no)\b', tl):            # "Does the interval contain zero?"
            if contains:
                return tl.startswith('yes')
            return tl.startswith('no') and (('positive' in tl) == (sign > 0) or ('negative' in tl) == (sign < 0))
        says_contains = re.search(r'contains (zero|0)|includes (zero|0)', tl) and not re.search(r'does not contain|not include', tl)
        if contains:
            return bool(says_contains) and 'do not provide evidence' in tl or bool(says_contains) and 'no evidence' in tl
        if says_contains or 'confident' not in tl:
            return False
        absn = {abs(v) for v in _nums(t) if abs(v) not in (Decimal(90), Decimal(95), Decimal(98), Decimal(99), Decimal(80))}
        if not any({abs(lo), abs(hi)} <= absn for lo, hi in ivs):
            return False
        pos = re.search(r'\b(longer|greater|more|higher|larger|farther|further|bigger|heavier|exceeds?)\b', tl)
        neg = re.search(r'\b(shorter|less|lower|smaller|fewer|lighter)\b', tl)
        if pos and not neg:
            return sign > 0
        if neg and not pos:
            return sign < 0
        return True

    keyed = [i for i, a in enumerate(ans) if (a.get('credit') or 0) >= 100]
    ok = [i for i, t in enumerate(texts) if right(t)]
    for i in keyed:
        if i not in ok:
            out.append(('ERROR', 'mc-key-wrong', 'the keyed choice does not match the interval.',
                        f'keyed "{texts[i][:90]}"; interval {ivs[0]}'))
    for i in ok:
        if i not in keyed and not contains:
            out.append(('WARN', 'mc-two-right', f'choice {i + 1} also matches the interval but is graded wrong.', texts[i][:80]))
    return out


# --- per-version checks ------------------------------------------------------------------

def check_version(q, row, spec):
    out = []
    try:
        n1, x1, s1, n2, x2, s2, cl = inputs(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the inputs.', str(e))]
    if min(s1, s2) <= 0:
        out.append(('ERROR', 'data', 'data', 'a standard deviation is not above zero.'))
    if n1 != int(n1) or n2 != int(n2) or min(n1, n2) < 2:
        out.append(('ERROR', 'data', 'data', 'a sample size is not a whole number of at least 2.'))
    if not 0 < cl < 1:
        out.append(('ERROR', 'data', 'data', 'the confidence level is not between 0 and 1.', str(cl)))
    assume = assumption(q, row, spec)
    if assume is None:
        out.append(('WARN', 'assumption', 'stem', 'the stem does not say whether the variances are equal.'))
    else:
        big, small = (s1, s2) if s1 >= s2 else (s2, s1)
        dfb, dfs = (n1 - 1, n2 - 1) if s1 >= s2 else (n2 - 1, n1 - 1)
        F = big ** 2 / small ** 2
        pval = min(1.0, 2 * stats.f.sf(F, dfb, dfs))
        if (pval < 0.05) == (assume == 'equal'):
            out.append(('ERROR', 'assumption-fails', 'stem',
                        f'the stem assumes {assume} variances, but the F test says '
                        + ('they differ.' if pval < 0.05 else 'they could be equal.'), f'F = {F:.2f}, p = {pval:.3f}'))
    t = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row)
    if re.search(r'mean difference', t, re.I):
        out.append(('WARN', 'paired-wording', 'stem', '"mean difference" is the wording for paired data; these are independent samples.'))
    # an interval quoted in the text must be the keyed interval
    ivs, p = _rounded_intervals(q, row, spec)
    for st in q.steps:
        for fld in (st.get('questionStatement'),):
            txt = q.render(fld or '', row)
            for m in re.finditer(r'interval\s*\(\s*([-−]?[\d.,]+)\s*,\s*([-−]?[\d.,]+)\s*\)', txt.replace('\n', '')):
                pair = tuple(Decimal(x.replace(',', '').replace('−', '-')) for x in m.groups())
                if pair not in ivs:
                    out.append(('ERROR', 'quoted-interval', f'Part {st.get("step")}',
                                'quotes an interval that no correct route gives.', f'({pair[0]}, {pair[1]})'))
    return out


STAT_NAMES = {'n1': 0, 'x1': 1, 's1': 2, 'n2': 3, 'x2': 4, 's2': 5}


def extra(q, row, spec, unit):
    """Quantities only one unit asks for: the sample statistics typed into labeled boxes."""
    ans = (unit.get('answers') or [None])[0]
    if not ans or not ans.get('textBoxes'):
        return {}
    names = []
    for b in ans['textBoxes']:
        t = re.sub(r'\s+', '', q.render(b.get('prefix') or '', row)).replace('\u0304', '').replace('\u00af', '').rstrip('=')
        m = re.fullmatch(r'(n|x|s)(1|2)', t)
        if not m:
            return {}
        names.append(m.group(1) + m.group(2))
    vals = inputs(q, row, spec)[:6]
    v = tuple(D(vals[STAT_NAMES[n]]) for n in names)
    return {'stats': {'family': 'stats', 'kind': 'right', 'value': v, 'label': 'the sample statistics',
                      'tags': set(), 'feedback_expected': False}}
