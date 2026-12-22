"""BEG 4e 9.3 calculators (mean of paired differences) for the seven questions built 2026-12-22, proposed by the
grading reviewer of the 9.3 walk (the gate printed 'answer screens not checked by a calculator').

Book method (BEG4 9.3): d = one value minus its pair in the order the stem states; E = t(alpha/2, n - 1) s_d / sqrt(n);
interval d-bar -/+ E. Conditions: n >= 30 pairs or paired differences approximately normal. An interval that contains 0
is no convincing evidence of a difference and does not prove equality. Every value is read from the rendered stem.

  ch93_raw          {"order": "second-first" | "first-second"}   TB10, RD1 / TB17
  ch93_prices       {}                                           RD2
  ch93_interpret0   {}                                           TB22
  ch93_reverse      {}                                           TB23
  ch93_conditions   {}                                           TB24
"""
import re
from decimal import Decimal

from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, _q, r, sqrt, t_tab, t_tech, z_tab, z_tech, D
from .beg4_ch9_1 import _s, _part_text
from .beg4_threads import stem_tables

TOPIC_NAMES = ('ch93_raw', 'ch93_prices', 'ch93_interpret0', 'ch93_reverse', 'ch93_conditions')
FAMILY = {'me': 'margin of error', 'df': 'degrees of freedom'}
F = False


