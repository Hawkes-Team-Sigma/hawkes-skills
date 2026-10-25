"""One-sample estimation: confidence interval for a mean with s (ESTMNSML, t) or with sigma
(ESTMEAN, z), for a proportion (ESTPROP), for a variance or standard deviation (ESTVAR), and
the sample sizes for a mean and a proportion. ESTPRO (which method) is not numeric: skipped.

The role search assigns the stem numbers; the confidence level, data lists and label digits
are taken out of the text first. The roles depend on the program, so source() sets them."""
import math
import re

from scipy import stats

import cilib
from cilib import conf_level, judge, z_tech, z_table, z_table_alt, t_tech
from harness import rhu

EXES = ['ESTMNSML', 'ESTPROP', 'ESTMEAN', 'ESTVAR', 'ESTPRO']
ROLES = []
OPTIONAL = []
CONTEXT = {
    'n': [(r'(sample of|samples? of|for|examines|of)\s*$', None, 2), (r'(n =)\s*$', None, 5)],
    'xbar': [(r'(mean|average)[^.]{0,40}(of|is|was|be)\s*\$?\s*$', None, 3)],
    'sd': [(r'(standard deviation|variance|σ)[^.]{0,30}(of|is|be|=)\s*\$?\s*$', None, 3)],
    'E': [(r'(error of|error of at most|error of no more than|within)\s*\$?\s*$', None, 4)],
    'p': [(r'(estimated to be|proportion was|was estimated to be)\s*$', None, 4)],
    'v': [(r'(variance|standard deviation|s²|s)\s*(of|is|=)?\s*$', None, 3)],
}

PLAN = {
    'ESTMNSML': (['n', 'xbar', 'sd'], ['n', 'xbar', 'sd']),
    'ESTMEAN': (['n', 'xbar', 'sd', 'E'], ['n', 'xbar', 'E']),
    'ESTPROP': (['p', 'E', 'n', 'x', 'comp'], ['p', 'E', 'n', 'x', 'comp']),
    'ESTVAR': (['n', 'v'], ['n', 'v']),
    'ESTPRO': ([], []),
}


def clean(seed):
    t = cilib.strip_copy(cilib.all_text(seed))
    t = re.sub(r'\bs 2 =', 's² =', t)
    t = cilib.drop_conf(t)
    if cilib.data_list(cilib.all_text(seed)):
        t = '\n'.join(l for l in t.split('\n') if not re.match(r'^[\s\d.,$\-−]+$', l) or l.count(',') < 2)
        t = re.sub(r':\s*[\d.,\s$\-−]+$', ': DATA', t, flags=re.M)
    return t


def source(seed):
    global ROLES, OPTIONAL
    exe = seed.get('_exe')
    ROLES, OPTIONAL = PLAN.get(exe, ([], []))
    t = clean(seed)
    if exe == 'ESTPROP' and re.search(r'Suppose a sample of', t):
        t = t + '\nFLAGS 0 1'            # the 'comp' role: does the count name the complement?
    return t


def prepare(i, seed):
    i = dict(i)
    exe = seed.get('_exe')
    txt = cilib.all_text(seed)
    i['c'] = conf_level(txt)
    i['data'] = cilib.data_list(txt)
    low = txt.lower()
    if exe == 'ESTMEAN' and i.get('sd') is not None:
        if re.search(r'variance', low) and not re.search(r'standard deviation', low):
            i['sd'] = math.sqrt(i['sd'])
    if exe == 'ESTPROP':
        if i.get('comp') not in (None, 0.0, 1.0):
            return None
        if i.get('x') is not None and i.get('n') is not None:
            if i['x'] > i['n'] or i['n'] != int(i['n']):
                return None
    return i


def plausible(i):
    n = i.get('n')
    if n is not None and (n != int(n) or n < 2):
        return False
    for k in ('sd', 'E', 'v'):
        if i.get(k) is not None and i[k] <= 0:
            return False
    if i.get('p') is not None and not 0 < i['p'] < 1:
        return False
    if i.get('E') is not None and i.get('p') is not None and i['E'] >= 0.5:
        return False
    return True


