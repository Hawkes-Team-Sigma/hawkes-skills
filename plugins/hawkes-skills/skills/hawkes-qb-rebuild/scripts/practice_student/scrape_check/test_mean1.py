"""Hypothesis test for one population mean (z when the population standard deviation is
given, t when only the sample standard deviation is). BEG3 9.x HYPMEANZ / HYPMEANT /
HYPMEANP, and the same programs in DBS2 and DIS4."""
import math
import re

from scipy import stats

from harness import half_step, key_numbers, match_value, places, rhu, stem

EXES = ['HYPMEANZ', 'HYPMEANT', 'HYPMEANP']
ROLES = ['mu0', 'n', 'xbar', 'sd', 'alpha']
OPTIONAL = ['alpha']
CONTEXT = {
    'n': [(r'(sample of|tested on|testing|samples? of|for a sample of|a sample of|after testing)\s*$', None, 3),
          (None, r'^\s*(bag|patients|engines|vans|cars|samples|students|boards|doors|jeeps|trucks)', 3)],
    'xbar': [(r'(mean|average)[^.]{0,60}(was|is|of)\s*$', None, 2), (r'had a mean of\s*$|found a mean[^.]{0,20}of\s*$', None, 3)],
    'sd': [(r'(standard deviation|variance)( is| of)?( known to be)?\s*$', None, 4)],
    'mu0': [(None, r'^\s*-?\s*gram setting', 4), (r'(designed|produce)[^.]{0,60}of\s*$', None, 3),
            (r'rating\s*$|has a\s*$|normally found is\s*$|(more|less|fewer|greater) than\s*$', None, 3)],
    'alpha': [(r'(level of significance of|at the)\s*$', None, 4), (None, r'^\s*level', 3)],
}
ALPHAS = {0.1, 0.05, 0.025, 0.02, 0.01, 0.005, 0.001}


def prepare(i, seed):
    """A stem that gives the variance means the standard deviation is its square root."""
    i = dict(i)
    if re.search(r'variance (is|of)', stem(seed), re.I):
        if i['sd'] <= 0:
            return None
        i['sd'] = math.sqrt(i['sd'])
    return i


def plausible(i):
    return ((i['alpha'] is None or i['alpha'] in ALPHAS) and i['n'] >= 2 and i['n'] == int(i['n']) and i['sd'] > 0
            and i['mu0'] != i['xbar'] and i['n'] not in (i['mu0'],) and i['sd'] < 10 * abs(i['mu0']) + 1e-9)


def tail_of(seed):
    for p in seed['parts']:
        k = p['key'].replace(' ', '')
        m = re.search(r'Ha:[μp]([<>≠]|!=)', k)
        if m:
            return {'<': 'left', '>': 'right'}.get(m.group(1), 'two')
    for p in seed['parts']:
        k = p['key'].replace(' ', '')
        if '|' in k or '≠' in k:
            return 'two'
        if re.search(r'[tz]<', k):
            return 'left'
        if re.search(r'[tz]>', k):
            return 'right'
        if p['key'] in ('Left-Tailed Test',):
            return 'left'
        if p['key'] in ('Right-Tailed Test',):
            return 'right'
        if p['key'] == 'Two-Tailed Test':
            return 'two'
    t = stem(seed).lower()
    if re.search(r'either|not at (the|a)|different|differs|not equal|changed|not the same|is not|not perform|incorrect', t):
        return 'two'
    if re.search(r'underfill|less than|below|fewer|lower|decrease|reduce|shorter|under', t):
        return 'left'
    if re.search(r'overfill|more than|above|greater|exceed|higher|increase|longer|over', t):
        return 'right'
    return None


def population_sd(text):
    return bool(re.search(r'population (standard deviation|variance)|(standard deviation|variance) of the population|'
                          r'(standard deviation|variance) is known|σ\s*=', text, re.I))


