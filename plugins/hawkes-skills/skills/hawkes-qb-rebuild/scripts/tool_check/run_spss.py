"""SPSS check, run by SPSS's own Python (statisticspython3.bat): every version of every card, in real SPSS.
- Compute Variable cards: the card's Numeric Expression, evaluated by SPSS (IDF.CHISQ, SQRT), full double.
- Minimum sample size: the card's syntax, run as typed, Minimum read from the Descriptives table.
- Frequencies cards: the data typed as a numeric variable (default F8.2), Frequencies with Std. deviation /
  Variance, the value read as SPSS prints it in the Statistics table (OMS, text)."""
import sys, os, re, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUTDIR = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()   # results go where you run it, not into the skill
import panels as P
import spss, spssaux

EXPR = re.compile(r'⟦([^⟧]*)⟧')


def sub(s, S, i):
    return re.sub(r'\{(\w+)\}', lambda m: P.val(S, i, m.group(1)), s)


def oms_text(cmds):
    out = os.path.join(tempfile.gettempdir(), 'spss_oms_%d.txt' % os.getpid())
    spss.Submit(['OMS /SELECT TABLES /DESTINATION FORMAT=TEXT OUTFILE="%s" /TAG="t".' % out] + cmds + ['OMSEND TAG="t".'])
    return open(out, encoding='utf-8', errors='replace').read()


jobs = []        # (question, block, version, col, kind, payload)
for name in P.TECH:
    q, S, panels = P.load(name)
    for (blk, tool), t in panels.items():
        if tool != 'sp':
            continue
        res = t[t.rfind('Result'):]
        cols = re.findall(r'(?:≈|=|\(⟦|, ⟦|= ⟦)\{(\w+)\}', res)
        for i in range(len(S)):
            if blk in ('tvi', 'tsdi'):
                ex = [e for e in EXPR.findall(t) if 'IDF.CHISQ' in e]
                for e, c in zip(ex, cols):
                    jobs.append((P.label(name), blk, i + 1, c, 'expr', sub(e, S, i)))
            elif blk == 'tcv':
                ex = [e for e in EXPR.findall(t) if 'IDF.CHISQ' in e]
                for e, c in zip(ex, cols):
                    jobs.append((P.label(name), blk, i + 1, c, 'expr', sub(e, S, i)))
            elif blk == 'tmss':
                lines = [sub(e, S, i) for e in EXPR.findall(t) if e.startswith(('INPUT', 'LOOP', 'END', 'COMPUTE', 'SELECT', 'DESCRIPTIVES'))]
                jobs.append((P.label(name), blk, i + 1, cols[0], 'syntax', lines))
            elif blk in ('t3sd', 'tsv'):
                dcol = None
                for (b2, t2), tt in panels.items():
                    if b2 == blk and t2 == 'xl':
                        dcol = re.search(r'A1:A\s*⟦\d+⟧: ⟦\{(\w+)\}', tt).group(1)
                jobs.append((P.label(name), blk, i + 1, cols[0], 'freq', (P.val(S, i, dcol), 'STDDEV' if blk == 't3sd' else 'VARIANCE')))

out = []
# 1. Compute Variable expressions: one case, one variable per job
ex = [j for j in jobs if j[4] == 'expr']
spss.Submit(['NEW FILE.', 'INPUT PROGRAM.', 'COMPUTE v = 1.', 'END CASE.', 'END FILE.', 'END INPUT PROGRAM.', 'EXECUTE.'])
for k in range(0, len(ex), 200):
    part = ex[k:k + 200]
    spss.Submit(['COMPUTE x%d = %s.' % (k + n, j[5]) for n, j in enumerate(part)] + ['EXECUTE.'])
cur = spss.Cursor()
row = cur.fetchone()
cur.close()
for n, j in enumerate(ex):
    out.append(list(j[:5]) + [j[5], repr(row[1 + n])])
# 2. syntax (minimum sample size), Minimum from the Descriptives table as printed
for j in [j for j in jobs if j[4] == 'syntax']:
    txt = oms_text(['NEW FILE.'] + j[5])
    m = re.search(r'\n\s*n\s+(\d+)\s+(\S+)', txt)
    out.append(list(j[:5]) + [' / '.join(j[5][-3:]), m.group(2) if m else 'NOT FOUND: ' + txt[-300:]])
# 3. Frequencies, the statistic as SPSS prints it
for j in [j for j in jobs if j[4] == 'freq']:
    data, stat = j[5]
    vals = [v.strip() for v in data.split(',')]
    cmds = ['NEW FILE.', 'DATA LIST FREE / x.', 'BEGIN DATA', ' '.join(vals), 'END DATA.',
            'FORMATS x (F8.2).', 'FREQUENCIES VARIABLES=x /FORMAT=NOTABLE /STATISTICS=%s.' % stat]
    txt = oms_text(cmds)
    m = re.search(r'(Std\. Deviation|Variance)\s+([-\d.,]+)', txt)
    out.append(list(j[:5]) + [data, m.group(2) if m else 'NOT FOUND: ' + txt[-300:]])
json.dump(out, open(os.path.join(OUTDIR, 'spss_out.json'), 'w'), indent=0)
print('spss done', len(out))
