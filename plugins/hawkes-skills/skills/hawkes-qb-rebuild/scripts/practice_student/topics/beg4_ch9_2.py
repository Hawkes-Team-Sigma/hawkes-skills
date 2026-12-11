"""BEG 4e 9.2 calculators (two population means, sigma unknown) for the 9.2 gap-analysis questions
built in December 2026: CQ2, CQ3, CQ4 and CQ5 (CQ1 is Elite's).

Book method (BEG 4e 9.2):
  * pool the sample variances only when it is reasonable to assume the population variances are equal,
    which is when the only difference between the two populations is the factor being compared (groups
    formed by random assignment under the same conditions); when unsure, do not pool;
  * pooled: df = n1 + n2 - 2; not pooled: the book uses the smaller sample size minus 1
    (technology uses Welch's df);
  * the sample standard deviations, independence and unknown sigmas do not decide pooling.

Every value is read from what the student sees (the rendered stem and part), never from a key column.

Interpretation (BEG 9.2 answer keys): both endpoints positive -> "between L and U more than";
both negative -> "between |U| and |L| less than"; containing 0 -> "between |L| less than and U more
than", and no evidence of a difference. The confidence level is not a probability for one interval;
the interval is about mu1 - mu2, not individual values or the sample means.

Topics
  ch92_pool        CQ2   the reason (Part 1) and pool or not with its df (Part 2); parts swapped 2026-12-04
  ch92_interpret   CQ3   sentence frame (Part 1), the two blanks (free response), select all
  ch92_claim       CQ4   a claimed difference (Part 1) and the claim of equal means (Part 2) against the
                         interval: inside -> consistent with the claim; outside -> not supported; never proved
  ch92_width       CQ5   width when the level changes (t changes, SE fixed) and when the sample sizes change
                         (SE and df both change, so t moves the same way as SE)
  ch92_chick       RD1   pooled: margin of error (free response; t from the book table to 3 places or from
                         technology), interval, decision (interval entirely above 0)
  ch92_penguin     RD2   not pooled, Chinstrap against Adelie or Gentoo penguins of one sex (independent
                         samples; the male/female Chinstrap design was dropped, 2026-12-04, because those
                         birds are breeding pairs): requirements, margin of error (free response; Welch's df
                         kept, truncated or rounded, and the conservative df, the smaller n - 1, are all
                         right), decision (interval entirely above 0, worded as plausible)
"""
import re
from decimal import Decimal

from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, stem, _q
from .beg4_ch9 import NUM, _num
from .beg4_ch9_1 import _s, _part_text, _iv, _level, _eq
from .beg4_ch8 import r, sqrt


# --------------------------------------------------------------------------- RD1 / RD2: tables
def _two_rows(s):
    m = re.search(r'Sample standard deviation \|\s*([A-Za-z][^|]*?) \| (\d+) \| (%s) \| (%s) \|\s*([A-Za-z][^|]*?) '
                  r'\| (\d+) \| (%s) \| (%s) \|' % (NUM, NUM, NUM, NUM), s)
    cl = _level(s, r'uses a (\d+)\s*% confidence level')
    if not m or cl is None:
        return None
    g = lambda i: Decimal(m.group(i))
    return dict(g1=m.group(1).strip(), n1=int(m.group(2)), x1=_num(m.group(3)), s1=_num(m.group(4)),
                g2=m.group(5).strip(), n2=int(m.group(6)), x2=_num(m.group(7)), s2=_num(m.group(8)), cl=cl)


def _t(cl, df):
    from scipy.stats import t as tdist
    return Decimal(repr(float(tdist.ppf(1 - (1 - float(cl)) / 2, float(df)))))


def _t_tab(cl, df):
    return r(_t(cl, df), 3)


