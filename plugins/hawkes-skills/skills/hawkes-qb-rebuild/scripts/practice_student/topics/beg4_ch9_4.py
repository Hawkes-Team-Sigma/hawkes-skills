"""BEG 4e 9.4 calculators (two proportions) for RD1, RD2, TB28, TB31 (2026-12-23).
Book method: p-hat = x/n; E = z(alpha/2) sqrt(p1q1/n1 + p2q2/n2); interval (p1-p2) -/+ E. All values from the stem.
  ch94_rd1  ch94_rd2  ch94_zero  ch94_double"""
import re
from decimal import Decimal
from scipy import stats
from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, r, D, z_tab, z_one_tail_tab, sqrt
from .beg4_ch9_1 import _s, _part_text
from .beg4_ch9_3 import _norm, _pair
TOPIC_NAMES = ('ch94_rd1', 'ch94_rd2', 'ch94_zero', 'ch94_double')
FAMILY = {'props': 'sample proportions', 'me': 'margin of error', 'x': 'counts', 'ci': 'interval'}
F = False
d = lambda x: Decimal(repr(float(x)))
G = {'varenicline': 'Varenicline', 'bupropion': 'Bupropion', 'the nicotine patch': 'Nicotine patch', 'a placebo': 'Placebo'}
E2 = {"the men's e-mail": 0, "the women's e-mail": 1, 'no e-mail': 2}

def family_of_text(q, prefix):
    q = _norm(q)
    if 'margin of error' in q and q.startswith('Find the margin'): return 'me'
    if q.startswith('Find the sample proportion'): return 'props'
    if q.startswith('Use the table to count'): return 'x'
    if q.startswith('Use the counts'): return 'ci'

def _in(q, row, spec):
    s = _norm(_s(q, row))
    cl = None
    for st in q.steps:
        m = re.search(r'(\d+)\s*% confidence interval', _norm(_part_text(q, row, st)))
        if m: cl = float(m[1]) / 100; break
    if spec['topic'] == 'ch94_rd1':
        m = re.search(r'to compare (.+?) with (a placebo|bupropion|the nicotine patch|varenicline)\.', s)
        tab = {k: (int(x), int(n)) for k, n, x in re.findall(r'(Varenicline|Bupropion|Nicotine patch|Placebo) \| (\d+) \| (\d+)', s)}
        a, b = m[1], m[2]
        return a, b, tab[G[a]], tab[G[b]], cl, None
    m = re.search(r"to compare (.+?) with (no e-mail|the women's e-mail|the men's e-mail)\.", s)
    a, b = m[1], m[2]
    w = re.findall(r'\b(?:Yes|No)\b', re.search(r'Mens \| Womens \| None \| ((?:(?:Yes|No) \| )+)', s)[1]); col = [w[j::3] for j in range(3)]
    n = [c.count('Yes') for c in col]
    other = ({0, 1, 2} - {E2[a], E2[b]}).pop()
    return a, b, (n[E2[a]], len(col[0])), (n[E2[b]], len(col[1])), cl, n[other]

def _calc(i):
    a, b, (x1, n1), (x2, n2), cl, _ = i
    p1, p2 = x1 / n1, x2 / n2
    v1, v2 = p1 * (1 - p1) / n1, p2 * (1 - p2) / n2
    se = (v1 + v2) ** .5; al = 1 - cl
    zt, ze = float(z_tab(cl)), stats.norm.isf(al / 2)
    ot, oe = float(z_one_tail_tab(cl)), stats.norm.isf(al)
    return p1, p2, v1, v2, se, zt, ze, ot, oe

def _it(fam, kind, val, lab, fb=False):
    val = tuple(d(x) for x in val) if isinstance(val, tuple) else d(val)
    return {'family': fam, 'kind': kind, 'value': val, 'label': lab, 'tags': set(), 'feedback_expected': fb}

