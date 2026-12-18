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

def filled(q, row, t):
    """A choice as the student reads it in one version: expressions and variables filled in, nothing cut off; only
    spacing and unit markup removed (2026-11-30: a key held in an expression, or changed after 60 characters,
    was never compared)."""
    ex = {e.get('index'): str(e.get('value', '')) for e in q.get('expressions') or []}
    for _ in range(4):
        t = re.sub(r'@Expression\[(\d+)\]', lambda m: ex.get(int(m.group(1)), '?'), t)
        t = re.sub(r'(?:@Variable\.|\\variable\[)\w+\]?\[([A-Z]+)\]',
                   lambda m: str(row[col(m.group(1))]) if col(m.group(1)) < len(row) else '?', t)
    t = re.sub(r'\\mmlToken\{\w+\}(?:\[[^\]]*\])?\{([^}]*)\}', r'\1', t)
    t = re.sub(r'<[^>]+>|&nbsp;|\\(?:unitapplication|invistimes|unit)(?![A-Za-z])|[{}\u2061\u2062]|\s+', '', t)
    return t.replace('\\percent', '%')


def graded(q, st, row):
    """{credit: sorted list of the values a student must type} for one version of one step."""
    out = defaultdict(list)
    if st.get('answerType') != 'freeResponse':
        for a in st.get('answers') or []:
            t = a.get('text') or a.get('value') or ''
            out[int(a.get('credit') or 0)].append(filled(q, row, t))
            # the form compared before 2026-11-30, kept beside it: a change either form sees is a change.
            # An expression reference is read as the expression it names (2026-12-03): removing an unused
            # expression renumbers the later ones, which changes no choice (7.1.CQ5/CQ8 looked "graded").
            ex = {e.get('index'): str(e.get('value', '')) for e in q.get('expressions') or []}
            t = re.sub(r'@Expression\[(\d+)\]', lambda m: '@E{%s}' % ex.get(int(m.group(1)), '?'), t)
            # \variable[VAR][X] inside an expression is read as its value too (BEG4 8.3 walk T4, 2026-12-18): a moved
            # column (8.3.TB23-24 P3, b9fb97b9) read as a key change and asked for a false sign-off.
            t = re.sub(r'(?:@Variable\.|\\variable\[)\w+\]?\[([A-Z]+)\]', lambda m: row[col(m.group(1))] if col(m.group(1)) < len(row) else '?', t)
            out[('raw', int(a.get('credit') or 0))].append(re.sub(r'<[^>]+>|&nbsp;|\s+', '', t)[:60])
        return {k: sorted(v) for k, v in out.items()}
    for a in st.get('answers') or []:
        vals = []
        for tb in (a.get('textBoxes') or ([{'value': a.get('value')}] if a.get('value') else [])):
            raw = tb.get('value') or ''
            refs = re.findall(r'\\variable\[\w+\]\[([A-Z]+)\]', raw)
            if len(refs) > 1:     # a list in one box: every value, in order
                vals.append(re.sub(r'\s+', '', re.sub(r'\\variable\[\w+\]\[([A-Z]+)\]',
                    lambda m: row[col(m.group(1))] if col(m.group(1)) < len(row) else '?', raw)))
                continue
            m = refs or re.findall(r'\[([A-Z]+)\]', raw)
            v = (row[col(m[-1])] if m and col(m[-1]) < len(row) else '?') if m else raw
            # trailing zeros grade the same (2026-12-03): storing 0.2 as 0.20, as the stem's places ask
            # (Elite 5.2.CQ6 rule, 7.1.CQ7), is not a grading change.
            v = str(v).strip()
            if re.fullmatch(r'-?\d+\.\d*', v):
                v = v.rstrip('0').rstrip('.')
            vals.append(('-' if raw.startswith('-') else '') + v)
        out[int(a.get('credit') or 0)].append(','.join(vals))
    return {k: sorted(v) for k, v in out.items()}

def pair_versions(rows_o, rows_q):
    """[(original index, current index)]: each current version paired with the original version it came
    from, by the most equal cells (dropped versions shift every later position, so position is no guide).
    Greedy on the best scores; a pair needs at least half its non-empty cells equal. Two passes
    (2026-12-02): first the same cells in the same columns; then, for versions still unpaired, the same
    cell VALUES whatever their column letter (relettered columns made every version of 8.3.RD1 look new),
    with the same-column score breaking ties; only what is left after both is paired by position."""
    from collections import Counter

    def same_col(a, b):
        n = sum(1 for x, y in zip(a, b) if x and x == y)
        m = max(1, min(sum(1 for x in a if x), sum(1 for y in b if y)))
        return n / m

    def same_val(a, b):
        ca, cb = Counter(x for x in a if x), Counter(y for y in b if y)
        m = max(1, min(sum(ca.values()), sum(cb.values())))
        return sum((ca & cb).values()) / m, same_col(a, b)
    used_o, used_q, pairs = set(), set(), []
    for score in (same_col, same_val):
        cand = sorted(((score(o, q), i, j) for i, o in enumerate(rows_o) if i not in used_o
                       for j, q in enumerate(rows_q) if j not in used_q), reverse=True)
        for s, i, j in cand:
            if (s[0] if isinstance(s, tuple) else s) < 0.5:
                break
            if i in used_o or j in used_q:
                continue
            used_o.add(i); used_q.add(j); pairs.append((i, j))
    # versions left over on both sides (their columns were rewritten): paired in order
    lo = [i for i in range(len(rows_o)) if i not in used_o]
    lq = [j for j in range(len(rows_q)) if j not in used_q]
    k = min(len(lo), len(lq)) if len(rows_o) == len(rows_q) else 0
    rewritten = set(lq[:k])
    pairs += list(zip(lo[:k], lq[:k]))
    return sorted(pairs, key=lambda p: p[1]), rewritten


