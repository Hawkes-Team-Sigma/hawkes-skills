"""BEG 4e 9.1 calculators (two population means, sigma known) for the nine 9.1 questions built in
December 2026: TB5, TB18, TB19, TB20, CQ2, CQ3, CQ4, RD1 and RD2 (CQ1, Elite's, uses
ch9_mean_diff_interpret in beg4_ch9.py).

Book method (BEG 4e 9.1, as in BEG3 9.1):
  * point estimate for mu1 - mu2 is x-bar1 - x-bar2, each mean the sum of its sample over n;
  * interval (x-bar1 - x-bar2) +/- z_(alpha/2) sqrt(sigma1^2/n1 + sigma2^2/n2), z from the table
    (1.645, 1.96, 2.576) or from technology; the samples are simple random samples, independent, the
    population standard deviations are known, and each population is normal or each n >= 30;
  * an interval entirely above 0: the first population mean is greater; entirely below 0: the second
    is greater; containing 0: no evidence of a difference (and no proof of equality); the confidence
    level is not a probability for one interval and the interval is about means, not individuals;
  * practical importance: every plausible value at least the threshold -> important; every value
    below it -> not important; values on both sides -> the interval cannot settle it;
  * width: proportional to z_(alpha/2) and, with n multiplied by k, to 1/sqrt(k).

Every value is read from what the student sees (the rendered stem and part), never from a key column.

Topics
  ch91_point_estimate      TB5   free response: x-bar1, x-bar2 (six places) and x-bar1 - x-bar2 from
                                 the two stem-and-leaf displays
  ch91_dependent           TB18  why the two-sample z-interval does not apply; what decides independence
  ch91_practical           TB19  statistical significance vs practical importance
  ch91_width               TB20  effect of the confidence level and of the sample sizes on the width
  ch91_side_interpret      CQ2, CQ3  interpret an interval entirely above or below 0
  ch91_requirement         CQ4   which requirement is not met (read from the scenario's words)
  ch91_naep                RD1   margin of error (free response), interval, decision (NAEP version, retired)
  ch91_gre                 RD1   the same on the GRE rebuild (2026-12-05): computer science vs psychology,
                                 sigma1 = 7 and sigma2 = 8 from ETS, interval entirely above 0
  ch91_sat                 RD2   requirements, interval, decision (interval contains 0)
"""
import re
from decimal import Decimal

from .gate_common import D, render_safe
from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, stem, r, z_tab, z_tech, sqrt, _q
from .beg4_ch9 import NUM, _num

TOPIC_NAMES = ('ch91_point_estimate', 'ch91_dependent', 'ch91_practical', 'ch91_width',
               'ch91_side_interpret', 'ch91_requirement', 'ch91_naep', 'ch91_sat', 'ch91_gre')
FAMILY = {'xbar1': 'first sample mean', 'xbar2': 'second sample mean', 'pe': 'point estimate',
          'me': 'margin of error'}
F = False


def _s(q, row):
    return stem(q, row).replace('⁡', ' ').replace('⁢', ' ').replace('\xa0', ' ').replace('’', "'")


def _part_text(q, row, unit):
    t = render_safe(q, (unit.get('questionStatement') or ''), row)
    return re.sub(r'\s+', ' ', t).replace('\xa0', ' ')


def _eq(a, b):
    return a is not None and b is not None and Decimal(a) == Decimal(b)


def _iv(text):
    m = re.search(r'\(\s*(%s)\s*,\s*(%s)\s*\)' % (NUM, NUM), text)
    return (_num(m.group(1)), _num(m.group(2))) if m else None


def _level(text, pat=r'(\d+)\s*%\s*confidence'):
    m = re.search(pat, text)
    return Decimal(m.group(1)) / 100 if m else None


def family_of_text(question, prefix):
    t = (question or '') + ' ' + (prefix or '')
    if re.search(r'margin of error', t, re.I):
        return 'me'
    return None


# --------------------------------------------------------------------------- TB5: stem-and-leaf data
def displays(q, row):
    """The two stem-and-leaf displays in the stem: [[values], [values]], read with each display's key."""
    s = _s(q, row)
    out = []
    for m in re.finditer(r'Key: (\d+) \| (\d+) = (\d+(?:\.\d+)?) Stem \| Leaves \|(.*?)(?=Key: |Find |$)', s):
        a, b, c = D(m.group(1)), D(m.group(2)), D(m.group(3))
        unit = (c - a) / b if b else Decimal(1).scaleb(c.as_tuple().exponent)
        cells = [x.strip() for x in m.group(4).split('|')]
        vals = []
        for st, lv in zip(cells[0::2], cells[1::2]):
            if not re.fullmatch(r'\d+', st or '') or not re.fullmatch(r'[\d ]+', lv or ''):
                break
            vals += [D(st) + D(x) * unit for x in lv.split()]
        out.append(vals)
    return out