def _routes92(v, pooled):
    """{name: (kind, margin)}: every right route and each misconception, from the values on screen."""
    n1, n2, s1, s2, cl = v['n1'], v['n2'], v['s1'], v['s2'], v['cl']
    from statistics import NormalDist
    z = Decimal(repr(NormalDist().inv_cdf(1 - (1 - float(cl)) / 2)))
    if pooled:
        df = n1 + n2 - 2
        sp = sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df)
        q = sqrt(Decimal(1) / n1 + Decimal(1) / n2)
        se = sp * q
        return {'table': ('right', _t_tab(cl, df) * se), 'tech': ('right', _t(cl, df) * se),
                'se': ('wrong', se), 'z': ('wrong', z * se), 'z_tab': ('wrong', r(z, 3) * se),
                'unweighted': ('wrong', _t(cl, df) * sqrt((s1 ** 2 + s2 ** 2) / 2) * q),
                'unweighted_tab': ('wrong', _t_tab(cl, df) * sqrt((s1 ** 2 + s2 ** 2) / 2) * q)}
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    se = sqrt(v1 + v2)
    dfc = min(n1, n2) - 1
    dfw = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    from scipy.stats import t as tdist
    one = Decimal(repr(float(tdist.ppf(float(cl), dfc))))
    return {'cons_table': ('right', _t_tab(cl, dfc) * se), 'cons_tech': ('right', _t(cl, dfc) * se),
            'welch': ('right', _t(cl, dfw) * se), 'welch_trunc': ('right', _t(cl, int(dfw)) * se),
            'welch_round': ('right', _t(cl, r(dfw, 0)) * se),
            'pooled': ('wrong', _t(cl, n1 + n2 - 2) * sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
                       * sqrt(Decimal(1) / n1 + Decimal(1) / n2)),
            'se': ('wrong', se), 'nosquare': ('wrong', _t_tab(cl, dfc) * sqrt(s1 / n1 + s2 / n2)),
            'onetail': ('wrong', one * se)}


LABEL92 = {'table': 't from the table, df n1 + n2 - 2', 'tech': 't from technology, df n1 + n2 - 2',
           'se': 'standard error only (no t)', 'z': 'z instead of t (technology z)',
           'z_tab': 'z instead of t (table z)',
           'unweighted': 'variances averaged without weighting by df (technology t)',
           'unweighted_tab': 'variances averaged without weighting by df (table t)',
           'cons_table': 't from the table, df the smaller n - 1', 'cons_tech': 't from technology, df the smaller n - 1',
           'welch': "t with Welch's df", 'welch_trunc': "t with Welch's df truncated (Excel)",
           'welch_round': "t with Welch's df rounded", 'pooled': 'variances pooled although not assumed equal',
           'nosquare': 'standard deviations not squared', 'onetail': 'one-tailed critical value'}

TOPIC_NAMES = ('ch92_pool', 'ch92_interpret', 'ch92_claim', 'ch92_width', 'ch92_chick', 'ch92_penguin')
FAMILY = {'b1': 'number in the first blank', 'b2': 'number in the second blank', 'me': 'margin of error'}
F = False


def family_of_text(question, prefix):
    t = (question or '') + ' ' + (prefix or '')
    if re.search(r'first blank', t):
        return 'b1'
    if re.search(r'second blank', t):
        return 'b2'
    if re.search(r'margin of error', t, re.I):
        return 'me'
    return None


POS = ('more', 'higher', 'longer', 'greater')
NEG = ('fewer', 'less', 'lower', 'shorter')


def _interval(s):
    m = re.search(r'is \(\s*(%s)\s*,\s*(%s)\s*\)' % (NUM, NUM), s)
    return (_num(m.group(1)), _num(m.group(2))) if m else None


def _blanks(lo, hi):
    if lo > 0:
        return 'A', lo, hi
    if hi < 0:
        return 'B', -hi, -lo
    return 'C', -lo, hi


def quantities(q, row, spec):
    if spec['topic'] in ('ch92_chick', 'ch92_penguin'):
        v = _two_rows(_s(q, row))
        if not v:
            return {}
        R = _routes92(v, spec['topic'] == 'ch92_chick')
        # each listed mistake has a feedback; a mistake that gets only the general feedback is a
        # missing technology-route twin (tech-answers twin rule; 9.2.RD1 v6/v8, finish walk 2026-12-05)
        return {nm: (dict(it, feedback_expected=True) if it['kind'] == 'wrong' else it)
                for nm, it in (_q('me_' + k, 'me', kind, e, LABEL92[k]) for k, (kind, e) in R.items())}
    if spec['topic'] != 'ch92_interpret':
        return {}
    iv = _interval(_s(q, row))
    if not iv:
        return {}
    case, b1, b2 = _blanks(*iv)
    mid = abs((iv[0] + iv[1]) / 2)
    return dict([_q('b1', 'b1', 'right', b1, 'first blank read from the interval'),
                 _q('b1_neg', 'b1', 'wrong', -b1, 'first blank with a negative sign'),
                 _q('b1_other', 'b1', 'wrong', b2, 'the second blank\'s amount'),
                 _q('b1_mid', 'b1', 'wrong', mid, 'the point estimate at the center'),
                 _q('b2', 'b2', 'right', b2, 'second blank read from the interval'),
                 _q('b2_neg', 'b2', 'wrong', -b2, 'second blank with a negative sign'),
                 _q('b2_other', 'b2', 'wrong', b1, 'the first blank\'s amount'),
                 _q('b2_mid', 'b2', 'wrong', mid, 'the point estimate at the center')])


