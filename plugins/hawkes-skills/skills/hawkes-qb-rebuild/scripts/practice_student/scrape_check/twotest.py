"""Shared grading for the two-sample and variance hypothesis tests (HYPTLARG, HYPTSMAL,
HYPTPROP, HTDEPEND, HYPVAR, HYPTVAR).

A topic module computes a "test" dict from its inputs:
  tail      'left' | 'right' | 'two'
  alpha     the significance level
  stats     [(value, dist, route)]   route 'tech' first, then table routes ('table')
  crit      [(dist, route)]          the distribution(s) the critical values come from
  extras    {kind: [(value, route)]} other numeric parts (pbar, phat, sdd ...)
  hyp       callable(key) -> (status, note) for the hypotheses part (optional)
and grade_parts() grades every part of the version against it."""
import math
import re

from scipy import stats as S

from harness import NUM, half_step, key_numbers, match_value, numbers, rhu, stem

ALPHAS = {0.2, 0.15, 0.1, 0.05, 0.025, 0.02, 0.01, 0.005, 0.001}

SUBS = [
    (r'\b(n|s|x|p|x ‾|p \^|μ|σ) (\d)( 2)?(?= *[=,)]| be\b| represent| and\b| is\b| for\b|$)', lambda m: m.group(1).replace(' ', '') + '_' + m.group(2) + ('sq' if m.group(3) else '')),
    (r'\b(Region|region|Group|group|compound|compounds|Population|population|Plant|plant|Machine|machine|Sample|sample|Subject|Type|type) (\d)\b', r'\1_\2'),
    (r'\( ?1 and 2 ?\)', ''),
    (r'H a :[^,\n]*', ''),
    (r'next \d+ years', 'next N years'),
]


def clean(text):
    """The stem without the Copy Data block and without subscripts ("n 1", "μ 2", "Region 1")
    that would read as data."""
    t = (text or '').split('Copy Data')[0]
    for pat, rep in SUBS:
        t = re.sub(pat, rep, t)
    return t


def source(seed):
    return clean(stem(seed)) if seed['parts'] else ''


def ha_tail(text):
    m = re.search(r'H\s*a\s*:([^,;\n]*)', text)
    if m:
        s = m.group(1)
        if '≠' in s or '!=' in s:
            return 'two'
        if '<' in s:
            return 'left'
        if '>' in s:
            return 'right'
    return None


def tail_of(seed):
    for p in seed['parts']:
        t = ha_tail(p['key'].replace(' ', ''))
        if t:
            return t
    t = ha_tail(stem(seed) or '')
    if t:
        return t
    for p in seed['parts']:
        k = p['key'].replace(' ', '')
        if re.search(r'\|[tz]\|', k):
            return 'two'
        if re.search(r'Reject.*[tzF]<', k):
            return 'left'
        if re.search(r'Reject.*[tzF]>', k):
            return 'right'
    return None


def alpha_of(text):
    m = re.search(r'(?:α\s*=\s*|significance level of\s*(?:α\s*=\s*)?|at the\s*|level of significance of\s*)(0?\.\d+)', text)
    if m:
        return float(m.group(1))
    m = re.search(r'(0?\.\d+)\s*level', text)
    return float(m.group(1)) if m else None


def p_value(stat, dist, tail):
    if tail == 'left':
        return dist.cdf(stat)
    if tail == 'right':
        return dist.sf(stat)
    name = getattr(dist, 'name', None) or getattr(getattr(dist, 'dist', None), 'name', None)
    sym = name in ('norm', 't')
    if sym:
        return 2 * dist.sf(abs(stat))
    return 2 * min(dist.cdf(stat), dist.sf(stat))


def crit_values(dist, tail, a):
    if tail == 'left':
        return [dist.ppf(a)]
    if tail == 'right':
        return [dist.ppf(1 - a)]
    return [dist.ppf(a / 2), dist.ppf(1 - a / 2)]


def eq_numbers(key):
    """Numbers after '=', '<' or '>' (subscripts and labels skipped); all numbers when none."""
    k = key.replace('−', '-')
    got = re.findall(r'[=<>]\s*\|?\s*(-?\d[\d,]*(?:\.\d+)?)', k)
    if got:
        return [(float(g.replace(',', '')), (len(g.split('.')[1]) if '.' in g else 0)) for g in got]
    return key_numbers(key)


def kind_of(p):
    d = ((p['desc'] or '') + ' ' + (p['qd'] or '')).lower()
    k = p['key']
    kk = k.replace(' ', '')
    if kk.startswith('H0:'):
        return 'hyp'
    if re.match(r'(Display Answer )?(Reject|Fail to reject) the null hypothesis\.', k):
        return 'decision+'
    if k in ('Reject Null Hypothesis', 'Fail to Reject Null Hypothesis'):
        return 'decision'
    if re.match(r'(Display Answer )?There is (not )?sufficient evidence', k) or k in ('Yes', 'No'):
        return 'conclusion'
    if 'weighted estimate' in d:
        return 'pbar'
    if 'two sample proportions' in d:
        return 'phat'
    if 'paired differences' in d:
        return 'sdd'
    if re.search(r'p -value|p-value|p- value', d):
        return 'p'
    if 'critical value' in d or 'decision rule' in d or kk.startswith('RejectH0'):
        return 'crit'
    if 'test statistic' in d:
        return 'stat'
    return None


