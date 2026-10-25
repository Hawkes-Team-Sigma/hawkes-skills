"""Shared pieces for the table-based topics (chi-square, ANOVA, regression).

Each topic module defines EXES and grade_seed(rec, seed) -> [(status, note), ...] (one entry
per part). run(module) grades every version in the scrapes and writes report_<module>.json in
the same shape as harness.py.

Statuses: match (the technology value), table-only (only a by-hand or table route reproduces
the key), live-rounding (the value sits on a 5 and the key rounded the other way), off-by-one,
mismatch, skip (part not judged), unparsed.
"""
import json
import math
import re
import sys
from collections import Counter

from harness import key_numbers, load, match_value, rhu

MINUS = '−'


def cell_num(c):
    """A table cell as a number ('- 0.644217', '19 %', '1,272'), or None."""
    s = (c or '').replace(MINUS, '-').replace(',', '').replace(' ', '').replace(' ', '')
    pct = s.endswith('%')
    s = s.rstrip('%')
    if not re.fullmatch(r'-?\d+(\.\d+)?', s):
        return None
    v = float(s)
    return v / 100 if pct else v


def pipe_rows(text):
    """The rows of the first pipe table(s) in a text, before 'Copy Data'."""
    text = (text or '').split('Copy Data')[0]
    out = []
    for line in text.split('\n'):
        if '|' not in line:
            continue
        cells = line.split('|')
        if cells and cells[-1].strip() == '':
            cells = cells[:-1]
        out.append([c.strip() for c in cells])
    return out


def half_boundary(v, kv, kp):
    step = 10 ** -kp
    x = abs(v) / step
    return abs(x - math.floor(x) - 0.5) < 1e-6 and abs(abs(v) - abs(kv)) <= step * 0.5 + 1e-9


def grade_num(key, routes, label='', all_match=False):
    """routes: [(name, value)], the first is the technology route. Returns (status, note)."""
    kn = key_numbers(key)
    if not kn:
        return 'skip', 'no number in key ' + key[:40]
    kv, kp = kn[0]
    routes = [(n, v) for n, v in routes if v is not None and not (isinstance(v, float) and math.isnan(v))]
    if not routes:
        return 'unparsed', label
    tech = routes[0][1]
    if match_value(round(tech, 10), kv, kp):
        return 'match', ''
    for name, v in routes[1:]:
        if match_value(round(v, 10), kv, kp):
            if all_match:
                return 'match', ''
            return 'table-only', f'{label}: key {key} is the {name} value; technology gives {tech:.{kp + 2}f}'
    for name, v in routes:
        if half_boundary(v, kv, kp):
            return 'live-rounding', f'{label}: key {key}; {name} gives {v:.{kp + 3}f}, a 5 at the next place'
    best = min(routes, key=lambda r: abs(r[1] - kv))
    if abs(best[1] - kv) <= 1.5 * 10 ** -kp:
        return 'off-by-one', f'{label}: key {key}; {best[0]} gives {best[1]:.{kp + 2}f}'
    return 'mismatch', f'{label}: key {key}; ' + ', '.join(f'{n} {v:.{kp + 2}f}' for n, v in routes[:4])


def decision_text(key):
    k = key.lower()
    if 'fail to reject' in k or k.startswith('do not reject'):
        return False
    if 'reject' in k:
        return True
    return None


def evidence_text(key):
    """True for 'There is (significant/enough/sufficient) evidence ...', False for 'not'."""
    k = key.lower().replace('display answer', '').strip()
    if re.search(r'\bnot (significant |enough |sufficient )?evidence|\bno (significant |sufficient )?evidence|not enough evidence', k):
        return False
    if re.search(r'evidence', k):
        return True
    return None


def summarize(results):
    tally = Counter()
    bad = []
    for seed, parts in results:
        for i, (status, note) in enumerate(parts):
            tally[status] += 1
            if status == 'mismatch':
                bad.append((seed, i + 1, note))
    return tally, bad


def run(modname, exes=None):
    import importlib
    sys.path.insert(0, '.')
    T = importlib.import_module(modname)
    exes = set(exes or T.EXES)
    report, total = [], Counter()
    per_exe = {}
    for rec in load(exes):
        results = []
        for s in rec['seeds']:
            s['_exe'] = rec['exe']
            try:
                parts = T.grade_seed(rec, s)
            except Exception as e:                       # a parse failure is a gap, not a crash
                parts = [('unparsed', f'{type(e).__name__}: {e}')] * len(s['parts'])
            results.append((s['seed'], parts))
        tally, bad = summarize(results)
        total.update(tally)
        per_exe.setdefault(rec['exe'], Counter()).update(tally)
        flag = '' if not bad else f'  <-- {len(bad)} mismatches'
        print(f"{rec['book']} {rec['exe']} PCN{rec['pcn']} ({rec['pcid']}): {dict(tally)}{flag}")
        others = [(seed, i + 1, n) for seed, ps in results for i, (st, n) in enumerate(ps)
                  if st in ('table-only', 'live-rounding', 'off-by-one', 'unparsed')]
        report.append({'book': rec['book'], 'exe': rec['exe'], 'pcn': rec['pcn'], 'pcid': rec['pcid'],
                       'tally': dict(tally), 'mismatches': bad[:30], 'notes': others[:30],
                       'issues': [[seed, i + 1, n, st] for seed, ps in results for i, (st, n) in enumerate(ps)
                                  if st in ('mismatch', 'live-rounding', 'off-by-one')][:60]})
    for e, t in sorted(per_exe.items()):
        print('EXE', e, dict(t))
    print('TOTAL', dict(total))
    json.dump(report, open(f'report_{modname}.json', 'w'), indent=1, ensure_ascii=False)
    return report


if __name__ == '__main__':
    sys.path.insert(0, '.')
    run(sys.argv[1], sys.argv[2:] or None)