def quantities(q, row, spec):
    if spec['topic'] not in ('ch94_rd1', 'ch94_rd2'): return {}
    i = _in(q, row, spec); p1, p2, v1, v2, se, zt, ze, ot, oe = _calc(i)
    x1, n1 = i[2]; x2, n2 = i[3]; D0 = p1 - p2; r3 = lambda x: float(r(d(x), 3))
    o = {}
    if spec['topic'] == 'ch94_rd1':
        o['p'] = _it('props', 'right', (p1, p2, D0), 'the proportions and the difference')
        o['pr'] = _it('props', 'right', (p1, p2, r3(p1) - r3(p2)), 'difference of the rounded proportions')
        o['pct'] = _it('props', 'wrong', tuple(100 * x for x in (p1, p2, D0)), 'percentages, from the table', True)
        o['swap'] = _it('props', 'wrong', (p2, p1, p2 - p1), 'order reversed', True)
        o['fail'] = _it('props', 'wrong', (1 - p1, 1 - p2, p2 - p1), 'failures', True)
        for k, z in (('table', zt), ('tech', ze)):
            o['E' + k] = _it('me', 'right', z * se, 'E, %s z' % k)
            o['sum' + k] = _it('me', 'wrong', z * (v1 ** .5 + v2 ** .5), 'two square roots added, %s z' % k, True)
        for k, z in (('table', ot), ('tech', oe)): o['one' + k] = _it('me', 'wrong', z * se, 'alpha not halved, %s z' % k, True)
        o['se'] = _it('me', 'wrong', se, 'no critical value', True)
    else:
        o['x'] = _it('x', 'right', (x1, x2), 'Yes counts')
        o['no'] = _it('x', 'wrong', (n1 - x1, n2 - x2), 'No counts', True)
        o['sw'] = _it('x', 'wrong', (x2, x1), 'columns swapped', True)
        o['col'] = _it('x', 'wrong', (i[5], x2), 'other column', True)
        ci = lambda c, e: (c - e, c + e)
        o['cse'] = _it('ci', 'wrong', ci(D0, se), 'no critical value', True)
        for k, z in (('table', zt), ('tech', ze)):
            o['c' + k] = _it('ci', 'right', ci(D0, z * se), 'interval, %s z' % k)
            o['r' + k] = _it('ci', 'wrong', ci(-D0, z * se), 'order reversed, %s z' % k, True)
            o['c1' + k] = _it('ci', 'wrong', ci(p1, z * se), 'centered at p-hat 1, %s z' % k, True)
        for k, z in (('table', ot), ('tech', oe)): o['o' + k] = _it('ci', 'wrong', ci(D0, z * se), 'alpha not halved, %s z' % k, True)
    return o

def check_version(q, row, spec):
    s = _norm(_s(q, row))
    if spec['topic'] in ('ch94_rd1', 'ch94_rd2'):
        i = _in(q, row, spec)
        bad = [] if min(i[2][0], i[2][1] - i[2][0], i[3][0], i[3][1] - i[3][0]) >= 10 else [('ERROR', 'condition', 'stem', 'fewer than 10 successes or failures.')]
        if i[4] is None: bad.append(('ERROR', 'no-level', 'stem', 'level not read.'))
        return bad
    if spec['topic'] == 'ch94_zero':
        lo, hi = _pair(s); w = 'larger' if hi > -lo else 'smaller'
        return [] if lo < 0 < hi and re.search(r'conclude that p ?1 is %s than' % w, s) else [('ERROR', 'stem', 'stem', 'the interval and the question disagree.')]
    m = re.search(r'samples, (\d+) for .*? and (\d+) for .*? doubled, to (\d+) and (\d+)', s)
    return [] if m and int(m[3]) == 2 * int(m[1]) and int(m[4]) == 2 * int(m[2]) else [('ERROR', 'stem', 'stem', 'the sizes are not doubled.')]

def _ivs(q, row, spec):
    i = _in(q, row, spec); p1, p2, v1, v2, se, zt, ze, ot, oe = _calc(i)
    return i, p1 - p2, {(r(d(p1 - p2 - z * se), 3), r(d(p1 - p2 + z * se), 3)) for z in (zt, ze)}

