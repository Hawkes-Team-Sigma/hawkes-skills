#!/usr/bin/env python3
"""Key-change list: every change to what is graded, original scrape -> current writer files.

For each question and step: answers added or removed (by credit), DecimalAccuracy and Tolerance
changes, and every version whose graded values (100% and 0% answers, rendered per version)
differ. Each changed key needs a reason and a rule source before upload (author, 2026-11-17).

usage: key_changes.py <original folder> <current folder> [-o key_changes.md]
"""
import argparse, glob, json, os, re
from collections import defaultdict

def col(c): return sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(c))) - 1

def graded(q, st, row):
    """{credit: sorted list of the values a student must type} for one version of one step."""
    out = defaultdict(list)
    if st.get('answerType') != 'freeResponse':
        for a in st.get('answers') or []:
            t = a.get('text') or a.get('value') or ''
            t = re.sub(r'@Variable\.\w+\[([A-Z]+)\]', lambda m: row[col(m.group(1))] if col(m.group(1)) < len(row) else '?', t)
            out[int(a.get('credit') or 0)].append(re.sub(r'<[^>]+>|\s+', '', t)[:60])
        return {k: sorted(v) for k, v in out.items()}
    for a in st.get('answers') or []:
        vals = []
        for tb in (a.get('textBoxes') or ([{'value': a.get('value')}] if a.get('value') else [])):
            m = re.findall(r'\[([A-Z]+)\]', tb.get('value') or '')
            v = (row[col(m[-1])] if m and col(m[-1]) < len(row) else '?') if m else tb.get('value')
            vals.append(('-' if (tb.get('value') or '').startswith('-') else '') + str(v))
        out[int(a.get('credit') or 0)].append(','.join(vals))
    return {k: sorted(v) for k, v in out.items()}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('orig'); ap.add_argument('cur'); ap.add_argument('-o', default=None)
    a = ap.parse_args()
    L = ['# Key changes: original -> current', '',
         'Every change to what a student is graded on. Each needs a reason and a rule source before upload.', '']
    total = 0
    for f in sorted(glob.glob(os.path.join(a.cur, '*_writer.json'))):
        name = os.path.basename(f); o = os.path.join(a.orig, name)
        if not os.path.exists(o):
            L.append('## %s: NEW (no original)' % name); continue
        Q, O = json.load(open(f, encoding='utf-8')), json.load(open(o, encoding='utf-8'))
        rows_q, rows_o = Q['variables'][0]['set'], O['variables'][0]['set']
        lines = []
        if len(rows_q) != len(rows_o):
            lines.append('- versions: %d -> %d' % (len(rows_o), len(rows_q)))
        for si, (sq, so) in enumerate(zip(Q['steps'], O['steps'])):
            for k in (('DecimalAccuracy', 'Tolerance') if sq.get('answerType') == 'freeResponse' else ()):
                a1, a2 = (so.get('metadata') or {}).get(k), (sq.get('metadata') or {}).get(k)
                if str(a1) != str(a2):
                    lines.append('- Part %d %s: %s -> %s' % (si + 1, k, a1, a2))
            co = sum(1 for x in so.get('answers') or [] if int(x.get('credit') or 0) == 100)
            cq = sum(1 for x in sq.get('answers') or [] if int(x.get('credit') or 0) == 100)
            wo = sum(1 for x in so.get('answers') or [] if int(x.get('credit') or 0) == 0)
            wq = sum(1 for x in sq.get('answers') or [] if int(x.get('credit') or 0) == 0)
            if (co, wo) != (cq, wq):
                lines.append('- Part %d answers: %d correct / %d wrong -> %d correct / %d wrong' % (si + 1, co, wo, cq, wq))
            changed = []
            for v in range(min(len(rows_q), len(rows_o))):
                g1, g2 = graded(O, so, rows_o[v]), graded(Q, sq, rows_q[v])
                if g1.get(100) != g2.get(100):
                    changed.append((v + 1, g1.get(100), g2.get(100)))
            if changed:
                lines.append('- Part %d correct answers changed in %d version(s), e.g. %s' % (
                    si + 1, len(changed), '; '.join('v%d %s -> %s' % c for c in changed[:4])))
        if len(Q['steps']) != len(O['steps']):
            lines.append('- parts: %d -> %d' % (len(O['steps']), len(Q['steps'])))
        if lines:
            total += 1
            L.append('## %s' % (Q.get('name') or name)); L += lines; L.append('')
    L.insert(3, '%d question(s) with graded changes.' % total); L.insert(4, '')
    txt = '\n'.join(L)
    if a.o: open(a.o, 'w', encoding='utf-8').write(txt)
    print(txt if not a.o else '%d question(s) with graded changes -> %s' % (total, a.o))

if __name__ == '__main__':
    main()