def kind_of(p, seed):
    t = (cilib.part_text(p) + ' ' + (p.get('q') or '')).lower()
    d = cilib.part_text(p).lower().strip() or t
    if 'select your answer' in d or (p['key'] or '').startswith('Display'):
        return 'concept'
    if re.search(r'critical value', d):
        return 'crit'
    if re.search(r'sample mean for the given', d):
        return 'mean'
    if re.search(r'sample standard deviation for the given', d):
        return 'sd'
    if re.search(r'how large|minimum sample size|minimum number|sample size', d) or \
            (not cilib.part_text(p).strip() and re.search(r'how large|minimum sample size|minimum number', t)):
        return 'size'
    if re.search(r'point estimate|estimate the proportion|best point estimate', d) or \
            (not cilib.part_text(p).strip() and re.search(r'best point estimate', t)):
        return 'point'
    if re.search(r'confidence interval|construct|determine the', d) or re.search(r'construct', t):
        return 'ci'
    return None


def table_rows(df):
    """The chi-square table's nearest rows: every df to 30, then 40, 50, ... 100."""
    if df <= 30:
        return [df]
    rows = [30, 40, 50, 60, 70, 80, 90, 100]
    d = min(abs(r - df) for r in rows)
    return [r for r in rows if abs(r - df) == d]


def _ci(center, E):
    return (center - E, center + E)


def values(i, seed, p, kind):
    """{route: value} for one part; the first route is technology."""
    exe = seed.get('_exe')
    c = i.get('c')
    if exe == 'ESTMNSML':
        data = i.get('data')
        if data:
            n, xb, s = len(data), cilib.mean(data), cilib.sd(data)
        else:
            n, xb, s = i.get('n'), i.get('xbar'), i.get('sd')
        if None in (n, xb, s):
            return None
        if kind == 'mean':
            return {'tech': xb}
        if kind == 'sd':
            return {'tech': s}
        t = t_tech(c, n - 1)
        if kind == 'crit':
            return {'tech': t}
        if kind == 'ci':
            out = {'tech': _ci(xb, t * s / math.sqrt(n)), 'table t': _ci(xb, rhu(t, 3) * s / math.sqrt(n))}
            pl = cilib.places_asked(cilib.part_text(p))
            if pl is None:
                pl = cilib.places_asked(cilib.all_text(seed))
            if data and pl is not None:
                out['rounded mean and s'] = _ci(rhu(xb, pl), rhu(t, 3) * rhu(s, pl) / math.sqrt(n))
            return out
        return None
    if exe == 'ESTMEAN':
        s, E = i.get('sd'), i.get('E')
        if kind == 'size':
            if s is None or E is None:
                return None
            f = lambda z: math.ceil(round((z * s / E) ** 2, 9))
            return {'tech': f(z_tech(c)), 'table z': f(z_table(c)), 'table z (3 places)': f(z_table_alt(c))}
        if kind == 'ci':
            n, xb = i.get('n'), i.get('xbar')
            if None in (n, xb, s):
                return None
            f = lambda z: _ci(xb, z * s / math.sqrt(n))
            return {'tech': f(z_tech(c)), 'table z': f(z_table(c)), 'table z (3 places)': f(z_table_alt(c))}
        return None
    if exe == 'ESTPROP':
        if kind == 'size':
            E = i.get('E')
            if E is None:
                return None
            pp = i['p'] if i.get('p') is not None else 0.5
            f = lambda z: math.ceil(round(z * z * pp * (1 - pp) / E ** 2, 9))
            return {'tech': f(z_tech(c)), 'table z': f(z_table(c)), 'table z (3 places)': f(z_table_alt(c))}
        n, x = i.get('n'), i.get('x')
        if n is None or x is None:
            return None
        ph = x / n
        if i.get('comp') == 1:
            ph = 1 - ph
        if kind == 'point':
            return {'tech': ph}
        if kind == 'ci':
            f = lambda z, q: _ci(q, z * math.sqrt(q * (1 - q) / n))
            return {'tech': f(z_tech(c), ph), 'table z': f(z_table(c), ph),
                    'table z, p-hat to 3 places': f(z_table(c), rhu(ph, 3)),
                    'p-hat to 3 places': f(z_tech(c), rhu(ph, 3)),
                    'table z (3 places), p-hat to 3 places': f(z_table_alt(c), rhu(ph, 3))}
        return None
    if exe == 'ESTVAR':
        txt = cilib.all_text(seed).lower()
        data = i.get('data')
        n, v = i.get('n'), i.get('v')
        stem = (seed['parts'][0].get('q') or '').lower()
        given_var = bool(re.search(r'variance (?:of|is|was)\s*\$?\s*\d|variance of the sample|s 2 =|s² =', stem))
        if data:
            n, v, given_var = len(data), cilib.sd(data) ** 2, True
        if kind == 'size':
            return size_for_spread(txt)
        if kind == 'point':
            if v is None:
                return None
            d = cilib.part_text(p).lower().strip() or txt
            want_sd = bool(re.search(r'estimate for the population.?s? standard deviation', d)) or \
                ('standard deviation' in d and 'variance' not in d.split('point estimate')[-1])
            var = v if given_var else v * v
            return {'tech': math.sqrt(var) if want_sd else var}
        if c is None or n is None:
            return None
        a = 1 - c
        R, L = stats.chi2.ppf(1 - a / 2, n - 1), stats.chi2.ppf(a / 2, n - 1)
        if kind == 'crit':
            return {'tech': (R, L)}
        if kind == 'ci':
            if v is None:
                return None
            var = v if given_var else v * v
            d = (cilib.part_text(p) + ' ' + txt).lower()
            want_sd = 'standard deviation' in d.split('construct')[-1] if 'construct' in d else 'standard deviation' in d
            f = lambda r, l: ((n - 1) * var / r, (n - 1) * var / l)
            out = {'tech': f(R, L), 'table chi-square': f(rhu(R, 3), rhu(L, 3))}
            for k, df in enumerate(table_rows(n - 1)):
                if df != n - 1:
                    out['chi-square table row df %d' % df] = f(rhu(stats.chi2.ppf(1 - a / 2, df), 3), rhu(stats.chi2.ppf(a / 2, df), 3))
            if want_sd:
                out = {k: tuple(math.sqrt(x) for x in w) for k, w in out.items()}
            return out
        return None
    return None


