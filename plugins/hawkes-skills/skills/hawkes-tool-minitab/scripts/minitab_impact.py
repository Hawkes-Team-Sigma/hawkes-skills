"""Which OT panels, QB questions and FF cards a Minitab change touches.

  python minitab_impact.py "Stat > Basic Statistics > 2-Sample t"   # name the routes
  python minitab_impact.py "2-Sample t" PERCENTILE                   # a dialog or function name is enough
  python minitab_impact.py --notes release_notes.txt                  # find routes named in release text
  python minitab_impact.py ... --out report.md                        # also write the report

Reads references/minitab_routes.json and minitab_where_used.json (run build_minitab_routes.py
first). Only reports; it never edits content.
"""
import argparse, json, os, re, sys

REF = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
GUIDE = r'C:/Users/hassaf/GitHub/beg-evaluation/stat-tools/instructor-guides/BEG4_Minitab_Instructor_Guide.html'
try:
    from audit_minitab_guide import guide_rows, leaf
    GUIDE_ROWS = guide_rows(open(GUIDE, encoding='utf-8').read()) if os.path.exists(GUIDE) else []
except ImportError:
    GUIDE_ROWS = []

    def leaf(route):
        return route.split(': ', 1)[1] if ': ' in route else route.split(' > ')[-1]


def load():
    w = json.load(open(os.path.join(REF, 'minitab_where_used.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(REF, 'minitab_routes.json'), encoding='utf-8'))
    return w, r


def resolve(name, routes):
    """A full route name, or every route whose dialog / function name is `name`."""
    if name in routes:
        return [name]
    hits = [k for k in routes if leaf(k).lower() == name.lower() or k.lower().endswith(('> ' + name.lower(), ': ' + name.lower()))]
    return hits or [name]


def routes_in_notes(text, routes):
    """Routes a release note names: the dialog name (2-Sample t, Display Descriptive Statistics,
    Probability Distribution Plot) or a Calculator function (PERCENTILE), as whole words."""
    hits, found = [], {}
    # longest names first, each blanked out once found, so "Display Descriptive Statistics" does
    # not also count as Stat > Tables > "Descriptive Statistics"
    for k in sorted(routes, key=lambda k: -len(leaf(k))):
        name = leaf(k)
        if '(desktop form)' in k or len(name) < 3:
            continue
        name = re.sub(r'\s*\([^)]*\)', '', name.replace('.mac', ''))
        rx = r'(?<![A-Za-z0-9])' + re.escape(name) + r'(?![A-Za-z0-9])'
        flags = 0 if k.startswith('Calc: ') else re.I  # functions are upper case in the notes
        if name in found:  # another route with the same name (Graph Builder picks)
            hits.append(k)
        elif re.search(rx, text, flags):
            hits.append(k)
            found[name] = True
            text = re.sub(rx, ' ', text, flags=flags)
    return hits


def report(names, w, r):
    routes = w['routes']
    L = ['# Minitab change impact', '', 'Routes checked: ' + ', '.join(names), '']
    ot, qb, ff, guide = set(), set(), set(), set()
    for n in names:
        if n not in routes:
            L.append('- **%s**: not a route we teach (no OT, QB or FF use found).' % n)
            continue
        v = routes[n]
        ot |= set(v['ot']); qb |= set(v['qb']); ff |= set(v['ff']) | set(v.get('ff_desktop', []))
        L += ['## %s' % n, '',
              'Minitab Support: ' + (', '.join(v['minitab_support']) or ', '.join(v['tool_docs_keys']) or '**no source yet**'), '',
              '- OT panels (%d): %s' % (len(v['ot']), ', '.join(
                  e + ('' if v.get('ot_walk', {}).get(e) == 'walked' else ' (%s)' % v.get('ot_walk', {}).get(e, 'not walked'))
                  for e in v['ot']) or '-'),
              '- QB files (%d): %s' % (len(v['qb']), ', '.join(v['qb']) or '-'),
              '- FF cards, web steps (%d): %s' % (len(v['ff']), ', '.join(v['ff']) or '-'),
              '- Tech-block templates (%d): %s' % (len(v.get('tpl', [])), ', '.join(v.get('tpl', [])) or '-')]
        if v.get('ff_desktop'):
            L.append('- FF cards, desktop steps (%d, legacy): %s' % (len(v['ff_desktop']), ', '.join(v['ff_desktop'])))
        name = leaf(n).replace('.mac', '')
        rx = r'(?<![A-Za-z0-9])' + re.escape(name) + r'(?![A-Za-z0-9])'
        g_hits = [g['section'] for g in GUIDE_ROWS if re.search(rx, g['tool'] + ' ' + g['diff'], re.I)]
        if g_hits:
            L.append('- Minitab instructor guide, "Functions and differences by section": ' + ', '.join(g_hits))
            guide.update(g_hits)
        L.append('')
    ops = [o['operation'] for o in r['operations'] if set(names) & set(o['routes'] + o.get('desktop_routes', []))]
    L += ['## Total', '', 'OT panels %d, QB files %d, FF cards %d, instructor guide rows %d. Operations: %s.' % (
        len(ot), len(qb), len(ff), len(guide), ', '.join(ops) or '-'), '',
        'A guide row that names a changed route gets its fix and a "Changes and updates" entry '
        '(audit_minitab_guide.py).', '',
        'A panel marked "not walked" or "changed since walk" has had no OT walk check of its '
        'current file. In an OT walk (hawkes-ot-walk step 11b) the OT panels and FF cards listed '
        'here are the reach of the fix; QB files go in "Logged for QB".', '',
        'Next: check each place against the change (live in the Minitab Web App on Hala\'s OK), then '
        'log what needs fixing. Nothing has been edited.']
    return '\n'.join(L) + '\n', (len(ot), len(qb), len(ff))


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
    text, counts = report(names, w, r)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text)
    sys.stdout.reconfigure(encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
