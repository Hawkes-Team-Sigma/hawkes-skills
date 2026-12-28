"""BEG 4e 9.5 calculators (ratio of two population variances) for RD1, RD2, TB30, TB32 (2026-12-28).
Book method: df = n - 1 for each sample; interval (s1^2/s2^2)/F(alpha/2) to (s1^2/s2^2)/F(1 - alpha/2), areas to the
right. Every value is read from the rendered stem.
  ch95_rd1 (raw data, larger variance is Population 1)   ch95_rd2 (raw data, men / women, unequal sizes)
  ch95_contains1   ch95_sd_ratio"""
import re
from decimal import Decimal
from scipy import stats
from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, r
from .beg4_ch9_1 import _s, _part_text
from .beg4_ch9_3 import _norm, _pair
TOPIC_NAMES = ('ch95_rd1', 'ch95_rd2', 'ch95_contains1', 'ch95_sd_ratio')
FAMILY = {'ratio': 'point estimate', 'crit': 'critical values', 'ci': 'interval', 'var': 'sample variances', 'recip': 'reciprocal interval', 'sd': 'interval for the ratio of standard deviations'}
F = False
d = lambda x: Decimal(repr(float(x)))
fq = lambda area, a, b: float(stats.f.isf(area, a, b))
POP = {'shoulder widths': '1.3758', 'heights': '1.2046'}   # as stated in the question; not recomputed here


