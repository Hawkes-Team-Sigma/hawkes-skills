"""Two independent proportions (HYPTPROP): pooled z test. The table routes round the sample
proportions and the weighted estimate to three places before the statistic."""
import math

from scipy import stats as _S


class _Light:
    norm = None

    @staticmethod
    def t(df):
        return None

import twotest as tt
from harness import rhu, stem

EXES = ['HYPTPROP']
ROLES = ['n1', 'a1', 'n2', 'a2', 'alpha']
OPTIONAL = ['alpha', 'n2']
CONTEXT = {'alpha': [(r'(significance of|α =)[^.]{0,6}$', None, 3)]}
source = tt.source


def prepare(i, seed):
    i = dict(i)
    if i['n2'] is None:
        i['n2'] = i['n1']
    if i['alpha'] is None:
        i['alpha'] = tt.alpha_of(stem(seed))
    for a, n in (('a1', 'n1'), ('a2', 'n2')):
        if i[a] is not None and i[n] and i[a] >= 1:
            if i[a] > i[n] or i[a] != int(i[a]):
                return None
            i[a] = i[a] / i[n]
    return i


def plausible(i):
    return (all(i[r] is not None for r in ('n1', 'a1', 'n2', 'a2')) and i['n1'] >= 10 and i['n2'] >= 10
            and i['n1'] == int(i['n1']) and i['n2'] == int(i['n2']) and 0 < i['a1'] < 1 and 0 < i['a2'] < 1
            and (i['alpha'] is None or i['alpha'] in tt.ALPHAS))


def z_of(p1, p2, n1, n2, pbar):
    return (p1 - p2) / math.sqrt(pbar * (1 - pbar) * (1 / n1 + 1 / n2))


def test(i, seed, light=False):
    tail = tt.tail_of(seed)
    if tail is None or i['alpha'] is None:
        return None
    S = _S if not light else _Light
    n1, p1, n2, p2 = i['n1'], i['a1'], i['n2'], i['a2']
    pbar = (n1 * p1 + n2 * p2) / (n1 + n2)
    z = z_of(p1, p2, n1, n2, pbar)
    r1, r2 = rhu(p1, 3), rhu(p2, 3)
    pbar_r = (n1 * r1 + n2 * r2) / (n1 + n2)
    stats = [(z, S.norm, 'tech'),
             (z_of(p1, p2, n1, n2, rhu(pbar, 3)), S.norm, 'weighted estimate rounded to 3 places'),
             (z_of(r1, r2, n1, n2, rhu(pbar_r, 3)), S.norm, 'proportions and weighted estimate rounded to 3 places'),
             (z_of(r1, r2, n1, n2, pbar_r), S.norm, 'proportions rounded to 3 places'),
             (z_of(r1, r2, n1, n2, rhu(pbar, 3)), S.norm, 'proportions and the weighted estimate each rounded to 3 places')]
    return {'tail': tail, 'alpha': i['alpha'], 'stats': stats, 'crit': [(S.norm, 'tech')],
            'pstats': [(rhu(v, 2), S.norm, r + ', statistic rounded to 2 places') for v, _, r in stats[1:]],
            'extras': {'pbar': [(pbar, 'tech'), (pbar_r, 'from the rounded proportions')],
                       'phat': [((p1, p2), 'tech')]}}


def score(i, seed):
    return tt.score(test(i, seed, light=True), seed)


def grade(i, seed):
    return tt.grade(test(i, seed), seed)