def _pe_quantities(q, row):
    d = displays(q, row)
    if len(d) != 2 or not all(d):
        return {}
    m1 = sum(d[0]) / len(d[0])
    m2 = sum(d[1]) / len(d[1])
    pe = m1 - m2
    Q = dict([_q('xbar1', 'xbar1', 'right', m1, 'x-bar1 = sum / n1'),
              _q('xbar2', 'xbar2', 'right', m2, 'x-bar2 = sum / n2'),
              _q('pe', 'pe', 'right', pe, 'x-bar1 - x-bar2'),
              _q('pe_six', 'pe', 'right', r(m1, 6) - r(m2, 6), 'difference of the six-place means'),
              _q('pe_rev', 'pe', 'wrong', -pe, 'x-bar2 - x-bar1 (order reversed)'),
              _q('pe_x10', 'pe', 'wrong', pe * 10, 'leaves read as whole units (times 10)')])
    rd1 = r(m1, 1) - r(m2, 1)
    if r(rd1, 2) != r(pe, 2):
        Q.update([_q('pe_rd1', 'pe', 'wrong', rd1, 'means rounded to one place before subtracting')])
    else:
        Q.update([_q('pe_rd0', 'pe', 'wrong', r(m1, 0) - r(m2, 0), 'means rounded to whole numbers before subtracting')])
    return Q


# --------------------------------------------------------------------------- RD1 / RD2: tables
def naep(q, row):
    s = _s(q, row)
    m = re.search(r'Standard deviation \| (\d{4}) \| ([\d{},]+) \| (\d+) \| (\d+) \| (\d{4}) \| ([\d{},]+) \| (\d+) \| (\d+) \|', s)
    cl = _level(s, r'uses a (\d+)\s*% confidence level')
    if not m or cl is None:
        return None
    n1, x1, s1, n2, x2, s2 = (D(m.group(i)) for i in (2, 3, 4, 6, 7, 8))
    return dict(n1=n1, x1=x1, s1=s1, n2=n2, x2=x2, s2=s2, cl=cl, y1=m.group(1), y2=m.group(5))


def gre(q, row):
    s = _s(q, row)
    m = re.search(r'Sample mean \| Computer science \| (\d+) \| (\d+(?:\.\d+)?) \| Psychology \| (\d+) \| (\d+(?:\.\d+)?) \|', s)
    sd = re.search(r'standard deviation of (\d+) for (?:test takers|those) who intend to (?:major in|do graduate work in) computer science and (\d+) for those', s)
    cl = _level(s, r'uses a (\d+)\s*% confidence level')
    if not (m and sd) or cl is None:
        return None
    return dict(n1=D(m.group(1)), x1=D(m.group(2)), n2=D(m.group(3)), x2=D(m.group(4)), s1=D(sd.group(1)),
                s2=D(sd.group(2)), cl=cl)


def _read(t, q, row):
    return {'ch91_naep': naep, 'ch91_sat': sat, 'ch91_gre': gre}[t](q, row)


def sat(q, row):
    s = _s(q, row)
    m = re.search(r'Sample mean \| (.+?) \| (\d+) \| (\d+) \| (.+?) \| (\d+) \| (\d+) \|', s)
    sd = re.search(r'standard deviation of (\d+)\. Use this standard deviation as the population standard deviation', s)
    if not (m and sd):
        return None
    return dict(g1=m.group(1), n1=D(m.group(2)), x1=D(m.group(3)), g2=m.group(4), n2=D(m.group(5)),
                x2=D(m.group(6)), s1=D(sd.group(1)), s2=D(sd.group(1)))


def _routes(v, cl):
    """{name: (kind, margin)} for the margin of error by each route and each misconception."""
    var = v['s1'] ** 2 / v['n1'] + v['s2'] ** 2 / v['n2']
    se = sqrt(var)
    one = Decimal(str(__import__('statistics').NormalDist().inv_cdf(float(cl))))
    return {'table': ('right', z_tab(float(cl)) * se), 'tech': ('right', z_tech(float(cl)) * se),
            'se': ('wrong', se), 'nosqrt': ('wrong', z_tab(float(cl)) * var), 'onetail': ('wrong', one * se),
            'addsd': ('wrong', z_tab(float(cl)) * (v['s1'] / sqrt(v['n1']) + v['s2'] / sqrt(v['n2']))),
            'onetail_tab': ('wrong', {Decimal('0.90'): D('1.28'), Decimal('0.95'): D('1.645'),
                                      Decimal('0.99'): D('2.33')}.get(cl, one) * se),
            'nosq': ('wrong', z_tab(float(cl)) * sqrt(v['s1'] / v['n1'] + v['s2'] / v['n2']))}


