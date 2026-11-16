"""Desmos jobs: per question and version, what to evaluate in the real Desmos engine and what the card stores."""
import re, json
import panels as P

T = r'⟦(\{\w+\}|[\d.]+)⟧'


def tok(s, S, i):
    return P.val(S, i, s[1:-1]) if s.startswith('{') else s


jobs = []
for name in P.TECH:
    q, S, panels = P.load(name)
    st = q['steps'][0]
    dp = int(st['metadata'].get('DecimalAccuracy', 0))
    lo = re.search(r'\[(\w+)\]$', [x for x in st['answers'] if x.get('isCorrect')][0]['value']).group(1)
    hi = P.colname(P.colidx(lo) + 1)
    for (blk, tool), t in panels.items():
        if tool != 'ds':
            continue
        for i in range(len(S)):
            job = dict(q=P.label(name), blk=blk, v=i + 1)
            if blk in ('tvi', 'tsdi'):
                df = re.search(r'degrees of freedom ' + T, t).group(1)
                c = re.search(T + ' as the area', t).group(1)
                r1, r2 = re.search(r'read ⟦\{(\w+)\}⟧ and ⟦\{(\w+)\}⟧', t).groups()
                seg = t[t.find('Compute'):t.rfind('Result')]
                TK = r'\{(\w+)\}|⟦([\d.]+)⟧'
                toks = re.findall(r'\{(\w+)\}', seg.split('Divide')[0])
                s, ncol = toks[-2], toks[-1]
                sq = blk == 'tsdi'
                ends = []
                for part in seg.split('÷')[1:]:
                    tk = [x for x, y in re.findall(TK, part) if x]
                    ends.append(tk[1])
                job.update(kind='int', sd=blk == 'tsdi', df=tok(df, S, i), c=tok(c, S, i), s=P.val(S, i, s), sq=sq,
                           want=dict(cl=P.val(S, i, r1), cu=P.val(S, i, r2), N=P.val(S, i, ncol),
                                     lo=P.val(S, i, ends[0]), hi=P.val(S, i, ends[1])),
                           key=[P.val(S, i, lo), P.val(S, i, hi)], dp=dp)
            elif blk == 'tcv':
                job.update(kind='cv', area=P.val(S, i, 'E'), df=P.val(S, i, 'D'),
                           want=dict(right=P.val(S, i, 'I'), left=P.val(S, i, 'J')))
            elif blk == 'tmss':
                forms = re.findall(r'⟦([^⟧]*)⟧', t)
                L = [f for f in forms if f.startswith('L=')][0]
                L = re.sub(r'\{(\w+)\}', lambda m: P.val(S, i, m.group(1)), L)
                job.update(kind='mss', L=L, want=dict(n=P.val(S, i, re.search(r'= ⟦\{(\w+)\}⟧\s*$', t[t.rfind('Result'):].split('<div')[0].strip() + ' ').group(1) if False else 'E')))
            elif blk in ('t3sd', 'tsv'):
                dcol = re.search(r'L = \[\{(\w+)\}\]', t).group(1)
                rcol = re.search(r'=\{(\w+)\}⟧\s*$', t.split('<div')[0].strip()).group(1)
                job.update(kind='stat', fn='stdev' if blk == 't3sd' else 'var', data=P.val(S, i, dcol), want=dict(val=P.val(S, i, rcol)))
            jobs.append(job)
json.dump(jobs, open('desmos_jobs.json', 'w'), separators=(',', ':'))
print(len(jobs), 'jobs', len(json.dumps(jobs, separators=(',', ':'))), 'bytes')
from collections import Counter
print(Counter((j['q'], j['blk']) for j in jobs))
