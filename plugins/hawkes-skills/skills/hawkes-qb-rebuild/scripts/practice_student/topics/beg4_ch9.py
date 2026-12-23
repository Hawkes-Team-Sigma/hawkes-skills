"""BEG 4e Chapter 9 calculators for the 20 Elite-built conceptual questions (9.1 two means with sigma
known, 9.2 two means with sigma unknown, 9.3 paired differences, 9.4 two proportions, 9.5 two
variances), built for the 2026-11-23 Chapter 9 gate folder. All 20 are multiple choice.

Book method (BEG3 Chapter 9, pdftotext of "BEG3 Chapter 9 Confidence Intervals for Two Samples.pdf"):
  * An interval for mu1 - mu2 or p1 - p2 that contains 0: there is not sufficient evidence of a
    difference; one that lies entirely above 0 (both endpoints positive): the first parameter is
    larger; entirely below 0: the first is smaller. "We are 90% confident that ..." is the
    interpretation; a confidence level is not the probability that this interval holds the parameter.
  * Pooling (9.2): the sample variances are pooled only when it is reasonable to assume the population
    variances are equal, i.e. the populations differ only in the factor being compared.
  * Paired data (9.3): one set of differences d = y - x, one sample variance; no pooling decision.
  * Two variances (9.5): the larger sample variance goes in the numerator (to simplify the
    calculations); df = n - 1 for each sample; requirements: simple random samples, independent
    samples, both populations approximately normal (strict: a large n does not fix it).
  * Practical importance (9.4 CQ4-CQ9): a difference matters only when it is at least the threshold
    the stem states ("at least 5 percentage points (0.05)"); every value in the interval must be
    below the threshold in size for "not of practical importance".

Every value comes from what the student sees: the interval, the level and the threshold are read from
the rendered stem, never from a key column. The scenario design in 9.2.CQ1 and 9.3.CQ2 (pool / do not
pool / paired) cannot be read by a script, so the spec lists it by version, from a person's reading of
each stem (2026-11-23, recorded in the spec file), and the calculator checks each choice against it.

Multiple-choice topics
  ch9_mean_diff_interpret  {}                                   9.1.CQ1
  ch9_pool                 {"pool": [versions]}                 9.2.CQ1
  ch9_paired_one_var       {}                                   9.3.CQ1
  ch9_pool_or_paired       {"pool": [...], "nopool": [...], "paired": [...]}   9.3.CQ2
  ch9_prop_interpret       {}                                   9.4.CQ1-CQ3
  ch9_prop_practical       {}                                   9.4.CQ4-CQ9
  ch9_df_meaning           {}                                   9.5.CQ1-CQ2
  ch9_f_setup              {}                                   9.5.CQ3-CQ5
  ch9_var_requirements     {}                                   9.5.CQ6-CQ7
"""
import re
from decimal import Decimal

from .gate_common import D
from .beg4_poisson_normal import _judge
from .beg4_ch8 import _choices, _rules, stem

TOPIC_NAMES = ('ch9_mean_diff_interpret', 'ch9_pool', 'ch9_paired_one_var', 'ch9_pool_or_paired',
               'ch9_prop_interpret', 'ch9_prop_practical', 'ch9_df_meaning', 'ch9_f_setup',
               'ch9_var_requirements')
FAMILY = {}
F = False
NUM = r'[-−]?\s*█?\s*[-−]?\s*\d+(?:\.\d+)?'


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _num(s):
    s = s.replace('█', '').replace('−', '-').replace(' ', '')
    return D(s)


def _stem(q, row):
    return stem(q, row).replace('⁢', ' ').replace('\xa0', ' ').replace('’', "'")


def interval(q, row):
    """The last (a, b) interval in the stem, as Decimals."""
    s = _stem(q, row)
    m = list(re.finditer(r'\(\s*(%s)\s*,\s*(%s)\s*\)' % (NUM, NUM), s))
    if not m:
        return None
    return _num(m[-1].group(1)), _num(m[-1].group(2))


def conf_level(q, row):
    m = re.search(r'(\d+)\s*%\s*confidence interval', _stem(q, row))
    return D(m.group(1)) if m else None


def threshold(q, row):
    m = re.search(r'at least (\d+)[\s⁡-⁤]*percentage points \((0\.\d+)\)', _stem(q, row))
    return (D(m.group(1)), D(m.group(2))) if m else (None, None)


def _vset(spec, key):
    return set(int(x) for x in spec.get(key) or [])