def quantities(i, tail, round_stat=None):
    n, xbar, mu0, sd = i['n'], i['xbar'], i['mu0'], i['sd']
    a = i['alpha'] if i['alpha'] is not None else 0.05
    se = sd / math.sqrt(n)
    stat = (xbar - mu0) / se
    if round_stat is not None:
        stat = rhu(stat, round_stat)
    df = n - 1
    q = {'stat': stat}
    for dist, name in ((stats.norm, 'z'), (stats.t(df), 't')):
        if tail == 'two':
            crit = dist.ppf(1 - a / 2)
            p = 2 * dist.sf(abs(stat))
        elif tail == 'left':
            crit = dist.ppf(a)
            p = dist.cdf(stat)
        else:
            crit = dist.ppf(1 - a)
            p = dist.sf(stat)
        q[f'crit_{name}'] = crit
        q[f'p_{name}'] = p
    q['alpha'] = a
    return q


def decide(stat, crit, tail):
    if tail == 'two':
        return abs(stat) > abs(crit)
    return stat < crit if tail == 'left' else stat > crit


def score(i, seed):
    tail = tail_of(seed) or 'two'
    q = dict(quantities(i, tail))
    for rs in (2, 3):                          # the table routes count as a fit too
        for k, v in quantities(i, tail, round_stat=rs).items():
            q[f'{k}_r{rs}'] = v
    if tail == 'two':
        q['p_tab'] = 2 * round(stats.norm.sf(round(abs(q['stat']), 2)), 4)
    s = 0
    for p in seed['parts']:
        if len(re.findall(r'[A-Za-z]{3,}', p['key'])) > 3:       # a sentence, not a value
            continue
        for kv, kp in key_numbers(p['key'])[-1:]:
            if any(match_value(abs(v), abs(kv), kp) for v in q.values()):
                s += 1
        if p['key'].replace(' ', '').startswith('H0:'):
            hn = [v for v, _ in key_numbers(p['key'])]
            if hn and abs(hn[0] - i['mu0']) < 1e-9:
                s += 1
    return s


