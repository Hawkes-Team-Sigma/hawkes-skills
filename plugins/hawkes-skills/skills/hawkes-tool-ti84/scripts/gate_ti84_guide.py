"""EVIDENCE GATE for the TI-84 instructor guide. Exit 1 on any failure; nothing is advisory.

  python gate_ti84_guide.py            # check the guide, print every failure, exit 1 if any

Why (Hala 2026-12-07): the guide's 1.3 row said randInt( "samples with replacement" while the
Function Finder card and the book's TI screens teach randIntNoRep(. The older audit listed that as
"advisory" and reported Findings: 0. This gate is the opposite: a row passes only if every claim in
it traces to evidence.

A row of "Functions and differences by section" passes only if ALL hold:
  G1 card routes   every main route of every card the row names is named in the row's TI-84 cell
                   (the card's key_routes in references/ti84_routes.json)
  G2 route proof   every route the TI-84 cell names has evidence: a tool_docs.py key with a TI
                   source quote and link, or an approved capture (a book screen on file)
  G3 traceable     the TI-84 cell names at least one known route (nothing untraceable)
  G4 difference    a non-blank difference cell has an entry in references/guide_evidence.json with
                   the exact cell text, action keep, and evidence items that ALL resolve: a tool_docs.py
                   key with a quote and link, a capture file that exists, or a book page (PDF, page,
                   quoted sentence). Hala approves each entry (approved: true).
  G5 cards exist   every card the row names is a TI-84 card in the Function Finder
And the guide passes only if:
  G6 coverage      every Beginning Statistics operation with a TI-84 card has a row
  G7 built         the guide's table is byte-identical to what build_ti84_guide_rows.py builds
"""
import html, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
G = r'C:/Users/hassaf/GitHub'
BUILD = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build')
GUIDE = os.path.join(G, 'beg-evaluation/stat-tools/instructor-guides/BEG4_TI-84_Instructor_Guide.html')
FF = os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html')
EVID = os.path.join(REF, 'guide_evidence.json')


def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


A = load('audit_ti84_guide', os.path.join(HERE, 'audit_ti84_guide.py'))   # row parsing, route words
B = load('build_ti84_routes', os.path.join(HERE, 'build_ti84_routes.py'))  # CATALOG: route -> (kind, keys)
T = load('tool_docs', os.path.join(BUILD, 'tool_docs.py'))


def names(route, text):
    if route.startswith('APPS '):
        app = route[5:].split(' (')[0]
        return re.search(r'(?<!\w)' + re.escape(app) + r'(?!\w)', text) is not None
    w = A.route_words(route)
    if w.endswith('('):
        t = re.sub(r'\s*(?:>|›|&gt;)\s*', ' > ', text)
        return re.search(r'(?<![\w])' + re.escape(w), t) is not None
    return A.guide_words(route, text)


def doc_ok(key):
    """A vendor source (link and quote), or a capture record in tool_docs (label 'captured from ...', the values read)."""
    d = T.DOCS.get(key) or {}
    src = d.get('url') or (d.get('label') or '').startswith('captured from')
    return bool(src and (d.get('quote') or '').strip())


def item_ok(x):
    if x.get('tool_docs'):
        return doc_ok(x['tool_docs'])
    if x.get('capture'):
        return os.path.exists(os.path.join(G, x['capture']))
    if x.get('book'):   # a textbook page: the PDF on disk, its page and the quoted sentence
        return os.path.exists(x['book']) and bool(x.get('page')) and bool((x.get('quote') or '').strip())
    return False


def resolves(e):
    """Every evidence item must resolve (tool_docs key with quote and link, capture on disk, or book page with quote),
    and the entry must not be waiting on a change to the guide (action reword/add/capture)."""
    items = e.get('evidence', [])
    return e.get('action', 'keep') == 'keep' and bool(items) and all(item_ok(x) for x in items)


