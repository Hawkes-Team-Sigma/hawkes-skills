"""Margin of error for the mean of paired differences (DIS 4e 12.3).

Spec:
  {"topic": "dis12_3_paired_me", "n": "B", "sd": "A", "set": "var"}
The confidence level is read from the text ("95% confidence").

RIGHT: Table D t (df n - 1; the next smaller listed row when n - 1 is not a row) to three
places, times sd / sqrt(n); technology (exact t) times sd / sqrt(n).
WRONG: z = 1.96 in place of t; sd / n in place of sd / sqrt(n); the standard error alone;
sd times t (not divided by sqrt(n)); the one-tail t; n degrees of freedom.
"""
import math
import re

from scipy import stats

from qrender import round_half_up
from topics import dis4_gate_common as G

TOPIC_NAMES = ('dis12_3_paired_me',)

FAMILY = {'me': 'margin of error'}


def family_of_text(question, prefix):
    return 'me' if re.search(r'margin of error', question, re.I) else None


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('−', '-').strip())


_cache = {}


def parts(q, row, spec):
    key = (getattr(q, 'path', id(q)), row, 'p')
    if key in _cache:
        return _cache[key]
    sn = spec.get('set') or next(iter(q.sets))
    n, sd = _num(q.cell(sn, spec['n'], row)), _num(q.cell(sn, spec['sd'], row))
    cl = G.stated_cl(q, row)
    a = 1 - cl
    df = int(n - 1)
    rw, ttab = G.t_table(df, a / 2)
    p = dict(n=n, sd=sd, cl=cl, a=a, df=df, row=rw, ttab=ttab, t=stats.t.ppf(1 - a / 2, df),
             se=sd / math.sqrt(n), z=stats.norm.ppf(1 - a / 2))
    _cache[key] = p
    return p


def quantities(q, row, spec):
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    p = parts(q, row, spec)
    Q = {}

    def add(name, kind, value, label, tags=(), fb=None):
        Q[name] = {'family': 'me', 'kind': kind, 'value': G.D(value), 'label': label, 'tags': set(tags),
                   'feedback_expected': bool(fb), 'fb': fb}

    se = p['se']
    add('tab', 'right', p['ttab'] * se, f'Table D (df {p["df"]}, row {p["row"]}, t = {p["ttab"]})', ('table',))
    add('tech', 'right', p['t'] * se, 'technology (exact t)', ('tech',))
    ztab = 1.96 if abs(p['a'] - 0.05) < 1e-9 else G.rq(p['z'], 3)
    add('z', 'wrong', ztab * se, f'z = {ztab} in place of t', fb=r'z-critical|standard normal')
    for nm, t in (('tech', p['t']), ('tab', p['ttab'])):
        add('div_n_' + nm, 'wrong', t * p['sd'] / p['n'], 'sd / n in place of sd / sqrt(n)', fb=r'by the number of pairs n instead')
        add('no_div_' + nm, 'wrong', t * p['sd'], 'sd times t (not divided by sqrt(n))', ('precision',))
    add('se_only', 'wrong', se, 'the standard error alone', fb=r'forgot to multiply|only the standard error')
    add('onetail', 'wrong', G.t_table(p['df'], p['a'])[1] * se, 'the one-tail t', fb=r'alpha/2|one-tail')
    add('df_n', 'wrong', G.t_table(int(p['n']), p['a'] / 2)[1] * se, 'n degrees of freedom in place of n - 1', ('precision',))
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
    txt = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or '') + ' ' +
                   ' '.join(st.get('questionStatement') or '' for st in q.steps), row)
    if p['n'] < 30 and not re.search(r'normal', txt, re.I):
        out.append(('ERROR', 'condition', 'stem', 'fewer than 30 pairs and the text does not say the differences are normal.',
                    f'n = {p["n"]:g}'))
    m = re.search(r'\b(\d+)\s+(?:patients|machines|homes|students|subjects|pairs|people|participants|cars|employees|stores|items|workers|athletes|days)', txt)
    if m and int(m.group(1)) != int(p['n']):
        out.append(('ERROR', 'text-number', 'stem', f'the story names {m.group(1)} but the table has n = {p["n"]:g}.'))
    for st in q.steps:
        lab = f'Part {st.get("step", q.steps.index(st) + 1)}'
        if st.get('answerType') != 'freeResponse':
            continue
        out += G.audit_stored(q, row, st, lab, Q, 'me')
        for k in ('solution', 'hint'):
            t = q.render(st.get(k) or '', row)
            w = f'{lab} {k}'
            G.said(t, r'giving\s*' + G.NUM + r'\s*degrees of freedom', p['df'], 0, w, 'the df', out)
            G.said(t, r'with\s*' + G.NUM + r'\s*degrees of freedom', p['df'], 0, w, 'the df', out)
            G.said(t, r'standard error is\s*' + G.NUM, p['se'], 6, w, 'the standard error', out)
            G.said(t, r'confidence is t\S*\s*=\s*' + G.NUM, p['t'], 6, w, 'the t-value', out)
            G.said(t, r'the table gives t\s*=\s*' + G.NUM, p['ttab'], 3, w, 'the Table D t-value', out)
            G.said(t, r'next smaller listed value,\s*' + G.NUM, p['row'], 0, w, 'the Table D row', out)
            m = re.search(r'Table D lists\s*' + G.NUM, t)
            if m and int(float(m.group(1))) not in G.T_ROWS:
                out.append(('ERROR', 'text-table', w, f'says Table D lists {m.group(1)} df; it does not.'))
            if k == 'solution':
                da = int(str((st.get('metadata') or {}).get('DecimalAccuracy') or 1))
                for x in re.findall(r'≈\s*' + G.NUM, t):
                    v = G.D(x.replace(',', ''))
                    if not any(round_half_up(it['value'], da) == v for it in Q.values() if it['kind'] == 'right'):
                        out.append(('ERROR', 'text-number', w, f'the Solution gives {v}, which no legitimate route gives.'))
        for fbk in [a.get('explainError') or '' for a in st.get('answers') or []]:
            t = q.render(fbk, row)
            G.said(t, r'with\s*' + G.NUM + r'\s*degrees of freedom', p['df'], 0, lab + ' feedback', 'the df', out)
    return out