def _eq(a, b):
    return a is not None and b is not None and Decimal(a) == Decimal(b)


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    if t in ('ch9_mean_diff_interpret', 'ch9_prop_interpret', 'ch9_prop_practical'):
        iv = interval(q, row)
        if iv is None:
            out.append(('ERROR', 'no-interval', 'stem', 'the calculator could not read the interval in the stem.'))
        elif iv[0] >= iv[1]:
            out.append(('ERROR', 'interval-order', 'stem', 'the lower endpoint is not below the upper endpoint.', str(iv)))
    if t == 'ch9_df_meaning':
        s = _stem(q, row)
        ns = re.search(r'random samples of (\d+) (.+?) and (\d+) (.+?)\.', s)
        dfs = re.search(r'df 1 = (\d+) and df 2 = (\d+)', s)
        big = re.search(r'The (.+?)\'?s?\' sample has the larger sample variance', s)
        if not (ns and dfs):
            out.append(('ERROR', 'df-unread', 'stem', 'the calculator could not read the sample sizes or the df.'))
        else:
            n1, n2, d1, d2 = int(ns.group(1)), int(ns.group(3)), int(dfs.group(1)), int(dfs.group(2))
            # the larger sample variance is in the numerator, so df1 belongs to that sample
            first_big = big is None or big.group(1).split()[0].lower() in ns.group(2).lower()
            want = (n1 - 1, n2 - 1) if first_big else (n2 - 1, n1 - 1)
            if (d1, d2) != want:
                out.append(('ERROR', 'df-wrong', 'stem', 'df 1 and df 2 are not n - 1 for the numerator and denominator samples.',
                            'n %s, %s; df %s, %s' % (n1, n2, d1, d2)))
    if t == 'ch9_f_setup':
        s = _stem(q, row)
        m = re.search(r'\)\s*=\s*(\d+(?:\.\d+)?)', s)
        if not m:
            out.append(('ERROR', 'ratio-unread', 'stem', 'the calculator could not read the point estimate.'))
    return out


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in TOPIC_NAMES:
        return None
    ch = _choices(q, row, unit)
    v = row + 1

    if t == 'ch9_mean_diff_interpret':
        lo, hi = interval(q, row)
        cl = conf_level(q, row)
        has0 = lo < 0 < hi

        def key(m):
            return (_eq(m.group(1), cl) and has0 and _eq(_num(m.group(2)), -lo) and _eq(_num(m.group(3)), hi))
        a1, b1 = sorted((abs(lo), abs(hi)))
        way1 = 'more' if lo > 0 else 'less' if hi < 0 else None

        def key1(m):
            return (_eq(m.group(1), cl) and way1 is not None and _eq(_num(m.group(2)), a1)
                    and _eq(_num(m.group(3)), b1) and m.group(4) == way1)
        # 2026-11-23 design change: 16 of the 48 versions lie entirely on one side of 0
        rules = [(r'^The researcher is (\d+) % confident that .* is between (' + NUM + r') \w+ (?:█ )?and (' + NUM + r') \w+ (more|less) than that for .*, '
                  r'so there is sufficient evidence that the population means differ', key1),
                 (r'^Since both endpoints of the confidence interval are (?:positive|negative), every individual', F),
                 (r' by exactly ' + NUM + r' \w+, the value at the center of the interval', F),
                 (r'^The researcher is (\d+) % confident that .* is between (' + NUM + r') \w+ less than and (' + NUM + r') \w+ more than that for .*, '
                  r'so there is not sufficient evidence that the population means differ', key),
                 (r'^Since the confidence interval contains both negative and positive values, .* sometimes higher and sometimes lower', F),
                 (r'^Since the confidence interval contains (?:a difference of )?0.* must be exactly the same', F),
                 (r'^There is a \d+ % probability that the true difference', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s) at %s%%' % (lo, hi, cl))

    if t == 'ch9_pool':
        pool = v in _vset(spec, 'pool')
        rules = [(r'^Yes, because the two populations differ only in the factor being compared', pool),
                 (r'^No, because the two populations differ in more than the factor being compared', not pool),
                 (r'can always be pooled', F),
                 (r'pooled only when the two population variances are known', F)]
        return _judge(ch, _rules(rules), 'populations differ only in the factor: %s' % pool)

    if t == 'ch9_paired_one_var':
        rules = [(r'^The confidence interval uses a single set of paired differences, which has only one sample variance', True),
                 (r'always have equal variances', F), (r'does not use any measure of variability', F),
                 (r'will have equal variances because the sample sizes', F)]
        return _judge(ch, _rules(rules), 'paired differences')

    if t == 'ch9_pool_or_paired':
        design = ('pool' if v in _vset(spec, 'pool') else 'nopool' if v in _vset(spec, 'nopool')
                  else 'paired' if v in _vset(spec, 'paired') else None)
        if design is None:
            return [('ERROR', 'no-design', 'the spec does not give the design of version %d.' % v)]
        rules = [(r'^No pooling decision is needed: the data are paired', design == 'paired'),
                 (r'^Use a pooled variance: the two populations differ only in the factor being compared', design == 'pool'),
                 (r'^Do not use a pooled variance: the two population variances cannot be assumed equal', design == 'nopool'),
                 (r'can always be combined', F)]
        return _judge(ch, _rules(rules), 'design %s' % design)

    if t == 'ch9_prop_interpret':
        lo, hi = interval(q, row)
        cl = conf_level(q, row)
        way = 'higher' if lo > 0 else 'lower' if hi < 0 else None
        a, b = sorted((abs(lo) * 100, abs(hi) * 100))

        def key(m):
            return (_eq(m.group(1), cl) and way is not None and _eq(_num(m.group(2)), a)
                    and _eq(_num(m.group(3)), b) and m.group(4) == way)
        rules = [(r'^We are (\d+) % confident that .* is between (' + NUM + r')(?: %)? and (' + NUM + r')(?: %| percentage points) (higher|lower) ', key),
                 (r'^There is a \d+ % probability that the true difference', F),
                 (r' is exactly ' + NUM + r'(?: %| percentage points) (?:higher|lower) ', F),
                 (r'^Between ' + NUM + r' % and ' + NUM + r' % of all .* at least one of the two', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s), %s' % (lo, hi, way))

    if t == 'ch9_prop_practical':
        lo, hi = interval(q, row)
        pts, thr = threshold(q, row)
        if thr is None:
            return [('ERROR', 'no-threshold', 'the calculator could not read the threshold in the stem.')]
        has0 = lo < 0 < hi
        way = 'higher' if lo > 0 else 'lower' if hi < 0 else None
        small = max(abs(lo), abs(hi)) < thr
        big = (not has0) and min(abs(lo), abs(hi)) >= thr
        crosses = (not has0) and min(abs(lo), abs(hi)) < thr < max(abs(lo), abs(hi))
        # 2026-11-23 design changes: 9.4.CQ5 is the practically important case, 9.4.CQ6 the case where the
        # interval crosses the threshold
        rules = [(r'^There is sufficient evidence that .* is (higher|lower),? by at least (\d+)[\s\u2061-\u2064]*percentage points, so the difference is of practical importance',
                  lambda m: way is not None and m.group(1) == way and big and _eq(m.group(2), pts)),
                 (r'^There is sufficient evidence of a difference, but (?:the interval includes values|its size could be) below (?:and|or) above (\d+)[\s\u2061-\u2064]*percentage points, so practical importance is not established',
                  lambda m: crosses and _eq(m.group(1), pts)),
                 (r'^Since the confidence interval does not include a difference of \d+', F),
                 (r'^There is sufficient evidence that .* is (higher|lower), but by less than (\d+)[\s⁡-⁤]*percentage points, so it is not of practical importance',
                  lambda m: way is not None and m.group(1) == way and small and _eq(m.group(2), pts)),
                 (r'^Since 0 is not in the confidence interval, the difference is large enough to matter', big),
                 (r'^Since the endpoints of the interval are close to 0, there is not sufficient evidence', F),
                 (r'^There is a \d+ % probability', F),
                 (r'^There is not sufficient evidence of a difference .*, and any difference in the interval is too small to be of practical importance',
                  has0 and small),
                 (r'^Since most of the confidence interval is (?:above|below) 0', F),
                 (r'^Since 0 is in the confidence interval, the two .* exactly the same', F)]
        return _judge(ch, _rules(rules), 'interval (%s, %s), threshold %s' % (lo, hi, thr))

    if t == 'ch9_df_meaning':
        rules = [(r'^The amount of independent information available to estimate each group\'s .* variability', True),
                 (r'whose .* changed during the study', F), (r'^The average difference', F),
                 (r'were actually used in the study', F),
                 # 2026-11-23 design change: the pooled-df misconception replaces 'whose ... changed'
                 (r'^The total information from both .* combined, used for one shared estimate', F)]
        return _judge(ch, _rules(rules), 'df = n - 1 per sample')

    if t == 'ch9_f_setup':
        s = _stem(q, row)
        m = re.search(r'\)\s*=\s*(\d+(?:\.\d+)?)', s)
        ratio = D(m.group(1)) if m else None
        rules = [(r'^Yes\. To simplify the calculations, the method puts the larger sample variance in the numerator',
                  ratio is not None and ratio < 1),
                 (r'^No\. The point estimate can be either ratio', F),
                 # 2026-11-23 design change: replaces the 'either ratio' choice
                 (r'^No\. The method puts the smaller sample variance in the numerator', F),
                 (r'cannot be less than 1', F),
                 (r'is the difference of the sample variances', F)]
        return _judge(ch, _rules(rules), 'point estimate %s' % ratio)

    if t == 'ch9_var_requirements':
        def truth(s):
            random = bool(re.search(r'random samples|randomly selects', s)) and not re.search(r'sign-up sheet|volunteered|poll|followers', s)
            paired = bool(re.search(r'and again during|before and after|each .* and again', s))
            skewed = 'skewed' in s
            normal = bool(re.search(r'approximately normal', s))
            return random and not paired and not skewed and normal
        return _judge(ch, truth, 'random, independent, both populations stated approximately normal')
    return None