def _intervals(v, cl, places=2):
    # RD2 gives whole-number statistics, so its endpoints are whole numbers (book 9.1 rounding rule; 9.1
    # multi-reviewer walk item 29, 2026-12-05); RD1 keeps 2 places.
    d = v['x1'] - v['x2']
    R = _routes(v, cl)
    right = {(r(d - e, places), r(d + e, places)) for k, e in R.values() if k == 'right'}
    wrong = {(r(d - R[n][1], places), r(d + R[n][1], places)) for n in ('nosqrt', 'onetail', 'addsd', 'nosq', 'se')}
    wrong.add((r(-d - R['table'][1], places), r(-d + R['table'][1], places)))
    return right, wrong


def quantities(q, row, spec):
    t = spec['topic']
    if t == 'ch91_point_estimate':
        return _pe_quantities(q, row)
    if t in ('ch91_naep', 'ch91_gre'):
        v = _read(t, q, row)
        if not v:
            return {}
        R = _routes(v, v['cl'])
        label = {'table': 'z from the table', 'tech': 'z from technology', 'se': 'standard error only (no z)',
                 'nosqrt': 'no square root', 'onetail': 'one-tailed critical value (technology)',
                 'onetail_tab': 'one-tailed critical value (table)', 'addsd': 'standard errors added',
                 'nosq': 'standard deviations not squared'}
        return dict(_q('me_' + k, 'me', kind, e, label[k]) for k, (kind, e) in R.items())
    return {}


# --------------------------------------------------------------------------- per-version checks
DEPENDENT = r'same (?:students|patients|drivers|items|runners|employees|individuals)|pairs of twins|married couples|partner in each of|each of \S+ cars|splits a field|same \S+ again|once while each \S+ holds|once without'


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    s = _s(q, row)
    if t == 'ch91_point_estimate':
        d = displays(q, row)
        if len(d) != 2 or not all(d):
            out.append(('ERROR', 'no-data', 'stem', 'the calculator could not read the two stem-and-leaf displays.'))
    elif t == 'ch91_dependent':
        if not re.search(DEPENDENT, s):
            out.append(('ERROR', 'not-paired', 'stem', 'the scenario does not describe paired or matched samples.'))
    elif t in ('ch91_practical', 'ch91_side_interpret'):
        iv = _iv(s)
        if iv is None or iv[0] >= iv[1]:
            out.append(('ERROR', 'no-interval', 'stem', 'the calculator could not read an ordered interval.'))
        elif t == 'ch91_practical' and not iv[0] > 0:
            out.append(('ERROR', 'not-above-0', 'stem', 'the stem says the interval is above 0, but it is not.', str(iv)))
    elif t == 'ch91_requirement':
        if len(_failed(s)) != 1:
            out.append(('ERROR', 'requirements', 'stem', 'the scenario does not break exactly one requirement.', str(_failed(s))))
    elif t in ('ch91_naep', 'ch91_gre'):
        v = _read(t, q, row)
        if not v:
            out.append(('ERROR', 'no-table', 'stem', 'the calculator could not read the sample table, sigma or the level.'))
        else:
            right, _ = _intervals(v, v['cl'])
            if len(right) != 1:
                out.append(('ERROR', 'routes-differ', 'stem', 'the table and technology routes give different intervals.', str(right)))
            elif not next(iter(right))[0] > 0:
                out.append(('ERROR', 'not-above-0', 'stem', 'the interval is not entirely above 0.'))
    elif t == 'ch91_sat':
        v = sat(q, row)
        if not v:
            out.append(('ERROR', 'no-table', 'stem', 'the calculator could not read the sample table or sigma.'))
    return out


def _failed(s):
    """The requirements the scenario's own words break."""
    f = []
    if not re.search(r'simple random sample', s):
        f.append('random')
    if re.search(r'couples|same patients|pairs of|each car once|before and after', s):
        f.append('independent')
    if not re.search(r'give population standard deviations', s):
        f.append('sigma')
    ns = [int(x) for x in re.findall(r'sample has (\d+) values', s)]
    if not re.search(r'approximately normally distributed', s) and ns and min(ns) < 30:
        f.append('normal')
    return f


