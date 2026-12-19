"""Build the Desmos route list and where-used index for the hawkes-tool-desmos skill.

Reads (never writes) the three surfaces that teach Desmos:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.ds, SOURCES)
  * OT panels        beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/chNN/*.html (otpan-ds)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the "Desmos &middot;" card)
plus OT _build/tool_docs.py (quoted help.desmos.com articles) and tool_manifest.json.

A Desmos route is one of:
  * a typed function or method, found only inside code (<kbd>, <code>, <pre>; QB also the visible
    aria-hidden twin): normaldist, tdist, .cdf, .inversecdf, mean, quartile, nCr, ttest ...
  * a language form: a list [..], a list filter L[...], a regression with ~, typed arithmetic
  * a menu route, found in the step text: + > inference > Probability Distribution, Cumulative
    Probability, the inference tests, Export Diagram, Export to the expression list, Add Item > Table
  * a Hawkes saved template: a desmos.com/calculator/<id> link

Each catalog route names the tool_docs.py keys whose quote supports it. A route is sourced when at
least one of those keys exists. Desmos rule (Hala 2026-12-03, memory desmos-menu-functions-only):
panels use Desmos's own menus, never a typed formula the menu can do; the report lists the typed
inference functions and the panels that type arithmetic next to a menu route.

Writes references/desmos_routes.json, desmos_where_used.json, DESMOS_ROUTES.md. Safe to rerun.
  python build_desmos_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, datetime, hashlib, html, importlib.util, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))

# route: (kind, [tool_docs keys whose quote supports it])
CATALOG = {
    # distributions and their methods
    'normaldist': ('function', ['desmos_normaldist', 'desmos_distributions']),
    'tdist': ('function', ['desmos_distributions', 'desmos_tdist_shift_scale']),
    'chisqdist': ('function', ['desmos_chisqdist', 'desmos_distributions']),
    'binomialdist': ('function', ['desmos_distributions']),
    'poissondist': ('function', ['desmos_distributions']),
    'uniformdist': ('function', ['desmos_distributions']),
    'discretedist': ('function', ['desmos_distributions']),
    '.cdf': ('method', ['desmos_cdf']),
    '.inversecdf': ('method', ['desmos_inversecdf']),
    '.pdf': ('method', ['desmos_pdf']),
    '.random': ('method', ['desmos_random_help']),
    # statistics
    'mean': ('function', ['desmos_functions']), 'median': ('function', ['desmos_functions']),
    'min': ('function', ['desmos_functions']), 'max': ('function', ['desmos_functions']),
    'quartile': ('function', ['desmos_functions', 'desmos_boxplot']),
    'quantile': ('function', ['desmos_functions', 'desmos_quantile_method']),
    'stdev': ('function', ['desmos_functions']), 'stdevp': ('function', ['desmos_functions']),
    'var': ('function', ['desmos_functions']), 'corr': ('function', ['desmos_functions']),
    'mad': ('function', ['desmos_functions']), 'stats': ('function', ['desmos_stats']),
    'total': ('function', ['desmos_total']), 'length': ('function', ['desmos_live_length_abs']),
    'count': ('function', ['desmos_count']),
    # counting
    'nCr': ('function', ['desmos_counting']), 'nPr': ('function', ['desmos_counting']),
    '!': ('function', ['desmos_counting']),
    # lists
    'sort': ('function', ['desmos_sort']), 'shuffle': ('function', ['desmos_shuffle']),
    'repeat': ('function', ['desmos_repeat']),
    'List': ('language', ['desmos_lists']), 'List filter': ('language', ['desmos_lists']),
    'List comprehension': ('language', ['desmos_list_comprehension']),
    # visualizations
    'histogram': ('function', ['desmos_visualizations', 'desmos_histogram_scale']),
    'dotplot': ('function', ['desmos_visualizations', 'desmos_dotplot']),
    'boxplot': ('function', ['desmos_visualizations', 'desmos_boxplot']),
    # typed inference functions (the menus are the house route)
    'ttest': ('function', ['desmos_typed_inference']), 'ittest': ('function', ['desmos_typed_inference']),
    'ztest': ('function', ['desmos_typed_inference']), 'zproptest': ('function', ['desmos_typed_inference']),
    'chisqtest': ('function', ['desmos_typed_inference']), 'chisqgof': ('function', ['desmos_typed_inference']),
    'int': ('function', ['desmos_integrals']),
    'Regression (~)': ('language', ['desmos_regressions', 'desmos_live_r2']),
    # helpers
    'sqrt': ('function', ['desmos_sqrt_abs']), 'abs': ('function', ['desmos_live_length_abs']),
    'ceil': ('function', ['desmos_ceil']), 'floor': ('function', ['desmos_ceil']),
    'round': ('function', ['desmos_ceil']), 'Arithmetic': ('language', ['desmos_evaluate']),
    # menus
    'Menu: Probability Distribution': ('menu', ['desmos_distribution_menu', 'desmos_live_inference_menu']),
    'Menu: Cumulative Probability': ('menu', ['desmos_regions', 'desmos_cdf']),
    'Menu: Cumulative Probability > Bounds': ('menu', ['desmos_bounds_equal_tails', 'desmos_cumulative_bounds']),
    'Menu: inference > z-test': ('menu', ['desmos_inference_ztest', 'desmos_inference_tests']),
    'Menu: inference > t-test': ('menu', ['desmos_inference_ttest', 'desmos_inference_tests']),
    'Menu: inference > z-test for proportions': ('menu', ['desmos_inference_zprop']),
    'Menu: inference > chi-square goodness of fit test': ('menu', ['desmos_inference_chisq_gof']),
    'Menu: inference > chi-square test for independence': ('menu', ['desmos_inference_chisq_indep']),
    'Menu: Hypothesis Test': ('menu', ['desmos_inference_hypothesis']),
    'Menu: Confidence Interval': ('menu', ['desmos_inference_ci']),
    'Menu: Export Diagram': ('menu', ['desmos_export_diagram']),
    'Menu: Export to the expression list': ('menu', ['desmos_export_expressions']),
    'Menu: Table': ('menu', ['desmos_tables_lines']),
    'Paste data (table)': ('menu', ['desmos_paste_table']),
}
GENERIC = {'Arithmetic', 'List', 'List filter', 'List comprehension', 'sqrt', 'abs', 'ceil', 'floor',
           'round', 'length', 'count', 'total', 'min', 'max', 'sort', 'repeat', 'Menu: Table'}
TYPED_INFERENCE = {'ttest', 'ittest', 'ztest', 'zproptest', 'chisqtest', 'chisqgof'}
# Operations Desmos has no route for, with the tool_docs key that sources the absence.
ABSENT = {'Choropleth Map (County)': 'desmos_visualizations (Supported Functions: the visualizations are histogram, dotplot and boxplot; no map)'}
# names typed in code that are variables, not functions (implicit multiplication: p(1-p), np(...))
VARIABLES = {'P', 'p', 'np', 'n', 'x', 'L', 'S', 'k', 'l', 'f', 'y', 'm', 'b', 'a', 'c', 'X', 'N', 'v', 'A', 'B', 'D', 'F', 'M', 'O', 'G'}

MENUS = [
    ('Menu: Probability Distribution', r'Probability Distribution|Create Distribution'),
    ('Menu: Cumulative Probability', r'Cumulative Probability'),
    ('Menu: Cumulative Probability > Bounds', r'Cumulative Probability[^.]{0,80}?\bBounds\b|\bclick (?:the )?Bounds\b'),
    ('Menu: inference > z-test for proportions', r'inference[^.]{0,60}?z-test for proportions'),
    ('Menu: inference > z-test', r'inference[^.]{0,60}?z-test(?! for proportions)'),
    ('Menu: inference > t-test', r'inference[^.]{0,60}?\bt-test'),
    ('Menu: inference > chi-square goodness of fit test', r'inference[^.]{0,60}?goodness of fit test'),
    ('Menu: inference > chi-square test for independence', r'inference[^.]{0,60}?test for independence'),
    ('Menu: Hypothesis Test', r'\bHypothesis Test\b'),
    ('Menu: Confidence Interval', r'Open (?:the )?Confidence Interval|\bConfidence level\b'),
    ('Menu: Export Diagram', r'Export (?:Significance )?Diagram'),
    ('Menu: Export to the expression list', r'Export to the expression list'),
    ('Menu: Table', r'Add Item\W+Table|\+\W+table\b|tables? with Lines'),
    ('Paste data (table)', r'paste (?:it |them |the \w+ )?into an empty expression line|Desmos makes a table'),
]

CODE_RX = re.compile(r'<(kbd|code|pre)\b[^>]*>(.*?)</\1>', re.S | re.I)
MONO_RX = re.compile(r'<span class="mono">(.*?)</span>', re.S)
TWIN_RX = re.compile(r'<span aria-hidden="true">(.*?)</span>', re.S)
FN_RX = re.compile(r'(?<![\w.])([A-Za-z][\w]*)\s*\(')
METHOD_RX = re.compile(r'\.(cdf|inversecdf|pdf|random)\b')
TEMPLATE_RX = re.compile(r'desmos\.com/calculator/([a-z0-9]{6,})')
# OT walk 5.2 Desmos I1 (Hala 'Yes, all as recommended' 2026-12-14): a Finder card can show a typed
# expression in <b> (the Binomial >= card's "1-binomialdist(n, p).cdf(x)" row), which code_of missed.
# For FF cards a bold run that looks like a call (a name and parentheses) is read as code too.
BOLD_CALL_RX = re.compile(r'<b>((?:(?!</b>).)*?[a-z]\w*\((?:(?!</b>).)*?\))</b>', re.S)


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def strip_twins(s):
    s = s.replace('\\"', '"').replace('\\n', ' ')
    return re.sub(r'<span class="sr-only">.*?</span>', ' ', s, flags=re.S)


def code_of(s, twins=False, bold=False):
    s = strip_twins(s)
    out = [html.unescape(re.sub(r'<[^>]+>', '', m.group(2))) for m in CODE_RX.finditer(s)]
    if bold:
        out += [html.unescape(re.sub(r'<[^>]+>', '', m.group(1))) for m in BOLD_CALL_RX.finditer(s)]
    out += [html.unescape(re.sub(r'<[^>]+>', '', m.group(1))) for m in MONO_RX.finditer(s)]
    if twins:
        out += [html.unescape(re.sub(r'<[^>]+>', '', m.group(1))) for m in TWIN_RX.finditer(s)]
    return ' ; '.join(out)


def plain(s):
    t = re.sub(r'<[^>]+>', ' ', strip_twins(s))
    return re.sub(r'\s+', ' ', html.unescape(t)).replace('&rsaquo;', '>').replace('\u203a', '>')


def routes_in(s, unknown=None, twins=False, bold=False):
    out = set()
    code = code_of(s, twins, bold)
    for name in FN_RX.findall(code):
        if name in CATALOG:
            out.add(name)
        elif name not in VARIABLES and unknown is not None:
            unknown[name] += 1
    out |= {'.' + m for m in METHOD_RX.findall(code)}
    if re.search(r'\d\s*!|[A-Za-z)]\s*!(?!=)|(?:^|; )!(?: ;|$)', code):
        out.add('!')
    if '~' in code:
        out.add('Regression (~)')
    if re.search(r'\[[^\]]*\]', code):
        out.add('List')
    if re.search(r'\w\[[^\]]*[<>=]', code):
        out.add('List filter')
    if re.search(r'\bfor\s+\w+\s*=', code):
        out.add('List comprehension')
    if re.search(r'\d\s*[-+*/^]\s*[\d(]', code):
        out.add('Arithmetic')
    text = plain(s)
    for route, rx in MENUS:
        if re.search(rx, text):
            out.add(route)
    for fn in re.findall(r'\bfunc\b[^.;]{0,40}?choose (nCr|nPr|!)', text):  # the keypad's func menu
        out.add(fn)
    # the keypad's functions menu: "choose stats from the STATISTICS section" (OT walk 3.1 T7)
    for fn in re.findall(r'\bchoose\s+(\w+)\s+from the [A-Z]+ section', text):
        if fn in CATALOG:
            out.add(fn)
    for tid in TEMPLATE_RX.findall(s):
        out.add('Template ' + tid)
    return out


def with_expressions(s):
    try:
        ex = {e.get('index'): str(e.get('value', '')) for e in json.loads(s).get('expressions', [])}
    except (ValueError, AttributeError):
        return s

    def sub(m):
        v = ex.get(int(m.group(1)))
        t = re.fullmatch(r'\\text\{([^{}\\]*)\}', v or '')
        if t:
            return t.group(1)
        if v and '\\text{' in v and '(' in v:
            c = re.sub(r'\\text\{([^{}]*)\}', r'\1', v)
            c = re.sub(r'\\variable\[[^\]]*\]\[[^\]]*\]', 'v', c)
            c = re.sub(r'\\(?:left|right|big|Big)\s*', '', c).replace('\\{', '{').replace('\\}', '}')
            c = re.sub(r'\\[A-Za-z]+', ' ', c)
            return '<code>%s</code>' % html.escape(c)
        return v if v is not None and '\\' not in v and len(v) < 40 else m.group(0)
    return re.sub(r'@Expression\[(\d+)\]', sub, s)


def js_obj(t, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t, m.end())[0]


def chapter_of(name):
    m = re.match(r'(?:BEG_4e_)?(\d+)[._]', name)
    return int(m.group(1)) if m else None


def steps_html(steps):
    return ' '.join(s.get('t', '') if isinstance(s, dict) else str(s) for s in steps)


def kind(r):
    return 'template' if r.startswith('Template ') else CATALOG[r][0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--qb-books', default='BEG4')
    a = ap.parse_args()
    G = a.github
    FF = os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html')
    OT = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies')
    BUILD = os.path.join(OT, '_build')
    unknown = {'ff': collections.Counter(), 'ot': collections.Counter(), 'qb': collections.Counter()}

    t = read(FF)
    DATA, STEPS, SOURCES, BOOK_SEC = js_obj(t, 'DATA'), js_obj(t, 'STEPS'), js_obj(t, 'SOURCES'), js_obj(t, 'BOOK_SEC')
    ds_steps = STEPS.get('ds', {})
    ds_src = {k[3:]: v for k, v in SOURCES.items() if k.startswith('ds|')}

    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    docs = {k: v for k, v in td.DOCS.items() if k.startswith('desmos')}

    def src_of(r):
        if r.startswith('Template '):
            return [], []
        keys = [k for k in CATALOG[r][1] if k in docs]
        return keys, sorted({docs[k]['url'] for k in keys})

    used = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set()})
    for card, v in ds_steps.items():
        steps = v if isinstance(v, list) else [s for part in v.values() for s in part]
        for r in routes_in(steps_html(steps), unknown['ff'], bold=True):
            used[r]['ff'].add(card)

    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))
    walks_p = os.path.join(G, 'beg-evaluation', 'tools', 'widget_walks.json')
    recorded = {}
    if os.path.exists(walks_p):
        for w in json.load(open(walks_p, encoding='utf-8')).get('walks', []):
            rec = w.get('recorded') or {}
            for f, h in (rec.get('hashes') or {}).items():
                if 'Other_Technologies' in f and (f not in recorded or rec.get('at', '') >= recorded[f][2]):
                    recorded[f] = (w.get('id'), h, rec.get('at', ''))
    ot_version, ot_walk, ot_noroute, ot_typed_with_menu = {}, {}, [], []
    for d, _, fs in os.walk(OT):
        if any(seg.startswith('_') for seg in os.path.relpath(d, OT).split(os.sep)):
            continue
        for f in fs:
            if not (f.startswith('Example_') and f.endswith('.html')):
                continue
            s = read(os.path.join(d, f))
            i = s.find('id="otpan-ds"')
            if i < 0:
                continue
            j = s.find('id="otpan-', i + 10)
            m = re.match(r'Example_([0-9][0-9A-Za-z.]*?)_other', f)
            ex = m.group(1) if m else f[8:-5]
            ot_version[ex] = manifest['panels'].get(ex + '|ds', {}).get('tool_version', 'not in manifest')
            rel = os.path.relpath(os.path.join(d, f), os.path.join(G, 'beg-evaluation')).replace(os.sep, '/')
            if rel in recorded:
                cur = hashlib.sha256(open(os.path.join(d, f), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
                ot_walk[ex] = 'walked' if cur == recorded[rel][1] else 'changed since walk'
            else:
                ot_walk[ex] = 'not walked'
            rs = routes_in(s[i:j if j > 0 else len(s)], unknown['ot'])
            # OT walk 5.1 T1 (2026-12-13): a panel can name a function only in a picture's alt or
            # the video's aria-label (5.1.4 named discretedist only there), so read those too.
            alts = ' ; '.join(html.unescape(x) for x in re.findall(r'\b(?:alt|aria-label)="([^"]*)"',
                                                                   s[i:j if j > 0 else len(s)]))
            rs |= {nm for nm in FN_RX.findall(alts) if nm in CATALOG}
            if not rs:
                ot_noroute.append(ex)
            if rs & TYPED_INFERENCE:
                ot_typed_with_menu.append((ex, sorted(rs & TYPED_INFERENCE)))
            for r in rs:
                used[r]['ot'].add(ex)

    qb_files, qb_noroute = 0, []
    for book in a.qb_books.split(','):
        root = os.path.join(G, 'QB-source', book.strip(), 'json writer')
        for d, _, fs in os.walk(root):
            for f in fs:
                if not f.endswith('.json') or 'superseded' in f or any(
                        seg.startswith('_') for seg in os.path.relpath(d, root).split(os.sep)):
                    continue
                s = read(os.path.join(d, f))
                if '>Desmos &middot;' not in s:
                    continue
                s = with_expressions(s)
                qb_files += 1
                name = os.path.splitext(f)[0]
                rs = set()
                for mm in re.finditer(r'>Desmos &middot;', s):
                    j = s.find('</ol>', mm.start())
                    rs |= routes_in(s[mm.start():j if j > 0 else mm.start() + 6000], unknown['qb'], twins=True)
                if not rs:
                    qb_noroute.append(name)
                for r in rs:
                    used[r]['qb'].add(name)

    def cards_for(op):
        n = op['n']
        hits = [c for c in ds_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:
            stem = n.split(' ')[0]
            hits = [c for c in ds_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
        return hits

    owned = {c: op['n'] for op in DATA for c in ds_steps
             if c == op['n'] or c.startswith(op['n'] + ':') or c.startswith(op['n'] + ' ')}
    rows = []
    for op in DATA:
        cards = [c for c in cards_for(op) if owned.get(c, op['n']) == op['n']]
        routes = sorted({k for c in cards for k, v in used.items() if c in v['ff']})
        key_routes = [r for r in routes if r not in GENERIC and not r.startswith('Template ')]
        chs_op = set(op.get('ch') or [])
        ot = sorted(e for e in set().union(*[used[r]['ot'] for r in key_routes])
                    if chapter_of(e) in chs_op) if key_routes else []
        qb = sorted(q for q in set().union(*[used[r]['qb'] for r in key_routes])
                    if chapter_of(q) in chs_op) if key_routes else []
        unsourced = [r for r in key_routes if not src_of(r)[0]]
        card_srcs = sorted({l.get('u') or l.get('l') for c in cards for l in ds_src.get(c, [])})
        if not cards and op['n'] in ABSENT:
            status, why = 'not in Desmos', 'Desmos has no route for it (source: %s)' % ABSENT[op['n']]
        elif not cards:
            status, why = 'gap', 'no Desmos card in the Function Finder'
        elif not routes:
            status, why = ('FF only', 'no catalog route in the card (sourced)') if card_srcs else (
                'gap', 'no catalog route in the card and no source')
        elif unsourced:
            status, why = 'gap', 'no quoted Desmos source for ' + ', '.join(unsourced)
        elif not key_routes:
            status, why = 'FF only', 'only shared helpers or a template (%s)' % ', '.join(routes)
        elif ot or qb:
            walked = [e for e in ot if ot_walk.get(e) == 'walked']
            if walked:
                status, why = 'walked', 'walked in %d of %d OT panels' % (len(walked), len(ot))
            else:
                status = 'built, not walked'
                changed = [e for e in ot if ot_walk.get(e) == 'changed since walk']
                why = ('no OT walk recorded' if not ot else 'no OT panel walked yet') + (
                    '; changed since its walk: ' + ', '.join(changed) if changed else '') + (
                    '' if ot else ' (QB card only)')
        else:
            status = 'FF only'
            why = 'not yet in an OT panel or QB question of its chapter' if chs_op else 'no BEG4 chapter (DIS/DBS only)'
        slug = re.sub(r'[^a-z0-9]+', '-', op['n'].lower()).strip('-')
        rows.append({
            'operation': op['n'], 'topic': op.get('topic'), 'beg4_chapters': op.get('ch', []),
            'other_books': {b: BOOK_SEC.get(b, {}).get(slug) for b in ('DIS4', 'DBS2') if BOOK_SEC.get(b, {}).get(slug)},
            'ff_cards': cards, 'routes': routes, 'key_routes': key_routes, 'sources': card_srcs,
            'typed_inference': sorted(set(routes) & TYPED_INFERENCE),
            'ot_examples': ot, 'qb_files': qb, 'ot_versions': sorted({ot_version.get(e, '?') for e in ot}),
            'ot_walked': [e for e in ot if ot_walk.get(e) == 'walked'],
            'ot_not_walked': [e for e in ot if ot_walk.get(e) != 'walked'],
            'status': status, 'why': why})

    where = {}
    for k, v in sorted(used.items()):
        keys, urls = src_of(k)
        where[k] = {'kind': kind(k), 'generic': k in GENERIC, 'ot': sorted(v['ot']), 'qb': sorted(v['qb']),
                    'ff': sorted(v['ff']), 'ot_walk': {e: ot_walk.get(e, 'not walked') for e in sorted(v['ot'])},
                    'desmos_help': urls, 'tool_docs_keys': keys,
                    'wanted_keys': [] if k.startswith('Template ') else [x for x in CATALOG[k][1] if x not in docs]}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'desmos_version_now': manifest.get('current', {}).get('ds'),
            'ot_panels_no_route': sorted(ot_noroute), 'qb_files_no_route': sorted(qb_noroute),
            'ot_panels_typed_inference': ot_typed_with_menu,
            'functions_not_in_catalog': {k: dict(v.most_common()) for k, v in unknown.items()},
            'about': 'Written by hawkes-tool-desmos/scripts/build_desmos_routes.py; do not hand-edit. '
                     'Hand-kept facts go in references/desmos_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'desmos_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'desmos_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    st = collections.Counter(r['status'] for r in rows)
    L = ['# Desmos routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). walked %d, built, not walked %d, FF only %d, gap %d, not in Desmos %d. '
         'OT Desmos panels walked: %d of %d. QB books scanned: %s (%d files with a Desmos card).' % (
             len(rows), st['walked'], st['built, not walked'], st['FF only'], st['gap'], st['not in Desmos'],
             sum(1 for e in ot_version if ot_walk.get(e) == 'walked'), len(ot_version), a.qb_books, qb_files), '',
         'Panels and QB files with no catalog route: OT %s; QB %s.' % (
             ', '.join(sorted(ot_noroute)) or 'none', ', '.join(sorted(qb_noroute)) or 'none'), '',
         '## Operations', '', '| Operation | BEG4 ch | Routes | OT (walked) | QB | Status |', '|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built, not walked': 2, 'walked': 3, 'not in Desmos': 4}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d (%d) | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            ', '.join(r['routes']).replace('|', '/') or '-', len(r['ot_examples']), len(r['ot_walked']),
            len(r['qb_files']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['tool_docs_keys'] and v['kind'] != 'template']
    L += ['', '## Routes with no quoted Desmos source (%d)' % len(nosrc), '',
          'Helpers are listed too; only non-helper routes make an operation a gap. `wanted` = the tool_docs key '
          'the catalog expects.', '']
    L += ['- %s%s (wanted %s; OT %d, QB %d, FF %d)' % (
        k, ' (helper)' if where[k]['generic'] else '', ', '.join(where[k]['wanted_keys']) or '-',
        len(where[k]['ot']), len(where[k]['qb']), len(where[k]['ff'])) for k in nosrc]
    tpl = [k for k in where if k.startswith('Template ')]
    L += ['', '## Hawkes saved templates (%d)' % len(tpl), '',
          'desmos.com/calculator links to graphs Hawkes saved. They are our own work: their evidence is the '
          'capture that ran them, not a Desmos help page.', '']
    L += ['- %s: FF %s; OT %s; QB %s' % (k, ', '.join(where[k]['ff']) or '-', ', '.join(where[k]['ot']) or '-',
                                        ', '.join(where[k]['qb']) or '-') for k in tpl]
    L += ['', '## Typed inference functions (menu rule)', '',
          'Hala 2026-12-03: panels use the inference menus, never a typed formula the menu can do. Places that '
          'type ttest/ztest/zproptest/chisqtest/chisqgof:', '']
    L += ['- %s: FF %s; OT %s; QB %s' % (k, ', '.join(where[k]['ff']) or '-', ', '.join(where[k]['ot']) or '-',
                                        ', '.join(where[k]['qb']) or '-') for k in sorted(where) if k in TYPED_INFERENCE] or ['- none']
    L += ['', '## Names not in the catalog', '']
    for surf in ('ff', 'ot', 'qb'):
        L.append('- %s: %s' % (surf.upper(), ', '.join('%s (%d)' % kv for kv in unknown[surf].most_common()) or 'none'))
    L += ['', '## Where used', '', '| Route | Kind | OT | QB | FF | Source |', '|---|---|---|---|---|---|']
    for k, v in where.items():
        L.append('| %s | %s | %d | %d | %d | %s |' % (k, v['kind'], len(v['ot']), len(v['qb']), len(v['ff']),
                                                     ', '.join(v['tool_docs_keys']) or ('ours' if v['kind'] == 'template' else '**no**')))
    open(os.path.join(REF, 'DESMOS_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('operations', len(rows), dict(st), '| routes', len(where), '| no source', len(nosrc),
          '| QB files', qb_files, '| OT panels', len(ot_version), '| no route: OT', len(ot_noroute), 'QB', len(qb_noroute))
    print('no source:', nosrc)
    print('not in catalog:', {k: dict(v.most_common(15)) for k, v in unknown.items()})


if __name__ == '__main__':
    main()
    import sys
    # the tech-block templates, read against the route list just written (hawkes-qb-method-blocks)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                    'hawkes-qb-method-blocks', 'scripts'))
    import template_drift
    books = sys.argv[sys.argv.index('--qb-books') + 1] if '--qb-books' in sys.argv else 'BEG4'
    template_drift.run('desmos', books)
