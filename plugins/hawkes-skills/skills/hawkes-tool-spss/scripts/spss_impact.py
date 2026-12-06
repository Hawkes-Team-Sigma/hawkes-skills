"""Which OT panels, QB questions, FF cards and guide rows a SPSS change touches.

  python spss_impact.py "Analyze > Compare Means and Proportions > One-Sample T Test"   # a route
  python spss_impact.py "Legacy Dialogs" CDF.BINOM          # any part of a route name or a function
  python spss_impact.py function                            # a kind: analyze, graph, transform, data,
                                                            # file, output, function, syntax
  python spss_impact.py --notes notes.txt                    # find routes named in release or news text
  python spss_impact.py ... --out report.md                  # also write the report

Reads references/spss_routes.json and spss_where_used.json (run build_spss_routes.py first).
Only reports; it never edits content.
"""
import argparse, json, os, re, sys

REF = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
GUIDE = r'C:/Users/hassaf/GitHub/beg-evaluation/stat-tools/instructor-guides/BEG4_SPSS_Instructor_Guide.html'
try:
    from audit_spss_guide import guide_rows, guide_words
    GUIDE_ROWS = guide_rows(open(GUIDE, encoding='utf-8').read()) if os.path.exists(GUIDE) else []
except ImportError:
    GUIDE_ROWS, guide_words = [], None

KINDS = ('analyze', 'graph', 'transform', 'data', 'file', 'output', 'function', 'syntax')


def load():
    w = json.load(open(os.path.join(REF, 'spss_where_used.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(REF, 'spss_routes.json'), encoding='utf-8'))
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
    """Routes a note names: a dialog by its last menu item (with its parent when the item alone is
    common, as Simple, Linear or Runs), a function or syntax command by its name as a whole word."""
    hits = []
    for k, v in routes.items():
        if v['kind'] in ('function', 'syntax'):
            name = k.split(': ', 1)[1]
            rx = r'(?<![\w.])' + re.escape(name) + r'(?![\w.])'
        else:
            parts = k.split(' > ')
            words = ' > '.join(parts[-2:]) if len(parts[-1]) < 8 or parts[-1] in ('Univariate', 'Bivariate') else parts[-1]
            rx = r'(?i)' + r'\W+'.join(re.escape(w) for w in re.split(r'\s*>\s*|\s+', words) if w)
        if re.search(rx, text):
            hits.append(k)
    return hits


def report(names, w, r):
    routes = w['routes']
    L = ['# SPSS change impact', '', 'Routes checked: ' + ', '.join(names), '']
    ot, qb, ff, guide = set(), set(), set(), set()
    for n in names:
        if n not in routes:
            L.append('- **%s**: not a route we teach (no OT, QB or FF use found).' % n)
            continue
        v = routes[n]
        ot |= set(v['ot']); qb |= set(v['qb']); ff |= set(v['ff'])
        L += ['## %s (%s)' % (n, v['kind']), '',
              'SPSS source: ' + (', '.join(v['tool_docs_keys']) or '**no source yet**'), '',
              '- OT panels (%d): %s' % (len(v['ot']), ', '.join(
                  e + ('' if v.get('ot_walk', {}).get(e) == 'walked' else ' (%s)' % v.get('ot_walk', {}).get(e, 'not walked'))
                  for e in v['ot']) or '-'),
              '- QB files (%d): %s' % (len(v['qb']), ', '.join(v['qb']) or '-'),
              '- FF cards (%d): %s' % (len(v['ff']), ', '.join(v['ff']) or '-'),
              '- Tech-block templates (%d): %s' % (len(v.get('tpl', [])), ', '.join(v.get('tpl', [])) or '-')]
        g_hits = [g['section'] for g in GUIDE_ROWS if guide_words and guide_words(n, g['tool'] + ' ' + g['diff'])]
        if g_hits:
            L.append('- SPSS instructor guide, "Functions and differences by section": ' + ', '.join(g_hits))
            guide.update(g_hits)
        L.append('')
    ops = [o['operation'] for o in r['operations'] if set(names) & set(o['routes'])]
    L += ['## Total', '', 'OT panels %d, QB files %d, FF cards %d, instructor guide rows %d. Operations: %s.' % (
        len(ot), len(qb), len(ff), len(guide), ', '.join(ops) or '-'), '',
        'A guide row that names a changed route gets its fix and a "Changes and updates" entry '
        '(audit_spss_guide.py).', '',
        'A panel marked "not walked" or "changed since walk" has had no OT walk check of its current '
        'file. In an OT walk (hawkes-ot-walk step 11b) the OT panels and FF cards listed here are the '
        'reach of the fix; QB files go in "Logged for QB".', '',
        'Next: check each place in SPSS Statistics on the capture machine (hawkes-tech-capture-spss), '
        'then log what needs fixing. Nothing has been edited.']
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