def grade(i, seed):
    """[(status, note)] per part: match / mismatch / skip."""
    tail = tail_of(seed)
    text = stem(seed)
    out = []
    if tail is None:
        return [('skip', 'no tail found')] * len(seed['parts'])
    q = quantities(i, tail)
    use = 'z' if (seed.get('_exe') == 'HYPMEANZ' or population_sd(text) or re.search(r'variance is known', text)) else 't'
    for p in seed['parts']:
        d = (p['desc'] or '').lower() or re.split(r'(?<=[.?])\s+(?=[A-Z])', text.strip())[-1].lower()
        if not p['desc'] and re.match(r'round your answer', d):
            d = ' '.join(re.split(r'(?<=[.?])\s+(?=[A-Z])', text.strip())[-2:]).lower()
        k = p['key']
        kn = key_numbers(k)
        kk = k.replace(' ', '')
        if kk.startswith('H0:'):
            hn = [v for v, _ in kn]
            out.append(('match', '') if hn and abs(hn[0] - i['mu0']) < 1e-9
                       else ('mismatch', f'hypotheses use {hn[:1]}, the stem gives {i["mu0"]}'))
            continue
        if k in ('One-Tailed Test', 'Two-Tailed Test', 'Left-Tailed Test', 'Right-Tailed Test'):
            want = {'two': 'Two-Tailed Test'}.get(tail, 'One-Tailed Test')
            ok = k == want or (k == 'Left-Tailed Test' and tail == 'left') or (k == 'Right-Tailed Test' and tail == 'right')
            out.append(('match', '') if ok else ('mismatch', f'key {k}, the hypotheses make it {tail}'))
            continue
        if re.match(r'There is (not )?sufficient evidence', k):
            rej = (q['p_' + use] < i['alpha'])
            says = not k.startswith('There is not')
            out.append(('match', '') if says == rej else
                       ('mismatch', f'key "{k[:60]}"; the test {"rejects" if rej else "does not reject"} H0 '
                                    f'(statistic {q["stat"]:.3f}, p {q["p_" + use]:.4f}), and the claim is the alternative'))
            continue
        if k in ('Reject Null Hypothesis', 'Fail to Reject Null Hypothesis'):
            rej = decide(q['stat'], q[f'crit_{use}'], tail)
            if 'p_' + use in q and abs(q['p_' + use] - i['alpha']) > 1e-12:
                rej_p = q['p_' + use] < i['alpha']
                rej = rej_p
            ok = (k == 'Reject Null Hypothesis') == rej
            out.append(('match', '') if ok else ('mismatch', f'key {k}; statistic {q["stat"]:.3f}, '
                                                 f'critical {q["crit_" + use]:.3f}, p {q["p_" + use]:.4f}'))
            continue
        if 'level of significance' in d:
            out.append(('match', '') if kn and abs(kn[-1][0] - i['alpha']) < 1e-12 else ('mismatch', f'key {k}, alpha {i["alpha"]}'))
            continue
        if 'p-value' in d.replace(' ', '') or 'p -value' in d:
            nums = [v for v, _ in kn]
            pv = q['p_' + use]
            if len(nums) >= 2 and '(' in k:          # a range read from the table, "(0.025,0.05) or 0.0303"
                lo, hi = nums[0], nums[1]
                exact = nums[2:] or []
                ok = lo <= pv <= hi and all(match_value(pv, e, places(str(e))) for e in exact[:1])
            else:
                ok = bool(kn) and match_value(pv, kn[-1][0], kn[-1][1])
            if not ok and kn:
                # the live key took the p-value from the statistic rounded to two (or three)
                # decimal places, the table route; technology on the raw data differs
                hit = None
                for rs in (2, 3):
                    pt = quantities(dict(i), tail, round_stat=rs)['p_' + use]
                    if match_value(pt, kn[-1][0], kn[-1][1]):
                        hit = (rs, pt)
                        break
                if not hit and use == 'z' and tail == 'two':
                    zr = rhu(abs(q['stat']), 2)
                    pt = 2 * round(stats.norm.sf(zr), 4)
                    if match_value(pt, kn[-1][0], kn[-1][1]):
                        hit = (2, pt)
                if hit:
                    out.append(('table-only', f'key {k} uses the statistic rounded to {hit[0]} places; '
                                              f'technology gives {pv:.4f}'))
                    continue
                if abs(kn[-1][0] - pv) <= 1.5 * 10 ** -kn[-1][1]:
                    out.append(('off-by-one', f'key {k}; technology gives {pv:.5f}, one unit away in the last place'))
                    continue
            out.append(('match', '') if ok else ('mismatch', f'key {k}; p-value ({use}) {pv:.5f}'))
            continue
        if 'decision rule' in d or kk.startswith('RejectH0') or (kn and 'test statistic' not in d and len(kn) == 1
                                                                   and not re.search(r'statistic', d)):
            if kn:
                kv, kp = kn[-1]
                c = q[f'crit_{use}']
                ok = match_value(abs(c), abs(kv), kp) or (kp == 3 and abs(abs(kv) - abs(c)) <= 0.0011)
                out.append(('match', '') if ok else ('mismatch', f'key {k}; critical value ({use}) {c:.4f}'))
                continue
        if 'statistic' in d or (kn and len(kn) == 1):
            kv, kp = kn[-1]
            ok = match_value(q['stat'], kv, kp)
            if not ok and half_step(q['stat'], kv, kp):
                out.append(('live-rounding', f'key {k}; the statistic is {q["stat"]:.6f}, which rounds the other way'))
                continue
            out.append(('match', '') if ok else ('mismatch', f'key {k}; statistic {q["stat"]:.4f}'))
            continue
        out.append(('skip', k[:60]))
    return out
