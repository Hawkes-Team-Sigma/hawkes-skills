"""BEG 4e 9.2.TB28 and 9.2.TB29 (Thought Questions 28 and 29, built 2026-12-11): calculators proposed by the
grading reviewer of the 2026-12-11 9.2 walk (the gate printed 'answer screens not checked by a calculator').

Book method (BEG3/BEG4 9.2):
  * Pooled variance s_p^2 = ((n1-1)s1^2 + (n2-1)s2^2) / (n1+n2-2): a weighted average of the two sample
    variances, weights n - 1. Equal sizes -> the ordinary average (s1^2+s2^2)/2. Unequal sizes -> it lies
    between the two sample variances, closer to the variance of the larger sample.
  * Margin of error with sigma1, sigma2 unknown: independent simple random samples (not paired), and both
    samples of at least 30 OR both populations approximately normal.

Every value is read from what the student sees (the rendered stem and choices), never from a key column.

  ch92_pool_weight  {}   9.2.TB28 (Part 1 equal sizes, Part 2 where the pooled variance lies)
  ch92_conditions   {}   9.2.TB29 (select all: situations where the formula can be used)
"""
import re
from decimal import Decimal

from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules
from .beg4_ch9_1 import _s, _part_text

TOPIC_NAMES = ('ch92_pool_weight', 'ch92_conditions')
F = False


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _weights(s):
    """Group names, sizes and variances from the TB28 stem."""
    m = re.search(r'The sample from (.+?) has size n 1 = (\d+) and sample variance s 1 2 = (\d+(?:\.\d+)?), and the sample '
                  r'from (.+?) has size n 2 = (\d+) and sample variance s 2 2 = (\d+(?:\.\d+)?)', s)
    if not m:
        return None
    n1, n2 = int(m.group(2)), int(m.group(5))
    v1, v2 = Decimal(m.group(3)), Decimal(m.group(6))
    sp2 = ((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2)
    return dict(g1=m.group(1).strip(), g2=m.group(4).strip(), n1=n1, n2=n2, v1=v1, v2=v2, sp2=sp2)


def _situation(text):
    """(paired, sizes, bell) from a TB29 choice; None when unreadable."""
    bell = 'roughly bell-shaped' in text
    skew = 'strongly skewed' in text
    if bell == skew:
        return None
    paired = bool(re.match(r'The same \d+ ', text))
    sizes = [int(x) for x in re.findall(r'has (\d+) ', text)]
    if not paired and len(sizes) != 2:
        return None
    return paired, sizes, bell


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    if t == 'ch92_pool_weight':
        v = _weights(_s(q, row))
        if not v:
            out.append(('ERROR', 'no-data', 'stem', 'the calculator could not read the sizes and variances.'))
        elif v['n1'] == v['n2'] or v['v1'] == v['v2']:
            out.append(('ERROR', 'degenerate', 'stem', 'equal sizes or equal variances: Part 2 has no single key.'))
    return out


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES:
        return None
    ch = _choices(q, row, unit)
    s = _s(q, row)
    pt = _part_text(q, row, unit)
    if t == 'ch92_pool_weight':
        v = _weights(s)
        if not v:
            return [('ERROR', 'no-data', 'the calculator could not read the stem.')]
        if 'same size' in pt:
            rules = [(r'^The ordinary average of the two sample variances', True),
                     (r'^The sum of the two sample variances', F),
                     (r'^The square of the average of the two sample standard deviations', F),
                     (r'^The larger of the two sample variances', F),
                     (r'^The average of the two sample standard deviations', F)]
            return _judge(ch, _rules(rules), 'equal sizes')
        big = v['g1'] if v['n1'] > v['n2'] else v['g2']
        small = v['g2'] if v['n1'] > v['n2'] else v['g1']
        near = v['v1'] if v['n1'] > v['n2'] else v['v2']
        far = v['v2'] if v['n1'] > v['n2'] else v['v1']
        closer_big = abs(v['sp2'] - near) < abs(v['sp2'] - far)
        lo, hi = min(v['v1'], v['v2']), max(v['v1'], v['v2'])

        def closer(m):
            g = m.group(1).strip()
            if g not in (big, small):
                return None
            return (g == big) == closer_big and m.group(2) == 'larger' and g == big

        rules = [(r'^Closer to the sample variance of (.+?), because the (larger|smaller) sample gets more weight', closer),
                 (r'^Exactly halfway between the two sample variances', v['sp2'] == (lo + hi) / 2),
                 (r'^Above both sample variances', v['sp2'] > hi)]
        return _judge(ch, _rules(rules), 'pooled variance %.4f, larger sample %s' % (v['sp2'], big))
    if t == 'ch92_conditions':
        def truth(text):
            sit = _situation(text)
            if sit is None:
                return None
            paired, sizes, bell = sit
            if paired:
                return False
            return all(n >= 30 for n in sizes) or bell
        return _judge(ch, truth, 'independent and (both n >= 30 or both normal)')
    return None
