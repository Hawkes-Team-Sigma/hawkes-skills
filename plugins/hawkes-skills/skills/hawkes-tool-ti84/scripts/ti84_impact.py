"""Which book screens, QB questions, FF cards and guide rows a TI-84 change touches.

  python ti84_impact.py "STAT TESTS 4:2-SampTTest"           # a route
  python ti84_impact.py invNorm 2-SampTTest                  # any part of a route name (a command)
  python ti84_impact.py distr                                # a kind: distr, test, calc, prob, list,
                                                             # plot, mode, helper
  python ti84_impact.py --notes notes.txt                    # find commands named in release or news text
  python ti84_impact.py ... --out report.md                  # also write the report

Reads references/ti84_routes.json and ti84_where_used.json (run build_ti84_routes.py first).
Only reports; it never edits content.
"""
import argparse, json, os, re, sys

REF = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references'))
GUIDE = r'C:/Users/hassaf/GitHub/beg-evaluation/stat-tools/instructor-guides/BEG4_TI-84_Instructor_Guide.html'
try:
    from audit_ti84_guide import guide_rows, guide_words
    GUIDE_ROWS = guide_rows(open(GUIDE, encoding='utf-8').read()) if os.path.exists(GUIDE) else []
except ImportError:
    GUIDE_ROWS, guide_words = [], None

KINDS = ('distr', 'test', 'calc', 'prob', 'list', 'plot', 'mode', 'helper')


def load():
    w = json.load(open(os.path.join(REF, 'ti84_where_used.json'), encoding='utf-8'))
    r = json.load(open(os.path.join(REF, 'ti84_routes.json'), encoding='utf-8'))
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
    """Routes a note names: a calculator command by its name as the calculator shows it (normalcdf,
    2-SampTTest, 1-Var Stats, DiagnosticOn), with any hyphen and chi-square spelling."""
    t = text.replace('\u2011', '-').replace('χ²', 'χ2')
    t = re.sub(r'(?i)(?<![A-Za-z])chi2', 'χ2', t)
    hits = []
    for k, v in routes.items():
        if v['kind'] == 'helper':
            continue
        name = command(k).rstrip('(').replace('χ²', 'χ2')
        if name == '!':
            continue
        rx = r'(?<![\w-])' + re.escape(name).replace(r'\ ', r' ?') + r'(?![\w-])'
        if re.search(rx, t):
            hits.append(k)
    return hits


def command(route):
    """'DISTR 2:normalcdf(' -> 'normalcdf(', 'CATALOG DiagnosticOn' -> 'DiagnosticOn', 'STAT PLOT' -> 'STAT PLOT'."""
    m = re.search(r'[0-9A-Z]:(.+)$', route)
    if m:
        return m.group(1)
    if route.startswith('CATALOG '):
        return route[8:]
    return route


def report(names, w, r):
    routes = w['routes']
    L = ['# TI-84 change impact', '', 'Routes checked: ' + ', '.join(names), '']
    ot, qb, ff, guide = set(), set(), set(), set()
    for n in names:
        if n not in routes:
            L.append('- **%s**: not a route we teach (no OT, QB or FF use found).' % n)
            continue
        v = routes[n]
        ot |= set(v['book']); qb |= set(v['qb']); ff |= set(v['ff'])
        L += ['## %s (%s)' % (n, v['kind']), '',
              'TI source: ' + (', '.join(v['tool_docs_keys']) or '**no source yet**'), '',
              '- Book screens (%d): %s' % (len(v['book']), ', '.join(v['book']) or '-'),
              '- QB files (%d): %s' % (len(v['qb']), ', '.join(v['qb']) or '-'),
              '- FF cards (%d): %s' % (len(v['ff']), ', '.join(v['ff']) or '-'),
              '- Tech-block templates (%d): %s' % (len(v.get('tpl', [])), ', '.join(v.get('tpl', [])) or '-')]
        g_hits = [g['section'] for g in GUIDE_ROWS if guide_words and guide_words(n, g['tool'] + ' ' + g['diff'])]
        if g_hits:
            L.append('- TI-84 instructor guide, "Functions and differences by section": ' + ', '.join(g_hits))
            guide.update(g_hits)
        L.append('')
    ops = [o['operation'] for o in r['operations'] if set(names) & set(o['routes'])]
    L += ['## Total', '', 'Book screens %d, QB files %d, FF cards %d, instructor guide rows %d. Operations: %s.' % (
        len(ot), len(qb), len(ff), len(guide), ', '.join(ops) or '-'), '',
        'A guide row that names a changed route gets its fix and a "Changes and updates" entry '
        '(audit_ti84_guide.py).', '',
        'Book screens are the TI screens on the GT example pages (ti_chNN_examples*.csv); a change '
        'that alters a screen is a retake (hawkes-tech-capture-ti). QB files go in "Logged for QB" '
        'when the change comes up in an OT walk.', '',
        'Next: check each place in TI-SmartView CE on the capture machine (hawkes-tech-capture-ti), '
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