# --------------------------------------------------------------------------- multiple choice
def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES or unit.get('answerType') == 'freeResponse':
        return None
    ch = _choices(q, row, unit)
    s = _s(q, row)
    pt = _part_text(q, row, unit)

    if t == 'ch91_dependent':
        if 'Why does' in pt:
            rules = [(r'^The samples are dependent: ', bool(re.search(DEPENDENT, s))),
                     (r'samples are the same size|so they are independent and the method applies', F),
                     (r'samples are too small', F),
                     (r'^The population standard deviations (?:are not known, so|come from earlier studies)', F)]
        else:
            rules = [(r'^Each value in one sample is paired with a particular value', True),
                     (r'^The two sample means are close', F), (r'^Each sample has fewer than', F),
                     (r'^The two sample standard deviations are equal', F)]
        return _judge(ch, _rules(rules), 'dependent samples')

    if t == 'ch91_practical':
        lo, hi = _iv(s)
        if 'Does the fact' in pt:
            rules = [(r'^No\. The interval gives evidence that the population means differ, but it does not show whether', lo > 0),
                     (r'^Yes\. The interval does not contain 0', F), (r'probability', F),
                     (r'shows that the two population means are equal', F)]
            return _judge(ch, _rules(rules), 'interval (%s, %s)' % (lo, hi))
        m = re.search(r'difference of at least (%s)' % NUM, pt)
        th = _num(m.group(1)) if m else None
        if th is None:
            return [('ERROR', 'no-threshold', 'the calculator could not read the threshold.')]
        case = 'yes' if lo >= th else 'no' if hi < th else 'cannot'
        rules = [(r'^The difference is not of practical importance, because every plausible value', case == 'no'),
                 (r'^The difference is of practical importance, because every plausible value', case == 'yes'),
                 (r'^The interval cannot settle practical importance', case == 'cannot'),
                 (r'because the interval does not contain (?:0|zero)\.$', F),
                 (r'because the confidence level leaves a chance', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s), threshold %s' % (lo, hi, th))

    if t == 'ch91_width':
        c0 = _level(s, r'constructs? a (\d+)\s*% confidence interval')
        if 'What happens to the width' in pt and 'sample sizes are not changed' in pt:
            c1 = _level(pt, r'(?:raised|lowered) to (\d+)\s*%')
            z0, z1 = z_tab(float(c0)), z_tab(float(c1))
            way = 'wider' if z1 > z0 else 'narrower'
            verb = 'increases' if z1 > z0 else 'decreases'

            def key(m):
                return m.group(1) == way and m.group(2) == verb
            rules = [(r'^The interval becomes (wider|narrower), because the critical value (increases|decreases) while (?:the standard error|sqrt\(\(σ 1 2 n 1\) \+ \(σ 2 2 n 2\)\)) stays the same', key),
                     (r'(?:always )?gives a (?:more|less) precise estimate', F), (r'^The width is unchanged', F),
                     (r'cannot be determined without the values of the sample means', F)]
            return _judge(ch, _rules(rules), 'level %s to %s' % (c0, c1))
        if 'What happens to the width' in pt:
            k = {'doubled': 2, 'tripled': 3, 'quadrupled': 4}[re.search(r'(doubled|tripled|quadrupled)', pt).group(1)]
            f = r(1 / sqrt(k), 2)

            def key(m):
                return _eq(m.group(1), k) and _eq(_num(m.group(2)), f)
            rules = [(r'^The interval becomes narrower, and its width is multiplied by \(1 sqrt\((\d+)\)\) ≈ (%s)' % NUM, key),
                     (r'^The interval becomes narrower, and its width is multiplied by \(1 \d+\)', F),
                     (r'^The interval becomes wider', F), (r'^The width is unchanged', F)]
            return _judge(ch, _rules(rules), 'n times %s' % k)
        rules = [(r'^A higher confidence level widens the interval unless the samples are made larger', True),
                 (r'^A higher confidence level gives a narrower interval', F),
                 (r'^The width depends only on the confidence level', F),
                 (r'more likely to contain the sample means', F)]
        return _judge(ch, _rules(rules), 'confidence vs precision')

    if t == 'ch91_side_interpret':
        lo, hi = _iv(s)
        cl = _level(s, r'The (\d+)\s*% confidence interval')
        g = re.search(r'where μ 1 is the population mean (.+?) for (.+?) and μ 2 is the population mean .+? for (.+?), is \(', s)
        if not g:
            return [('ERROR', 'no-groups', 'the calculator could not read the two groups.')]
        g1, g2 = g.group(2), g.group(3)
        big, small = (g1, g2) if lo > 0 else (g2, g1) if hi < 0 else (None, None)
        a, b = sorted((abs(lo), abs(hi)))

        def key(m):
            return (_eq(Decimal(m.group(1)) / 100, cl) and m.group(2) == big and _eq(_num(m.group(3)), a)
                    and _eq(_num(m.group(4)), b) and m.group(5) == small
                    and m.group(6) == 'the population mean for %s is greater.' % big)
        rules = [(r'^\S+(?: \S+)? is (\d+) %% confident that the population mean .+? for (.+?) is between (%s) and (%s) (?:[a-z -]+ )?more than the population mean for (.+?), so (.*)$' % (NUM, NUM), key),
                 (r'^There is a \d+ % probability', F), (r'of the individual differences|differences between individual', F),
                 (r'cannot be negative', F), (r'order of subtraction is wrong', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s) at %s' % (lo, hi, cl))

    if t == 'ch91_requirement':
        f = _failed(s)
        one = f[0] if len(f) == 1 else None
        rules = [(r'^The samples are not simple random samples', one == 'random'),
                 (r'^The two samples are not independent', one == 'independent'),
                 (r'^The population standard deviations are not known', one == 'sigma'),
                 (r'^The populations are skewed, and the samples are small', one == 'normal'),
                 (r'^All of the requirements are met', not f)]
        return _judge(ch, _rules(rules), 'requirement broken: %s' % f)

    if t in ('ch91_naep', 'ch91_sat', 'ch91_gre'):
        v = _read(t, q, row)
        if not v:
            return [('ERROR', 'no-table', 'the calculator could not read the table.')]
        cl = v['cl'] if t != 'ch91_sat' else _level(pt, r'Which interval is the (\d+)\s*% confidence interval')
        if cl is None:
            for _, u, _ in q.parts():
                cl = cl or _level(_part_text(q, row, u), r'Which interval is the (\d+)\s*% confidence interval')
        right, wrong = _intervals(v, cl, 0 if t == 'ch91_sat' else 2) if cl is not None else (set(), set())
        if 'Which interval' in pt:
            def truth(text):
                iv = _iv(text)
                if iv is None:
                    return None
                return iv in right
            return _judge(ch, truth, 'interval %s' % sorted(right))
        corr = next(iter(right)) if len(right) == 1 else None
        if t == 'ch91_sat' and 'requirements' in pt:
            big = v['n1'] >= 30 and v['n2'] >= 30
            rules = [(r'^Yes\. The samples are random and independent, σ is given, and each sample has at least 30', big),
                     (r'^Yes\. The two samples have different sizes, so they are independent', F),
                     (r'^No\. SAT Math scores are not known to be normally distributed', not big),
                     (r'^No\. The standard deviations must be computed from the two samples', F)]
            return _judge(ch, _rules(rules), 'n %s, %s' % (v['n1'], v['n2']))
        if corr is None:
            return [('ERROR', 'routes-differ', 'the routes give different intervals.')]
        lo, hi = corr
        if t == 'ch91_naep':
            pct = int(cl * 100)

            def key(m):
                return (int(m.group(1)) == pct and _eq(_num(m.group(2)), lo) and _eq(_num(m.group(3)), hi)
                        and lo > 0)
            rules = [(r'^The board can be (\d+) %% confident that the national mean score fell by between (%s) and (%s) points .* the entire interval is above 0, so the data give evidence of a decline' % (NUM, NUM), key),
                     (r'^There is a \d+ % probability', F), (r'so every student', F), (r'too narrow to show a change', F)]
            return _judge(ch, _rules(rules), 'interval (%s, %s)' % (lo, hi))
        if t == 'ch91_gre':
            pct = int(cl * 100)

            def key(m):
                return (int(m.group(1)) == pct and _eq(_num(m.group(2)), lo) and _eq(_num(m.group(3)), hi)
                        and lo > 0)
            rules = [(r'can be (\d+) %% confident that the population mean Quantitative Reasoning score is between (%s) and (%s) points higher for computer science than for psychology test takers, which is evidence that the population means differ' % (NUM, NUM), key),
                     (r'^There is a \d+ % probability', F),
                     (r'^\d+ % of computer science test takers score between', F),
                     (r'^The two population standard deviations differ, so this interval cannot compare', F)]
            return _judge(ch, _rules(rules), 'interval (%s, %s)' % (lo, hi))
        has0 = lo < 0 < hi
        rules = [(r'^The interval contains 0, so the data do not give enough evidence that the two population means differ', has0),
                 (r'^Because \d+ > \d+, the population mean', not has0 and lo > 0 and False),
                 (r'^There is a \d+ % probability', F), (r'it (?:proves|shows) that the two population means are equal', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s)' % (lo, hi))
    return None
