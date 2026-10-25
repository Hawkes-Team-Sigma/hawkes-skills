"""Control charts: x-bar chart from s (MEANS), x-bar chart from R (MEANR), R chart (RCHARTS),
p chart (PCHARTS) and c chart (CCHARTS).

Each version carries its sample table (after "Copy Table"). Every part is graded by what its
question asks for: the center line, the z (sigma level), the UCL, the LCL (floored at 0), an
in/out-of-control call for a new sample, or the false-alarm probability.

The technology route keeps every intermediate unrounded. The by-hand routes round the
intermediates first (center line to 3 places, R-bar / s-bar / p-bar to 3 or 4 places, z to 2
places, the table's own rounded column values); a key that only a by-hand route reproduces is
"table-only".

Usage: python3 control.py   (writes report_control.json)
"""
import itertools
import json
import math
import re
import statistics as st
import sys
from collections import Counter

from scipy import stats

sys.path.insert(0, '.')
from harness import key_numbers, load, match_value, rhu  # noqa: E402

EXES = ['MEANS', 'MEANR', 'RCHARTS', 'PCHARTS', 'CCHARTS']

# Standard control-chart constants by subgroup size n: d2, d3, A2 (3-sigma).
D2 = {2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534, 7: 2.704, 8: 2.847, 9: 2.970, 10: 3.078,
      11: 3.173, 12: 3.258, 13: 3.336, 14: 3.407, 15: 3.472}
D3c = {2: 0.853, 3: 0.888, 4: 0.880, 5: 0.864, 6: 0.848, 7: 0.833, 8: 0.820, 9: 0.808, 10: 0.797,
       11: 0.787, 12: 0.778, 13: 0.770, 14: 0.763, 15: 0.756}
A2 = {2: 1.880, 3: 1.023, 4: 0.729, 5: 0.577, 6: 0.483, 7: 0.419, 8: 0.373, 9: 0.337, 10: 0.308,
      11: 0.285, 12: 0.266, 13: 0.249, 14: 0.235, 15: 0.223}
D3 = {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0.076, 8: 0.136, 9: 0.184, 10: 0.223, 11: 0.256, 12: 0.283,
      13: 0.307, 14: 0.328, 15: 0.347}
D4 = {2: 3.267, 3: 2.574, 4: 2.282, 5: 2.114, 6: 2.004, 7: 1.924, 8: 1.864, 9: 1.816, 10: 1.777,
      11: 1.744, 12: 1.717, 13: 1.693, 14: 1.672, 15: 1.653}


def table(q):
    i = q.find('Copy Table')
    if i < 0:
        return None, []
    lines = q[i:].split('\n')
    head = lines[0].split()
    rows = []
    for line in lines[1:]:
        v = line.split()
        if not v or not re.match(r'^-?\d', v[0]):
            break
        try:
            rows.append([float(x) for x in v])
        except ValueError:
            break
    return head, rows


def sigma_level(q):
    """(z exact, kind): k-sigma limits, an alpha risk, or a coverage percent. Default 3-sigma."""
    t = q.split('Table')[0].lower()
    m = re.search(r'(\d+(?:\.\d+)?)\s*-\s*sigma', t)
    if m:
        return float(m.group(1)), 'k'
    m = re.search(r'(?:risk|level of significance)[^.%]*?(\d+(?:\.\d+)?)\s*%', t)
    if m:
        a = float(m.group(1)) / 100
        return stats.norm.isf(a / 2), 'alpha'
    m = re.search(r'(?:include|contain|within)[^.%]*?(\d+(?:\.\d+)?)\s*%', t) or \
        re.search(r'(\d+(?:\.\d+)?)\s*%[^.]*(?:within|between) the control limits', t)
    if m:
        a = 1 - float(m.group(1)) / 100
        return stats.norm.isf(a / 2), 'alpha'
    return 3.0, 'k'


def stats_of(exe, head, rows, q):
    """The chart's raw statistics from the table, two ways: computed from the observations
    (technology) and read from the table's rounded columns."""
    if exe in ('PCHARTS', 'CCHARTS'):
        counts = [r[1] for r in rows]
        out = {'counts': counts, 'm': len(rows)}
        if exe == 'PCHARTS':
            m = re.search(r'samples (\d[\d,]*)', q.split('Table')[0])
            if not m:
                return None
            out['n'] = float(m.group(1).replace(',', ''))
        return out
    nobs = len([h for h in head if h.lower().startswith('obs')])
    obs = [r[1:1 + nobs] for r in rows]
    if not obs or any(len(o) != nobs for o in obs):
        return None
    means = [sum(o) / nobs for o in obs]
    ranges = [max(o) - min(o) for o in obs]
    sds = [st.stdev(o) for o in obs]
    out = {'n': nobs, 'means': means, 'ranges': ranges, 'sds': sds}
    # the table's printed columns (rounded)
    extra = [r[1 + nobs:] for r in rows]
    if exe == 'MEANS' and all(len(e) >= 2 for e in extra):
        out['t_means'] = [e[0] for e in extra]
        out['t_sds'] = [e[1] for e in extra]
    if exe == 'MEANR' and all(len(e) >= 2 for e in extra):
        out['t_means'] = [e[0] for e in extra]
        out['t_ranges'] = [e[1] for e in extra]
    if exe == 'RCHARTS' and all(len(e) >= 1 for e in extra):
        out['t_ranges'] = [e[0] for e in extra]
    return out


