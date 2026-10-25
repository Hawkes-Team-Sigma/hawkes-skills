"""Shared runner for the descriptive, probability and counting calculators.

Each topic module gives handle(exe, seed, part) -> one of
  None                      no calculator for this part (counted as skip)
  ('skip', note)            a wording-only or True/False part
  {'tech': v, 'hand': v2}   the value(s) each route gives; v is a number, a Fraction
                            or a list of numbers in the order the key lists them
The key's numbers are compared with each route in turn ('tech' first).
"""
import json
import math
import re
import os
import sys
from collections import Counter
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import load, rhu  # noqa: E402

KNUM = re.compile(r'(?<![\w.])[-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s?%)?')


def places(s):
    m = re.search(r'\.(\d+)', s)
    return len(m.group(1)) if m else 0


def parse_key(key):
    """(numbers as [(value, places)], fraction digits or None).

    'Mean =0.555, Median =0.570' -> two numbers; '1077 or 0.1299' -> the decimal and the
    run-together fraction digits '1077'; '1.63×1012' -> 1.63e12; percents keep their unit."""
    k = re.sub(r'-\s*\$\s*', '-', key.replace('\u2212', '-').replace('\u2009', ' ')).replace('$', '')
    frac = None
    m = re.match(r'^\s*(-?[\d,]+)\s+or\s+(-?[\d.]+)\s*$', k)
    if m:
        frac = m.group(1).replace(',', '')
        k = m.group(2)
    m = re.match(r'^\s*(-?\d+(?:\.\d+)?)×10(\d+)\s*$', k)
    if m:
        return [(float(m.group(1)) * 10 ** int(m.group(2)), None)], None
    out = []
    for t in KNUM.findall(k):
        v = float(t.replace(',', '').replace('%', '').replace(' ', ''))
        out.append((v, places(t)))
    return out, frac


def list_key(key):
    """For a key that is a plain comma list ('2,13,15.5,20,23')."""
    return [(float(t), places(t)) for t in re.findall(r'-?\d+(?:\.\d+)?', key.replace('−', '-'))]


def same(q, kv, kp):
    if q is None:
        return False
    q = float(q)
    if math.isnan(q):
        return False
    if kp is None:                       # scientific key: three significant figures
        return kv != 0 and abs(q - kv) / abs(kv) < 0.006
    return rhu(round(q, 10), kp) == round(kv, kp)


def close(q, kv, kp):
    return kp is not None and q is not None and abs(float(q) - kv) <= 1.5 * 10 ** -kp + 1e-12


def on_half(q, kv, kp):
    if kp is None or q is None:
        return False
    step = 10 ** -kp
    x = abs(float(q)) / step
    return abs(x - math.floor(x) - 0.5) < 1e-6 and abs(abs(float(q)) - abs(kv)) <= step * 0.5 + 1e-9


def as_list(v):
    return list(v) if isinstance(v, (list, tuple)) else [v]


def fraction_ok(digits, exact):
    """'1077' is 10/77 with the bar lost: some split of the digits must equal the value."""
    if digits is None or not isinstance(exact, Fraction):
        return True
    if exact.denominator == 1 and digits.lstrip('-') == str(abs(exact.numerator)):
        return True
    neg = digits.startswith('-')
    d = digits.lstrip('-')
    for i in range(1, len(d)):
        a, b = int(d[:i]), int(d[i:])
        if b and Fraction(a, b) == abs(exact) and (exact < 0) == neg:
            return True
    return False


def grade_part(routes, key, listed=False):
    if routes is None:
        return 'skip', 'no calculator: ' + key[:40]
    if isinstance(routes, tuple):
        return routes
    kn, frac = (list_key(key), None) if listed else parse_key(key)
    if not kn:
        return 'skip', 'not a numeric key: ' + key[:40]
    tech = as_list(routes['tech'])
    if len(tech) != len(kn):
        return 'mismatch', f'key {key[:60]!r} has {len(kn)} numbers; calculator gives {len(tech)}'

    def all_same(vals):
        return all(same(q, kv, kp) for q, (kv, kp) in zip(vals, kn))
    if all_same(tech):
        if not fraction_ok(frac, tech[0] if len(tech) == 1 else None):
            return 'mismatch', f'key {key!r}: the decimal is right but the fraction is not {tech[0]}'
        return 'match', ''
    for name, v in routes.items():
        if name != 'tech' and v is not None and len(as_list(v)) == len(kn) and all_same(as_list(v)):
            if name.startswith('live'):
                return 'mismatch', f'LIVE ERROR ({name[6:]}): key {key[:50]!r}; correct {fmt(tech)}'
            return 'table-only', f'key {key[:50]!r} is the {name} value; technology gives {fmt(tech)}'
    if all(same(q, kv, kp) or on_half(q, kv, kp) for q, (kv, kp) in zip(tech, kn)):
        return 'live-rounding', f'key {key[:50]!r}; exact {fmt(tech)} sits on a 5'
    if all(same(q, kv, kp) or close(q, kv, kp) for q, (kv, kp) in zip(tech, kn)):
        return 'off-by-one', f'key {key[:50]!r}; calculator {fmt(tech)}'
    return 'mismatch', f'key {key[:60]!r}; calculator {fmt(tech)}'


