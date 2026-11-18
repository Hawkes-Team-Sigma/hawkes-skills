"""Margin of error for the difference of two proportions (DIS 4e 12.4).

Spec:
  {"topic": "dis12_4_prop_me", "x1": "C", "n1": "D", "x2": "E", "n2": "F", "set": "var"}
The confidence level is read from the text ("95% confidence").

RIGHT: the table z (1.96 at 95%; DIS 4e keeps 2.575 at 99%) and technology (exact z), each
times the unpooled standard error.
WRONG: the standard error alone; p-hat / n in place of p-hat (1 - p-hat) / n; the variance in
place of the standard error (no square root); the pooled proportion (the test's standard
error); the one-tail z.
Condition (DIS 4e 12.4): at least 10 successes and 10 failures in each sample.
"""
import math
import re

from scipy import stats

from qrender import round_half_up
from topics import dis4_gate_common as G

TOPIC_NAMES = ('dis12_4_prop_me',)

FAMILY = {'me': 'margin of error'}
ZTAB = {0.80: 1.28, 0.90: 1.645, 0.95: 1.96, 0.98: 2.33, 0.99: 2.575}


def family_of_text(question, prefix):
    return 'me' if re.search(r'margin of error', question, re.I) else None


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').strip())


_cache = {}


def parts(q, row, spec):
    key = (getattr(q, 'path', id(q)), row, 'p')
    if key in _cache:
        return _cache[key]
    sn = spec.get('set') or next(iter(q.sets))
    x1, n1, x2, n2 = (_num(q.cell(sn, spec[k], row)) for k in ('x1', 'n1', 'x2', 'n2'))
    cl = G.stated_cl(q, row)
    a = 1 - cl
    p1, p2 = x1 / n1, x2 / n2
    var = p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2
    pp = (x1 + x2) / (n1 + n2)
    p = dict(x1=x1, n1=n1, x2=x2, n2=n2, cl=cl, a=a, p1=p1, p2=p2, var=var, se=math.sqrt(var),
             z=stats.norm.ppf(1 - a / 2), ztab=ZTAB.get(round(cl, 3), G.rq(stats.norm.ppf(1 - a / 2), 2)),
             zone=ZTAB.get(round(1 - 2 * a, 3), G.rq(stats.norm.ppf(1 - a), 2)),
             sepool=math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2)), se_nop=math.sqrt(p1 / n1 + p2 / n2))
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

    add('tab', 'right', p['ztab'] * p['se'], f'the table z ({p["ztab"]})', ('table',))
    add('tech', 'right', p['z'] * p['se'], 'technology (exact z)', ('tech',))
    z0 = p['ztab']
    add('se_only', 'wrong', p['se'], 'the standard error alone', fb=r'forgot to multiply|only the standard error')
    add('no_1mp', 'wrong', z0 * p['se_nop'], 'p-hat / n in place of p-hat (1 - p-hat) / n', fb=r'left out the factor')
    add('no_sqrt', 'wrong', z0 * p['var'], 'the variance in place of the standard error (no square root)',
        fb=r'square root')
    add('pooled', 'wrong', z0 * p['sepool'], 'the pooled proportion in the standard error', ('precision',), fb=r'pool')
    add('onetail', 'wrong', p['zone'] * p['se'], 'the one-tail z', ('precision',))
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
    for nm, x, n in (('sample 1', p['x1'], p['n1']), ('sample 2', p['x2'], p['n2'])):
        if x < 10 or n - x < 10:
            out.append(('ERROR', 'condition', 'data', f'{nm} has fewer than 10 successes or 10 failures (DIS 4e 12.4).',
                        f'{x:g} of {n:g}'))
        if x > n:
            out.append(('ERROR', 'data', 'data', f'{nm} has more successes than its sample size.'))
    for st in q.steps:
        lab = f'Part {st.get("step", q.steps.index(st) + 1)}'
        if st.get('answerType') != 'freeResponse':
            continue
        out += G.audit_stored(q, row, st, lab, Q, 'me')
        sol = q.render(st.get('solution') or '', row)
        w = lab + ' solution'
        # p-hat = x/n is exact only when it ends; a rounded one takes approx (independent review 2026-11-17)
        G.said(sol, r'p\^1\s*=\s*[\d,]+\s*/\s*[\d,]+\s*(?:=|≈)\s*' + G.NUM, p['p1'], 6, w, 'p-hat 1', out)
        G.said(sol, r'p\^2\s*=\s*[\d,]+\s*/\s*[\d,]+\s*(?:=|≈)\s*' + G.NUM, p['p2'], 6, w, 'p-hat 2', out)
        m = re.search(r'p\^1\s*=\s*([\d,]+)\s*/\s*([\d,]+)', sol)
        if m and (float(m.group(1).replace(',', '')), float(m.group(2).replace(',', ''))) != (p['x1'], p['n1']):
            out.append(('ERROR', 'text-number', w, 'p-hat 1 is built from other counts than the table shows.', m.group(0)))
        G.said(sol, r'standard error is\s*' + G.NUM, p['se'], 6, w, 'the standard error', out)
        da = int(str((st.get('metadata') or {}).get('DecimalAccuracy') or 4))
        for x in re.findall(r'≈\s*' + G.NUM, sol):
            v = G.D(x.replace(',', ''))
            if v in (round_half_up(p['p1'], 6), round_half_up(p['p2'], 6)):
                continue   # the six-place sample proportions, checked by the p-hat lines above
            if not any(round_half_up(it['value'], da) == v for it in Q.values() if it['kind'] == 'right'):
                out.append(('ERROR', 'text-number', w, f'the Solution gives {v}, which no legitimate route gives.'))
    return out