def avg(v):
    return sum(v) / len(v)


# The z values the live c-chart keys were built with (read back from the keys): the generator's own
# inverse-normal approximation, off from the exact value by up to 0.0006 (1.8814 for 6 %).
LIVE_Z = {1.6449: 1.645, 1.6954: 1.6956, 1.7507: 1.751, 1.8119: 1.8114, 1.8808: 1.8814, 1.96: 1.96,
          2.0537: 2.054, 2.1701: 2.17, 2.3263: 2.3267, 2.5758: 2.575}


def limits(exe, S, z, route):
    """(CL, UCL, LCL) for one route. route is a dict of rounding choices."""
    r = lambda x, p: rhu(x, p) if p is not None else x
    zz = r(z, route.get('z'))
    if exe == 'MEANS':
        cl = avg(S['t_means'] if route.get('table') and 't_means' in S else S['means'])
        sb = avg(S['t_sds'] if route.get('table') and 't_sds' in S else S['sds'])
        cl, sb = r(cl, route.get('cl')), r(sb, route.get('spread'))
        hw = zz * sb / math.sqrt(S['n'])
        if route.get('c4'):
            n = S['n']
            c4 = math.sqrt(2 / (n - 1)) * math.gamma(n / 2) / math.gamma((n - 1) / 2)
            hw = hw / c4
        hw = r(hw, route.get('hw'))
        return cl, cl + hw, cl - hw
    if exe == 'MEANR':
        cl = avg(S['t_means'] if route.get('table') and 't_means' in S else S['means'])
        rb = avg(S['t_ranges'] if route.get('table') and 't_ranges' in S else S['ranges'])
        cl, rb = r(cl, route.get('cl')), r(rb, route.get('spread'))
        n = S['n']
        a2 = A2[n] * zz / 3 if route.get('factor') else zz / (D2[n] * math.sqrt(n))
        if route.get('factor') == 2:
            a2 = rhu(a2, 2)
        hw = r(a2 * rb, route.get('hw'))
        return cl, cl + hw, cl - hw
    if exe == 'RCHARTS':
        rb = avg(S['t_ranges'] if route.get('table') and 't_ranges' in S else S['ranges'])
        rb = r(rb, route.get('spread') or route.get('cl'))
        n = S['n']
        if route.get('factor') and abs(zz - 3) < 1e-9:
            if route.get('factor') == 2:
                return rb, rhu(D4[n], 2) * rb, rhu(D3[n], 2) * rb
            return rb, D4[n] * rb, D3[n] * rb
        hw = zz * D3c[n] / D2[n] * rb
        return rb, rb + hw, max(0.0, rb - hw)
    if exe == 'PCHARTS':
        pb = sum(S['counts']) / (S['m'] * S['n'])
        pb = r(pb, route.get('cl'))
        hw = r(zz * math.sqrt(pb * (1 - pb) / S['n']), route.get('hw'))
        return pb, pb + hw, max(0.0, pb - hw)
    if exe == 'CCHARTS':
        cb = r(avg(S['counts']), route.get('cl'))
        hw = r(zz * math.sqrt(cb), route.get('hw'))
        return cb, cb + hw, max(0.0, cb - hw)


TECH = {}
HAND = [dict(zip(('z', 'cl', 'spread', 'hw', 'table', 'factor', 'c4'), v)) for v in itertools.product(
    (None, 2, 3), (None, 3, 4), (None, 3, 4), (None, 3, 4), (False, True), (False, True, 2), (False, True))]


def part_kind(text):
    t = text.lower()
    if 'probability' in t:
        return 'prob'
    if re.search(r'value of z|z -value|z-value', t):
        return 'z'
    if 'center line' in t:
        return 'cl'
    if 'upper control limit' in t:
        return 'ucl'
    if 'lower control limit' in t:
        return 'lcl'
    if 'in control' in t or 'out of control' in t or 'detected' in t:
        return 'call'
    return None