def fmt(vals):
    return ', '.join(f'{float(v):.6g}' if v is not None else 'None' for v in vals)


def run(module, exes, name=None):
    total = Counter()
    by_exe = {}
    report = []
    for rec in load(set(exes)):
        tally = Counter()
        kinds = Counter()
        bad = []
        for s in rec['seeds']:
            s['_exe'] = rec['exe']
            for i, p in enumerate(s['parts']):
                try:
                    routes = module.handle(rec['exe'], s, p, i)
                except Exception as e:          # a calculator crash is a gap, not a live error
                    routes = ('unparsed', f'{type(e).__name__}: {e}'[:80])
                listed = isinstance(routes, dict) and routes.get('_listed')
                if isinstance(routes, dict):
                    routes = {k: v for k, v in routes.items() if not k.startswith('_')}
                st, note = grade_part(routes, p['key'], listed)
                tally[st] += 1
                if st in ('mismatch', 'off-by-one', 'live-rounding', 'unparsed', 'table-only'):
                    bad.append((s['seed'], i + 1, st, note))
                    if st == 'table-only':
                        kinds[(st, re.search(r'is the (.*?) value', note).group(1))] += 1
                    else:
                        kinds[(st, re.sub(r"key .*", '', note)[:70] if 'LIVE' in note else '')] += 1
        total.update(tally)
        by_exe.setdefault(rec['exe'], Counter()).update(tally)
        nm = sum(1 for b in bad if b[2] == 'mismatch')
        flag = f'  <-- {nm} mismatches' if nm else ''
        print(f"{rec['book']} {rec['exe']} PCN{rec['pcn']} ({rec['pcid']}): {dict(tally)}{flag}")
        report.append({'book': rec['book'], 'exe': rec['exe'], 'pcn': rec['pcn'], 'pcid': rec['pcid'],
                       'tally': dict(tally), 'kinds': [[k[0], k[1], v] for k, v in kinds.items()], 'mismatches': [b for b in bad if b[2] == 'mismatch'][:20],
                       'other': [b for b in bad if b[2] not in ('mismatch', 'table-only')][:20]})
    for e, c in sorted(by_exe.items()):
        print('EXE', e, dict(c))
    print('TOTAL', dict(total))
    json.dump(report, open(f'report_{name or module.__name__}.json', 'w'), indent=1, ensure_ascii=False)


# ---------- text helpers ----------

def nums(text):
    """Numbers in a text, with spaced minus signs joined ('- 8' -> -8) and commas dropped."""
    t = (text or '').replace('−', '-').replace(' ', ' ')
    t = re.sub(r'(^|[\s,|(=:])-\s+(?=\d)', r'\1-', t)
    out = []
    for m in re.finditer(r'(?<![\w.])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?', t):
        out.append(float(m.group(0).replace(',', '')))
    return out


def copy_rows(text):
    """Rows of numbers after 'Copy Data' (one line each); the header line is dropped."""
    if not text or 'Copy Data' not in text:
        return None
    block = text.split('Copy Data', 1)[1]
    rows = []
    for ln in block.split('\n'):
        if ln.strip() and not re.search(r'[A-Za-z]', ln):
            v = nums(ln)
            if v:
                rows.append(v)
    return rows


def copy_list(text):
    rows = copy_rows(text)
    if rows is None:
        return None
    return [v for r in rows for v in r]


def dp(values):
    """Largest number of decimal places in the data (as written)."""
    best = 0
    for v in values:
        s = repr(float(v))
        if 'e' in s:
            continue
        a = s.split('.')[1].rstrip('0') if '.' in s else ''
        best = max(best, len(a))
    return best


def ordinal(word):
    W = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7,
         'eighth': 8, 'ninth': 9, 'tenth': 10}
    return W.get(word)
