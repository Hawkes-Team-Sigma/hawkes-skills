"""Which OT panels, QB questions, FF cards and guide rows a Rguroo change touches.

  python rguroo_impact.py "Mean Inference > One Population"   # name a route (dialog)
  python rguroo_impact.py "Variance Inference" Binomial        # any part of a route name
  python rguroo_impact.py plot                                 # a kind: analytics, probability,
                                                               # distribution, plot, data, applet, typed
  python rguroo_impact.py --notes notes.txt                    # find routes named in release or news text
  python rguroo_impact.py ... --out report.md                  # also write the report

Reads references/rguroo_routes.json and rguroo_where_used.json (run build_rguroo_routes.py first).
Only reports; it never edits content.
"""
import argparse, json, os, re, sys

REF = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
GUIDE = r'C:/Users/hassaf/GitHub/beg-evaluation/stat-tools/instructor-guides/BEG4_Rguroo_Instructor_Guide.html'
try:
    from audit_rguroo_guide import guide_rows, guide_words
    GUIDE_ROWS = guide_rows(open(GUIDE, encoding='utf-8').read()) if os.path.exists(GUIDE) else []
except ImportError:
    GUIDE_ROWS, guide_words = [], None

KINDS = ('analytics', 'probability', 'distribution', 'plot', 'data', 'applet', 'typed')


def load():
    w = json.load(open(os.path.join(REF, 'rguroo_where_used.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(REF, 'rguroo_routes.json'), encoding='utf-8'))
    return w, r


def resolve(name, routes):
    if name in routes:
        return [name]
    if name.lower() in KINDS:
        return [k for k, v in routes.items() if v['kind'] == name.lower()]
    low = name.lower().lstrip('.')
    hits = [k for k in routes if k.lower().lstrip('.') == low]
    return hits or [k for k in routes if low in k.lower()] or [name]


def routes_in_notes(text, routes):
    """Routes a note names: a dialog by its distinctive words (the last segment, or the whole path
    when the last segment is "One Population" and the like), a distribution by its name, typed code
    by the name as a whole word."""
    hits = []
    for k, v in routes.items():
        if v['kind'] == 'typed':
            rx = r'(?<![\w])' + re.escape(k.split(' (')[0]) + r'(?![\w])'
        elif v['kind'] == 'distribution':
            rx = r'(?i)\b' + re.escape(k.split(': ', 1)[1]) + r'\b'
        else:
            parts = [p for p in k.split(' > ')]
            last = parts[-1]
            words = k if re.match(r'(?i)(one|two)( &| population)', last) else last
            if last in ('Continuous', 'Discrete'):
                words = parts[0]  # "Probability Calculator" names both calculators
            rx = r'(?i)' + r'\W+'.join(re.escape(w) for w in re.split(r'\s*>\s*|\s+', words) if w)
        if re.search(rx, text):
            hits.append(k)
    return hits


def report(names, w, r):
    routes = w['routes']
    L = ['# Rguroo change impact', '', 'Routes checked: ' + ', '.join(names), '']
    ot, qb, ff, guide = set(), set(), set(), set()
    for n in names:
        if n not in routes:
            L.append('- **%s**: not a route we teach (no OT, QB or FF use found).' % n)
            continue
        v = routes[n]
        ot |= set(v['ot']); qb |= set(v['qb']); ff |= set(v['ff'])
        L += ['## %s (%s)' % (n, v['kind']), '',
              'Rguroo source: ' + (', '.join(v['tool_docs_keys']) or '**no source yet**'), '',
              '- OT panels (%d): %s' % (len(v['ot']), ', '.join(
                  e + ('' if v.get('ot_walk', {}).get(e) == 'walked' else ' (%s)' % v.get('ot_walk', {}).get(e, 'not walked'))
                  for e in v['ot']) or '-'),
              '- QB files (%d): %s' % (len(v['qb']), ', '.join(v['qb']) or '-'),
              '- FF cards (%d): %s' % (len(v['ff']), ', '.join(v['ff']) or '-'),
              '- Tech-block templates (%d): %s' % (len(v.get('tpl', [])), ', '.join(v.get('tpl', [])) or '-')]
        g_hits = [g['section'] for g in GUIDE_ROWS if guide_words and guide_words(n, g['tool'] + ' ' + g['diff'])]
        if g_hits:
            L.append('- Rguroo instructor guide, "Functions and differences by section": ' + ', '.join(g_hits))
            guide.update(g_hits)
        L.append('')
    ops = [o['operation'] for o in r['operations'] if set(names) & set(o['routes'])]
    L += ['## Total', '', 'OT panels %d, QB files %d, FF cards %d, instructor guide rows %d. Operations: %s.' % (
        len(ot), len(qb), len(ff), len(guide), ', '.join(ops) or '-'), '',
        'A guide row that names a changed route gets its fix and a "Changes and updates" entry '
        '(audit_rguroo_guide.py).', '',
        'A panel marked "not walked" or "changed since walk" has had no OT walk check of its current '
        'file. In an OT walk (hawkes-ot-walk step 11b) the OT panels and FF cards listed here are the '
        'reach of the fix; QB files go in "Logged for QB".', '',
        'Next: check each place in live Rguroo (one sign-in by Hala, one window per run: memory '
        'rguroo-sign-in-per-run), then log what needs fixing. Nothing has been edited.']
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('routes', nargs='*')
    ap.add_argument('--notes', help='text file of release notes to scan for route names')
    ap.add_argument('--out')
    a = ap.parse_args()
    w, r = load()
    names = []
    for n in a.routes:
        names += [x for x in resolve(n, w['routes']) if x not in names]
    if a.notes:
        names += [k for k in routes_in_notes(open(a.notes, encoding='utf-8').read(), w['routes']) if k not in names]
    if not names:
        print('No route named and none found in the notes: nothing we teach is touched.')
        return
    text = report(names, w, r)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text)
    sys.stdout.reconfigure(encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
