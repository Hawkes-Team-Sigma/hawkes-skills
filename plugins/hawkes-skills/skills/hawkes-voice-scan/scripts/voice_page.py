"""Check the readers' returns and build the one before/after page.

  python voice_page.py <scan folder> --returns <r1.txt> <r2.txt> ... --book <chapter .txt> --title "Chapter 11"

Each return is the reader's message: a JSON array, then optional OTHER: lines. Every passage must have a verdict.
A rewrite that breaks a check is shown with the reason and is not ready to approve. If the scan was run with
--controls, prints how many book passages were wrongly marked and how many planted sentences were caught.
"""
import argparse, collections, html, json, os, re, sys

E = html.escape
NAMES = {'dash': 'Long dash', 'shorthand': 'Shorthand for a book term', 'emphasis': 'All capitals', 'inflated': 'Inflated wording',
         'figure': 'Idiom or metaphor', 'pattern': 'Stock pattern', 'chatty': 'Chatty', 'dense': 'Too dense'}


def norm(t): return re.sub(r'\W+', ' ', t.lower()).strip()


def problems(p, r, book):
    old, new, out = p['text'], r.get('rewrite') or '', []
    if not new.strip(): return ['no rewrite given']
    if '\u2014' in new: out.append('the rewrite has a long dash')
    if new.count('#') != old.count('#'): out.append(f"filled-in values changed ({old.count('#')} before, {new.count('#')} after)")
    num = lambda t: sorted(re.findall(r'\d+(?:\.\d+)?', t))
    if num(old) != num(new): out.append('numbers changed')
    if norm(old) == norm(new) and '\u2014' not in old and not re.search(r'\b[A-Z]{2,}\b', old): out.append('nothing changed')
    if not set(r.get('codes') or []) & set(NAMES): out.append('no reason from the list')
    if r.get('quote') and norm(r['quote']) not in norm(old) and '...' not in r['quote']: out.append('the quoted words are not in the passage')
    m = re.search(r'Remember that[^.]*\.(?!\d)', new)
    if 'Explain Error' in p['place'] and m and len(m[0]) > 120: out.append(f'the Remember sentence is {len(m[0])} characters (limit 120)')
    if r.get('model') and r['model'] != 'none found' and norm(r['model']) not in book: r['model'] = 'none found'; r['bad_model'] = True
    return out


