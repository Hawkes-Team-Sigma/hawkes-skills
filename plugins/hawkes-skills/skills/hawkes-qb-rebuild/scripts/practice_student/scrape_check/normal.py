"""Normal distribution: probability of a region for X ~ N(mu, sigma) (NORMDIST), area under
the standard normal curve (READNORM), and the z-score of a value (INTRONORM)."""
import math
import re

from scipy import stats

from harness import contexts, key_numbers, match_value, numbers, rhu, stem

EXES = ['NORMDIST', 'READNORM', 'INTRONORM']
ROLES = ['mu', 'sd', 'a', 'b']
OPTIONAL = ['mu', 'sd', 'b']
CONTEXT = {
    'mu': [(r'(mean|average|μ)[^.]{0,50}(of|is|=)\s*$', None, 4)],
    'sd': [(r'(standard deviation|σ)[^.]{0,40}(of|is|=)\s*$', None, 4)],
    'a': [(r'(less than|more than|greater than|between|exceed|over|under|below|above|at least|at most|z =|x =|than)\s*$', None, 2)],
    'b': [(r'\band\s*$|z =\s*$', None, 2)],
}


def source(seed):
    p = seed['parts'][0]
    return (p['q'] or '') + ' ' + (p['desc'] or '') if p['desc'] and p['desc'] not in (p['q'] or '') else (p['q'] or p['qd'])


def prepare(i, seed):
    i = dict(i)
    if seed.get('_exe') == 'READNORM':
        i['mu'], i['sd'] = 0.0, 1.0
    elif i['sd'] is None or i['mu'] is None or i['sd'] <= 0:
        return None
    if re.search(r'variance', source(seed), re.I) and not re.search(r'standard deviation', source(seed), re.I):
        i['sd'] = math.sqrt(i['sd'])
    return i


def plausible(i):
    return i['sd'] is not None and i['sd'] > 0


def kind_of(text):
    t = text.lower()
    if re.search(r'to the left of[^?]{0,80}and to the right of', t) or re.search(r'outside|less than[^?]{0,80}or (more|greater) than', t):
        return 'outside'
    if 'between' in t:
        return 'between'
    if re.search(r'standard score|z -score of|z-score of|z score of', t):
        return 'zscore'
    if re.search(r'to the left of|less than|below|under\s+-?\d|at most|fewer than|lower than|shorter than|no more than', t):
        return 'below'
    if re.search(r'to the right of|more than|greater than|above|exceed|over|at least|longer than|higher than', t):
        return 'above'
    return None


def value(i, kind, route='tech'):
    mu, sd, a, b = i['mu'], i['sd'], i['a'], i['b']
    z = lambda x: (x - mu) / sd
    if route == 'table':
        F = lambda x: rhu(stats.norm.cdf(rhu(z(x), 2)), 4)
    else:
        F = lambda x: stats.norm.cdf(z(x))
    if kind == 'zscore':
        return z(a)
    if kind == 'below':
        return F(a)
    if kind == 'above':
        return 1 - F(a)
    if kind in ('between', 'outside'):
        if b is None:
            return None
        lo, hi = sorted((a, b))
        inside = F(hi) - F(lo)
        return inside if kind == 'between' else 1 - inside


def question_text(seed, p):
    t = (p['desc'] or '') + ' ' + (p['q'] or '')
    return t


def score(i, seed):
    s = 0
    for p in seed['parts']:
        kn = key_numbers(p['key'])
        k = kind_of(question_text(seed, p))
        if not kn or k is None:
            continue
        for route in ('tech', 'table'):
            v = value(i, k, route)
            if v is not None and match_value(v, kn[0][0], kn[0][1]):
                s += 1
                break
    return s


def grade(i, seed):
    out = []
    for p in seed['parts']:
        kn = key_numbers(p['key'])
        k = kind_of(question_text(seed, p))
        if not kn or k is None or (p['key'].startswith('Correct Graph')):
            out.append(('skip', p['key'][:60]))
            continue
        kv, kp = kn[0]
        v = value(i, k)
        if v is None:
            out.append(('skip', 'no second bound'))
            continue
        if match_value(v, kv, kp):
            out.append(('match', ''))
            continue
        t = value(i, k, 'table')
        if t is not None and match_value(t, kv, kp):
            out.append(('table-only', f'key {p["key"]} is the z-table value; technology gives {v:.4f}'))
            continue
        if abs(v - kv) <= 1.5 * 10 ** -kp:
            out.append(('off-by-one', f'key {p["key"]}; technology gives {v:.5f}'))
            continue
        out.append(('mismatch', f'key {p["key"]}; {k} {v:.5f}, table {t}'))
    return out
