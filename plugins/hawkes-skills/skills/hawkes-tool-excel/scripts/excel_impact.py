"""Which OT panels, QB questions and FF cards an Excel change touches.

  python excel_impact.py QUARTILE.EXC "ToolPak: Regression"      # name the routes
  python excel_impact.py --notes release_notes.txt               # find routes named in release text
  python excel_impact.py ... --out report.md                     # also write the report

Reads references/excel_routes.json and excel_where_used.json (run build_excel_routes.py first).
Only reports; it never edits content.
"""
import argparse, json, os, re, sys

REF = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
GUIDE = r'C:/Users/hassaf/GitHub/beg-evaluation/stat-tools/instructor-guides/BEG4_Excel_Instructor_Guide.html'
try:
    from audit_excel_guide import guide_rows
    GUIDE_ROWS = guide_rows(open(GUIDE, encoding='utf-8').read()) if os.path.exists(GUIDE) else []
except ImportError:
    GUIDE_ROWS = []


def load():
    w = json.load(open(os.path.join(REF, 'excel_where_used.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(REF, 'excel_routes.json'), encoding='utf-8'))
    return w, r


def resolve(name, routes):
    """A full route name, or every route whose name after 'ToolPak: ', 'Chart: ' ... is `name`."""
    if name in routes:
        return [name]
    return [k for k in routes if k.split(': ', 1)[-1].lower() == name.lower()] or [name]


def routes_in_notes(text, routes):
    """Routes a release note names: a function as a whole word (NORM.S.DIST, not NORM),
    a ToolPak tool, chart or menu by its name."""
    hits = []
    for k in routes:
        name = k.split(': ', 1)[1] if ': ' in k else k
        if ': ' in k and k.startswith('Formula'):
            continue
        rx = r'(?<![A-Za-z0-9.])' + re.escape(name) + r'(?![A-Za-z0-9.])'
        flags = 0 if ': ' not in k else re.I
        if re.search(rx, text, flags):
            hits.append(k)
    if re.search(r'Analysis ToolPak|Data Analysis', text, re.I):
        hits += [k for k in routes if k.startswith('ToolPak: ') and k not in hits]
    return hits


def report(names, w, r):
    routes = w['routes']
    L = ['# Excel change impact', '', 'Routes checked: ' + ', '.join(names), '']
    ot, qb, ff, guide = set(), set(), set(), set()
    for n in names:
        if n not in routes:
            L.append('- **%s**: not a route we teach (no OT, QB or FF use found).' % n)
            continue
        v = routes[n]
        ot |= set(v['ot']); qb |= set(v['qb']); ff |= set(v['ff'])
        L += ['## %s' % n, '',
              'Microsoft: ' + (', '.join(v['microsoft']) or '**no source yet**'), '',
              '- OT panels (%d): %s' % (len(v['ot']), ', '.join(
                  e + ('' if v.get('ot_walk', {}).get(e) == 'walked' else ' (%s)' % v.get('ot_walk', {}).get(e, 'not walked'))
                  for e in v['ot']) or '-'),
              '- QB files (%d): %s' % (len(v['qb']), ', '.join(v['qb']) or '-'),
              '- FF cards (%d): %s' % (len(v['ff']), ', '.join(v['ff']) or '-'),
              '- Tech-block templates (%d): %s' % (len(v.get('tpl', [])), ', '.join(v.get('tpl', [])) or '-')]
        mo = v.get('mentioned_only', {})
        if mo:
            L.append('- Named in a note or another tool\'s panel, no formula: ' + '; '.join(
                '%s %s' % (wh.upper(), ', '.join(x)) for wh, x in mo.items()))
            ot |= set(mo.get('ot', [])); qb |= set(mo.get('qb', [])); ff |= set(mo.get('ff', []))
        name = n.split(': ', 1)[1].split(':')[0] if n.startswith('ToolPak: ') else n
        rx = r'(?<![A-Za-z0-9.])' + re.escape(name) + r'(?![A-Za-z0-9])(?!\.[A-Z])'
        g_hits = [r['section'] for r in GUIDE_ROWS if re.search(rx, r['excel'] + ' ' + r['diff'])]
        if g_hits:
            L.append('- Excel instructor guide, "Functions and differences by section": ' + ', '.join(g_hits))
            guide.update(g_hits)
        L.append('')
    ops = [o['operation'] for o in r['operations'] if set(names) & set(o['functions'] + o['toolpak'] + o['charts'])]
    L += ['## Total', '', 'OT panels %d, QB files %d, FF cards %d, instructor guide rows %d. Operations: %s.' % (
        len(ot), len(qb), len(ff), len(guide), ', '.join(ops) or '-'), '',
        'A guide row that names a changed route gets its fix and a "Changes and updates" entry '
        '(audit_excel_guide.py).', '',
        'A panel marked "not walked" or "changed since walk" has had no OT walk check of its '
        'current file. In an OT walk (hawkes-ot-walk step 11b) the OT panels and FF cards listed '
        'here are the reach of the fix; QB files go in "Logged for QB".', '',
        'Next: check each place against the change (live in Excel 365 on Hala\'s OK), then log '
        'what needs fixing. Nothing has been edited.']
    return '\n'.join(L) + '\n', (len(ot), len(qb), len(ff))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('routes', nargs='*')
    ap.add_argument('--notes', help='text file of release notes to scan for route names')
    ap.add_argument('--out')
    a = ap.parse_args()
    w, r = load()
    names = list(dict.fromkeys(k for n in a.routes for k in resolve(n, w['routes'])))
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
