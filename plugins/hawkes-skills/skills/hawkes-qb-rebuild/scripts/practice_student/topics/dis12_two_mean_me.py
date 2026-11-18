"""Margin of error for the difference of two means, independent samples, sigmas unknown and
NOT assumed equal (DIS 4e 12.2).

Spec:
  {"topic": "dis12_2_me_unequal",
   "n1": "G", "x1": "C", "s1": "E", "n2": "H", "x2": "D", "s2": "F",   # summary-table columns
   "set": "var"}
The confidence level is read from the text ("95% confidence").

RIGHT routes (DIS 4e 12.2, pp. 603-606)
  Option 1 by table: df = smaller of n1 - 1, n2 - 1; Table D (next smaller listed row when the df
    is not a row); t to three places.
  Option 1 by technology: the same df, exact t.
  Option 2 by technology: Welch (Satterthwaite) df, exact t (TI-84, R, Minitab, ...).
  Option 2 by hand: Welch df rounded DOWN (the book: "rounded down to the nearest integer"), Table D
    (next smaller row when not listed), t to three places.
  Option 2 with the df rounded down and an exact t (Excel T.INV.2T truncates the df).
WRONG
  the standard error alone; z = 1.96 in place of t; s in place of s^2 under the radical; the
  standard error squared (no square root); the one-tail t; the pooled standard error with
  n1 + n2 - 2 df; n1 + n2 - 2 df with the unpooled standard error.
"""
import math
import re

from scipy import stats

from qrender import round_half_up
from topics import dis4_gate_common as G

TOPIC_NAMES = ('dis12_2_me_unequal',)

FAMILY = {'me': 'margin of error'}


def family_of_text(question, prefix):
    return 'me' if re.search(r'margin of error', question, re.I) else None


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('$', '').replace('−', '-').strip())


def inputs(q, row, spec):
    sn = spec.get('set') or next(iter(q.sets))
    v = {k: _num(q.cell(sn, spec[k], row)) for k in ('n1', 'x1', 's1', 'n2', 'x2', 's2')}
    v['cl'] = G.stated_cl(q, row)
    return v


_cache = {}


def parts(q, row, spec):
    key = (getattr(q, 'path', id(q)), row, 'p')
    if key in _cache:
        return _cache[key]
    v = inputs(q, row, spec)
    n1, s1, n2, s2, cl = v['n1'], v['s1'], v['n2'], v['s2'], v['cl']
    a = 1 - cl
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    se = math.sqrt(v1 + v2)
    dfc = int(min(n1, n2) - 1)
    dfw = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    dff = math.floor(dfw)
    rowc, tc_tab = G.t_table(dfc, a / 2)
    rowf, tf_tab = G.t_table(dff, a / 2)
    dfp = int(n1 + n2 - 2)
    sp = math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / dfp)
    p = dict(v, a=a, se=se, dfc=dfc, dfw=dfw, dff=dff, rowc=rowc, tc_tab=tc_tab, rowf=rowf, tf_tab=tf_tab,
             tc=stats.t.ppf(1 - a / 2, dfc), tw=stats.t.ppf(1 - a / 2, dfw), tf=stats.t.ppf(1 - a / 2, dff),
             dfp=dfp, sep=sp * math.sqrt(1 / n1 + 1 / n2), tp=stats.t.ppf(1 - a / 2, dfp),
             z=stats.norm.ppf(1 - a / 2), se_s=math.sqrt(s1 / n1 + s2 / n2))
    _cache[key] = p
    return p


