"""Compare JMP's results (jmp_out.txt from run_jmp.jsl: quantiles; jmp_out2.txt from run_jmp2.jsl: minimum
sample sizes and the Distribution platform) with each card's stored JMP values and the answer key.

    python jmp_compare.py <writer files or folder>

Distribution values are the text JMP displays (Summary Statistics 7 places, Confidence Intervals 6, trailing
zeros dropped). The JMP Distribution Calculator (a teaching module) cannot be scripted: its critical values
are checked with JMP's ChiSquare Quantile and compared at the card's places.
"""
import re
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP as H
import panels as P

pl = lambda s: len(s.split('.')[1]) if '.' in s else 0
qz = lambda x, k: D(x).quantize(D(1).scaleb(-k), rounding=H)
Q, M, DD = {}, {}, {}
for line in open('jmp_out.txt', encoding='utf-8'):
    p = line.strip().split('|')
    if p[0] == 'Q':
        Q[(p[1], repr(float(p[2])))] = float(p[3])
for line in open('jmp_out2.txt', encoding='utf-8'):
    p = line.rstrip('\n').split('|')
    if p[0] == 'M':
        M[(p[1], int(p[2]))] = p[3]
    elif p[0] == 'D':
        DD[(p[1], p[2], int(p[3]))] = p[4]
res, ex = defaultdict(lambda: defaultdict(int)), defaultdict(list)


def mark(k, kind, info):
    res[k][kind] += 1
    if kind not in ('same', 'rounded', 'KEY ok') and len(ex[k]) < 3:
        ex[k].append(info)


def cmp(got, want):
    if D(got) == D(want):
        return 'same'
    if pl(want) < pl(got) and qz(got, pl(want)) == D(want):
        return 'rounded'
    if pl(want) > pl(got) and qz(want, pl(got)) == D(got):
        return 'jmp shows fewer places'
    return 'WRONG'


for name in P.TECH:
    q, S, panels = P.load(name)
    lab = P.label(name)
    st = q['steps'][0]
    dp = int(st['metadata'].get('DecimalAccuracy', 0))
    lo_c = re.search(r'\[(\w+)\]$', [x for x in st['answers'] if x.get('isCorrect')][0]['value']).group(1)
    hi_c = P.colname(P.colidx(lo_c) + 1)
    for (blk, tool), t in panels.items():
        if tool != 'jmp':
            continue
        k = (lab, blk)
        for i in range(len(S)):
            v = lambda c: P.val(S, i, c)
            if blk == 'tcv':
                e, df = v('E'), v('D')
                mark(k, cmp(repr(Q[(df, repr(round(1 - float(e), 10)))]), v('I')), (i + 1, 'right', v('I')))
                mark(k, cmp(repr(Q[(df, repr(float(e)))]), v('J')), (i + 1, 'left', v('J')))
            elif 'DistributionCalculator' in t:
                dfc = re.search(r'DF to ⟦\{(\w+)\}', t).group(1)
                cc = re.search(r'type ⟦\{(\w+)\}⟧ in Probability', t).group(1)
                lc, hc = re.search(r'low = ⟦\{(\w+)\}⟧, high = ⟦\{(\w+)\}', t).groups()
                df, c = v(dfc), float(v(cc))
                mark(k, cmp(repr(Q[(df, repr(round((1 - c) / 2, 10)))]), v(lc)), (i + 1, 'low', v(lc)))
                mark(k, cmp(repr(Q[(df, repr(round((1 + c) / 2, 10)))]), v(hc)), (i + 1, 'high', v(hc)))
            elif blk == 'tmss':
                mark(k, 'same' if int(float(M[(lab, i + 1)])) == int(v('E')) else 'WRONG', (i + 1, M[(lab, i + 1)], v('E')))
            else:
                txt = DD[(lab, blk, i + 1)]
                res_cols = re.findall(r'\{(\w+)\}', t[t.rfind('Result'):].split('<div')[0])
                if blk == 't3sd':
                    g = re.search(r'Std Dev ([\d.]+)', txt).group(1)
                    mark(k, cmp(g, v(res_cols[-1])), (i + 1, g, v(res_cols[-1])))
                elif blk == 'tsv':
                    g = re.search(r'Variance ([\d.]+)', txt).group(1)
                    mark(k, cmp(g, v(res_cols[-1])), (i + 1, g, v(res_cols[-1])))
                else:
                    m = re.search(r'Std Dev ([\d.]+) ([\d.]+) ([\d.]+)', txt.split('#CI#')[1])
                    a, b = m.group(2), m.group(3)
                    A, B = (res_cols[-2], res_cols[-1]) if blk == 'tsdi' else \
                        re.search(r'table, ⟦\{(\w+)\}⟧ and ⟦\{(\w+)\}', t).groups()
                    mark(k, cmp(a, v(A)), (i + 1, a, v(A)))
                    mark(k, cmp(b, v(B)), (i + 1, b, v(B)))
                    lo, hi = (D(a), D(b)) if blk == 'tsdi' else (D(a) ** 2, D(b) ** 2)
                    ok = qz(lo, dp) == D(v(lo_c)) and qz(hi, dp) == D(v(hi_c))
                    mark(k, 'KEY ok' if ok else 'KEY WRONG', (i + 1, str(lo), str(hi), v(lo_c), v(hi_c)))
for k, v in res.items():
    print(k, dict(v), ex[k])