def _pool_facts(s):
    m = re.search(r'n 1 = (\d+) and n 2 = (\d+)', s)
    sd = re.search(r's 1 = ([\d.]+) and s 2 = ([\d.]+)', s)
    if not (m and sd):
        return None
    n1, n2 = int(m.group(1)), int(m.group(2))
    s1, s2 = Decimal(sd.group(1)), Decimal(sd.group(2))
    # random assignment under the same conditions is what makes the only difference the factor compared
    pool = bool(re.search(r'randomly assigns|randomly chooses some plants', s))
    return dict(n1=n1, n2=n2, s1=s1, s2=s2, pool=pool, df=(n1 + n2 - 2) if pool else min(n1, n2) - 1,
                ratio=max(s1, s2) / min(s1, s2))


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    if t in ('ch92_interpret', 'ch92_claim'):
        iv = _interval(_s(q, row))
        if not iv or iv[0] >= iv[1]:
            out.append(('ERROR', 'no-interval', 'stem', 'the calculator could not read an ordered interval.'))
    if t in ('ch92_chick', 'ch92_penguin'):
        v = _two_rows(_s(q, row))
        if not v:
            out.append(('ERROR', 'no-table', 'stem', 'the calculator could not read the two-row table or the level.'))
            return out
        pooled = t == 'ch92_chick'
        if pooled and not re.search(r'population variances are equal', _s(q, row)):
            out.append(('ERROR', 'not-pooled', 'stem', 'the stem does not state that the variances are equal.'))
        if not pooled and not re.search(r'do not assume that the population variances are equal', _s(q, row)):
            out.append(('ERROR', 'pooled', 'stem', 'the stem does not say to leave the variances unpooled.'))
        if not pooled and (v['g1'] == v['g2'] or v['g1'] not in ('Adelie', 'Chinstrap', 'Gentoo')
                           or v['g2'] not in ('Adelie', 'Chinstrap', 'Gentoo')):
            out.append(('ERROR', 'not-independent', 'stem', 'the two rows are not two different penguin species '
                        '(males and females of one species are breeding pairs, not independent samples).'))
        if not pooled and v['x1'] <= v['x2']:
            out.append(('ERROR', 'order', 'stem', 'population 1 is not the species with the larger sample mean.'))
        if pooled and max(v['s1'], v['s2']) > 2 * min(v['s1'], v['s2']):
            out.append(('ERROR', 'sd-ratio', 'stem', 'the larger sample SD is more than twice the smaller.'))
        d = v['x1'] - v['x2']
        R = _routes92(v, pooled)
        for k, (kind, e) in R.items():
            if kind == 'right' and not d - e > 0:
                out.append(('ERROR', 'not-above-0', 'stem', 'the %s interval is not entirely above 0.' % k))
    if t == 'ch92_pool':
        v = _pool_facts(_s(q, row))
        if not v:
            out.append(('ERROR', 'no-data', 'stem', 'the calculator could not read the sample sizes and standard deviations.'))
        # The sample SDs point away from the key in 8 versions and agree with it in 4, so a student cannot
        # learn to pick the opposite of what the SDs suggest (fresh review, Hala 2026-12-04). No per-version check.
    return out


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES or unit.get('answerType') == 'freeResponse':
        return None
    ch = _choices(q, row, unit)
    s = _s(q, row)
    pt = _part_text(q, row, unit)
    if t in ('ch92_chick', 'ch92_penguin'):
        v = _two_rows(s)
        if not v:
            return [('ERROR', 'no-table', 'the calculator could not read the table.')]
        pooled = t == 'ch92_chick'
        d = v['x1'] - v['x2']
        R = _routes92(v, pooled)
        right = {(r(d - e, 2), r(d + e, 2)) for k, e in R.values() if k == 'right'}
        if 'Which interval' in pt:
            def truth(text):
                iv = _iv(text)
                return None if iv is None else iv in right
            return _judge(ch, truth, 'interval %s' % sorted(right))
        if 'requirements' in pt:
            big = v['n1'] >= 30 and v['n2'] >= 30
            rules = [(r'^Yes\. The samples are independent random samples, and each sample has at least 30', big),
                     (r'^No\. The population standard deviations are unknown', F),
                     (r'^No\. Penguin measurements are not known to be normally distributed', not big),
                     (r'^Yes\. The sample standard deviations are used in place of', F)]  # 9.2 walk item 5
            return _judge(ch, _rules(rules), 'n %s, %s' % (v['n1'], v['n2']))
        above = all(lo > 0 for lo, _ in right)
        if pooled:
            if len(right) != 1:
                return [('ERROR', 'routes-differ', 'the table and technology routes give different intervals.', str(right))]
            lo, hi = next(iter(right))
            pct = int(v['cl'] * 100)
            f1, f2 = v['g1'].lower(), v['g2'].lower()

            def key(m):
                return (int(m.group(1)) == pct and m.group(2) == f1 and _eq(_num(m.group(3)), lo)
                        and _eq(_num(m.group(4)), hi) and m.group(5) == f2 and lo > 0)
            rules = [(r'^\S+(?: \S+)? can be (\d+) %% confident that the population mean six-week weight with the (.+?) supplement is between (%s) and (%s) grams greater than with the (.+?) supplement, which is evidence' % (NUM, NUM), key),
                     (r'^There is a \d+ % probability', F), (r'so every chick', F),
                     (r'^\d+ % of the chicks given the .+? supplement weigh between', F),  # finish walk 2026-12-05
                     (r'^The samples are too small', F)]
            return _judge(ch, _rules(rules), 'interval (%s, %s)' % (lo, hi))
        rules = [(r'^Every value in the interval is positive, so it is plausible that the population mean', above),
                 (r'^Every value in the interval is positive, so every \S+ \S+ penguin has a greater', F),
                 (r'^The interval contains 0', not above and any(lo < 0 < hi for lo, hi in right)),
                 (r'^There is a \d+ % probability', F)]
        return _judge(ch, _rules(rules), 'intervals %s' % sorted(right))
    if t == 'ch92_width':
        m = re.search(r'sizes n 1 = (\d+) and n 2 = (\d+)', s)
        pool = 'are pooled' in s
        if not m:
            return [('ERROR', 'no-sizes', 'the calculator could not read the sample sizes.')]
        n1, n2 = int(m.group(1)), int(m.group(2))
        if 'confidence level is changed from' in pt:
            c = re.search(r'from (\d+) % to (\d+) %', pt)
            up = int(c.group(2)) > int(c.group(1))

            def key(m):
                return (m.group(1) == 'wider') == up and (m.group(2) == 'increases') == up
            rules = [(r'^The interval becomes (wider|narrower), because the t critical value (increases|decreases) while the standard error stays the same', key),
                     (r'^The width is unchanged', F), (r'cannot be determined', F)]
            return _judge(ch, _rules(rules), 'level up %s' % up)
        k = re.search(r'stays at (\d+) % and the sample sizes are changed to n 1 = (\d+) and n 2 = (\d+)', pt)
        if not k:
            k2 = None
            for _, u, _ in q.parts():
                k2 = k2 or re.search(r'stays at (\d+) % and the sample sizes are changed to n 1 = (\d+) and n 2 = (\d+)', _part_text(q, row, u))
            k = k2
        if not k:
            return [('ERROR', 'no-new-sizes', 'the calculator could not read the new sample sizes.')]
        cl, m1, m2 = int(k.group(1)), int(k.group(2)), int(k.group(3))
        from scipy.stats import t as tdist
        df0 = n1 + n2 - 2 if pool else min(n1, n2) - 1
        df1 = m1 + m2 - 2 if pool else min(m1, m2) - 1
        a = 1 - (1 - cl / 100) / 2
        se_down = (1 / m1 + 1 / m2) < (1 / n1 + 1 / n2)
        t_down = tdist.ppf(a, df1) < tdist.ppf(a, df0)
        if se_down != t_down:
            return [('ERROR', 'mixed', 'the standard error and t move in opposite directions.')]
        if 'What happens to the width' in pt:
            rules = [(r'^The interval becomes (narrower|wider)\.$', lambda m: (m.group(1) == 'narrower') == se_down),
                     (r'^The width is unchanged', F), (r'cannot be determined', F)]
            return _judge(ch, _rules(rules), 'sizes %s,%s -> %s,%s' % (n1, n2, m1, m2))
        rules = [(r'^Both factors of the margin of error (decrease|increase): the standard error (decreases|increases), and the (larger|smaller) degrees of freedom give a (smaller|larger) t',
                  lambda m: (m.group(1) == 'decrease') == se_down and (m.group(2) == 'decreases') == se_down
                  and (m.group(3) == 'larger') == (df1 > df0) and (m.group(4) == 'smaller') == t_down),
                 (r'which partly offsets it', F), (r'^Only the standard error changes', F),
                 (r'^The sample means (change|depend on the sample sizes)', F)]  # 9.2 walk item 13
        return _judge(ch, _rules(rules), 'sizes %s,%s -> %s,%s' % (n1, n2, m1, m2))
    if t == 'ch92_claim':
        iv = _interval(s)
        if not iv:
            return [('ERROR', 'no-interval', 'the calculator could not read the interval.')]
        if 'claims that the two population means are equal' in pt:
            v = Decimal(0)
        else:
            m = re.search(r'claims that (.*?)\. Which statement', pt)
            amt = re.search(r'(%s)' % NUM, m.group(1)) if m else None
            if not amt:
                return [('ERROR', 'no-claim', 'the calculator could not read the claimed amount.')]
            neg = re.search(r'\b(saves|lowers|less|fewer|shorter|lower)\b', m.group(1))
            pos = re.search(r'\b(farther|longer|more|raises|greater|higher)\b', m.group(1))
            if bool(neg) == bool(pos):
                return [('ERROR', 'claim-direction', 'the calculator could not tell the direction of the claim.', m.group(1))]
            v = _num(amt.group(1)) * (-1 if neg else 1)
        lo, hi = iv
        rules = [(r'^The data are consistent with the claim, because the claimed (?:difference|value of .{1,25}?) lies inside the interval', lo <= v <= hi),
                 (r'is above the upper endpoint of the interval', v > hi),
                 (r'is below the lower endpoint of the interval', v < lo),
                 (r'^The data prove the claim', F)]
        return _judge(ch, _rules(rules), 'claim %s, interval %s' % (v, iv))
    if t == 'ch92_interpret':
        iv = _interval(s)
        if not iv:
            return [('ERROR', 'no-interval', 'the calculator could not read the interval.')]
        case, b1, b2 = _blanks(*iv)
        g = re.search(r'where μ 1 is the population mean (.+?) for (.+?) and μ 2 is the population mean .+? for (.+?), is \(', s)
        if not g:
            return [('ERROR', 'no-groups', 'the calculator could not read the two groups.')]
        qty, g1, g2 = g.group(1), g.group(2), g.group(3)
        if 'Which sentence' in pt and 'interprets the interval correctly' not in pt:   # the old blanks frame
            def frame(m):
                if m.group(1).startswith('There is'):
                    return False
                txt = re.sub(r'\s+', ' ', m.group(2).replace('\u2009', ' '))
                both = re.search(r'between (?:_+|\(blank\)) (?:[a-z ]+ )?(\w+) than and (?:_+|\(blank\)) (?:[a-z ]+ )?(\w+) than', txt)
                if both:
                    return case == 'C' and both.group(1) in NEG and both.group(2) in POS
                one = re.search(r'between (?:_+|\(blank\)) and (?:_+|\(blank\)) (?:[a-z ]+ )?(\w+) than the mean', txt)
                if not one:
                    return None
                return (case == 'A' and one.group(1) in POS) or (case == 'B' and one.group(1) in NEG)
            rules = [(r'^(There is a \d+ % probability|We are \d+ % confident) that the mean (.*)$', frame)]
            return _judge(ch, _rules(rules), 'interval %s, case %s' % (iv, case))
        if 'interprets the interval correctly' in pt:   # CQ3 rebuild, Hala 'Yes, use it' 2026-12-11
            def filled(m):
                if m.group(1).startswith('There is'):
                    return False
                txt = re.sub(r'\s+', ' ', m.group(2).replace('\u2009', ' ').replace('\u2212', '-'))
                two = re.search(r'between (-?%s) (?:[a-z ]+ )?(\w+) than and (-?%s) (?:[a-z ]+ )?(\w+) than' % (NUM, NUM), txt)
                if two:
                    a1, w1, a2, w2 = _num(two.group(1)), two.group(2), _num(two.group(3)), two.group(4)
                    return (case == 'C' and w1 in NEG and w2 in POS and a1 > 0 and a2 > 0
                            and _eq(a1, b1) and _eq(a2, b2))
                one = re.search(r'between (-?%s) and (-?%s) (?:[a-z ]+ )?(\w+) than the mean' % (NUM, NUM), txt)
                if not one:
                    return None
                a1, a2, w = _num(one.group(1)), _num(one.group(2)), one.group(3)
                if a1 < 0 or a2 < 0:
                    return False
                ok = _eq(a1, b1) and _eq(a2, b2)
                return ok and ((case == 'A' and w in POS) or (case == 'B' and w in NEG))
            rules = [(r'^(There is a \d+ ?% probability|We are \d+ ?% confident) that the mean (.*)$', filled)]
            return _judge(ch, _rules(rules), 'interval %s, case %s' % (iv, case))
        if 'What does the interval show' in pt:
            def ev2(m):
                if case == 'C':
                    return False
                return m.group(2) == g1 and m.group(4) == g2 and (m.group(3) == 'greater') == (case == 'A')
            rules = [(r'^The data give evidence that the mean (.+?) for (.+?) is (greater|less) than the mean .+? for (.+?)\.$', ev2),
                     (r'^The data do not give evidence of a difference', case == 'C'),
                     (r'^The interval proves that the two population means are equal', F)]
            return _judge(ch, _rules(rules), 'interval %s, case %s' % (iv, case))
        if 'Select all' in pt:
            big = g1 if case == 'A' else g2 if case == 'B' else None
            small = g2 if case == 'A' else g1 if case == 'B' else None

            def ev(m):
                return case != 'C' and m.group(2) == big and m.group(3) == small
            rules = [(r'^We are \d+ % confident that the interval .* contains μ 1 − μ 2\.$', True),
                     (r'^The data give evidence that the mean (.+?) for (.+?) is greater than the mean .+? for (.+?)\.$', ev),
                     (r'^The data do not give evidence of a difference', case == 'C'),
                     (r'^There is a \d+ % probability', F), (r'individual differences', F),
                     (r'two sample means', F),
                     (r'^The interval gives no evidence of a difference', case == 'C'),
                     (r'^The interval proves that the two population means are equal', F)]
            return _judge(ch, _rules(rules), 'interval %s' % (iv,))
        return [('ERROR', 'unknown-part', 'the calculator does not know this part.')]
    if t == 'ch92_pool':
        v = _pool_facts(s)
        if not v:
            return [('ERROR', 'no-data', 'the calculator could not read the stem.')]
        if 'Which procedure' in pt:
            def key(m):
                return (m.group(1).lower() == 'pool') == v['pool'] and int(m.group(2)) == v['df']
            rules = [(r'^(Pool|Do not pool) the sample variances and use (\d+) degrees of freedom', key)]
            return _judge(ch, _rules(rules), 'pool %s, df %s' % (v['pool'], v['df']))
        rules = [(r'^The groups were randomly assigned and differ only in', v['pool']),
                 (r'^The groups were not randomly assigned and may differ in more than', not v['pool']),
                 (r'^The populations differ only in', v['pool']),  # book terms (9.2 walk D2, 2026-12-04)
                 (r'^The populations may differ in more than', not v['pool']),
                 (r'^The sample standard deviations are', F),
                 (r'^The samples of .* (are independent|have different sizes), (so|and)', F),
                 (r'^The population standard deviations for .* are unknown, so', F)]
        return _judge(ch, _rules(rules), 'pool %s' % v['pool'])
    return None