# BEG3 Tables 8.5.1 and 8.5.2: minimum sample size for s^2 (or s) to be within a percent of
# sigma^2 (or sigma). The keys are these table values (author, 2026-10-25: grade by the table
# and accept technology).
SIZE_TABLE = {
    'variance': {1: (77209, 133450), 5: (3150, 5459), 10: (807, 1403), 20: (212, 370), 30: (99, 173),
                 40: (58, 102), 50: (39, 69)},
    'sd': {1: (19206, 33220), 5: (769, 1337), 10: (193, 337), 20: (49, 86), 30: (22, 39), 40: (13, 23),
           50: (9, 15)},
}


def size_exact(d, conf, sd):
    """The technology route (the Hawkes Tool's Minimum Sample Size page, and the formula
    route in the other tools): the smallest n for which P(chi-square > (n - 1)(1 + d)^2),
    with n - 1 degrees of freedom, is at most (1 - c)/2 ((1 + d) for a variance). It gives
    every value in BEG3 Tables 8.5.1 and 8.5.2 except s within 1% at 99%: 33,219, table
    33,220."""
    f = (1 + d) ** 2 if sd else 1 + d
    a = (1 - conf) / 2
    lo, hi = 2, 10 ** 6
    while lo < hi:
        m = (lo + hi) // 2
        if stats.chi2.sf((m - 1) * f, m - 1) <= a:
            hi = m
        else:
            lo = m + 1
    return lo


def size_for_spread(txt):
    m = re.search(r'(\d+)\s*%\s*confident', txt)
    w = re.search(r'within\s*(\d+)\s*%\s*of the population.?s?\s*(standard deviation|variance)', txt)
    if not (m and w):
        return None
    conf, d, what = int(m.group(1)), int(w.group(1)), w.group(2)
    sd = what == 'standard deviation'
    row = SIZE_TABLE['sd' if sd else 'variance'].get(d)
    out = {'tech': size_exact(d / 100, conf / 100, sd)}
    if row and conf in (95, 99):
        out['book table (BEG3 Tables 8.5.1 and 8.5.2)'] = row[0 if conf == 95 else 1]
    return out


def score(i, seed):
    s = 0
    for p in seed['parts']:
        k = kind_of(p, seed)
        if k in (None, 'concept'):
            continue
        v = values(i, seed, p, k)
        if v:
            s += cilib.best_score(v, p['key'])
    return s


def grade(i, seed):
    out = []
    exe = seed.get('_exe')
    for p in seed['parts']:
        if exe == 'ESTPRO':
            out.append(('skip', 'which-method question'))
            continue
        k = kind_of(p, seed)
        if k == 'concept':
            out.append(('skip', 'choice question'))
            continue
        if not cilib.key_values(p['key']):
            out.append(('skip', 'not numeric: ' + p['key'][:40]))
            continue
        v = values(i, seed, p, k) if k else None
        if not v:
            out.append(('skip', f'not computed ({k}): ' + cilib.part_text(p)[:80]))
            continue
        out.append(judge(v, p['key']))
    return out
