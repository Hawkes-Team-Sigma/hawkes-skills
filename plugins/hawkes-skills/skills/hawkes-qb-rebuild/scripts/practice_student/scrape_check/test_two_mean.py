"""Two independent means: z with known population standard deviations (HYPTLARG) and t with
sample standard deviations (HYPTSMAL; pooled when the stem says the variances are equal,
otherwise Welch, with the smaller n - 1 as the by-hand degrees of freedom)."""
import math
import re

from scipy import stats as _S


class _Light:
    norm = None

    @staticmethod
    def t(df):
        return None

import twotest as tt
from harness import rhu, stem

EXES = ['HYPTLARG', 'HYPTSMAL']
ROLES = ['n1', 'x1', 's1', 'n2', 'x2', 's2', 'alpha']
OPTIONAL = ['alpha', 'n2']
CONTEXT = {
    'n1': [(r'(sample of|survey of|group of)\s*$', None, 2)], 'n2': [(r'(sample of|survey of|group of)\s*$', None, 2)],
    'x1': [(r'(mean|average)[^.]{0,60}(of|is)\s*\$?\s*$', None, 2)], 'x2': [(r'(mean|average)[^.]{0,60}(of|is)\s*\$?\s*$', None, 2)],
    's1': [(r'(standard deviation)[^.]{0,40}(of|is|be)\s*\$?\s*$', None, 2)], 's2': [(r'(standard deviation)[^.]{0,40}(of|is|be)\s*\$?\s*$', None, 2)],
    'alpha': [(r'(level of significance|significance level|α =|at the)[^.]{0,10}$', None, 3), (None, r'^\s*level', 3)],
}
source = tt.source


def prepare(i, seed):
    i = dict(i)
    if i['n2'] is None:
        i['n2'] = i['n1']
    if i['alpha'] is None:
        i['alpha'] = tt.alpha_of(stem(seed))
    return i


def plausible(i):
    return (all(i[r] is not None for r in ('n1', 'x1', 's1', 'n2', 'x2', 's2')) and i['n1'] >= 2 and i['n2'] >= 2
            and i['n1'] == int(i['n1']) and i['n2'] == int(i['n2']) and i['s1'] > 0 and i['s2'] > 0
            and (i['alpha'] is None or i['alpha'] in tt.ALPHAS) and i['x1'] != i['x2'])


def test(i, seed, light=False):
    tail = tt.tail_of(seed)
    if tail is None or i['alpha'] is None:
        return None
    S = _S if not light else _Light
    n1, x1, s1, n2, x2, s2 = (i[r] for r in ('n1', 'x1', 's1', 'n2', 'x2', 's2'))
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    if seed.get('_exe') == 'HYPTLARG':
        z = (x1 - x2) / math.sqrt(v1 + v2)
        return {'tail': tail, 'alpha': i['alpha'], 'stats': [(z, S.norm, 'tech')], 'crit': [(S.norm, 'tech')]}
    text = stem(seed).lower()
    if re.search(r'variances are equal|equal (population )?variances', text) and not re.search(r'not equal', text):
        df = n1 + n2 - 2
        sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df
        t = (x1 - x2) / math.sqrt(sp2 * (1 / n1 + 1 / n2))
        tr = (x1 - x2) / (rhu(math.sqrt(sp2), 3) * math.sqrt(1 / n1 + 1 / n2))
        return {'tail': tail, 'alpha': i['alpha'], 'stats': [(t, S.t(df), 'tech'),
                (tr, S.t(df), 'pooled standard deviation rounded to 3 places')],
                'pstats': [(rhu(tr, 3), S.t(df), 'statistic from the rounded pooled standard deviation')],
                'crit': [(S.t(df), 'tech')]}
    t = (x1 - x2) / math.sqrt(v1 + v2)
    df = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    dfm = min(n1, n2) - 1
    return {'tail': tail, 'alpha': i['alpha'], 'stats': [(t, S.t(df), 'tech')],
            'pstats': [(t, S.t(dfm), 'smaller n - 1 degrees of freedom'), (t, S.t(math.floor(df)), 'Welch df rounded down'),
                       (rhu(t, 3), S.t(dfm), 'statistic rounded to 3 places and the smaller n - 1 df'),
                       (rhu(t, 3), S.t(df), 'statistic rounded to 3 places')],
            'crit': [(S.t(df), 'tech'), (S.t(math.floor(df)), 'Welch df rounded down'), (S.t(dfm), 'smaller n - 1 df')]}


def score(i, seed):
    return tt.score(test(i, seed, light=True), seed)


def grade(i, seed):
    return tt.grade(test(i, seed), seed)
