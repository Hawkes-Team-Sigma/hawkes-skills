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
  ch92_pool        CQ2   pool or not, its df (Part 1), and the reason (Part 2)
  ch92_interpret   CQ3   sentence frame (Part 1), the two blanks (free response), select all
  ch92_claim       CQ4   a claimed difference (Part 1) and the claim of equal means (Part 2) against the
                         interval: inside -> consistent with the claim; outside -> not supported; never proved
  ch92_width       CQ5   width when the level changes (t changes, SE fixed) and when the sample sizes change
                         (SE and df both change, so t moves the same way as SE)
"""
import re
from decimal import Decimal

from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, stem, _q
from .beg4_ch9 import NUM, _num
from .beg4_ch9_1 import _s, _part_text

TOPIC_NAMES = ('ch92_pool', 'ch92_interpret', 'ch92_claim', 'ch92_width')
FAMILY = {'b1': 'number in the first blank', 'b2': 'number in the second blank'}
F = False


def family_of_text(question, prefix):
    t = (question or '') + ' ' + (prefix or '')
    if re.search(r'first blank', t):
        return 'b1'
    if re.search(r'second blank', t):
        return 'b2'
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
    pool = bool(re.search(r'randomly assigns|randomly chooses some plants|fills bottles .* on the same filling line', s))
    return dict(n1=n1, n2=n2, s1=s1, s2=s2, pool=pool, df=(n1 + n2 - 2) if pool else min(n1, n2) - 1,
                ratio=max(s1, s2) / min(s1, s2))


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    if t in ('ch92_interpret', 'ch92_claim'):
        iv = _interval(_s(q, row))
        if not iv or iv[0] >= iv[1]:
            out.append(('ERROR', 'no-interval', 'stem', 'the calculator could not read an ordered interval.'))
    if t == 'ch92_pool':
        v = _pool_facts(_s(q, row))
        if not v:
            out.append(('ERROR', 'no-data', 'stem', 'the calculator could not read the sample sizes and standard deviations.'))
        elif v['pool'] and not v['ratio'] >= Decimal('1.3'):
            out.append(('WARN', 'no-trap', 'stem', 'a pooled version whose sample SDs are close: the SD misconception is not tested.', str(v['ratio'])))
        elif not v['pool'] and not v['ratio'] <= Decimal('1.15'):
            out.append(('WARN', 'no-trap', 'stem', 'an unpooled version whose sample SDs are far apart: the SD misconception is not tested.', str(v['ratio'])))
    return out


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES or unit.get('answerType') == 'freeResponse':
        return None
    ch = _choices(q, row, unit)
    s = _s(q, row)
    pt = _part_text(q, row, unit)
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
                 (r'^The sample means change', F)]
        return _judge(ch, _rules(rules), 'sizes %s,%s -> %s,%s' % (n1, n2, m1, m2))
    if t == 'ch92_claim':
        iv = _interval(s)
        if not iv:
            return [('ERROR', 'no-interval', 'the calculator could not read the interval.')]
        if 'Another reader claims that the two population means are equal' in pt:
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
        rules = [(r'^The data are consistent with the claim, because the claimed difference lies inside the interval', lo <= v <= hi),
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
        if 'Which sentence' in pt:
            def frame(m):
                if m.group(1).startswith('There is'):
                    return False
                txt = re.sub(r'\s+', ' ', m.group(2).replace('\u2009', ' '))
                both = re.search(r'between _+ (?:[a-z ]+ )?(\w+) than and _+ (?:[a-z ]+ )?(\w+) than', txt)
                if both:
                    return case == 'C' and both.group(1) in NEG and both.group(2) in POS
                one = re.search(r'between _+ and _+ (?:[a-z ]+ )?(\w+) than the mean', txt)
                if not one:
                    return None
                return (case == 'A' and one.group(1) in POS) or (case == 'B' and one.group(1) in NEG)
            rules = [(r'^(There is a \d+ % probability|We are \d+ % confident) that the mean (.*)$', frame)]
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
                 (r'^The sample standard deviations are', F),
                 (r'^The samples are independent, so', F),
                 (r'^The population standard deviations are unknown, so', F)]
        return _judge(ch, _rules(rules), 'pool %s' % v['pool'])
    return None