def diff(a, b):
    import difflib
    x, y = re.findall(r'\s+|[^\s]+', a), re.findall(r'\s+|[^\s]+', b); l, r = [], []
    for op, i, j, k, m in difflib.SequenceMatcher(None, x, y, False).get_opcodes():
        s, t = E(''.join(x[i:j])), E(''.join(y[k:m]))
        l.append(s if op == 'equal' or not s.strip() else f'<del>{s}</del>'); r.append(t if op == 'equal' or not t.strip() else f'<ins>{t}</ins>')
    return ''.join(l), ''.join(r)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('folder'); a.add_argument('--returns', nargs='+', required=True)
    a.add_argument('--book', required=True); a.add_argument('--title', required=True); a.add_argument('--corrections', help='json {id: rewrite}, made when checking the findings')
    a.add_argument('--facts', help='json [[where, now, proposed]]: wrong facts and grammar slips, each checked in the file'); a = a.parse_args()
    key = os.path.join(a.folder, 'controls_key.json')
    if not os.path.exists(key): key = os.path.join(a.folder, 'passages.json')
    P = json.load(open(key, encoding='utf-8')); book = norm(open(a.book, encoding='utf-8').read())
    R, other = {}, []
    for f in a.returns:
        t = open(f, encoding='utf-8').read(); arr, end = json.JSONDecoder().raw_decode(t[t.index('['):])
        for x, y in re.findall(r'READ:?\W*P(\d+) to P(\d+)', t):    # short form, one line per packet: only the passages to change are listed
            R.update({i: dict(id=i, verdict='ok') for i in P if int(x) <= int(i[1:]) <= int(y)})
        for r in arr: R[r['id']] = r
        other += [x.strip() for x in t[t.index('[') + end:].splitlines() if re.search(r'P\d{3}', x)]
    missing = sorted(set(P) - set(R))
    if missing: sys.exit(f'{len(missing)} passages have no verdict: {missing[:20]}')
    for i, x in (json.load(open(a.corrections, encoding='utf-8')) if a.corrections else {}).items():
        if x is None: R[i] = dict(id=i, verdict='ok')      # null: the finding was dropped when it was checked
        else: R[i]['rewrite'] = x
    mark = lambda i: R[i]['verdict'] == 'change'
    for s in ('listed', 'sample', 'book', 'planted'):
        ids = [i for i in P if P[i]['src'] == s]
        if ids: print(f'{s}: {sum(map(mark, ids))} of {len(ids)} marked')
    for i in P:
        if P[i]['src'] == 'book' and mark(i): print('  BOOK MARKED', i, R[i].get('codes'), P[i]['text'][:160])
        if P[i]['src'] == 'planted' and not mark(i): print('  PLANTED MISSED', i, P[i]['text'][:160])
    find = [i for i in P if P[i]['src'] in ('listed', 'sample') and mark(i)]
    bad = {i: problems(P[i], R[i], book) for i in find}
    codes = collections.Counter(c for i in find for c in R[i].get('codes') or [])
    print(f'{len(find)} findings; {sum(map(bool, bad.values()))} fail a check;', dict(codes))
    print('model phrase not in the chapter, removed:', sum('bad_model' in R[i] for i in find))
    print(collections.Counter(re.sub(r'\d+', 'N', b) for v in bad.values() for b in v))
    groups = collections.OrderedDict()
    for i in find: groups.setdefault(os.path.basename(P[i]['file']), []).append(i)
    b = [f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{E(a.title)} voice scan</title><style>'
         'body{font:16px/1.5 Segoe UI,Arial,sans-serif;max-width:1100px;margin:24px auto;padding:0 16px;color:#1b1b1b}'
         'h2{font-size:19px;margin:32px 0 8px;border-bottom:2px solid #1f3a5f}table{width:100%;border-collapse:collapse;table-layout:fixed}'
         'td,th{border:1px solid #bbb;padding:8px 10px;vertical-align:top;text-align:left;overflow-wrap:anywhere}th{background:#eef2f7}'
         'del{background:#fbdcdc}ins{background:#d9f2dd;text-decoration:none}.m{font-size:14px;color:#444}.x{color:#9b1c1c;font-weight:600}</style>',
         f'<h1>{E(a.title)}: wording that does not sound like the book</h1>',
         f'<p>{len(find)} passages in {len(groups)} files. Nothing has been changed. # stands for a value filled in by the question.</p>',
         '<ul>' + ''.join(f'<li>{NAMES[c]}: {n}</li>' for c, n in codes.most_common() if c in NAMES) + '</ul>']
    if a.facts:
        fs = json.load(open(a.facts, encoding='utf-8')); other = []
        b.append(f'<h2>Not voice: {len(fs)} content fixes found on the way</h2><table><tr><th>Where</th><th>Now, and why it is wrong</th><th>Proposed</th></tr>' +
                 ''.join('<tr>' + ''.join(f'<td>{E(c)}</td>' for c in x) + '</tr>' for x in fs) + '</table>')
    for f, ids in groups.items():
        b.append(f'<h2>{E(f)}</h2><table><tr><th>Now</th><th>Proposed</th></tr>')
        for i in ids:
            l, r = diff(P[i]['text'], R[i].get('rewrite') or ''); x = R[i]
            why = ', '.join(NAMES.get(c, c) for c in x.get('codes') or [])
            also = P[i].get('also') or []
            b.append(f'<tr><td>{l}<div class="m">{i}, {E(P[i]["place"])}' +
                     (f'. Also in {E(", ".join(os.path.basename(z) for z in also))}' if also else '') + f'</div></td><td>{r}<div class="m">{E(why)}' +
                     (f'. Book: “{E(x["model"])}”' if x.get('model') and x['model'] != 'none found' else '') + '</div>' +
                     (f'<div class="x">Not ready: {E("; ".join(bad[i]))}</div>' if bad[i] else '') + '</td></tr>')
        b.append('</table>')
    if other: b.append('<h2>Other things the readers noticed</h2><ul>' + ''.join(f'<li>{E(o)}</li>' for o in other) + '</ul>')
    out = os.path.join(a.folder, 'voice_before_after.html'); open(out, 'w', encoding='utf-8').write('\n'.join(b) + '</html>')
    json.dump({i: dict(P[i], **R[i], checks=bad[i]) for i in find}, open(os.path.join(a.folder, 'findings.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print(out)


main()
