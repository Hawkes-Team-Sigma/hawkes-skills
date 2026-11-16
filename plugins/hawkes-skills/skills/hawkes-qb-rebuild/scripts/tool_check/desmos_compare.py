"""Desmos step 3 of 3: compare what Desmos returned (desmos_all.txt, the comma list from desmos_run.js)
with each card's stored Desmos values and the answer key. Desmos shows 12 significant digits; an endpoint the
student divides in Desmos uses the critical value as Desmos displays it (the division is Desmos's own double
arithmetic, the same as Python's float).

    python desmos_compare.py
"""
import json
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP as H

req = json.load(open('desmos_req.json'))
vals = open('desmos_all.txt').read().strip().split(',')
nq, nm, ns = len(req['q']), len(req['m']), len(req['st'])
assert len(vals) == nq + nm + ns, (len(vals), nq, nm, ns)
Q = {tuple(k): float(v) for k, v in zip(req['q'], vals[:nq])}
M = {k: float(v) for k, v in zip(req['m'], vals[nq:nq + nm])}
ST = {tuple(k): float(v) for k, v in zip(req['st'], vals[nq + nm:])}


def sig12(x):
    return float('%.12g' % x)


def pl(s):
    return len(s.split('.')[1]) if '.' in s else 0


def agree(x, want):
    return D(repr(x)).quantize(D(1).scaleb(-pl(want)), rounding=H) == D(want)


res, ex = defaultdict(lambda: defaultdict(int)), defaultdict(list)


def mark(k, ok, info):
    res[k]['ok' if ok else 'DIFF'] += 1
    if not ok and len(ex[k]) < 4:
        ex[k].append(info)


for j in json.load(open('desmos_jobs.json')):
    k, w = (j['q'], j['blk']), j['want']
    if j['kind'] == 'int':
        c, df = float(j['c']), j['df']
        lo_cv = sig12(Q[(df, repr(round((1 - c) / 2, 10)))])
        hi_cv = sig12(Q[(df, repr(round((1 + c) / 2, 10)))])
        mark(k, agree(lo_cv, w['cl']) and agree(hi_cv, w['cu']), (j['v'], 'critical values', lo_cv, w['cl'], hi_cv, w['cu']))
        N = float(D(w['N']))
        lo, hi = N / hi_cv, N / lo_cv
        if j['sd']:
            lo, hi = lo ** .5, hi ** .5
        lo, hi = sig12(lo), sig12(hi)
        mark(k, agree(lo, w['lo']) and agree(hi, w['hi']), (j['v'], 'endpoints', lo, w['lo'], hi, w['hi']))
        q = lambda x: D(repr(x)).quantize(D(1).scaleb(-j['dp']), rounding=H)
        mark(k, q(lo) == D(j['key'][0]) and q(hi) == D(j['key'][1]), (j['v'], 'KEY', lo, hi, j['key']))
    elif j['kind'] == 'cv':
        a, df = float(j['area']), j['df']
        r, l = sig12(Q[(df, repr(round(1 - a, 10)))]), sig12(Q[(df, repr(a))])
        mark(k, agree(r, w['right']) and agree(l, w['left']), (j['v'], r, w['right'], l, w['left']))
    elif j['kind'] == 'mss':
        mark(k, int(M[j['L']]) == int(w['n']), (j['v'], M[j['L']], w['n']))
    else:
        x = sig12(ST[(j['fn'], j['data'])])
        mark(k, agree(x, w['val']) or D(w['val']) == D('%.12g' % x), (j['v'], x, w['val']))
for k, v in res.items():
    print(k, dict(v), ex[k][:3])
print('DIFF on a "critical values" or "endpoints" line: read the value on screen in Desmos before changing a card '
      '(2026-11-16: 76.1920481663 shown, 662 stored).')