def main():
    g = open(GUIDE, encoding='utf-8').read()
    routes = json.load(open(os.path.join(REF, 'ti84_routes.json'), encoding='utf-8'))['operations']
    where = json.load(open(os.path.join(REF, 'ti84_where_used.json'), encoding='utf-8'))['routes']
    evid = json.load(open(EVID, encoding='utf-8'))['rows'] if os.path.exists(EVID) else []
    t = open(FF, encoding='utf-8').read()
    m = re.search(r'(?:const|var|let)\s+STEPS\s*=\s*', t)
    ti_cards = {A.norm(c) for c in json.JSONDecoder().raw_decode(t, m.end())[0].get('ti', {})}
    exact, by_card = {}, {}
    for o in routes:
        for c in o['ff_cards'] + [o['operation']]:
            exact.setdefault(c.strip().lower(), o)
            by_card.setdefault(A.norm(c), o)
    rows = A.guide_rows(g)
    fails = []

    def fail(row, code, msg):
        fails.append((row['section'] if row else '-', code, msg))

    for r in rows:
        ops = []   # (operation, card name the row uses or None when it names the operation)
        for c in A.card_names(r['card']):
            k = A.norm(c.split(': ', 1)[-1])
            if not ({k, A.norm(c)} & (ti_cards | set(by_card))):
                fail(r, 'G5', '"%s" is neither a TI-84 card in the Function Finder nor an operation in the route list' % c)
            o = exact.get(c.strip().lower()) or exact.get(c.split(': ', 1)[-1].strip().lower()) \
                or by_card.get(k) or by_card.get(A.norm(c))
            if o:
                full = c.strip()
                ops.append((o, full if full in o['ff_cards'] else None))
        # G1: every main route of the cards is named in the TI-84 cell
        for o, card in ops:
            for f in o['main_routes']:
                if card and card not in (where.get(f) or {}).get('ff', []):
                    continue
                if not names(f, r['tool'] + ' ' + r['diff']):
                    fail(r, 'G1', 'card "%s" teaches %s; the row ("%s") does not name it'
                         % (o['operation'], f, r['tool']))
        # G2 / G3: every route named in the TI-84 cell has evidence
        named = [rt for rt in B.CATALOG if names(rt, r['tool'])]
        if not named:
            cell = [e for e in evid if e.get('section') == r['section'] and e.get('cell') == 'tool'
                    and e.get('text') == r['tool']]
            if not cell:
                fail(r, 'G3', 'the TI-84 cell ("%s") names no known route and has no evidence entry' % r['tool'])
            for e in cell:
                if not resolves(e):
                    fail(r, 'G3', 'the TI-84 cell ("%s"): its evidence does not resolve' % r['tool'])
                if not e.get('approved'):
                    fail(r, 'G3', 'the TI-84 cell ("%s"): evidence not approved by Hala' % r['tool'])
        for rt in named:
            keys = B.CATALOG[rt][1]
            capt = (where.get(rt) or {}).get('book') or []
            if not any(doc_ok(k) for k in keys) and not capt:
                fail(r, 'G2', 'route %s has no TI source quote and no capture on file' % rt)
        # G4: a difference needs an approved evidence entry
        if r['diff'].strip():
            hit = [e for e in evid if e.get('section') == r['section'] and e.get('cell', 'diff') == 'diff'
                   and e.get('text') == r['diff']]
            if not hit:
                fail(r, 'G4', 'difference "%s" has no evidence entry' % r['diff'])
            for e in hit:
                if not resolves(e):
                    fail(r, 'G4', 'difference "%s": its evidence does not resolve' % r['diff'])
                if not e.get('approved'):
                    fail(r, 'G4', 'difference "%s": evidence not approved by Hala' % r['diff'])
    # G6 coverage
    covered = {x for r in rows for c in A.card_names(r['card']) for x in (A.norm(c), A.norm(c.split(': ', 1)[-1]))}
    for o in routes:
        if o['beg4_chapters'] and o['ff_cards'] and not (({A.norm(c) for c in o['ff_cards']} | {A.norm(o['operation'])}) & covered):
            fail(None, 'G6', 'operation "%s" (ch %s) has a TI-84 card but no guide row'
                 % (o['operation'], ','.join(map(str, o['beg4_chapters']))))

    # G7: the guide's table is the one the skill builds (no hand edits)
    import subprocess
    chk = subprocess.run([sys.executable, os.path.join(HERE, 'build_ti84_guide_rows.py'), '--check'],
                         capture_output=True, text=True, encoding='utf-8')
    if chk.returncode:
        fail(None, 'G7', 'the guide table differs from build_ti84_guide_rows.py (edit guide_rows.json / '
                         'guide_evidence.json and run --write, never the guide by hand)')
    print('TI-84 instructor guide evidence gate: %d rows checked' % len(rows))
    for sec, code, msg in fails:
        print('FAIL %-4s %-8s %s' % (code, sec, msg))
    print('RESULT: %s (%d failures)' % ('FAIL' if fails else 'PASS', len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