def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES: return None
    ch = [(_norm(a), k) for a, k in _choices(q, row, unit)]
    s, pt = _norm(_s(q, row)), _norm(_part_text(q, row, unit)).replace('{,}', ',')
    if t == 'ch94_zero':
        lo, hi = _pair(s); w = ('larger', 'positive') if hi > -lo else ('smaller', 'negative'); c = (lo + hi) / 2
        def cen(m): return None if Decimal(m[1].replace(' ', '')) != c or m[2] != w[1] else F   # a wrong centre is unreadable
        return _judge(ch, _rules([(r'^No\. The interval contains 0, so p ?1 could be smaller than, equal to, or larger', lo < 0 < hi), (r'must be equal', F),
              (r'^Yes\. Most of the interval is %s, so p ?1 is %s' % (w[1], w[0]), F), (r'^Yes\. The center of the interval, (-? ?[\d.]+), is (\w+)', cen)]), 'interval (%s, %s)' % (lo, hi))
    if t == 'ch94_double':
        return _judge(ch, _rules([(r'^It is divided by .*about 29 ?% smaller, because the sample sizes are under a square root', True), (r'about 50 ?% smaller', F), (r'^It is multiplied', F), (r'^It does not change', F)]), 'E/sqrt 2')
    i, D0, ivs = _ivs(q, row, spec)
    if len(ivs) != 1: return [('ERROR', 'routes-differ', 'the table and technology intervals differ: %s' % ivs)]
    lo, hi = next(iter(ivs)); a, b = i[0], i[1]
    if t == 'ch94_rd1' and pt.startswith('Which statement gives'):
        def key(x):
            if _pair(x) != (lo, hi) or 'probability' in x or ('We are %d' % round(i[4] * 100)) not in x: return F
            if lo > 0:
                m = re.search(r'between ([\d.]+) and ([\d.]+) more people per 100 would quit with (.+?) than with (.+?)\.', x)
                return bool(m) and (Decimal(m[1]), Decimal(m[2]), m[3], m[4]) == (lo * 100, hi * 100, a, b)
            m = re.search(r'between ([\d.]+) fewer and ([\d.]+) more people per 100 would quit with (.+?) than with (.+?)\.', x)
            return (Decimal(m[1]), Decimal(m[2]), m[3], m[4]) == (-lo * 100, hi * 100, a, b) if m else None
        return _judge(ch, key, 'interval (%s, %s), %s - %s' % (lo, hi, a, b))
    if t == 'ch94_rd1':
        m = re.search(r'a difference of at least (0\.\d+)|a difference greater than (0)', pt); c = Decimal(m[1] or m[2]); N = r'\D{0,3}%s\b' % re.escape(str(c))
        return _judge(ch, _rules([(r'^Yes\. The whole interval is above ' + N, lo > c), (r'^No\. The interval contains ' + N, lo < c < hi), (r'^No\. The whole interval is below ' + N, hi < c),
              (r'^Yes\. The sample difference', F), (r'^Yes\. Every value in the interval is above 0', F), (r'^Yes\. The interval contains', F)]), '(%s, %s) against %s' % (lo, hi, c))
    if 'should the store conclude' in pt:
        return _judge(ch, _rules([(r'^No\. The interval contains 0, so a difference of 0 is also plausible', lo < 0 < hi), (r'^Yes\. There is a \d+ ?% probability', F), (r'^Yes\. The whole interval is above 0', lo > 0), (r'population proportions are equal', F), (r'^Yes\. In the samples', F)]), '(%s, %s)' % (lo, hi))
    m = re.search(r'the ([\d,]+) customers who received .+?, ([\d,]+) visited the website\. Of the ([\d,]+) customers who received .+?, ([\d,]+) visited.*?([\d.]+\d)', pt)
    g = [int(m[k].replace(',', '')) for k in range(1, 5)]; pop = r(d(g[1] / g[0] - g[3] / g[2]), 3); z = lo < 0 < hi; has = lo < pop < hi
    if ('%s' % pop) not in pt: return [('ERROR', 'pop-diff', 'the stated population difference is not %s' % pop)]
    return _judge(ch, _rules([(r'A higher level of confidence would have shown', F), (r'^It contains [\d.]+ but not 0\. The interval would not contain', F), (r'^It contains [\d.]+ and 0\. There is a difference, but this interval does not show it', has and z), (r'^It contains [\d.]+ but not 0\. There is a difference, and this interval shows it', has and not z), (r'so every interval', F), (r'^It does not contain', not has)]), 'pop %s, (%s, %s)' % (pop, lo, hi))