def sample_stat(exe, text, S):
    """The new sample's plotted value from the part text."""
    if exe in ('PCHARTS', 'CCHARTS'):
        if exe == 'PCHARTS':
            m = re.search(r'(\d[\d,]*) [^.]*?sampled and (\d+)', text)
            if not m:
                return None
            return float(m.group(2)) / float(m.group(1).replace(',', ''))
        m = re.search(r'(\d+) defects? (?:were|was) detected', text)
        return float(m.group(1)) if m else None
    m = re.search(r'Observations:\s*([-\d.,\s]+)', text)
    if not m:
        return None
    obs = [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', m.group(1))]
    if exe == 'RCHARTS':
        return max(obs) - min(obs)
    return sum(obs) / len(obs)


def grade_seed(exe, seed):
    q = seed['parts'][0]['q'] or ''
    head, rows = table(q)
    if not rows:
        return None
    S = stats_of(exe, head, rows, q)
    if S is None:
        return None
    z, zkind = sigma_level(q)
    tech = limits(exe, S, z, TECH)
    hands = [limits(exe, S, z, h) for h in HAND]
    lz = LIVE_Z.get(round(z, 4)) if zkind == 'alpha' else None
    live = [limits(exe, S, lz, h) for h in HAND if h['z'] is None and not h['c4']] if lz else []
    out = []
    for p in seed['parts']:
        text = (p['desc'] or p['qd'] or p['q'] or '')
        if p is seed['parts'][0] and p['desc']:
            text = p['desc']
        kind = part_kind(text)
        key = p['key'].strip()
        if kind is None:
            out.append(('skip', 'part not read: ' + text[:60]))
            continue
        if kind == 'call':
            v = sample_stat(exe, text, S)
            if v is None:
                out.append(('skip', 'sample not read: ' + text[:60]))
                continue
            _, U, L = tech
            ours = 'In Control' if L <= v <= U else 'Out of Control'
            if key.lower() == ours.lower():
                out.append(('match', ''))
            else:
                # a by-hand limit that flips the call
                alt = {('In Control' if h[2] <= v <= h[1] else 'Out of Control') for h in hands}
                near = min(abs(v - U), abs(v - L))
                if key in alt and near < 0.002 * max(1, abs(U)):
                    out.append(('table-only', f'key {key}: value {v:.5f} sits at a limit ({L:.5f}, {U:.5f}); rounded limits flip it'))
                else:
                    out.append(('mismatch', f'key {key}; value {v:.5f}, limits ({L:.5f}, {U:.5f})'))
            continue
        kn = key_numbers(key)
        if not kn:
            out.append(('skip', 'not numeric: ' + key[:30]))
            continue
        kv, kp = kn[0]
        if kind == 'prob':
            v = 2 * stats.norm.sf(z) if zkind == 'k' else 2 * stats.norm.sf(z)
            alts = [2 * stats.norm.sf(rhu(z, 2)), 2 * stats.norm.sf(rhu(z, 3))]
        elif kind == 'z':
            v, alts = z, [rhu(z, 3)]          # 1.645 from the table, then rounded to 1.65
        else:
            idx = {'cl': 0, 'ucl': 1, 'lcl': 2}[kind]
            v = tech[idx]
            alts = [h[idx] for h in hands]
        if match_value(round(v, 12), kv, kp):
            out.append(('match', ''))
        elif kind in ('cl', 'ucl', 'lcl') and any(match_value(round(h[idx], 12), kv, kp) for h in live) \
                and not any(match_value(round(a, 12), kv, kp) for a in alts):
            out.append(('table-only', f'{kind} key {key} uses the generator z {lz} for z {z:.4f}; technology gives {v:.5f}'))
        elif any(match_value(round(a, 12), kv, kp) for a in alts):
            out.append(('table-only', f'{kind} key {key} needs rounded intermediates; technology gives {v:.5f}'))
        elif abs(v - kv) <= 1.5 * 10 ** -kp:
            out.append(('off-by-one', f'{kind} key {key}; technology gives {v:.5f}'))
        else:
            out.append(('mismatch', f'{kind} key {key}; technology gives {v:.5f}, z {z:.4f}'))
    return out


def main():
    report, total = [], Counter()
    for rec in load(set(EXES)):
        tally, bad = Counter(), []
        for s in rec['seeds']:
            res = grade_seed(rec['exe'], s)
            if res is None:
                tally['unparsed'] += 1
                continue
            for i, (status, note) in enumerate(res):
                tally[status] += 1
                if status in ('mismatch', 'live-rounding', 'off-by-one'):
                    bad.append((s['seed'], i + 1, note, status))
        total.update(tally)
        flag = '' if not tally.get('mismatch') else f"  <-- {tally['mismatch']} mismatches"
        print(f"{rec['book']} {rec['exe']} PCN{rec['pcn']} ({rec['pcid']}): {dict(tally)}{flag}")
        report.append({'book': rec['book'], 'exe': rec['exe'], 'pcn': rec['pcn'], 'pcid': rec['pcid'],
                       'tally': dict(tally), 'mismatches': [b[:3] for b in bad if b[3] == 'mismatch'][:20],
                       'issues': [list(b) for b in bad][:60]})
    print('TOTAL', dict(total))
    json.dump(report, open('report_control.json', 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
