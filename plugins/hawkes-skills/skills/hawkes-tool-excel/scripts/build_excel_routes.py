"""Build the Excel route list and where-used index for the hawkes-tool-excel skill.

Reads (never writes) the three surfaces that teach Excel:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.xl, SOURCES)
  * OT panels        beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/chNN/*.html (otpan-xl)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the green "Excel &middot;" card)
plus the OT evidence files in Other_Technologies/_build: tool_docs.py (quoted Microsoft
sources) and tool_manifest.json (Excel version behind each OT panel's pictures).

Writes:
  references/excel_routes.json   one row per FF operation, with status walked / built, not walked /
                                 FF only / gap (walked = an OT panel using the route passed an OT
                                 walk recorded in beg-evaluation tools/widget_walks.json and has not
                                 changed since)
  references/excel_where_used.json  function or ToolPak tool -> every OT panel, QB file, FF card
  references/EXCEL_ROUTES.md     the same, readable

Safe to rerun. Usage:
  python build_excel_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, datetime, hashlib, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))

# Detection list only (which ToolPak dialog a step opens). The names are the dialog names in
# Microsoft's "Use the Analysis ToolPak to perform complex data analysis" page; the source for
# each route still has to be recorded in the route row before it counts as sourced.
TOOLPAK = ['Anova: Single Factor', 'Anova: Two-Factor With Replication',
           'Anova: Two-Factor Without Replication', 'Correlation', 'Covariance',
           'Descriptive Statistics', 'Exponential Smoothing', 'F-Test Two-Sample for Variances',
           'Histogram', 'Moving Average', 'Random Number Generation', 'Rank and Percentile',
           'Regression', 'Sampling', 't-Test: Paired Two Sample for Means',
           't-Test: Two-Sample Assuming Equal Variances',
           't-Test: Two-Sample Assuming Unequal Variances', 'z-Test: Two Sample for Means']
CHARTS = ['Box & Whisker', 'Box and Whisker', 'Pareto', 'Histogram', 'Pie', 'Scatter', 'Clustered Column',
          'Clustered Bar', 'Line', 'Stacked Column', 'Treemap', 'Waterfall']


# Helper functions that many operations share; they never decide an operation's status.
GENERIC = {'ABS', 'AVERAGE', 'COUNT', 'COUNTA', 'COUNTIF', 'COUNTIFS', 'IF', 'INT', 'MAX', 'MIN',
           'MOD', 'ROUND', 'ROUNDUP', 'SQRT', 'SUM', 'SUMPRODUCT'}
# Menu routes (no function): detection patterns on the step text.
MENUS = {'PivotTable': r'\bPivotTable\b',
         'Sort': r'\bSort (?:Smallest|Largest|A to Z)|\bCustom Sort\b',
         'Filter': r'Sort & Filter\W+(?:then\s+)?(?:click\s+)?Filter\b|\bAutoFilter\b',
         'Map chart': r'\bFilled Map\b',
         'Forecast Sheet': r'\bForecast Sheet\b',
         'Trendline': r'\bTrendline\b'}

ROUTE_KEYS = {
    'Chart: Pie': 'excel_pie', 'Chart: Pareto': 'excel_pareto', 'Chart: Histogram': 'excel_histogram_bins',
    'Chart: Clustered Column': 'excel_column_bar', 'Chart: Stacked Column': 'excel_column_bar',
    'Chart: Clustered Bar': 'excel_column_bar', 'Chart: Line': 'excel_line_chart',
    'Chart: Scatter': 'excel_line_chart', 'Chart: Box & Whisker': 'excel_boxplot_raw_data',
    'Chart: Box and Whisker': 'excel_boxplot_raw_data', 'Chart: Treemap': 'excel_chart_types',
    'Chart: Waterfall': 'excel_chart_types',
    'Menu: PivotTable': 'excel_pivottable', 'Menu: Sort': 'excel_sort_menu', 'Menu: Filter': 'excel_filter_menu',
    'Menu: Map chart': 'excel_map_chart', 'Menu: Forecast Sheet': 'excel_forecast_sheet',
    'Menu: Trendline': 'excel_trendline', 'Formula: typed arithmetic': 'excel_operators'}

FN = re.compile(r'(?<![A-Za-z0-9_.$])([A-Z][A-Z0-9]*(?:\.[A-Z0-9]+)*)\s*\(')


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def plain(s):
    s = re.sub(r'<span class=\\?"sr-only\\?">.*?</span>', ' ', s)  # skip spoken twins
    s = re.sub(r'<[^>]+>', ' ', s)
    return html.unescape(s.replace('\\"', '"').replace('\\n', ' '))


def functions_in(text):
    """Excel function names inside formulas (a run that starts with '=')."""
    out = set()
    # a formula runs from '=' to the next space: =B1-CONFIDENCE.NORM(1-B2,B3,B4)
    for m in re.finditer(r'=\s*([A-Za-z0-9$(+-][^\s"]{0,240})', text):
        out.update(FN.findall(m.group(1)))
    # a function named without its brackets, e.g. "use =MODE.MULT for multimodal data"
    out.update(re.findall(r'=\s*([A-Z]{2,}(?:\.[A-Z0-9]+)+)(?![A-Za-z0-9.(])', text))
    return {f for f in out if len(f) > 1 and f not in ('IN', 'OR', 'TI')}


def menus_in(text):
    return {k for k, rx in MENUS.items() if re.search(rx, text)}


def add_routes(used, txt, where, name):
    for f in functions_in(txt):
        used[f][where].add(name)
    for tp in toolpak_in(txt):
        used['ToolPak: ' + tp][where].add(name)
    for c in charts_in(txt):
        used['Chart: ' + c.replace('Box & Whisker', 'Box and Whisker')][where].add(name)
    if not functions_in(txt) and re.search(r'=\s*[A-Za-z0-9$(][^\s"]*[*/+^-]', txt):
        used['Formula: typed arithmetic'][where].add(name)
    for c in menus_in(txt):
        used['Menu: ' + c][where].add(name)


def toolpak_in(text):
    if 'Data Analysis' not in text:
        return set()
    return {t for t in TOOLPAK if re.search(r'\b' + re.escape(t) + r'\b', text)}


def charts_in(text):
    if not re.search(r'\bInsert\b', text):
        return set()
    return {c for c in CHARTS if re.search(r'\b' + re.escape(c) + r'\b', text)}


def js_obj(t, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t, m.end())[0]


def ms_function_from_url(u):
    m = re.search(r'/functions?/([a-z0-9-]+?)-function', u)
    if not m:
        m = re.search(r'/([a-z0-9-]+?)-function-[0-9a-f-]{20,}', u)
    return m.group(1).upper().replace('-', '.') if m else None


def chapter_of(name):
    """BEG4 chapter of an OT example (11.2.1) or a QB writer file (BEG_4e_8_3_RD1)."""
    m = re.match(r'(?:BEG_4e_)?(\d+)[._]', name)
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--qb-books', default='BEG4', help='comma list of QB-source book folders')
    a = ap.parse_args()
    G = a.github
    FF = os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html')
    OT = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies')
    BUILD = os.path.join(OT, '_build')

    # ---------- Function Finder ----------
    t = read(FF)
    DATA, STEPS, SOURCES = js_obj(t, 'DATA'), js_obj(t, 'STEPS'), js_obj(t, 'SOURCES')
    BOOK_SEC = js_obj(t, 'BOOK_SEC')
    xl_steps = STEPS.get('xl', {})
    xl_src = {k[3:]: v for k, v in SOURCES.items() if k.startswith('xl|')}

    # ---------- quoted sources in OT tool_docs.py ----------
    import importlib.util
    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td_mod)
    doc_keys = {k: v.get('url') for k, v in td_mod.DOCS.items() if k.startswith('excel_')}

    # function -> Microsoft page, from both source lists
    fn_src = collections.defaultdict(set)
    for card, links in xl_src.items():
        for l in links:
            f = ms_function_from_url(l['u'])
            if f and 'microsoft' in l['u']:
                fn_src[f].add(l['u'])
    for k, u in doc_keys.items():
        if u and 'microsoft' in u:
            f = ms_function_from_url(u)
            if f:
                fn_src[f].add(u)
    fn_dockey = {}
    for k in doc_keys:
        fn_dockey.setdefault(k[6:].upper().replace('_', '.'), k)
    # chart, menu and ToolPak routes -> their tool_docs key (a key not yet in tool_docs = no source)
    for r, k in ROUTE_KEYS.items():
        if doc_keys.get(k):
            fn_src[r].add(doc_keys[k])
            fn_dockey[r] = k

    def src_of(route):
        if route.startswith('ToolPak: ') and doc_keys.get('excel_toolpak'):
            return {doc_keys['excel_toolpak']}
        return fn_src.get(route, set())

    # ---------- where used ----------
    used = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set()})
    # whole texts, to find places that only NAME a function (a note, another tool's panel)
    whole = {'ot': {}, 'qb': {}, 'ff': {}}
    for tool, cards in STEPS.items():
        for card, steps in cards.items():
            whole['ff'][tool + ' | ' + card] = plain(json.dumps(steps, ensure_ascii=False))

    for card, steps in xl_steps.items():
        txt = ' '.join(plain(s.get('t', '')) for s in steps)
        add_routes(used, txt, 'ff', card)

    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))
    ot_version = {}
    # OT walks Hala recorded on the beg-evaluation tracker: file -> (walk id, hash at recording)
    walks_p = os.path.join(G, 'beg-evaluation', 'tools', 'widget_walks.json')
    recorded = {}
    if os.path.exists(walks_p):
        for w in json.load(open(walks_p, encoding='utf-8')).get('walks', []):
            rec = w.get('recorded') or {}
            for f, h in (rec.get('hashes') or {}).items():
                if 'Other_Technologies' in f and (f not in recorded or rec.get('at', '') >= recorded[f][2]):
                    recorded[f] = (w.get('id'), h, rec.get('at', ''))
    ot_walk = {}  # example -> 'walked' / 'changed since walk' / 'not walked'
    for d, _, fs in os.walk(OT):
        if any(seg.startswith('_') for seg in os.path.relpath(d, OT).split(os.sep)):
            continue  # _build and _superseded_* copies
        for f in fs:
            if not (f.startswith('Example_') and f.endswith('.html')):
                continue
            s = read(os.path.join(d, f))
            m = re.match(r'Example_([0-9][0-9A-Za-z.]*?)_other', f)
            whole['ot'][m.group(1) if m else f[8:-5]] = plain(s)
            i = s.find('id="otpan-xl"')
            if i < 0:
                continue
            j = s.find('id="otpan-', i + 10)
            txt = plain(s[i:j if j > 0 else len(s)])
            m = re.match(r'Example_([0-9][0-9A-Za-z.]*?)_other', f)
            ex = m.group(1) if m else f[8:-5]
            ot_version[ex] = manifest['panels'].get(ex + '|xl', {}).get('tool_version', 'not in manifest')
            rel = os.path.relpath(os.path.join(d, f), os.path.join(G, 'beg-evaluation')).replace(os.sep, '/')
            if rel in recorded:
                cur = hashlib.sha256(open(os.path.join(d, f), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
                ot_walk[ex] = 'walked' if cur == recorded[rel][1] else 'changed since walk'
            else:
                ot_walk[ex] = 'not walked'
            add_routes(used, txt, 'ot', ex)

    qb_files = 0
    for book in a.qb_books.split(','):
        root = os.path.join(G, 'QB-source', book.strip(), 'json writer')
        for d, _, fs in os.walk(root):
            for f in fs:
                if not f.endswith('.json') or 'superseded' in f or any(
                        seg.startswith('_') for seg in os.path.relpath(d, root).split(os.sep)):
                    continue  # _archive, _superseded, _to_delete copies
                s = read(os.path.join(d, f))
                whole['qb'][os.path.splitext(f)[0]] = plain(s)
                cards = [m.start() for m in re.finditer(r'>Excel &middot;', s)]
                if not cards:
                    continue
                qb_files += 1
                name = os.path.splitext(f)[0]
                for i in cards:
                    j = s.find('</ol>', i)  # the card is its header plus one step list
                    txt = plain(s[i:j if j > 0 else i + 6000])
                    add_routes(used, txt, 'qb', name)

    mentions = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set()})
    for k in list(used):
        if ':' in k or len(k) < 3:
            continue
        rx = re.compile(r'(?<![A-Za-z0-9.])' + re.escape(k) + r'(?![A-Za-z0-9])(?!\.[A-Z])')
        for wh, texts in whole.items():
            for name, txt in texts.items():
                key = name.split(' | ', 1)[1] if wh == 'ff' and name.startswith('xl | ') else name
                if k in txt and rx.search(txt) and key not in used[k][wh]:
                    mentions[k][wh].add(name)

    # ---------- route rows, one per FF operation ----------
    def cards_for(op):
        n = op['n']
        hits = [c for c in xl_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:  # FF split some operations into sub-cards with a shorter stem
            stem = n.split(' ')[0]
            hits = [c for c in xl_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
            hits = [c for c in hits if c.lower().startswith(n.split(' ')[0].lower())] if len(n.split()) > 1 else hits
        return hits

    rows = []
    for op in DATA:
        cards = cards_for(op)
        fns, tps, chs = set(), set(), set()
        for c in cards:
            for k, v in used.items():
                if c in v['ff']:
                    (tps if k.startswith('ToolPak: ') else chs if k.startswith(('Chart: ', 'Menu: ', 'Formula: ')) else fns).add(k)
        routes = sorted(fns) + sorted(tps) + sorted(chs)
        # status rests on the routes that identify this operation, not on shared helpers
        key_routes = [r for r in routes if r not in GENERIC]
        # only the panels and questions of the operation's own BEG4 chapters count: NORM.S.INV in a
        # ch11 test panel says nothing about the ch8 sample-size panels (no BEG4 chapter = FF only)
        chs_op = set(op.get('ch') or [])
        ot = sorted(e for e in set().union(*[used[r]['ot'] for r in key_routes])
                    if chapter_of(e) in chs_op) if key_routes else []
        qb = sorted(q for q in set().union(*[used[r]['qb'] for r in key_routes])
                    if chapter_of(q) in chs_op) if key_routes else []
        unsourced = [r for r in routes if not src_of(r)]
        card_srcs = sorted({l['u'] for c in cards for l in xl_src.get(c, [])} |
                           {l['u'] for l in xl_src.get(op['n'], [])})
        if not cards:
            status = 'gap'
            why = 'no Excel card in the Function Finder'
        elif not routes and card_srcs:
            # no Excel function exists: the card reads a table, under a sourced
            # "Excel provides no ... function" note (e.g. q Critical Value (Tukey))
            status = 'FF only'
            why = 'no Excel function; the card gives the table route (absence sourced)'
        elif unsourced or not routes:
            status = 'gap'
            why = 'no Microsoft source for ' + (', '.join(sorted(unsourced)) if unsourced else 'the route')
        elif not key_routes:
            status = 'FF only'
            why = 'only shared helper functions (%s); OT/QB use not matched' % ', '.join(routes)
        elif ot or qb:
            walked = [e for e in ot if ot_walk.get(e) == 'walked']
            if walked:
                status = 'walked'
                why = 'walked in %d of %d OT panels' % (len(walked), len(ot))
            else:
                status = 'built, not walked'
                changed = [e for e in ot if ot_walk.get(e) == 'changed since walk']
                why = ('no OT walk recorded' if not ot else 'no OT panel walked yet') + (
                    '; changed since its walk: ' + ', '.join(changed) if changed else '') + (
                    '' if ot else ' (QB card only)')
        else:
            status = 'FF only'
            why = ('not yet in an OT panel or QB question of its chapter' if chs_op
                   else 'no BEG4 chapter (DIS/DBS only)')
        slug = re.sub(r'[^a-z0-9]+', '-', op['n'].lower()).strip('-')
        rows.append({
            'operation': op['n'], 'topic': op.get('topic'), 'beg4_chapters': op.get('ch', []),
            'other_books': {b: BOOK_SEC.get(b, {}).get(slug) for b in ('DIS4', 'DBS2') if BOOK_SEC.get(b, {}).get(slug)},
            'ff_cards': cards, 'functions': sorted(fns), 'toolpak': sorted(tps), 'charts': sorted(chs),
            'key_routes': key_routes, 'sources': card_srcs, 'ot_examples': ot, 'qb_files': qb,
            'ot_versions': sorted({ot_version.get(e, '?') for e in ot}),
            'ot_walked': [e for e in ot if ot_walk.get(e) == 'walked'],
            'ot_not_walked': [e for e in ot if ot_walk.get(e) != 'walked'],
            'status': status, 'why': why})

    where = {k: {'ot': sorted(v['ot']), 'qb': sorted(v['qb']), 'ff': sorted(v['ff']),
                 'ot_walk': {e: ot_walk.get(e, 'not walked') for e in sorted(v['ot'])},
                 'microsoft': sorted(src_of(k)),
                 'tool_docs_key': fn_dockey.get(k),
                 'mentioned_only': {wh: sorted(x) for wh, x in mentions.get(k, {}).items() if x}}
             for k, v in sorted(used.items())}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'excel_version_now': manifest.get('current', {}).get('xl'),
            'about': 'Written by hawkes-tool-excel/scripts/build_excel_routes.py; do not hand-edit. '
                     'Hand-kept facts (quirks, decisions) go in references/excel_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'excel_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'excel_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    # ---------- readable report ----------
    st = collections.Counter(r['status'] for r in rows)
    L = ['# Excel routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). walked %d, built, not walked %d, FF only %d, gap %d. OT Excel panels walked: %d of %d. QB books scanned: %s (%d files with an Excel card). Excel now: %s.' % (
             len(rows), st['walked'], st['built, not walked'], st['FF only'], st['gap'],
             sum(1 for e in ot_version if ot_walk.get(e) == 'walked'), len(ot_version),
             a.qb_books, qb_files, meta['excel_version_now']), '',
         '## Operations', '', '| Operation | BEG4 ch | Routes | OT (walked) | QB | Status |', '|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built, not walked': 2, 'walked': 3}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d (%d) | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            ', '.join(r['functions'] + r['toolpak'] + r['charts']) or '-', len(r['ot_examples']), len(r['ot_walked']),
            len(r['qb_files']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['microsoft'] and not k.startswith(('Chart: ', 'Menu: ', 'Formula: '))]
    L += ['', '## Routes with no Microsoft source (%d)' % len(nosrc), '']
    L += ['- %s (OT %d, QB %d, FF %d)' % (k, len(where[k]['ot']), len(where[k]['qb']), len(where[k]['ff'])) for k in nosrc]
    L += ['', '## Where used', '', '| Route | OT | QB | FF | Microsoft |', '|---|---|---|---|---|']
    for k, v in where.items():
        L.append('| %s | %d | %d | %d | %s |' % (k, len(v['ot']), len(v['qb']), len(v['ff']), 'yes' if v['microsoft'] else '**no**'))
    open(os.path.join(REF, 'EXCEL_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('operations', len(rows), dict(st), '| routes', len(where), '| no source', len(nosrc), '| QB files', qb_files)


if __name__ == '__main__':
    main()
    import sys
    # the tech-block templates, read against the route list just written (hawkes-qb-method-blocks)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                    'hawkes-qb-method-blocks', 'scripts'))
    import template_drift
    books = sys.argv[sys.argv.index('--qb-books') + 1] if '--qb-books' in sys.argv else 'BEG4'
    template_drift.run('excel', books)
