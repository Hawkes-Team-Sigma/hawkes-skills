"""Paired (dependent) samples t test (HTDEPEND). The data come from the two rows of the
table; d is oriented by the stem's "Let d = (A) - (B)"."""
import math
import re
import statistics

from scipy import stats as S

import twotest as tt
from harness import numbers, rhu, stem

EXES = ['HTDEPEND']
ROLES = []
OPTIONAL = []
source = tt.source
LATER = {'after', 'with', 'new', 'post', 'second', 'later', 'final'}
EARLIER = {'before', 'without', 'old', 'prior', 'first', 'pre', 'initial'}


def group(text):
    words = re.findall(r'[a-z]+', text.lower())
    for w in words:
        if w in LATER:
            return 'later'
        if w in EARLIER:
            return 'earlier'
    return None


def rows(text):
    out = []
    for line in text.split('\n'):
        if '|' not in line:
            continue
        cells = [c.strip() for c in line.split('|') if c.strip()]
        vals = [numbers(c)[0] for c in cells[1:] if numbers(c)]
        if len(vals) >= 3 and vals != list(range(1, len(vals) + 1)):
            out.append((cells[0], vals))
    return out


def prepare(i, seed):
    text = stem(seed)
    rs = rows(text.split('Copy Data')[0])
    if len(rs) != 2 or len(rs[0][1]) != len(rs[1][1]):
        return None
    (l1, a), (l2, b) = rs
    m = re.search(r'Let d = \(([^)]*)\) - \(([^)]*)\)', text)
    flip = False
    if m:
        first = m.group(1)
        g, g1, g2 = group(first), group(l1), group(l2)
        if g and g1 and g2 and g1 != g2:
            flip = g != g1
        else:
            w = set(re.findall(r'[a-z0-9]+', first.lower()))
            o1 = len(w & set(re.findall(r'[a-z0-9]+', l1.lower())))
            o2 = len(w & set(re.findall(r'[a-z0-9]+', l2.lower())))
            flip = o2 > o1
    d = [y - x for x, y in zip(a, b)] if flip else [x - y for x, y in zip(a, b)]
    return {'d': d, 'alpha': tt.alpha_of(text), 'flip': flip}


def plausible(i):
    return True


def sd_places(seed):
    for p in seed['parts']:
        if 'paired differences' in (p['desc'] or ''):
            m = re.search(r'Round your answer to (one|two|three) decimal', p['desc'])
            if m:
                return {'one': 1, 'two': 2, 'three': 3}[m.group(1)]
    return None


def test(i, seed):
    tail = tt.tail_of(seed)
    if i is None or tail is None or i['alpha'] is None:
        return None
    d = i['d']
    n = len(d)
    dbar, sd = statistics.mean(d), statistics.stdev(d)
    if sd == 0:
        return None
    t = dbar / (sd / math.sqrt(n))
    dist = S.t(n - 1)
    st = [(t, dist, 'tech')]
    k = sd_places(seed)
    for r in ([k] if k else []) + [1, 2, 3]:
        st.append((dbar / (rhu(sd, r) / math.sqrt(n)), dist, f'standard deviation of the differences rounded to {r} places'))
        st.append((rhu(dbar, r) / (rhu(sd, r) / math.sqrt(n)), dist, f'mean and standard deviation of the differences rounded to {r} places'))
        for a in (2, 3, 4):
            st.append((rhu(dbar, a) / (rhu(sd, r) / math.sqrt(n)), dist, f'mean of the differences rounded to {a} places and standard deviation to {r}'))
    return {'tail': tail, 'alpha': i['alpha'], 'stats': st, 'crit': [(dist, 'tech')],
            'pstats': [(rhu(v, 3), dist, r + ', statistic rounded to 3 places') for v, _, r in st],
            'extras': {'sdd': [(sd, 'tech')]}}


def score(i, seed):
    return tt.score(test(i, seed), seed)


def grade(i, seed):
    return tt.grade(test(i, seed), seed)
