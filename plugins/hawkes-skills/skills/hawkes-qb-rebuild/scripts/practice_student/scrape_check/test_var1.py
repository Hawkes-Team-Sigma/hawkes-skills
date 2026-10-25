"""Chi-square test for one population standard deviation or variance (HYPVAR). The stem may
give the null value and the sample value as a standard deviation or a variance."""
import math
import re

from scipy import stats as _S

import twotest as tt
from harness import rhu, stem


class _Light:
    @staticmethod
    def chi2(df):
        return None


EXES = ['HYPVAR']
ROLES = ['v0', 'n', 's', 'alpha', 'mu', 'xbar']
OPTIONAL = ['alpha', 'mu', 'xbar']
CONTEXT = {
    'v0': [(r'(should be|is supposed|policy that the standard deviation[^.]*is|population standard deviation was|equal to|claim that the variance of the share price is|with a variance of|variance of|standard deviation of)\s*$', None, 1)],
    's': [(r'(sample standard deviation was|standard deviation of|variance of|was found to be|finds a standard deviation of)\s*$', None, 1)],
    'n': [(r'(sample of|samples|selects|sampled|randomly sampled)\s*$', None, 2), (None, r'^\s*(bolts|tablets|packages|days|students|bottles|random|scores)', 2)],
    'alpha': [(r'α =\s*$', None, 4)],
}
source = tt.source
WORDS = ['variance', 'standard deviation']


def prepare(i, seed):
    i = dict(i)
    text = source(seed)
    if i['alpha'] is None:
        i['alpha'] = tt.alpha_of(text)
    for r in ('v0', 's'):
        if i[r] is None or i[r] <= 0:
            return None
        w = tt.word_before(text, i[r], WORDS)
        i[r + '_kind'] = w
        i[r + '_sd'] = math.sqrt(i[r]) if w == 'variance' else i[r]
    return i


def plausible(i):
    return (i['n'] is not None and i['n'] >= 2 and i['n'] == int(i['n']) and (i['alpha'] is None or i['alpha'] in tt.ALPHAS)
            and i['v0_kind'] is not None and i['s_kind'] is not None)


def hyp(i):
    def check(key):
        nums = [v for v, _ in tt.eq_numbers(key)]
        var_form = bool(re.search(r'σ2|σ\^2|σ²', key.replace(' ', '')))
        want = i['v0_sd'] ** 2 if var_form else i['v0_sd']
        if nums and (abs(nums[0] - want) < 1e-9 or abs(nums[0] - rhu(want, 4)) < 1e-9):
            return 'match', ''
        return 'mismatch', f'hypotheses use {nums[:1]}, the stem gives {"variance" if var_form else "standard deviation"} {want:.4f}'
    return check


def test(i, seed, light=False):
    S = _Light if light else _S
    tail = tt.tail_of(seed)
    if tail is None or i['alpha'] is None:
        return None
    n, s0, s = i['n'], i['v0_sd'], i['s_sd']
    chi = (n - 1) * s ** 2 / s0 ** 2
    dist = S.chi2(n - 1)
    stats = [(chi, dist, 'tech'),
             ((n - 1) * s ** 2 / rhu(s0, 4) ** 2, dist, 'null standard deviation rounded to 4 places'),
             ((n - 1) * rhu(s ** 2, 4) / s0 ** 2, dist, 'sample variance rounded to 4 places'),
             ((n - 1) * rhu(s ** 2, 4) / rhu(s0, 4) ** 2, dist, 'both rounded to 4 places')]
    return {'tail': tail, 'alpha': i['alpha'], 'stats': stats, 'crit': [(dist, 'tech')], 'hyp': hyp(i)}


def score(i, seed):
    return tt.score(test(i, seed, light=True), seed)


def grade(i, seed):
    return tt.grade(test(i, seed), seed)
