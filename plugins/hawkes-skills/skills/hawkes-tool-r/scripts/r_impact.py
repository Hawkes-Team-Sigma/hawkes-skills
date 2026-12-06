"""Which OT panels, QB questions, FF cards and guide rows an R change touches.

  python r_impact.py t.test qt                # name the functions
  python r_impact.py BSDA                     # a package: every function we use from it
  python r_impact.py --notes NEWS.txt         # find functions named in R or package release notes
  python r_impact.py ... --out report.md      # also write the report

Reads references/r_routes.json and r_where_used.json (run build_r_routes.py first). Only reports;
it never edits content.
"""
import argparse, json, os, re, sys

REF = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
GUIDE = r'C:/Users/hassaf/GitHub/beg-evaluation/stat-tools/instructor-guides/BEG4_R_Instructor_Guide.html'
try:
    from audit_r_guide import guide_rows
    GUIDE_ROWS = guide_rows(open(GUIDE, encoding='utf-8').read()) if os.path.exists(GUIDE) else []
except ImportError:
    GUIDE_ROWS = []


def fname(route):
    return route.split('::')[-1]


def load():
    w = json.load(open(os.path.join(REF, 'r_where_used.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(REF, 'r_routes.json'), encoding='utf-8'))
    return w, r


def resolve(name, routes):
    """A function (t.test, zsum.test, BSDA::zsum.test) or a package (BSDA, stats, graphics)."""
    if name in routes:
        return [name]
    hits = [k for k in routes if fname(k) == fname(name)]
    hits = hits or [k for k, v in routes.items() if v['package'].lower() == name.lower()]
    return hits or [name]


def routes_in_notes(text, routes):
    """Functions a release note names, as whole names ("t.test()", "qt"); helpers only when written
    with parentheses, so ordinary words (sum, list, names) do not count."""
    hits = []
    for k, v in routes.items():
        f = re.escape(fname(k))
        rx = r'(?<![\w.])' + f + (r'\s*\(' if v.get('generic') else r'(?![\w])')
        if re.search(rx, text):
            hits.append(k)
    for k, v in routes.items():  # a package named in the notes (BSDA 1.2.3)
        if v['package'] not in ('base', 'stats', 'graphics', 'utils') and re.search(r'\b' + re.escape(v['package']) + r'\b', text) and k not in hits:
            hits.append(k)
    return hits


def report(names, w, r):
    routes = w['routes']
    L = ['# R change impact', '', 'Functions checked: ' + ', '.join(names), '']
    ot, qb, ff, guide = set(), set(), set(), set()
    for n in names:
        if n not in routes:
            L.append('- **%s**: not a function we teach (no OT, QB or FF use found).' % n)
            continue
        v = routes[n]
        ot |= set(v['ot']); qb |= set(v['qb']); ff |= set(v['ff'])
        L += ['## %s (%s, help topic %s)' % (n, v['package'], v['help_topic']), '',
              'R help: ' + (', '.join(v['r_help']) or ', '.join(v['tool_docs_keys']) or '**no source yet**'), '',
              '- OT panels (%d): %s' % (len(v['ot']), ', '.join(
                  e + ('' if v.get('ot_walk', {}).get(e) == 'walked' else ' (%s)' % v.get('ot_walk', {}).get(e, 'not walked'))
                  for e in v['ot']) or '-'),
              '- QB files (%d): %s' % (len(v['qb']), ', '.join(v['qb']) or '-'),
              '- FF cards (%d): %s' % (len(v['ff']), ', '.join(v['ff']) or '-'),
              '- Tech-block templates (%d): %s' % (len(v.get('tpl', [])), ', '.join(v.get('tpl', [])) or '-')]
        rx = r'(?<![\w.])' + re.escape(fname(n)) + r'(?![\w])'
        g_hits = [g['section'] for g in GUIDE_ROWS if re.search(rx, g['tool'] + ' ' + g['diff'])]
        if g_hits:
            L.append('- R instructor guide, "Functions and differences by section": ' + ', '.join(g_hits))
            guide.update(g_hits)
        L.append('')
    ops = [o['operation'] for o in r['operations'] if set(names) & set(o['routes'])]
    L += ['## Total', '', 'OT panels %d, QB files %d, FF cards %d, instructor guide rows %d. Operations: %s.' % (
        len(ot), len(qb), len(ff), len(guide), ', '.join(ops) or '-'), '',
        'A guide row that names a changed function gets its fix and a "Changes and updates" entry '
        '(audit_r_guide.py).', '',
        'A panel marked "not walked" or "changed since walk" has had no OT walk check of its current '
        'file. In an OT walk (hawkes-ot-walk step 11b) the OT panels and FF cards listed here are the '
        'reach of the fix; QB files go in "Logged for QB".', '',
        'Next: check each place against the change (run the command in R on Hala\'s OK), then log what '
        'needs fixing. Nothing has been edited.']
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('routes', nargs='*')
    ap.add_argument('--notes', help='text file of release notes to scan for function names')
    ap.add_argument('--out')
    a = ap.parse_args()
    w, r = load()
    names = []
    for n in a.routes:
        names += [x for x in resolve(n, w['routes']) if x not in names]
    if a.notes:
        names += [k for k in routes_in_notes(open(a.notes, encoding='utf-8').read(), w['routes']) if k not in names]
    if not names:
        print('No function named and none found in the notes: nothing we teach is touched.')
        return
    text = report(names, w, r)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text)
    sys.stdout.reconfigure(encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
