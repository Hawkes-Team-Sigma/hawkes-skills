"""Test a topic calculator against every live version in the scrapes.

A code-based question words every version from one template, so the numbers sit in the
same places in every version's stem. For each problem case the harness finds which stem
number is which input (sample size, mean, ...) by trying the assignments and keeping the
one that reproduces the live keys in the most versions. With 30 to 50 versions per case a
wrong assignment cannot match by chance, so what is left over is either a gap in the
calculator or a mistake in the live question; both are listed.

Usage: harness.py TOPIC [EXE ...] [--out report.json]
"""
import itertools
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP

# The compact scrape extract (one JSON line per problem case). Set HAWKES_SCRAPES to its path.
SCRAPES = os.environ.get('HAWKES_SCRAPES', 'compact_scrapes.jsonl')
NUM = re.compile(r'(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?:\s?%)?')


def signs(text):
    """'z = - 0.77' and '( - 2.1' carry a spaced minus sign; join it to its number."""
    return re.sub(r'([=(,]\s*|\bz\s*=\s*)[-\u2212]\s+(?=\d)', r'\1-', text or '')


def numbers(text):
    out = []
    for m in NUM.finditer(signs(text)):
        s = m.group(0).replace(',', '').replace('−', '-').replace(' ', '')
        pct = s.endswith('%')
        try:
            v = float(s.rstrip('%'))
        except ValueError:
            continue
        out.append(v / 100 if pct else v)
    return out


def places(s):
    m = re.search(r'\d\.(\d+)', s)
    return len(m.group(1)) if m else 0


def rhu(x, p):
    q = Decimal(1).scaleb(-p) if p > 0 else Decimal(1)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def half_step(q, kv, kp):
    """True when q sits on a rounding boundary (…5 at the next place) and the key took the
    other side: a rounding slip in the live key, not a wrong method."""
    step = 10 ** -kp
    frac = abs(q) / step - math.floor(abs(q) / step)
    return abs(frac - 0.5) < 1e-6 and abs(abs(q) - abs(kv)) <= step * 0.5 + 1e-9


def key_numbers(key):
    return [(v, places(t)) for t in NUM.findall(key.replace('−', '-')) for v in [numbers(t)[0]]]


def load(exes):
    for line in open(SCRAPES, encoding='utf-8'):
        r = json.loads(line)
        if r['exe'] in exes:
            yield r


def stem(seed):
    p = seed['parts'][0]
    return p['q'] or p['qd']


def match_value(q, kv, kp):
    return q is not None and isinstance(q, (int, float)) and not math.isnan(q) and rhu(q, kp) == round(kv, kp)


def template(seed):
    """The stem with its numbers masked: versions that share it put each input in the same place."""
    return NUM.sub('#', stem(seed))


def contexts(text):
    """(before, after) text around each number in the stem."""
    out = []
    text = signs(text)
    for m in NUM.finditer(text):
        try:
            float(m.group(0).replace(',', '').replace('\u2212', '-').replace(' ', '').rstrip('%'))
        except ValueError:
            continue
        out.append((text[max(0, m.start() - 70):m.start()].lower(), text[m.end():m.end() + 40].lower()))
    return out


def context_score(topic, role, ctx):
    before, after = ctx
    s = 0
    for rb, ra, w in getattr(topic, 'CONTEXT', {}).get(role, []):
        if (rb is None or re.search(rb, before)) and (ra is None or re.search(ra, after)):
            s += w
    return s


def src(topic, seed):
    """The text the topic reads its inputs from (the stem, unless the topic says otherwise)."""
    return topic.source(seed) if hasattr(topic, 'source') else stem(seed)


