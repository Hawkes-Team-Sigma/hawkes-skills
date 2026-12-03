"""Compare SPSS's results (spss_out.json from run_spss.py) with each card's stored SPSS values.

    python spss_compare.py <writer files or folder>

Compute Variable values are SPSS's full double, compared at the card's places. Frequencies values are what
SPSS PRINTS (OMS text): 'spss shows fewer places' means the card needs the Cell Format decimals step
(hawkes-qb-tech-answers, "A tool's displayed decimals"), or the card's value is wrong.
"""
import json
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP as H
import panels as P

out = json.load(open('spss_out.json'))
S_of = {P.label(n): P.load(n)[1] for n in P.TECH}
pl = lambda x: len(x.split('.')[1]) if '.' in x else 0
res, ex = defaultdict(lambda: defaultdict(int)), defaultdict(list)
for q, blk, v, c, kind, inp, got in out:
    want = P.val(S_of[q], v - 1, c).strip()
    if kind == 'expr':
        k = 'same' if D(got).quantize(D(1).scaleb(-pl(want)), rounding=H) == D(want) else 'WRONG'
    else:
        gs = got.strip()
        if gs.startswith('NOT'):
            k = 'NOTFOUND'
        else:
            gv = D('0' + gs if gs.startswith('.') else gs.replace(',', ''))
            if gv == D(want):
                k = 'same'
            elif D(want).quantize(D(1).scaleb(-pl(str(gv))), rounding=H) == gv:
                k = 'spss shows fewer places'
            else:
                k = 'WRONG'
    res[(q, blk)][k] += 1
    if k != 'same' and len(ex[(q, blk)]) < 3:
        ex[(q, blk)].append((v, c, want, got))
for k, v in res.items():
    print(k, dict(v), ex[k])
