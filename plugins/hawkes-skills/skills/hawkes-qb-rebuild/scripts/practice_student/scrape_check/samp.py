"""Sampling distribution of the sample mean (SAMPMEAN) and of the sample proportion
(SAMPPROP): the probability that the sample mean or proportion falls in a region.

The stem gives the population (mean and standard deviation or variance, or the
proportion); the part gives the sample size and the region."""
import math
import re

from scipy import stats

from harness import key_numbers, match_value, numbers, rhu, stem

EXES = ['SAMPMEAN', 'SAMPPROP']
ROLES = ['mu', 'sd']
OPTIONAL = ['sd']                          # SAMPPROP has only the proportion
CONTEXT = {
    'mu': [(r'(mean|average|proportion|percent|true proportion)[^.]{0,40}(of|is|be)\s*$', None, 3)],
    'sd': [(r'(standard deviation|variance)( of| is)?\s*$', None, 4)],
}


def part_text(p):
    return p['desc'] or p['qd'] or ''


def is_prop(seed):
    return seed.get('_exe') == 'SAMPPROP'


def prepare(i, seed):
    i = dict(i)
    if is_prop(seed):
        i['sd'] = None
        return i if 0 < i['mu'] < 1 else None
    if i['sd'] is None or i['sd'] <= 0:
        return None
    if re.search(r'variance', stem(seed), re.I) and not re.search(r'standard deviation', stem(seed), re.I):
        i['sd'] = math.sqrt(i['sd'])
    return i


def plausible(i):
    return True


def region(text):
    """(kind, numbers after the sample size) read from the part."""
    t = text.lower()
    nums = numbers(text)
    if len(nums) < 2:
        return None
    from harness import contexts
    ctx = contexts(text)
    # the sample size: "If 65 babies are sampled", "a sample of 50", "if 50 horses are sampled"
    idx = 0
    for k, (before, after) in enumerate(ctx):
        if re.search(r'(\bif|sample of|size|sample of size)\s*$', before) or \
                re.search(r'^\s*[a-z \-]{0,30}\b(are|is|were)\s+(randomly\s+)?(sampled|selected|chosen|tested)', after):
            idx = k
            break
    n = nums[idx]
    rest = [v for k, v in enumerate(nums) if k != idx]
    cw = re.search(r'(be|is|are|was) (less than|below|lower than|smaller than|fewer than|under|greater than|more than|above|exceed|over|higher than|between)|differ|within', t)
    if cw:                                     # "more than 6 feet tall will be less than 48 %": the bound follows the comparison
        after = [v for v in numbers(text[cw.start():]) if v != n or 'sample' not in text[cw.start():].lower()]
        if after:
            rest = after
    if re.search(r'differ[^?]*by (more than|greater than|at least)', t):
        return n, 'outside', rest[:1]
    if re.search(r'differ[^?]*by (less than|at most|no more than)|within', t):
        return n, 'inside', rest[:1]
    if re.search(r'between', t) and len(rest) >= 2:
        return n, 'between', rest[:2]
    if re.search(r'(less than|below|lower than|smaller than|fewer than|under)', t):
        return n, 'below', rest[:1]
    if re.search(r'(greater than|more than|above|exceed|over|higher than)', t):
        return n, 'above', rest[:1]
    return None


def probability(i, seed, p, round_z=None):
    r = region(part_text(p))
    if r is None:
        return None
    n, kind, b = r
    if is_prop(seed):
        se = math.sqrt(i['mu'] * (1 - i['mu']) / n)
    else:
        se = i['sd'] / math.sqrt(n)
    mu = i['mu']

    def z(x):
        v = (x - mu) / se
        return round(v, round_z) if round_z is not None else v

    def zd(d):
        v = d / se
        return round(v, round_z) if round_z is not None else v
    N = stats.norm
    if kind == 'below':
        return N.cdf(z(b[0]))
    if kind == 'above':
        return N.sf(z(b[0]))
    if kind == 'between':
        lo, hi = sorted(b)
        return N.cdf(z(hi)) - N.cdf(z(lo))
    if kind == 'outside':
        return 2 * N.sf(zd(b[0]))
    if kind == 'inside':
        return 1 - 2 * N.sf(zd(b[0]))


def table_probability(i, seed, p, down=False):
    """The table route: z rounded to two places and each area read to four places.
    down=True rounds a z sitting exactly on a 5 at the third place down."""
    r = region(part_text(p))
    if r is None:
        return None
    n, kind, b = r
    se = math.sqrt(i['mu'] * (1 - i['mu']) / n) if is_prop(seed) else i['sd'] / math.sqrt(n)

    def zr(zz):
        zz = round(zz, 9)
        if down and abs(abs(zz) * 100 - math.floor(abs(zz) * 100) - 0.5) < 1e-6:
            return math.copysign(math.floor(abs(zz) * 100) / 100, zz)
        return rhu(zz, 2)
    A = lambda zz: rhu(stats.norm.cdf(zr(zz)), 4)
    mu = i['mu']
    if kind == 'below':
        return A((b[0] - mu) / se)
    if kind == 'above':
        return round(1 - A((b[0] - mu) / se), 4)
    if kind == 'between':
        lo, hi = sorted(b)
        return round(A((hi - mu) / se) - A((lo - mu) / se), 4)
    if kind == 'outside':
        return round(2 * (1 - A(b[0] / se)), 4)
    if kind == 'inside':
        return round(1 - 2 * (1 - A(b[0] / se)), 4)


def score(i, seed):
    s = 0
    for p in seed['parts']:
        kn = key_numbers(p['key'])
        if not kn:
            continue
        for v in (probability(i, seed, p), table_probability(i, seed, p)):
            if v is not None and match_value(v, kn[-1][0], kn[-1][1]):
                s += 1
                break
    return s


def grade(i, seed):
    out = []
    for p in seed['parts']:
        kn = key_numbers(p['key'])
        if not kn:
            out.append(('skip', p['key'][:60]))
            continue
        kv, kp = kn[-1]
        v = probability(i, seed, p)
        if v is None:
            out.append(('skip', 'region not read: ' + part_text(p)[:80]))
            continue
        if match_value(v, kv, kp):
            out.append(('match', ''))
            continue
        t = table_probability(i, seed, p)
        d = table_probability(i, seed, p, down=True)
        if d is not None and d != t and match_value(d, kv, kp):
            out.append(('live-rounding', f'key {p["key"]} rounds a z that ends in 5 down; half up gives {t}, technology {v:.4f}'))
            continue
        if t is not None and match_value(t, kv, kp):
            out.append(('table-only', f'key {p["key"]} is the z-table value; technology gives {v:.4f}'))
            continue
        if abs(v - kv) <= 1.5 * 10 ** -kp:
            out.append(('off-by-one', f'key {p["key"]}; technology gives {v:.5f}'))
            continue
        out.append(('mismatch', f'key {p["key"]}; probability {v:.5f}, table {t}'))
    return out
