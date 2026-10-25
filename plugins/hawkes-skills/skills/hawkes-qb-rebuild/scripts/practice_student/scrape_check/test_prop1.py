"""Hypothesis test for one population proportion (z test). BEG3 HYPPROPZ / HYPPROPP and the
same programs in DBS2 and DIS4. Shares the part grading with the one-mean test."""
import math

from scipy import stats

import test_mean1 as base
from harness import rhu, stem

EXES = ['HYPPROPZ', 'HYPPROPP']
ROLES = ['p0', 'n', 'phat', 'alpha']
OPTIONAL = ['alpha']
CONTEXT = {
    'n': [(r'(sample of|samples? of|survey of|surveyed|poll of|random sample of)\s*$', None, 4)],
    'phat': [(r'(found that|shows that|revealed that|showed that|found|of whom)\s*$', None, 3)],
    'p0': [(r'(reports that|claims that|states that|told that|is over|more than|less than|below|above)\s*$', None, 3)],
    'alpha': [(r'(level of significance of|at the)\s*$', None, 4), (None, r'^\s*level', 3)],
}


def prepare(i, seed):
    i = dict(i)
    if i['phat'] > 1:                       # a count: "found that 70 were uninsured"
        if i['phat'] > i['n']:
            return None
        i['phat'] = i['phat'] / i['n']
    i['mu0'] = i['p0']                     # the null value, for the shared hypothesis check
    return i


def plausible(i):
    return ((i['alpha'] is None or i['alpha'] in base.ALPHAS) and 0 < i['p0'] < 1 and 0 <= i['phat'] <= 1 and i['n'] >= 10
            and i['n'] == int(i['n']) and i['p0'] != i['phat'])


def quantities(i, tail, round_stat=None):
    n, ph, p0 = i['n'], i['phat'], i['p0']
    a = i['alpha'] if i['alpha'] is not None else 0.05
    stat = (ph - p0) / math.sqrt(p0 * (1 - p0) / n)
    if round_stat is not None:
        stat = rhu(stat, round_stat)
    q = {'stat': stat, 'alpha': a}
    dist = stats.norm
    if tail == 'two':
        crit, p = dist.ppf(1 - a / 2), 2 * dist.sf(abs(stat))
    elif tail == 'left':
        crit, p = dist.ppf(a), dist.cdf(stat)
    else:
        crit, p = dist.ppf(1 - a), dist.sf(stat)
    q.update(crit_z=crit, p_z=p, crit_t=crit, p_t=p)
    return q


base.quantities = quantities
base.population_sd = lambda text: True        # a proportion test always uses z


def score(i, seed):
    return base.score(i, seed)


def grade(i, seed):
    return base.grade(i, seed)
