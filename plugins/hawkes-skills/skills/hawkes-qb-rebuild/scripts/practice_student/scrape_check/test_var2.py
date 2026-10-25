"""F test for two population variances (HYPTVAR): F = s1^2 / s2^2 with (n1 - 1, n2 - 1) df."""
import math

from scipy import stats as _S

import twotest as tt
from harness import rhu


class _Light:
    @staticmethod
    def f(a, b):
        return None


EXES = ['HYPTVAR']
ROLES = ['n1', 'v1', 'n2', 'v2', 'alpha']
OPTIONAL = ['n1', 'v1', 'n2', 'v2', 'alpha']
CONTEXT = {
    'n1': [(r'n_1 =\s*$', None, 5), (r'sample of\s*$', None, 1)], 'n2': [(r'n_2 =\s*$', None, 5), (r'sample of\s*$', None, 1)],
    'v1': [(r's_1sq =\s*$', None, 5), (r'\bis\s*$', None, 1)], 'v2': [(r's_2sq =\s*$', None, 5), (r'\bis\s*$', None, 1)],
    'alpha': [(r'(α =|level of significance|significance level of|using a)\s*$', None, 5)],
}
source = tt.source
WORDS = ['variance', 'standard deviation']


def prepare(i, seed):
    i = dict(i)
    text = source(seed)
    if i['alpha'] is None:
        i['alpha'] = tt.alpha_of(text)
    for r in ('v1', 'v2'):
        if i[r] is not None and tt.word_before(text, i[r], WORDS) == 'standard deviation':
            i[r] = i[r] ** 2
    return i


def plausible(i):
    if any(i[r] is None for r in ('n1', 'v1', 'n2', 'v2')):
        return all(i[r] is None for r in ('n1', 'v1', 'n2', 'v2'))
    return (i['n1'] >= 2 and i['n2'] >= 2 and i['n1'] == int(i['n1']) and i['n2'] == int(i['n2'])
            and i['v1'] > 0 and i['v2'] > 0 and (i['alpha'] is None or i['alpha'] in tt.ALPHAS))


def test(i, seed, light=False):
    S = _Light if light else _S
    if i['n1'] is None:
        return {'tail': tt.tail_of(seed), 'alpha': 0.05, 'stats': [], 'crit': [], 'hypothesis-only': True}
    tail = tt.tail_of(seed)
    if tail is None:
        kinds = {tt.kind_of(p) for p in seed['parts']}
        if kinds <= {None, 'stat'}:
            tail = 'two'
        else:
            return None
    a = i['alpha'] if i['alpha'] is not None else 0.05
    F = i['v1'] / i['v2']
    dist = S.f(i['n1'] - 1, i['n2'] - 1)
    return {'tail': tail, 'alpha': a, 'stats': [(F, dist, 'tech')], 'crit': [(dist, 'tech')],
            'pstats': [(rhu(F, 4), dist, 'statistic rounded to 4 places'), (rhu(F, 3), dist, 'statistic rounded to 3 places'),
                       (rhu(F, 2), dist, 'statistic rounded to 2 places')]}


def score(i, seed):
    T = test(i, seed, light=True)
    if T is None or T.get('hypothesis-only'):
        return 0
    return tt.score(T, seed)


def grade(i, seed):
    T = test(i, seed)
    if T is not None and T.get('hypothesis-only'):
        return [('match', '') if tt.kind_of(p) == 'hyp' and T['tail'] else ('skip', p['key'][:40]) for p in seed['parts']]
    return tt.grade(T, seed)