def _data(q, row, spec):
    """(first column, second column) as shown in the table of the stem."""
    st = q.d.get('questionStatement') or ''
    A, B = [], []
    body = re.search(r'<tbody>(.*?)</tbody>', st, re.S)[1]
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', body, re.S):
        c = [_norm(re.sub(r'<[^>]+>', ' ', q.render(x, row))) for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        for k, t in ((c[0], A), (c[1], B)):
            m = re.search(r'\d+(?:\.\d+)?', k)
            if m: t.append(Decimal(m[0]))
    return A, B


def _var(v):
    m = sum(v) / len(v)
    return sum((x - m) ** 2 for x in v) / (len(v) - 1)


def _cl(q, row):
    for st in q.steps:
        m = re.search(r'(\d+)\s*% confidence interval', _norm(_part_text(q, row, st)))
        if m: return int(m[1])


def _in(q, row, spec):
    A, B = _data(q, row, spec); va, vb = _var(A), _var(B); s = _norm(_s(q, row))
    if spec['topic'] == 'ch95_rd1':
        m = re.search(r'gears from Batch (\d+) and 10 gears from Batch (\d+)', s); a, b = m[1], m[2]
        if va < vb: A, B, va, vb, a, b = B, A, vb, va, b, a
    else: a, b = 'men', 'women'
    return len(A), len(B), va, vb, a, b, _cl(q, row)


def family_of_text(question, prefix):
    x = _norm(question)
    if 'point estimate for the ratio' in x and x.startswith('Find the point'): return 'ratio'
    if x.startswith('Find the critical values'): return 'crit'
    if x.startswith('Construct the'): return 'ci'
    if x.startswith('Find the sample variance'): return 'var'
    if x.startswith('Use this interval to find'): return 'recip'
    if x.startswith('Use the interval for'): return 'sd'


def _it(fam, kind, val, lab, fb=False):
    val = tuple(d(x) for x in val) if isinstance(val, tuple) else d(val)
    return {'family': fam, 'kind': kind, 'value': val, 'label': lab, 'tags': set(), 'feedback_expected': fb}


def _routes(n1, n2, cl):
    al = (100 - cl) / 100
    def c(area, x, y): return fq(area, x, y)
    te = lambda x, y, a: (c(a, x, y), c(1 - a, x, y))
    tb = lambda x, y, a: tuple(float(r(d(z), 4)) for z in te(x, y, a))
    return al, te, tb


def _given(q, row):
    m = re.search(r'(\d+\.\d+)\s*<.*?<\s*(\d+\.\d+)', _norm(_s(q, row)))
    return float(m[1]), float(m[2])


def quantities(q, row, spec):
    t = spec['topic']; o = {}
    if t == 'ch95_sd_ratio':
        lo, hi = _given(q, row); s = lambda x: x ** .5
        o['rec'] = _it('recip', 'right', (1 / hi, 1 / lo), 'reciprocals')
        for k, v, l in (('ord', (1 / lo, 1 / hi), 'order not reversed'), ('same', (lo, hi), 'given interval'), ('rsd', (s(1 / hi), s(1 / lo)), 'square roots of the reciprocals')):
            o[k] = _it('recip', 'wrong', v, l, True)
        o['sd'] = _it('sd', 'right', (s(lo), s(hi)), 'square roots')
        for k, v, l in (('var', (lo, hi), 'variances'), ('half', (lo / 2, hi / 2), 'halved'), ('sq', (lo ** 2, hi ** 2), 'squared'), ('inv', (s(1 / hi), s(1 / lo)), 'reciprocal ratio')):
            o['s' + k] = _it('sd', 'wrong', v, l, True)
        return o
    if t not in ('ch95_rd1', 'ch95_rd2'): return {}
    n1, n2, v1, v2, _, _, cl = _in(q, row, spec); v1, v2 = float(v1), float(v2); R = v1 / v2
    al, te, tb = _routes(n1, n2, cl)
    ci = lambda R, c: (R / c[0], R / c[1])
    if t == 'ch95_rd1':
        o['R'] = _it('ratio', 'right', R, 's1^2/s2^2')
        for k, v, l in (('inv', 1 / R, 'smaller over larger'), ('sd', R ** .5, 'ratio of sds'), ('sq', R * R, 'squared again')): o[k] = _it('ratio', 'wrong', v, l, True)
        o['c'] = _it('crit', 'right', te(n1 - 1, n2 - 1, al / 2), 'critical values')
        c = te(n1 - 1, n2 - 1, al / 2)
        for k, v, l in (('sw', c[::-1], 'swapped'), ('al', te(n1 - 1, n2 - 1, al), 'alpha not halved'), ('n', te(n1, n2, al / 2), 'n for df')): o['c' + k] = _it('crit', 'wrong', v, l, True)
        o['cirg'] = _it('ci', 'right', ci(R, tuple(float('%.5g' % x) for x in c)), "interval, Rguroo's five-digit critical values from Part 2")
    else:
        o['v'] = _it('var', 'right', (v1, v2), 'sample variances')
        for k, v, l in (('pop', (v1 * (n1 - 1) / n1, v2 * (n2 - 1) / n2), 'divided by n'), ('sd', (v1 ** .5, v2 ** .5), 'sds'), ('sw', (v2, v1), 'swapped')): o['v' + k] = _it('var', 'wrong', v, l, True)
    for nm, f in (('table', tb), ('tech', te)):
        c = f(n1 - 1, n2 - 1, al / 2); x = ci(R, c); fb = nm == 'table'   # technology copies are named in the general explanation (two-route-twins)
        o['ci' + nm] = _it('ci', 'right', x, 'interval, %s F' % nm)
        w = {'sd ratio': ci(R ** .5, c)}
        if t == 'ch95_rd1': w.update({'endpoints swapped': x[::-1], 'square roots': (x[0] ** .5, x[1] ** .5), 'reversed ratio': ci(1 / R, c)})
        else: w.update({'df reversed': ci(R, f(n2 - 1, n1 - 1, al / 2)), 'alpha not halved': ci(R, f(n1 - 1, n2 - 1, al)), 'n for df': ci(R, f(n1, n2, al / 2))})
        for k, v in w.items(): o['%s %s' % (k, nm)] = _it('ci', 'wrong', v, '%s, %s F' % (k, nm), fb)
    return o


def check_version(q, row, spec):
    t = spec['topic']; s = _norm(_s(q, row))
    if t in ('ch95_rd1', 'ch95_rd2'):
        i = _in(q, row, spec); bad = []
        want = (10, 10) if t == 'ch95_rd1' else (20, 16)
        if (i[0], i[1]) != want: bad.append(('ERROR', 'sizes', 'stem', 'the table does not hold the stated sample sizes.', str(i[:2])))
        if i[2] <= i[3]: bad.append(('ERROR', 'order', 'stem', 'the first sample variance is not the larger one.'))
        if not i[6]: bad.append(('ERROR', 'no-level', 'stem', 'level not read.'))
        if 'approximately normally distributed' not in s: bad.append(('ERROR', 'condition', 'stem', 'normal populations not stated.'))
        return bad
    if t == 'ch95_sd_ratio':
        lo, hi = _given(q, row); return [] if 0 < lo < hi else [('ERROR', 'order', 'stem', 'endpoints out of order.')]
    lo, hi = _pair(_norm(_part_text(q, row, q.steps[0]))); return [] if 0 < lo < 1 < hi else [('ERROR', 'interval', 'stem', 'the interval does not contain 1.')]


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES: return None
    ch = [(_norm(a), k) for a, k in _choices(q, row, unit)]; pt = _norm(_part_text(q, row, unit))
    if t == 'ch95_contains1':
        lo, hi = _pair(pt); one = lo < 1 < hi
        first = re.search(r', ([^,]+?) \(Population 1\)', pt)[1].strip()
        def most(m): return None if (m[1] != first or not hi - 1 > 1 - lo) else F     # an untrue premise is unreadable
        def ends(m): return None if (Decimal(m[1]), Decimal(m[2])) != (lo, hi) else F
        return _judge(ch, _rules([(r'^The data do not provide evidence that the population variances are unequal, and do not prove that they are equal', one), (r'^The data provide evidence that the population variances are equal\. ', F),
              (r'^The data provide evidence that the population variance is greater for (.+?)\. Most of the interval is greater than 1', most), (r'^The data provide evidence that the population variances are unequal\. The endpoints, ([\d.]+) and ([\d.]+), are different', ends)]), '(%s, %s)' % (lo, hi))
    if t == 'ch95_sd_ratio':
        lo, hi = _given(q, row); a, b = r(d(lo ** .5), 4), r(d(hi ** .5), 4); cl = re.search(r'The (\d+) ?% confidence', _norm(_s(q, row)))[1]
        def key(m): return (m[1] == cl and m[2] == m[6] == 'standard deviation' and m[3].endswith(' A') and m[7].endswith(' B') and (Decimal(m[4]), Decimal(m[5])) == (a, b))
        return _judge(ch, _rules([(r'^We are (\d+) ?% confident that the population (standard deviation|variance) for (.+?) is between ([\d.]+) and ([\d.]+) times the population (standard deviation|variance) for (.+?)\.$', key), (r' greater than the population', F)]), '(%s, %s)' % (a, b))
    n1, n2, v1, v2, a, b, cl = _in(q, row, spec); al, te, tb = _routes(n1, n2, cl); R = float(v1 / v2)
    ivs = {(r(d(R / c[0]), 4), r(d(R / c[1]), 4)) for c in (f(n1 - 1, n2 - 1, al / 2) for f in (te, tb))}
    ver = {(lo > 1, lo < 1 < hi) for lo, hi in ivs}
    if len(ver) != 1: return [('ERROR', 'routes-differ', 'table and technology give different conclusions: %s' % ivs)]
    up, one = ver.pop(); lo, hi = sorted(ivs)[0]; what = '%s, larger %s' % (sorted(ivs), a)
    if t == 'ch95_rd1': W = r'^The data provide evidence that the population variance is greater for Batch (\d+), because '
    else: W = r'^The data provide evidence that .+? vary more among (men|women), because '
    if 'when it is compared with the ratio of the population variances' in pt:
        p = Decimal(re.search(r'≈\s*([\d.]+\d)', pt)[1]); kind = 'heights' if 'heights' in pt else 'shoulder widths'
        if str(p) != POP[kind] or not all(x < p < y for x, y in ivs): return [('ERROR', 'pop-ratio', 'population ratio %s not as expected or outside %s' % (p, ivs))]
        N = r'%s ' % re.escape(str(p))
        return _judge(ch, _rules([(r'A higher level of confidence would have shown', F), (r'would not contain 1 at any higher level', F), (r'^It contains ' + N + r'and 1, so it does not show that the population variances differ, although they do', one),
              (r'^It contains ' + N + r'but not 1, so it correctly shows that the population variances differ', up), (r'so every interval', F), (r'^It does not contain', F)]), 'pop %s, %s' % (p, what))
    return _judge(ch, _rules([(W + r'both endpoints are greater than 1', lambda m: up and m[1] == a), (W + r'(?:its|the) sample variance is greater', F),
          (r'^The data do not provide evidence that the population variances are unequal, because the interval contains 1', one), (r'because both endpoints are greater than 0', F), (r'^The data provide evidence that the population variances are equal, because 1 is inside', F)]), what)