def says_reject(k):
    k = k.replace('Display Answer ', '')
    if k in ('Yes', 'No'):
        return k == 'Yes'
    if k.startswith('Reject') or k.startswith('Fail'):
        return k.startswith('Reject')
    if re.search(r'There is not sufficient|does not have sufficient|do not have sufficient|not enough', k):
        return False
    return True


def decisions(T):
    """(tech decision, table decision): technology compares the p-value with alpha; the table
    route compares the statistic rounded to two places with the table critical value."""
    a, tail = T['alpha'], T['tail']
    v, dist, _ = T['stats'][0]
    tech = p_value(v, dist, tail) < a
    vt = rhu(v, 2)
    cv = crit_values(T['crit'][-1][0], tail, a)
    if tail == 'left':
        tab = vt < cv[0]
    elif tail == 'right':
        tab = vt > cv[0]
    else:
        tab = vt < cv[0] or vt > cv[-1]
    return tech, tab


def stat_table(T):
    """The statistic rounded to two places, the table route for z and the p-value."""
    return [(rhu(v, 2), d, 'table') for v, d, r in T['stats'][:1]]


def score(T, seed, light=True):
    """How many parts the inputs reproduce. light=True (the fit) checks only the parts that
    need no distribution: the statistic and the other computed values."""
    if T is None:
        return 0
    s = 0
    for p in seed['parts']:
        kind = kind_of(p)
        if kind is None and seed.get('_exe') in ('HYPTVAR',):
            kind = 'stat'
        if light and kind in ('p', 'crit'):
            continue
        if kind in ('stat', 'p', 'crit', 'pbar', 'phat', 'sdd'):
            st, _ = grade_part(T, p, kind)
            s += st in ('match', 'table-only', 'off-by-one', 'live-rounding')
        elif kind == 'hyp' and T.get('hyp'):
            s += T['hyp'](p['key'])[0] == 'match'
    return s


