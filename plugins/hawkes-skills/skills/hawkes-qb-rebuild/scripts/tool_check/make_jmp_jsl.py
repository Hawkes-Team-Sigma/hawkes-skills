"""Write one JSL file that runs every JMP route in the 8.5 cards, version by version, and saves what JMP gives."""
import re, json, os
import panels as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
OUT = os.path.join(OUTDIR, 'jmp_out.txt').replace('\\', '/')
Q, MSS, DIST = set(), [], []
meta = []
for name in P.TECH:
    q, S, panels = P.load(name)
    for (blk, tool), t in panels.items():
        if tool != 'jmp':
            continue
        for i in range(len(S)):
            if blk == 'tcv':
                e, df = P.val(S, i, 'E'), P.val(S, i, 'D')
                Q.add((df, repr(round(1 - float(e), 10))))
                Q.add((df, e))
            elif 'DistributionCalculator' in t:
                df = re.search(r'DF to ⟦\{(\w+)\}', t).group(1)
                c = re.search(r'type ⟦\{(\w+)\}⟧ in Probability', t).group(1)
                df, c = P.val(S, i, df), float(P.val(S, i, c))
                Q.add((df, repr(round((1 - c) / 2, 10))))
                Q.add((df, repr(round((1 + c) / 2, 10))))
            elif blk == 'tmss':
                f = re.search(r'⟦(Col Minimum[^⟧]*)⟧', t).group(1)
                MSS.append((name, i + 1, re.sub(r'\{(\w+)\}', lambda m: P.val(S, i, m.group(1)), f)))
            else:   # Distribution platform (summary statistics, or the confidence interval)
                dcol = None
                for (b2, t2), tt in panels.items():
                    if t2 == 'xl' and b2 in ('t3sd', 'tsv'):
                        dcol = re.search(r'A1:A\s*⟦\d+⟧: ⟦\{(\w+)\}', tt).group(1)
                if 'Confidence Interval' in t:
                    c = re.search(r'Confidence Interval , then ⟦\{(\w+)\}', t).group(1)
                    c = P.val(S, i, c)
                else:
                    c = ''
                DIST.append((name, blk, i + 1, P.val(S, i, dcol), c))

SAVE = 'Save Text File("%s", out);' % OUT
js = ['out = "";']
qs = sorted(Q)
js.append('qs = {%s};' % ', '.join('{%s, %s}' % (a, b) for a, b in qs))
js.append('For(i = 1, i <= N Items(qs), i++, out = out || "Q|" || Char(qs[i][1]) || "|" || Char(qs[i][2]) || "|" || Char(ChiSquare Quantile(qs[i][2], qs[i][1]), 30, 15) || "\\!N");')
# Minimum sample sizes and the Distribution platform are in make_jmp2.py: a 4,999-row formula table here
# hung JMP under automation (2026-11-16), so make_jmp2 evaluates the card's formula in a loop.
js.append('Save Text File("%s", out);' % OUT)
open(os.path.join(OUTDIR, 'run_jmp.jsl'), 'w', encoding='utf-8').write('\n'.join(js))
print(len(qs), 'quantiles -> run_jmp.jsl; run make_jmp2.py for the rest')
