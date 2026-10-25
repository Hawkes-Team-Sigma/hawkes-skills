"""Two-sample confidence intervals: independent means with s (CMSMALL, t; pooled when the
variances are equal, otherwise df = smaller n - 1), with sigma (CMLARGE, z), proportions
(CMPROP, z), the ratio of variances (CMVAR, F) and paired data (CMDEPEND, t).

Labeled stems ('n 1 = 16 x ‾ 1 = 115 ...') are read directly; word problems use the role
search. source() sets the roles for the program."""
import math
import re

from scipy import stats

import cilib
from cilib import conf_level, judge, z_tech, z_table, z_table_alt, t_tech
from harness import numbers, rhu

EXES = ['CMSMALL', 'CMLARGE', 'CMPROP', 'CMVAR', 'CMDEPEND']
ROLES = []
OPTIONAL = []
_n = [(r'(sample of|samples? of|random sample of|polled a random sample of|and)\s*$', None, 3)]
_x = [(r'(mean|average)[^.]{0,50}(of|is|was)\s*\$?\s*$', None, 3)]
_s = [(r'(standard deviation|variance)[^.]{0,50}(of|is|was)\s*\$?\s*$', None, 3)]
CONTEXT = {'n1': _n, 'n2': _n, 'x1': _x, 'x2': _x, 's1': _s, 's2': _s, 'a1': [], 'a2': []}

WORD_ROLES = {
    'CMSMALL': (['n1', 'x1', 's1', 'n2', 'x2', 's2'], []),
    'CMLARGE': (['n1', 'x1', 's1', 'n2', 'x2', 's2'], ['x1', 'x2']),
    'CMPROP': (['n1', 'a1', 'n2', 'a2'], []),
    'CMVAR': (['n1', 's1', 'n2', 's2'], []),
    'CMDEPEND': (['order'], []),
}


def norm_labels(t):
    t = re.sub(r's 1 2 s 2 2 =', 'RATIO =', t)
    t = re.sub(r'(n|x ‾|s|σ|p \^|x) ([12]) 2 (?==)', lambda m: m.group(1).replace(' ', '') + ('ONE' if m.group(2) == '1' else 'TWO') + 'SQ ', t)
    t = re.sub(r'(n|x ‾|s|σ|p \^|x) ([12]) (?==)', lambda m: m.group(1).replace(' ', '') + ('ONE' if m.group(2) == '1' else 'TWO') + ' ', t)
    t = re.sub(r's 1 2 s 2 2 =', 'RATIO =', t)
    t = re.sub(r'F 1 - α / 2 =', 'FLOW =', t)
    t = re.sub(r'F α / 2 =', 'FHIGH =', t)
    return t


def labeled(seed):
    """{label: value} from a labeled stem, or None."""
    t = norm_labels(cilib.strip_copy(seed['parts'][0].get('q') or ''))
    out = {}
    for m in re.finditer(r'([A-Za-z‾^σ]+(?:ONE|TWO)(?:SQ)?|RATIO|FLOW|FHIGH)\s*=\s*([-−]?[\d,]*\.?\d+)', t):
        out[m.group(1)] = float(m.group(2).replace(',', '').replace('−', '-'))
    return out or None


def data_lists(text):
    out = []
    for line in cilib.strip_copy(text).split('\n'):
        m = re.search(r':\s*([\d.,\s$\-−]+)$', line)
        if m and m.group(1).count(',') >= 2:
            try:
                out.append([float(x.replace('$', '').replace('−', '-').strip()) for x in m.group(1).split(' , ') if x.strip()])
            except ValueError:
                pass
    return out


def source(seed):
    global ROLES, OPTIONAL
    exe = seed.get('_exe')
    if labeled(seed) or data_lists(cilib.all_text(seed)):
        ROLES, OPTIONAL = [], []
    else:
        ROLES, OPTIONAL = WORD_ROLES[exe]
    t = cilib.strip_copy(cilib.all_text(seed))
    t = '\n'.join(l for l in t.split('\n') if '|' not in l)      # data tables are read directly
    t = norm_labels(cilib.drop_conf(t))
    t = re.sub(r':\s*[\d.,\s$\-−]+$', ': DATA', t, flags=re.M)
    if exe == 'CMDEPEND':
        t += '\nFLAGS 0 1'
    if ROLES and exe in ('CMSMALL', 'CMLARGE', 'CMVAR'):
        t = keep_stat_numbers(t)
    return t