def fit(group, topic):
    """Best assignment of stem positions to the topic's inputs for one template: the live keys
    decide first; the words around each number break ties (a question with no numeric part)."""
    nums0 = numbers(src(topic, group[0]))
    ctx = contexts(src(topic, group[0]))
    opt = getattr(topic, 'OPTIONAL', [])
    role_sets = []
    for k in range(len(opt) + 1):              # leave out 0, 1, 2 ... of the optional inputs
        for drop in itertools.combinations(opt, k):
            role_sets.append([r for r in topic.ROLES if r not in drop])
    pre = [(numbers(src(topic, s)), s) for s in group[:6]]
    best = None
    for roles in role_sets:                     # an optional input (alpha) the stem may leave out
        if len(roles) > len(nums0):
            continue
        if len(roles) != len(nums0) and len(roles) < len(nums0) and any(
                len(r2) == len(nums0) for r2 in role_sets):
            continue                           # prefer the role sets that use every number
        b = _fit_roles(roles, opt, nums0, ctx, pre, topic)
        if b is not None and (best is None or b[0] > best[0]):
            best = b
    return best


def _fit_roles(roles, opt, nums0, ctx, pre, topic):
    best = None
    for perm in itertools.permutations(range(len(nums0)), len(roles)):
        score = sum(context_score(topic, r, ctx[i]) for r, i in zip(roles, perm)) / 100.0
        for nums, s in pre:
            if len(nums) != len(nums0):
                continue
            inp = topic.prepare(dict({o: None for o in opt}, **{r: nums[i] for r, i in zip(roles, perm)}), s)
            if inp is None or not topic.plausible(inp):
                score = None
                break
            score += topic.score(inp, s)
        if score is not None and (best is None or score > best[0]):
            best = (score, perm, roles)
    return best


def run_case(rec, topic):
    """Grade every version of one problem case; each wording template gets its own assignment."""
    groups = defaultdict(list)
    for s in rec['seeds']:
        s['_exe'] = rec['exe']
        groups[NUM.sub('#', signs(src(topic, s)))].append(s)
    results, perms = [], []
    for g in groups.values():
        b = fit(g, topic)
        if b is None:
            results += [{'seed': s['seed'], 'status': 'unparsed'} for s in g]
            continue
        perms.append(b[1])
        opt = getattr(topic, 'OPTIONAL', [])
        for s in g:
            nums = numbers(src(topic, s))
            if len(nums) != len(numbers(src(topic, g[0]))):
                results.append({'seed': s['seed'], 'status': 'unparsed'})
                continue
            inp = topic.prepare(dict({o: None for o in opt}, **{r: nums[i] for r, i in zip(b[2], b[1])}), s)
            results.append({'seed': s['seed'], 'inputs': inp, 'parts': topic.grade(inp, s)})
    return {'perms': perms, 'templates': len(groups), 'results': results}


def summarize(rec, res):
    tally = Counter()
    bad = []
    for r in res['results']:
        if r.get('status') == 'unparsed':
            tally['unparsed'] += 1
            continue
        for i, (status, note) in enumerate(r['parts']):
            tally[status] += 1
            if status in ('mismatch', 'live-rounding', 'off-by-one'):
                bad.append((r['seed'], i + 1, note, status))
    return tally, bad


def main(argv):
    import importlib
    topic = importlib.import_module(argv[0])
    exes = argv[1:] or topic.EXES
    report = []
    total = Counter()
    for rec in load(set(exes)):
        res = run_case(rec, topic)
        if res is None:
            print(f"{rec['book']} {rec['exe']} PCN{rec['pcn']} ({rec['pcid']}): no input assignment fits")
            total['cases_unfit'] += 1
            continue
        tally, bad = summarize(rec, res)
        total.update(tally)
        flag = '' if not tally.get('mismatch') else f"  <-- {tally['mismatch']} mismatches"
        print(f"{rec['book']} {rec['exe']} PCN{rec['pcn']} ({rec['pcid']}): {dict(tally)}{flag}")
        report.append({'book': rec['book'], 'exe': rec['exe'], 'pcn': rec['pcn'], 'pcid': rec['pcid'],
                       'tally': dict(tally), 'mismatches': [b[:3] for b in bad if b[3] == 'mismatch'][:20],
                       'issues': [list(b) for b in bad][:60]})
    print('TOTAL', dict(total))
    json.dump(report, open(f'report_{topic.__name__}.json', 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    sys.path.insert(0, '.')
    main(sys.argv[1:])