def _norm(s):
    s = s.replace('█', ' ').replace('−', '-').replace('\u2062', '').replace('’', "'").replace('\xa0', ' ')
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\(\s+', '(', s); s = re.sub(r'\s+([),.%])', r'\1', s); s = re.sub(r'-\s+(?=[$\d])', '-', s)
    return re.sub(r'\$\s+', '$', s).strip()


def _nums(s):
    return [Decimal(m.group(1) + m.group(2)) for m in re.finditer(r'(-?)\$?(\d+(?:\.\d+)?)', s)]


def _pair(s):
    m = re.search(r'\((-?)\$?(\d+(?:\.\d+)?),\s*(-?)\$?(\d+(?:\.\d+)?)\)', s)
    return (Decimal(m[1] + m[2]), Decimal(m[3] + m[4])) if m else None


def _cl(q, row):
    for st in q.steps:
        m = re.search(r'(\d+)\s*% confidence interval', _norm(_part_text(q, row, st)))
        if m:
            return float(m[1]) / 100


def _summary(q, row, spec):
    """n, d-bar, s_d, df row used by the table."""
    if spec['topic'] == 'ch93_prices':
        rows = stem_tables(q, row)
        cells = rows[0][1][0] if rows else []
        s = _norm(_s(q, row))
        m = re.search(r'(-?)\$(\d+\.\d+) \|? ?\$(\d+\.\d+)', s)
        n = re.search(r'For (\d+) courses', s)
        return (int(n[1]), Decimal(m[1] + m[2]), Decimal(m[3])) if m and n else None
    tabs = stem_tables(q, row)
    if not tabs:
        return None
    d = [(b - a) if spec['order'] == 'second-first' else (a - b) for a, b in tabs[0][1]]
    n = Decimal(len(d)); m = sum(d) / n
    return int(n), m, sqrt(sum((x - m) ** 2 for x in d) / (n - 1))


def family_of_text(question, prefix):
    if 'margin of error' in question:
        return 'me'
    return 'df' if 'degrees of freedom' in question else None


def _w(name, v, lab):
    k, it = _q(name, 'me', 'wrong', v, lab)
    it['feedback_expected'] = True
    return k, it


def quantities(q, row, spec):
    t = spec['topic']
    if t == 'ch93_conditions':
        n = int(re.search(r'(\d+) pairs of values', _norm(_part_text(q, row, q.steps[1])))[1])
        out = dict([_q('df', 'df', 'right', n - 1, 'pairs - 1')])
        for nm, v, lab in (('n', n, 'n'), ('2n1', 2 * n - 1, '2n - 1'), ('2n2', 2 * n - 2, '2n - 2')):
            k, it = _q(nm, 'df', 'wrong', v, lab); it['feedback_expected'] = True; out[k] = it
        return out
    if t not in ('ch93_raw', 'ch93_prices'):
        return {}
    v = _summary(q, row, spec)
    if not v:
        return {}
    n, m, s = v; cl = _cl(q, row); a = 1 - cl; se = s / sqrt(n)
    tt, tb = t_tech(n - 1, a / 2), t_tab(n - 1, a / 2)
    return dict([_q('tech', 'me', 'right', tt * se, 'E, technology t'), _q('tab', 'me', 'right', tb * se, 'E, table t'),
                 _q('s6', 'me', 'right', tb * r(s, 6) / sqrt(n), 'E, six-place s_d', ('precision',)),
                 _w('noT', se, 'no critical value'), _w('z', z_tech(cl) * se, 'z, technology'), _w('ztab', z_tab(cl) * se, 'z, table'),
                 _w('one', t_tech(n - 1, a) * se, 'alpha not halved, technology'), _w('one_tab', t_tab(n - 1, a) * se, 'alpha not halved, table'),
                 _w('nosqrt', tt * s, 'no square root of n, technology'), _w('nosqrt_tab', tb * s, 'no square root of n, table')])


def check_version(q, row, spec):
    if spec['topic'] in ('ch93_raw', 'ch93_prices') and (not _summary(q, row, spec) or not _cl(q, row)):
        return [('ERROR', 'no-data', 'stem', 'the calculator could not read the data or the level.')]
    return []


def _ci(q, row, spec, dp):
    n, m, s = _summary(q, row, spec); a = 1 - _cl(q, row); se = s / sqrt(n)
    return {(r(m - c * se, dp), r(m + c * se, dp)) for c in (t_tech(n - 1, a / 2), t_tab(n - 1, a / 2))}


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES:
        return None
    ch = [(_norm(a), k) for a, k in _choices(q, row, unit)]
    s, pt = _norm(_s(q, row)), _norm(_part_text(q, row, unit))
    if t == 'ch93_raw':
        dp = 2 if 'hour' in s else 1
        cis = _ci(q, row, spec, dp)
        if len(cis) != 1:
            return [('ERROR', 'routes-differ', 'the table and technology intervals differ.')]
        lo, hi = next(iter(cis))
        if pt.startswith('Which of the following is'):
            return _judge(ch, lambda x: _pair(x) == (lo, hi), 'interval (%s, %s)' % (lo, hi))
        way = 1 if lo > 0 else -1 if hi < 0 else 0
        cl = str(int(round(_cl(q, row) * 100)))
        if 'App' in s:
            a, b = sorted((abs(lo), abs(hi)))
            def fast(m):
                return way != 0 and m[1] == ('B' if way > 0 else 'A') and (Decimal(m[2]), Decimal(m[3])) == (a, b)
            rules = [(r'^App ([AB]) is faster on average, by about (\d+\.\d+) to (\d+\.\d+) minutes', fast),
                     (r'^App [AB] is faster on average, because the sample mean', F),
                     (r'^The data do not provide convincing evidence', way == 0),
                     (r'^Every employee', F), (r'^The two apps have equal', F), (r'^There is a', F)]
        elif 'pretest' in s:
            rules = [(r'^The interval is entirely above 0, .*cannot conclude that the teaching method caused', way > 0),
                     (r'^The interval is entirely above 0, .*can conclude', F), (r'^The scores of 95', F),
                     (r'^The interval contains 0, so the data do not provide .*cannot conclude', way == 0),
                     (r'^The interval contains 0, so the mean score did not change', F)]
        else:
            def conf(m):
                x = re.search(r'between (-?\d+\.\d+) and (-?\d+\.\d+)', m.string)
                ok = m[1] == cl and (Decimal(x[1]), Decimal(x[2])) == (lo, hi)
                if 'do not provide convincing evidence' in m.string:
                    return ok and way == 0
                return ok and way > 0 and 'evidence that people sleep longer on weekends than on weekdays, on average' in m.string
            rules = [(r'^We can be (\d+)% confident that the mean of the paired differences for all people', conf),
                     (r'^For \d+% of all people', F), (r'^There is an? \d+% probability', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s)' % (lo, hi))
    if t == 'ch93_prices':
        if 'conditions' in pt:
            n = _summary(q, row, spec)[0]
            return _judge(ch, _rules([(r'^Yes\. The number of pairs is at least 30', n >= 30), (r'^No\.', F), (r'^Yes\. The two samples', F)]), 'n = %d' % n)
        ways = {1 if lo > 0 else -1 if hi < 0 else 0 for lo, hi in _ci(q, row, spec, 2)}
        if len(ways) != 1:
            return [('ERROR', 'routes-differ', 'the routes disagree about 0.')]
        way = ways.pop(); amz_first = bool(re.search(r'let d ?= ?Amazon ?- ?bookstore', s)); store_more = way * (-1 if amz_first else 1)
        rules = [(r'^Every value in the interval is (positive|negative), so the data are evidence that new textbooks (at the campus bookstore cost more on average than those on Amazon|on Amazon cost less on average than those at the campus bookstore)',
                  lambda m: store_more > 0 and (m[1] == 'positive') == (way > 0)),
                 (r'^Every value in the interval is \w+, so every', F),
                 (r'^The interval contains 0, so the data do not provide', way == 0), (r'^The interval contains 0, so the mean', F),
                 (r'^There is an? \d+% probability', F)]
        return _judge(ch, _rules(rules), 'way %d' % way)
    if t == 'ch93_interpret0':
        lo, hi = _pair(s)
        if pt.startswith('Which statement'):
            def key(m):
                x = _nums(m[1])
                return x == [abs(lo), hi]
            return _judge(ch, _rules([(r'^We can be 95% confident that the mean .* is between (.*greater) than the mean', key),
                                      (r'^For 95% of all', F), (r'^There is a 95% probability', F)]), 'interval (%s, %s)' % (lo, hi))
        return _judge(ch, _rules([(r'^No\. The interval contains 0, so the data are consistent', lo < 0 < hi), (r'^Yes\.', F), (r'^No\. Most of', F)]), 'contains 0')
    if t == 'ch93_reverse':
        lo, hi = _pair(s)
        if pt.startswith('What is'):
            return _judge(ch, lambda x: _pair(x) == (-hi, -lo), 'reversed (%s, %s)' % (-hi, -lo))
        a, b = sorted((abs(lo), abs(hi)))
        def key(m):
            return (Decimal(m[1]), Decimal(m[2])) == (a, b) and (m[3] == 'greater') == (lo > 0) and ' after' in m.string.split('between')[0]
        return _judge(ch, _rules([(r'^Both intervals show the same result: .* is between (\d+(?:\.\d+)?) and (\d+(?:\.\d+)?) .*?(greater|less) than the mean before', key),
                                  (r'^The two intervals show different', F), (r'^Only the interval', F)]), 'interval (%s, %s)' % (lo, hi))
    if t == 'ch93_conditions':
        if 'degrees of freedom' in pt:
            return None
        n = int(re.search(r'the (\d+) paired differences', s)[1])
        d = s[s.index('paired differences is'):]
        ok = n >= 30 or 'approximately bell-shaped with no outliers' in d
        return _judge(ch, _rules([(r'^Yes\. The histogram of the paired differences is approximately bell-shaped', ok),
                                  (r'^No\. There are fewer than 30 pairs, and the paired differences do not appear', not ok),
                                  (r'^No\.', F), (r'^Yes\.', F)]), 'n = %d, ok %s' % (n, ok))