KEYWORDS = r'sample of|samples of|sample size|mean|average|standard deviation|variance|σ'
NUMRE = re.compile(r'(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?')


def keep_stat_numbers(t):
    """Word problems: keep only numbers that a statistic word introduces ('a sample of 168',
    'an average of 71.5', 'standard deviation of 17'); 'Method 1' and the like drop out, which
    keeps the role search small."""
    out, last = [], 0
    for m in NUMRE.finditer(t):
        before = t[max(0, m.start() - 150):m.start()]
        ends = [e.end() for e in re.finditer(r'[.?!]\s', before)]
        span = before[ends[-1]:] if ends else before
        label = re.search(r'(method|compound|machine|plant|group|population|route|tablet|class|grade)\s*$', span, re.I)
        out.append(t[last:m.start()])
        out.append(m.group(0) if re.search(KEYWORDS, span.lower()) and not label else 'NUM')
        last = m.end()
    out.append(t[last:])
    return ''.join(out)


def prepare(i, seed):
    i = dict(i)
    exe = seed.get('_exe')
    txt = cilib.all_text(seed)
    i['c'] = conf_level(txt)
    lab = labeled(seed)
    if lab:
        g = lambda *ks: next((lab[k] for k in ks if k in lab), None)
        i.update(n1=g('nONE'), n2=g('nTWO'), x1=g('x‾ONE'), x2=g('x‾TWO'), s1=g('sONE', 'σONE'), s2=g('sTWO', 'σTWO'),
                 v1=g('sONESQ'), v2=g('sTWOSQ'), ratio=g('RATIO'), fhigh=g('FHIGH'), flow=g('FLOW'))
        if exe == 'CMPROP':
            i['a1'] = g('p^ONE', 'xONE')
            i['a2'] = g('p^TWO', 'xTWO')
    lists = data_lists(txt)
    if len(lists) >= 2:
        A, B = lists[0], lists[1]
        i.update(n1=len(A), x1=cilib.mean(A), s1=cilib.sd(A), n2=len(B), x2=cilib.mean(B), s2=cilib.sd(B))
    if exe == 'CMPROP':
        for k in ('1', '2'):
            a, n = i.get('a' + k), i.get('n' + k)
            if a is None or n is None:
                return None
            i['p' + k] = a if a < 1 else a / n
            if i['p' + k] > 1:
                return None
    if exe == 'CMVAR' and not lab:
        low = txt.lower()
        is_var = bool(re.search(r'variance (of|is)\s*\d', low)) or 'sample variance' in low
        if i.get('s1') is not None:
            i['v1'] = i['s1'] if is_var else i['s1'] ** 2
            i['v2'] = i['s2'] if is_var else i['s2'] ** 2
    if exe == 'CMDEPEND':
        rows = cilib.data_rows(txt)
        if len(rows) < 2 or i.get('order') not in (0.0, 1.0):
            return None
        a, b = rows[-2][1], rows[-1][1]
        if len(a) != len(b):
            return None
        d = [x - y for x, y in zip(a, b)] if i['order'] == 0 else [y - x for x, y in zip(a, b)]
        i['d'] = d
    return i


def plausible(i):
    for k in ('n1', 'n2'):
        v = i.get(k)
        if v is not None and (v != int(v) or v < 2):
            return False
    for k in ('s1', 's2'):
        v = i.get(k)
        if v is not None and v <= 0:
            return False
    return True


def kind_of(p):
    d = cilib.part_text(p).lower().strip() or (p.get('q') or '').lower()
    if re.search(r'two sample proportions', d):
        return 'props'
    if re.search(r'critical value', d):
        return 'crit'
    if re.search(r'standard error', d):
        return 'se'
    if re.search(r'margin of error', d):
        return 'margin'
    if re.search(r'mean of the paired differences|point estimate', d):
        return 'point'
    if re.search(r'standard deviation of the paired differences', d):
        return 'sdd'
    if re.search(r'confidence interval|construct', d):
        return 'ci'
    return None