def compare(Q, O):
    """(report lines, set of current part indices whose grading changed). Dropped versions alone change
    no part: a part counts when its correct answers, their number, DecimalAccuracy or Tolerance changed,
    or it is new. The content gate asks for a sign-off on exactly these parts."""
    graded_parts = set()
    if True:
        rows_q, rows_o = [((X.get('variables') or [{}])[0] or {}).get('set') or [[]] for X in (Q, O)]
        lines = []
        pairs, rewritten = pair_versions(rows_o, rows_q)
        gone = sorted(set(range(len(rows_o))) - {i for i, _ in pairs})
        new = sorted(set(range(len(rows_q))) - {j for _, j in pairs})
        if len(rows_q) != len(rows_o) or gone or new:
            lines.append('- versions: %d -> %d%s%s' % (len(rows_o), len(rows_q),
                         ('; dropped (original numbers) v%s' % ', v'.join(str(i + 1) for i in gone)) if gone else '',
                         ('; new (current numbers) v%s' % ', v'.join(str(j + 1) for j in new)) if new else ''))
        if new:
            graded_parts |= set(range(len(Q['steps'])))   # a version nobody has read: every part (2026-11-30)
        if rewritten:
            lines.append('- %d version(s) have most of their columns rewritten (paired by position)' % len(rewritten))
        renum = any(i != j for i, j in pairs)
        if renum:
            lines.append('- versions below are named by their ORIGINAL number')
        # parts paired by what they ask (a part moved to another position is the same part)
        # same position when the part still asks the same thing; otherwise the original part (not yet
        # used) that asks the most similar thing
        import difflib
        ask = lambda st: re.sub(r'<[^>]+>|&nbsp;|\s+', '', st.get('questionStatement') or st.get('questionTemplate') or '')
        step_pairs, used = [None] * len(Q['steps']), set()
        for si, sq in enumerate(Q['steps']):
            if si < len(O['steps']) and ask(O['steps'][si]) == ask(sq):
                step_pairs[si] = (sq, O['steps'][si]); used.add(si)
        for si, sq in enumerate(Q['steps']):
            if step_pairs[si]:
                continue
            best = max(((difflib.SequenceMatcher(None, ask(so), ask(sq)).ratio(), oi) for oi, so in enumerate(O['steps']) if oi not in used),
                       default=(0, None))
            oi = best[1] if best[0] >= 0.6 else None
            if oi is None and si < len(O['steps']) and si not in used:
                oi = si
                lines.append('- Part %d: question wording changed (compared with original Part %d)' % (si + 1, si + 1))
            if oi is not None:
                used.add(oi)
                if oi != si:
                    lines.append('- parts reordered: current Part %d was Part %d' % (si + 1, oi + 1))
            step_pairs[si] = (sq, O['steps'][oi] if oi is not None else None)
        for si, (sq, so) in enumerate(step_pairs):
            if so is None:
                lines.append('- Part %d: NEW part' % (si + 1)); graded_parts.add(si); continue
            for k in (('DecimalAccuracy', 'Tolerance') if sq.get('answerType') == 'freeResponse' else ()):
                a1, a2 = (so.get('metadata') or {}).get(k), (sq.get('metadata') or {}).get(k)
                if str(a1) != str(a2):
                    lines.append('- Part %d %s: %s -> %s' % (si + 1, k, a1, a2)); graded_parts.add(si)
            co = sum(1 for x in so.get('answers') or [] if int(x.get('credit') or 0) == 100)
            cq = sum(1 for x in sq.get('answers') or [] if int(x.get('credit') or 0) == 100)
            wo = sum(1 for x in so.get('answers') or [] if int(x.get('credit') or 0) == 0)
            wq = sum(1 for x in sq.get('answers') or [] if int(x.get('credit') or 0) == 0)
            if (co, wo) != (cq, wq):
                lines.append('- Part %d answers: %d correct / %d wrong -> %d correct / %d wrong' % (si + 1, co, wo, cq, wq))
            if co != cq:
                graded_parts.add(si)
            changed = []
            for i, j in pairs:
                g1, g2 = graded(O, so, rows_o[i]), graded(Q, sq, rows_q[j])
                if g1.get(100) != g2.get(100) or g1.get(('raw', 100)) != g2.get(('raw', 100)):
                    changed.append((i + 1, g1.get(100), g2.get(100)))
            if changed:
                graded_parts.add(si)
                lines.append('- Part %d correct answers changed in %d version(s), e.g. %s' % (
                    si + 1, len(changed), '; '.join('v%d %s -> %s' % c for c in changed[:4])))
        if len(Q['steps']) != len(O['steps']):
            lines.append('- parts: %d -> %d' % (len(O['steps']), len(Q['steps'])))
    return lines, graded_parts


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
        lines, _ = compare(Q, O)
        if lines:
            total += 1
            L.append('## %s' % (Q.get('name') or name)); L += lines; L.append('')
    L.insert(3, '%d question(s) with graded changes.' % total); L.insert(4, '')
    txt = '\n'.join(L)
    if a.o: open(a.o, 'w', encoding='utf-8').write(txt)
    print(txt if not a.o else '%d question(s) with graded changes -> %s' % (total, a.o))

if __name__ == '__main__':
    main()