def grade_part(T, p, kind):
    k = p['key']
    tail, a = T['tail'], T['alpha']
    if kind in ('stat',):
        kn = eq_numbers(k)
        if not kn:
            return 'skip', k[:40]
        kv, kp = kn[-1]
        v = round(T['stats'][0][0], 10)               # 20.6975 must round as 20.698, not 20.697499...
        if match_value(v, kv, kp):
            return 'match', ''
        for v2, _, route in T['stats'][1:]:
            if match_value(v2, kv, kp):
                return 'table-only', f'key {k} is the {route} value; technology gives {v:.5f}'
        if half_step(v, kv, kp):
            return 'live-rounding', f'key {k}; the statistic is {v:.6f}, which rounds the other way'
        if abs(v - kv) <= 1.5 * 10 ** -kp:
            return 'off-by-one', f'key {k}; technology gives {v:.6f}'
        return 'mismatch', f'key {k}; statistic {v:.5f}' + ''.join(f', {r} {x:.5f}' for x, _, r in T['stats'][1:])
    if kind == 'p':
        kn = eq_numbers(k)
        if not kn:
            return 'skip', k[:40]
        kv, kp = kn[-1]
        v, dist, _ = T['stats'][0]
        pv = p_value(v, dist, tail)
        if match_value(pv, kv, kp):
            return 'match', ''
        alts = [(p_value(v2, d2, tail), r) for v2, d2, r in T['stats'][1:]]
        alts += [(p_value(v2, d2, tail), 'statistic rounded to 2 places') for v2, d2, r in stat_table(T)]
        alts += [(p_value(v2, d2, tail), r) for v2, d2, r in T.get('pstats', [])]
        if tail == 'two' and (getattr(dist, 'name', None) == 'norm' or getattr(getattr(dist, 'dist', None), 'name', None) == 'norm'):
            alts += [(2 * rhu(dist.sf(rhu(abs(v2), 2)), 4), 'z-table tail area doubled') for v2, _, _ in T['stats']]
        for x, r in alts:
            if match_value(x, kv, kp):
                return 'table-only', f'key {k} uses the {r}; technology gives {pv:.4f}'
        if abs(pv - kv) <= 1.5 * 10 ** -kp:
            return 'off-by-one', f'key {k}; technology gives {pv:.5f}'
        return 'mismatch', f'key {k}; p-value {pv:.5f}' + ''.join(f', {r} {x:.5f}' for x, r in alts)
    if kind == 'crit':
        kn = eq_numbers(k)
        if not kn:
            return 'skip', k[:40]
        want = sorted(abs(x) for x, _ in kn)
        res = []
        for dist, route in T['crit']:
            cv = crit_values(dist, tail, a)
            if len(kn) == 1 and len(cv) == 2 and (abs(cv[0] + cv[1]) < 1e-9):
                cv = [cv[1]]                                   # |t| > c
            elif len(kn) == 1 and len(cv) == 2:
                res.append(('mismatch', route, cv))
                continue
            got = sorted(abs(c) for c in cv)
            if len(got) != len(want):
                res.append(('mismatch', route, cv))
                continue
            places = [kp for _, kp in sorted(kn, key=lambda t: abs(t[0]))]
            if all(match_value(g, w, kp) for g, w, kp in zip(got, want, places)):
                res.append(('match' if route == 'tech' else 'table-only', route, cv))
            elif all(abs(g - w) <= 0.0011 + 1e-9 for g, w in zip(got, want)):
                res.append(('table-only', 'z/t table convention', cv))
            elif all(abs(g - w) <= 1.5 * 10 ** -kp for g, w, kp in zip(got, want, places)):
                res.append(('off-by-one', route, cv))
            else:
                res.append(('mismatch', route, cv))
        for want_st in ('match', 'table-only', 'off-by-one'):
            for st, route, cv in res:
                if st == want_st:
                    return st, ('' if st == 'match' else f'key {k}; {route} gives ' + ', '.join(f'{c:.4f}' for c in cv))
        return 'mismatch', f'key {k}; critical ' + '; '.join(r + ' ' + ', '.join(f'{c:.4f}' for c in cv) for _, r, cv in res)
    if kind in T.get('extras', {}):
        kn = eq_numbers(k)
        if not kn:
            return 'skip', k[:40]
        cands = T['extras'][kind]
        # several values in one key (two sample proportions): all must match
        if len(kn) > 1 and isinstance(cands[0][0], (list, tuple)):
            for vals, route in cands:
                if all(match_value(v, kv, kp) for v, (kv, kp) in zip(vals, kn)):
                    return ('match' if route == 'tech' else 'table-only'), ('' if route == 'tech' else f'key {k}; {route}')
            return 'mismatch', f'key {k}; ' + '; '.join(f'{r} ' + ', '.join(f'{v:.5f}' for v in vals) for vals, r in cands)
        kv, kp = kn[-1]
        for v, route in cands:
            if match_value(v, kv, kp):
                return ('match' if route == 'tech' else 'table-only'), ('' if route == 'tech' else f'key {k}; {route}')
        v = cands[0][0]
        if half_step(v, kv, kp):
            return 'live-rounding', f'key {k}; the value is {v:.6f}, which rounds the other way'
        if abs(v - kv) <= 1.5 * 10 ** -kp:
            return 'off-by-one', f'key {k}; technology gives {v:.6f}'
        return 'mismatch', f'key {k}; ' + ', '.join(f'{r} {v:.5f}' for v, r in cands)
    return 'skip', k[:40]


def grade(T, seed):
    out = []
    if T is None:
        return [('skip', 'inputs not read')] * len(seed['parts'])
    tech, tab = decisions(T)
    v, dist, _ = T['stats'][0]
    pv = p_value(v, dist, T['tail'])
    for p in seed['parts']:
        kind = kind_of(p)
        if kind is None and seed.get('_exe') == 'HYPTVAR':
            kind = 'stat'
        k = p['key']
        if kind == 'hyp':
            out.append(T['hyp'](k) if T.get('hyp') else ('match', ''))
            continue
        if kind in ('decision', 'decision+', 'conclusion'):
            says = says_reject(k)
            if says == tech:
                out.append(('match', ''))
            elif says == tab:
                out.append(('table-only', f'key "{k[:50]}" follows the table route; technology p {pv:.4f}'))
            elif abs(pv - T['alpha']) < 5e-4:
                out.append(('live-rounding', f'key "{k[:50]}"; p {pv:.5f} sits on alpha {T["alpha"]}'))
            else:
                out.append(('mismatch', f'key "{k[:60]}"; the test {"rejects" if tech else "does not reject"} H0 '
                                        f'(statistic {v:.3f}, p {pv:.4f}, alpha {T["alpha"]})'))
            continue
        if kind is None:
            out.append(('skip', k[:60]))
            continue
        out.append(grade_part(T, p, kind))
    return out


def word_before(text, value, words):
    """Which of `words` is nearest before the number `value` in the text (None if absent)."""
    best = None
    t = text.lower()
    for m in NUM.finditer(t):
        vs = numbers(m.group(0))
        if not vs or abs(vs[0] - value) > 1e-12:
            continue
        before = t[max(0, m.start() - 80):m.start()]
        pos = {w: before.rfind(w) for w in words}
        w = max(pos, key=pos.get)
        if pos[w] >= 0:
            return w                       # the first occurrence: a later equal number is usually alpha
    return best