def sibling_places(seed, kind):
    """Places the key of an earlier part shows (used for rounded-intermediate routes)."""
    for p in seed['parts']:
        if kind_of(p) == kind:
            kv = cilib.key_values(p['key'])
            if kv:
                return kv[0][0][1]
    return None


def _ci(c, E):
    return (c - E, c + E)


def build(center, crits, se, kind, extra=None, round_E=None):
    """Routes from (name, critical value) pairs and (name, se) pairs."""
    out = {}
    for cn, cv in crits:
        for sn, sv in se:
            name = 'tech' if (cn == 'tech' and sn == 'tech') else ', '.join(x for x in (cn, sn) if x != 'tech')
            if kind == 'margin':
                out[name] = cv * sv
            elif kind == 'ci':
                cen = center if not isinstance(center, dict) else center[sn]
                out[name] = _ci(cen, cv * sv)
                if round_E is not None:
                    out[name + ', margin rounded first'] = _ci(cen, rhu(cv * sv, round_E))
    return out


def values(i, seed, p, kind):
    exe = seed.get('_exe')
    c = i.get('c')
    if exe == 'CMSMALL' or exe == 'CMLARGE':
        n1, n2, x1, x2, s1, s2 = (i.get(k) for k in ('n1', 'n2', 'x1', 'x2', 's1', 's2'))
        if (x1 is None) != (x2 is None):
            return None
        if kind == 'point':
            return None if x1 is None else {'tech': x1 - x2}
        if None in (n1, n2, s1, s2):
            return None
        if exe == 'CMLARGE':
            crits = [('tech', z_tech(c)), ('table z', z_table(c)), ('table z (3 places)', z_table_alt(c))]
            if kind == 'crit':
                return {'tech': crits[0][1], 'table z': crits[1][1], 'table z (3 places)': crits[2][1]}
            se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
            ses = [('tech', se)]
        else:
            txt = cilib.all_text(seed).lower()
            pooled = bool(re.search(r'variances are equal', txt)) and not re.search(r'variances are not equal', txt)
            if pooled:
                df = n1 + n2 - 2
                sp = math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df)
                se = sp * math.sqrt(1 / n1 + 1 / n2)
            else:
                df = min(n1, n2) - 1
                se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
            a, b = s1 ** 2 / n1, s2 ** 2 / n2
            welch = (a + b) ** 2 / (a * a / (n1 - 1) + b * b / (n2 - 1))
            t = t_tech(c, df)
            crits = [('tech', t), ('table t', rhu(t, 3))]
            if not pooled:
                crits.append(('Welch df', t_tech(c, welch)))
            if kind == 'crit':
                return {n: v for n, v in crits}
            ses = [('tech', se)]
            if pooled:
                ses.append(('sqrt(1/n1 + 1/n2) to 6 places', sp * rhu(math.sqrt(1 / n1 + 1 / n2), 6)))
            pl = sibling_places(seed, 'se')
            if pl is not None:
                ses.append(('SE rounded to %d places' % pl, rhu(se, pl)))
        if kind == 'se':
            return {'tech': se}
        if kind in ('margin', 'ci'):
            if kind == 'ci' and x1 is None:
                return None
            kv = cilib.key_values(p['key'])
            return build(None if x1 is None else x1 - x2, crits, ses, kind, round_E=kv[0][0][1] if kv else None)
        return None
    if exe == 'CMPROP':
        n1, n2, p1, p2 = i['n1'], i['n2'], i['p1'], i['p2']
        if kind == 'props':
            return {'tech': (p1, p2)}
        crits = [('tech', z_tech(c)), ('table z', z_table(c)), ('table z (3 places)', z_table_alt(c))]
        if kind == 'crit':
            return {n: v for n, v in crits}
        se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
        r1, r2 = rhu(p1, 3), rhu(p2, 3)
        se_r = math.sqrt(r1 * (1 - r1) / n1 + r2 * (1 - r2) / n2)
        if kind == 'se':
            return {'tech': se, 'p-hats to 3 places': se_r}
        if kind == 'point':
            return {'tech': p1 - p2, 'p-hats to 3 places': r1 - r2}
        center = {'tech': p1 - p2, 'p-hats to 3 places': r1 - r2, 'SE to 3 places': p1 - p2,
                  'p-hats and SE to 3 places': r1 - r2}
        ses = [('tech', se), ('p-hats to 3 places', se_r), ('SE to 3 places', rhu(se, 3)),
               ('p-hats and SE to 3 places', rhu(se_r, 3))]
        return build(center, crits, ses, kind)
    if exe == 'CMVAR':
        n1, n2 = i.get('n1'), i.get('n2')
        ratio = i.get('ratio')
        if ratio is None and i.get('v1') is not None:
            ratio = i['v1'] / i['v2']
        if kind is None:
            d = (p.get('qd') or '') + ' ' + cilib.part_text(p) + ' ' + (p.get('q') or '')
            kind = 'crit' if 'critical values' in d else 'point' if 'point estimate' in d else 'ci'
        if kind == 'point':
            return None if ratio is None else {'tech': ratio}
        if i.get('fhigh') is not None:
            hi, lo = i['fhigh'], i['flow']
            return {'tech': (ratio / hi, ratio / lo)}
        if None in (n1, n2) or c is None:
            return None
        a = 1 - c
        hi, lo = stats.f.ppf(1 - a / 2, n1 - 1, n2 - 1), stats.f.ppf(a / 2, n1 - 1, n2 - 1)
        if kind == 'crit':
            return {'tech': (hi, lo), 'F table (4 places)': (rhu(hi, 4), rhu(lo, 4))}
        if ratio is None:
            return None
        return {'tech': (ratio / hi, ratio / lo), 'F table (4 places)': (ratio / rhu(hi, 4), ratio / rhu(lo, 4))}
    if exe == 'CMDEPEND':
        d = i.get('d')
        if not d:
            return None
        n, db, sd = len(d), cilib.mean(d), cilib.sd(d)
        t = t_tech(c, n - 1)
        if kind == 'point':
            return {'tech': db}
        pd0 = sibling_places(seed, 'point')
        sd_m = None
        if pd0 is not None:              # the key's s taken about the rounded mean
            m = rhu(db, pd0)
            sd_m = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
        if kind == 'sdd':
            return {'tech': sd, 'sd about the rounded mean': sd_m}
        if kind == 'crit':
            return {'tech': t}
        crits = [('tech', t), ('table t', rhu(t, 3))]
        ses = [('tech', sd / math.sqrt(n))]
        pd, ps = sibling_places(seed, 'point'), sibling_places(seed, 'sdd')
        center = {'tech': db}
        if pd is not None and ps is not None:
            nm = 'mean and sd rounded'
            ses.append((nm, rhu(sd, ps) / math.sqrt(n)))
            center[nm] = rhu(db, pd)
        if sd_m is not None:
            nm = 'sd about the rounded mean'
            ses.append((nm, sd_m / math.sqrt(n)))
            center[nm] = rhu(db, pd0)
            if ps is not None:
                nm2 = 'sd about the rounded mean, rounded to %d places' % ps
                ses.append((nm2, rhu(sd_m, ps) / math.sqrt(n)))
                center[nm2] = rhu(db, pd0)
        return build(center, crits, ses, kind)
    return None


def score(i, seed):
    s = 0
    for p in seed['parts']:
        k = kind_of(p)
        v = values(i, seed, p, k)
        if v:
            s += cilib.best_score(v, p['key'])
    return s


def grade(i, seed):
    out = []
    for p in seed['parts']:
        if not cilib.key_values(p['key']):
            out.append(('skip', 'not numeric: ' + p['key'][:40]))
            continue
        k = kind_of(p)
        v = values(i, seed, p, k)
        if not v:
            out.append(('skip', f'not computed ({k}): ' + cilib.part_text(p)[:80]))
            continue
        out.append(judge(v, p['key']))
    return out