def quantities(q, row, spec):
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    p = parts(q, row, spec)
    se = p['se']
    Q = {}

    def add(name, kind, value, label, tags=(), fb=None):
        Q[name] = {'family': 'me', 'kind': kind, 'value': G.D(value), 'label': label, 'tags': set(tags),
                   'feedback_expected': bool(fb), 'fb': fb}

    add('opt1_tab', 'right', p['tc_tab'] * se, f'Option 1 with Table D (df {p["dfc"]}, row {p["rowc"]}, t = {p["tc_tab"]})', ('table',))
    add('opt1_tech', 'right', p['tc'] * se, f'Option 1 with technology (df {p["dfc"]}, exact t)', ('tech',))
    add('welch', 'right', p['tw'] * se, f'Option 2 with technology (Welch df {p["dfw"]:.3f})', ('tech', 'welch'))
    add('opt2_tab', 'right', p['tf_tab'] * se,
        f'Option 2 by hand (Welch df rounded down to {p["dff"]}, Table D row {p["rowf"]}, t = {p["tf_tab"]})', ('table',))
    add('opt2_floor', 'right', p['tf'] * se, f'Option 2 with the df rounded down to {p["dff"]} and an exact t (Excel)', ('tech',))
    ztab = 1.96 if abs(p['a'] - 0.05) < 1e-9 else G.rq(p['z'], 3)
    add('se_only', 'wrong', se, 'the standard error alone (not multiplied by t)', fb=r'forgot to multiply|only the standard error')
    add('z', 'wrong', ztab * se, f'z = {ztab} in place of t', fb=r'z-critical|z-value|standard normal')
    for nm, t in (('welch', p['tw']), ('tab', p['tc_tab'])):
        add('s_not_sq_' + nm, 'wrong', t * p['se_s'], 's in place of s squared under the radical',
            fb=r'square the sample standard deviations|did not square')
        add('no_sqrt_' + nm, 'wrong', t * se ** 2, 'the standard error squared (no square root)', fb=r'square root')
    add('onetail', 'wrong', G.t_table(p['dfc'], p['a'])[1] * se, 'the one-tail t (alpha in place of alpha / 2)',
        fb=r'alpha/2|one tail|one-tail')
    add('pooled', 'wrong', p['tp'] * p['sep'], 'the pooled standard error with n1 + n2 - 2 df', ('precision',),
        fb=r'pool')
    add('df_pooled', 'wrong', p['tp'] * se, 'n1 + n2 - 2 df with the unpooled standard error', ('precision',),
        fb=r'n1\s*\+\s*n2')
    _cache[key] = Q
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def check_version(q, row, spec):
    out = []
    try:
        p = parts(q, row, spec)
        Q = quantities(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the inputs.', str(e))]
    if p['cl'] is None:
        out.append(('ERROR', 'inputs', 'stem', 'the text does not state a confidence level.'))
    stem = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or '') + ' ' +
                    ' '.join(st.get('questionStatement') or '' for st in q.steps), row)
    if min(p['n1'], p['n2']) < 30 and not re.search(r'normal', stem, re.I):
        out.append(('ERROR', 'condition', 'stem', 'a sample has fewer than 30 values and the text does not say the '
                    'populations are normal.', f'n1 = {p["n1"]:g}, n2 = {p["n2"]:g}'))
    if not re.search(r'(not assume|unequal|not equal)', stem, re.I):
        out.append(('WARN', 'assumption', 'stem', 'the text does not say the standard deviations are not assumed equal.'))
    for st in q.steps:
        lab = f'Part {st.get("step", q.steps.index(st) + 1)}'
        if st.get('answerType') != 'freeResponse':
            continue
        out += G.audit_stored(q, row, st, lab, Q, 'me')
        sol = q.render(st.get('solution') or '', row)
        w = lab + ' solution'
        G.said(sol, r'standard error is\s*' + G.NUM, p['se'], 6, w, 'the standard error', out)
        G.said(sol, r'degrees of freedom, which is\s*' + G.NUM, p['dfc'], 0, w, 'the smaller df', out)
        G.said(sol, r'next smaller listed value,\s*' + G.NUM, p['rowc'], 0, w, 'the Table D row', out)
        G.said(sol, r'From Table D, the critical value for \d+% confidence is t\S*\s*=\s*' + G.NUM, p['tc_tab'], 3, w,
               'the Table D t-value', out)
        G.said(sol, r'gives approximately\s*' + G.NUM + r'\s*degrees of freedom', p['dfw'], 3, w, 'the Welch df', out)
        G.said(sol, r'degrees of freedom and the critical value t\S*\s*=\s*' + G.NUM, p['tw'], 6, w, 'the Welch t-value', out)
        m = re.search(r'Table D does not list\s*' + G.NUM, sol)
        if m and int(float(m.group(1))) in G.T_ROWS:
            out.append(('ERROR', 'text-table', w, f'says Table D does not list {m.group(1)}, but it does.'))
        if not m and p['dfc'] not in G.T_ROWS:
            out.append(('ERROR', 'text-table', w, f'uses {p["dfc"]} df from Table D, which has no such row, without saying which row.'))
        # final statement: both stored right values must be the routes named
        da = int(str((st.get('metadata') or {}).get('DecimalAccuracy') or 2))
        nums = re.findall(r'≈\s*' + G.NUM, sol)
        for x in nums:
            v = G.D(x.replace(',', ''))
            if not any(round_half_up(it['value'], da) == v for it in Q.values() if it['kind'] == 'right'):
                out.append(('ERROR', 'text-number', w, f'the Solution gives {v}, which no legitimate route gives.'))
    return out
