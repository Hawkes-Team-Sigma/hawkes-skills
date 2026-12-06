"""Build the Rguroo route list and where-used index for the hawkes-tool-rguroo skill.

Reads (never writes) the three surfaces that teach Rguroo:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.rg, SOURCES)
  * OT panels        beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/chNN/*.html (otpan-rg)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the "Rguroo &middot;" card)
plus OT _build/tool_docs.py (quoted Rguroo User's Guide pages and capture records) and tool_manifest.json.

Rguroo is menu driven, so a route is a DIALOG reached from a toolbox: Analytics > Analysis > Mean
Inference > One Population, Probability-Simulation > Probability > Probability Calculator >
Continuous (+ the distribution chosen in it), Plots > Barplot, Data > Functions > Transform,
Applets-Calculators > Calculators (Desmos) > Scientific Calculator ... Steps name a dialog either as a
chain ("Analytics › Analysis › Mean Inference › One Population") or as the guide's sentences ("Use the
Analysis dropdown menu, choose the Mean Inference option, and then select One Population"); both are
normalised to the chain before matching. Typed code is read only from <kbd>/<code>/<pre>/mono (QB also
the aria-hidden twin): R code in Transform, the Desmos calculator's nCr/nPr/!, a formula typed in a
parameter box.

Each catalog route names the tool_docs.py keys whose quote supports it. A route is sourced when at
least one of those keys exists.

Writes references/rguroo_routes.json, rguroo_where_used.json, RGUROO_ROUTES.md. Safe to rerun.
  python build_rguroo_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, datetime, hashlib, html, importlib.util, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
TOOL, PANEL, QBHEAD, DOCPFX = 'rg', 'otpan-rg', '>Rguroo &middot;', 'rguroo'

# route: (kind, [tool_docs keys], regex on the normalised step text)
DIALOGS = [
    # Analytics
    ('Mean Inference > One Population', 'analytics', ['rguroo_mean_ci', 'rguroo_mean_ht'],
     r'Mean Inference›One Population|One Population Mean Inference'),
    ('Mean Inference > One & Two Population', 'analytics',
     ['rguroo_two_mean_ci', 'rguroo_two_mean_ci_data', 'rguroo_two_mean_test_hyp_value', 'rguroo_paired_needs_data'],
     r'Mean Inference›(?:One & )?Two Population|Two Population Mean Inference'),
    ('Proportion Inference > One Population', 'analytics', ['rguroo_one_prop_ci', 'rguroo_prop_ht'],
     r'Proportion Inference›One Population|One Population Proportion Inference'),
    ('Proportion Inference > Two Populations', 'analytics', ['rguroo_two_prop_ci'],
     r'Proportion Inference›Two Populations?|Two Population Proportion Inference'),
    ('Variance Inference > One Population', 'analytics', ['rguroo_one_var'],
     r'Variance Inference›One Population|One Population Standard Deviation'),
    ('Variance Inference > Two Population', 'analytics', ['rguroo_two_var'],
     r'Variance Inference›Two Population'),
    ('Median Inference > One Population', 'analytics', ['rguroo_median'], r'Median Inference›One Population'),
    ('Median Inference > Two Population', 'analytics', ['rguroo_median_two'], r'Median Inference›Two Population'),
    ('Summary Statistic', 'data', ['rguroo_summary_stat'], r'Summary Statistic\b'),
    ('Numerical Summaries', 'analytics', ['rguroo_numerical_summaries', 'rguroo_summary_stat'], r'Numerical Summaries'),
    ('Tabulation > Categorical', 'analytics', ['rguroo_tabulation'], r'Tabulation›Categorical'),
    ('Tabulation > Numerical (Binning)', 'analytics', ['rguroo_binning'], r'Tabulation›Numerical'),
    ('ANOVA', 'analytics', ['rguroo_anova'], r'(?<!Non-Parametric )(?:›|choose (?:the )?)ANOVA\b|\bANOVA (?:prints|dialog)'),
    ('Non-Parametric ANOVA', 'analytics', ['rguroo_np_anova'], r'Non-?Parametric ANOVA'),
    ('Linear Regression > Simple Regression', 'analytics', ['rguroo_simple_regression'],
     r'Linear Regression›Simple Regression'),
    ('Linear Regression > Simple & Multiple Regression', 'analytics', ['rguroo_linear_regression'],
     r'Simple & Multiple Regression'),
    ('Contingency Table', 'analytics', ['rguroo_contingency'], r'Contingency Table'),
    ('Goodness of Fit', 'analytics', ['rguroo_gof'], r'Goodness of Fit'),
    ('Time Series', 'analytics', ['rguroo_time_series'], r'›Time Series|Time Series (?:option|function)'),
    # Probability-Simulation
    ('Probability Calculator > Continuous', 'probability', ['rguroo_prob_calc', 'rguroo_probability_calculator'],
     r'Probability Calculator›Continuous|Continuous Distributions Probability Calculator'),
    ('Probability Calculator > Discrete', 'probability', ['rguroo_probability_calculator', 'rguroo_discrete_calc'],
     r'Probability Calculator›Discrete|Discrete Distributions Probability Calculator'),
    ('Probability => Values (inverse)', 'probability', ['rguroo_inverse'], r'Probability ?(?:⇒|= ?›|=>) ?Values'),
    ('Random Selection', 'probability', ['rguroo_random_selection'], r'Random Selection'),
    # Plots
    ('Barplot', 'plot', ['rguroo_qualitative'], r'Barplot'),
    ('Pie Chart', 'plot', ['rguroo_pie'], r'Pie ?[Cc]hart|›Pie\b'),
    ('Histogram', 'plot', ['rguroo_numerical_plots'], r'(?:›|choose (?:the )?)Histogram|Histogram (?:dialog|function)'),
    ('Boxplot', 'plot', ['rguroo_boxplot_raw'], r'(?:›|choose (?:the )?)Boxplot|Boxplot (?:dialog|function)'),
    ('Dotplot', 'plot', ['rguroo_dotplot'], r'Dotplot'),
    ('Stem-and-Leaf', 'plot', ['rguroo_stemleaf'], r'Stem-and-Leaf|Stem and Leaf'),
    ('Scatterplot', 'plot', ['rguroo_scatterplot', 'rguroo_numerical_plots'], r'Scatterplot'),
    ('Line Plot', 'plot', ['rguroo_line_plot'], r'Line Plot'),
    # Data
    ('Create New Dataset', 'data', ['rguroo_new_dataset', 'rguroo_create_dataset'], r'Create New Dataset|Create Dataset'),
    ('Import Dataset', 'data', ['rguroo_import'], r'Import Dataset|Data Import(?!›Create)'),
    ('Transform', 'data', ['rguroo_transform'], r'(?:Functions›|f\(x\) Functions›)?Transform\b'),
    ('Subset', 'data', ['rguroo_subset'], r'(?:›|choose (?:the )?)Subset\b|Subset (?:option|function)'),
    ('Sort', 'data', ['rguroo_sort'], r'(?:›|choose (?:the )?)Sort\b|Sort (?:option|function)'),
    ('Level Editor', 'data', ['rguroo_level_editor'], r'Level Editor'),
    # Applets-Calculators
    ('Scientific Calculator (Desmos)', 'applet', ['rguroo_applets'], r'Scientific Calculator|Calculators \(Desmos\)'),
    ('Art of Stat > Explore Quantitative Data', 'applet', ['rguroo_aos_explore'], r'Explore Quantitative Data'),
    ('Art of Stat > Find Sample Size', 'applet', ['rguroo_applets_samplesize'], r'Inference for a (?:Mean|Proportion)|Find Sample Size'),
]
# distributions chosen inside a Probability Calculator (counted only with a calculator route)
DISTS = [
    ('Continuous: Normal', ['rguroo_prob_calc'], r'\bNormal\b(?! Probability Plot)', 'Probability Calculator > Continuous'),
    ('Continuous: Student t', ['rguroo_prob_calc'], r'Student t\b', 'Probability Calculator > Continuous'),
    ('Continuous: Chi-Square', ['rguroo_prob_calc'], r'Chi-Square', 'Probability Calculator > Continuous'),
    ('Continuous: F', ['rguroo_prob_calc'], r'\bF\b (?:as the|as) Distribution|Distribution(?: to| menu to)? F\b|\bF distribution', 'Probability Calculator > Continuous'),
    ('Discrete: Binomial', ['rguroo_discrete_calc', 'rguroo_probability_calculator'], r'Binomial', 'Probability Calculator > Discrete'),
    ('Discrete: Poisson', ['rguroo_discrete_calc', 'rguroo_probability_calculator'], r'Poisson', 'Probability Calculator > Discrete'),
    ('Discrete: Hypergeometric', ['rguroo_discrete_calc', 'rguroo_probability_calculator'], r'Hypergeometric', 'Probability Calculator > Discrete'),
]
# typed code: (route, keys)
TYPED = {
    'nCr': ['rguroo_applets', 'desmos_counting'], 'nPr': ['rguroo_applets', 'desmos_counting'],
    '!': ['rguroo_applets', 'desmos_counting'], 'sqrt': ['rguroo_formula_field'],
    'R code (Transform)': ['rguroo_transform'],
}
R_FUNCS = {'rank', 'filter', 'as.numeric', 'stats::filter', 'c', 'min', 'max', 'pchisq', 'round', 'mean', 'sd', 'log', 'abs'}
CATALOG = {r: (k, keys) for r, k, keys, _ in DIALOGS}
CATALOG.update({r: ('distribution', keys) for r, keys, _, _ in DISTS})
CATALOG.update({r: ('typed', keys) for r, keys in TYPED.items()})
GENERIC = {'Create New Dataset', 'Import Dataset', 'Level Editor', 'R code (Transform)', 'sqrt'}
TYPED_INFERENCE = set()
ABSENT = {}
VARIABLES = {'P', 'p', 'n', 'x', 'k', 'r', 'N', 'X', 'Y', 'y', 'a', 'b'}

CODE_RX = re.compile(r'<(kbd|code|pre)\b[^>]*>(.*?)</\1>', re.S | re.I)
MONO_RX = re.compile(r'<span class="mono">(.*?)</span>', re.S)
TWIN_RX = re.compile(r'<span aria-hidden="true">(.*?)</span>', re.S)
FN_RX = re.compile(r'(?<![\w.])([A-Za-z][\w.:]*)\s*\(')
TEMPLATE_RX = re.compile(r'(?!)')


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def strip_twins(s):
    s = s.replace('\\"', '"').replace('\\n', ' ')
    return re.sub(r'<span class="sr-only">.*?</span>', ' ', s, flags=re.S)


def code_of(s, twins=False):
    s = strip_twins(s)
    out = [html.unescape(re.sub(r'<[^>]+>', '', m.group(2))) for m in CODE_RX.finditer(s)]
    out += [html.unescape(re.sub(r'<[^>]+>', '', m.group(1))) for m in MONO_RX.finditer(s)]
    if twins:
        out += [html.unescape(re.sub(r'<[^>]+>', '', m.group(1))) for m in TWIN_RX.finditer(s)]
    return ' ; '.join(out)


def plain(s):
    t = re.sub(r'<[^>]+>', ' ', strip_twins(s))
    t = re.sub(r'\s+', ' ', html.unescape(t))
    t = re.sub(r'\s*(?:›|&rsaquo;|\u203a|—>|–>|->)\s*', '›', t)
    t = re.sub(r'\s+>\s+(?=[A-Z(])', '›', t)
    t = re.sub(r',?\s+then\s+(?=(?:Probability|Analysis|Continuous|Discrete|Create Plot|Linear Regression|Simple|Mean|Variance|'
               r'Proportion|Median|Tabulation|Numerical|Data Import|Functions|f\(x\)|Art of Stat|Calculators)\b)', '›', t)
    # the guide's sentences -> the chain
    t = re.sub(r'\s*dropdown menu,? (?:and )?(?:choose|select) (?:the )?', '›', t)
    t = re.sub(r' (?:option|function),? (?:and )?then select ', '›', t)
    t = re.sub(r'(?:choose|select) Probability Calculator, then ', 'Probability Calculator›', t)
    return t


def routes_in(s, unknown=None, twins=False):
    out = set()
    text = plain(s)
    for route, _, _, rx in DIALOGS:
        if re.search(rx, text):
            out.add(route)
    for route, _, rx, needs in DISTS:
        if needs in out and re.search(rx, text):
            out.add(route)
    code = code_of(s, twins)
    for name in FN_RX.findall(code):
        if name in ('nCr', 'nPr', 'sqrt'):
            out.add(name)
        elif name in R_FUNCS:
            out.add('R code (Transform)')
        elif name not in VARIABLES and unknown is not None:
            unknown[name] += 1
    if re.search(r'\d\s*!|[A-Za-z)]\s*!(?!=)', code) or re.search(r'\bfunc\b[^.;]{0,40}?\b!', text):
        out.add('!')
    for fn in re.findall(r'\bfunc\b[^.;]{0,40}?(nCr|nPr)', text):
        out.add(fn)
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
    rg_steps = STEPS.get(TOOL, {})
    rg_src = {k[3:]: v for k, v in SOURCES.items() if k.startswith(TOOL + '|')}

    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    docs = {k: v for k, v in td.DOCS.items() if (k.startswith(DOCPFX) or k == 'desmos_counting')}

    def src_of(r):
        if r.startswith('Template '):
            return [], []
        keys = [k for k in CATALOG[r][1] if k in docs]
        return keys, sorted({docs[k].get('url') or ('record: ' + k) for k in keys})

    used = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set()})
    for card, v in rg_steps.items():
        steps = v if isinstance(v, list) else [s for part in v.values() for s in part]
        for r in routes_in(steps_html(steps), unknown['ff']):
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
            i = s.find('id="%s"' % PANEL)
            if i < 0:
                continue
            j = s.find('id="otpan-', i + 10)
            m = re.match(r'Example_([0-9][0-9A-Za-z.]*?)_other', f)
            ex = m.group(1) if m else f[8:-5]
            ot_version[ex] = manifest['panels'].get(ex + '|' + TOOL, {}).get('tool_version', 'not in manifest')
            rel = os.path.relpath(os.path.join(d, f), os.path.join(G, 'beg-evaluation')).replace(os.sep, '/')
            if rel in recorded:
                cur = hashlib.sha256(open(os.path.join(d, f), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
                ot_walk[ex] = 'walked' if cur == recorded[rel][1] else 'changed since walk'
            else:
                ot_walk[ex] = 'not walked'
            rs = routes_in(s[i:j if j > 0 else len(s)], unknown['ot'])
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
                if QBHEAD not in s:
                    continue
                s = with_expressions(s)
                qb_files += 1
                name = os.path.splitext(f)[0]
                rs = set()
                for mm in re.finditer(re.escape(QBHEAD), s):
                    j = s.find('</ol>', mm.start())
                    rs |= routes_in(s[mm.start():j if j > 0 else mm.start() + 6000], unknown['qb'], twins=True)
                if not rs:
                    qb_noroute.append(name)
                for r in rs:
                    used[r]['qb'].add(name)

    def cards_for(op):
        n = op['n']
        hits = [c for c in rg_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:
            stem = n.split(' ')[0]
            hits = [c for c in rg_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
        return hits

    owned = {c: op['n'] for op in DATA for c in rg_steps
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
        card_srcs = sorted({l.get('u') or l.get('l') for c in cards for l in rg_src.get(c, [])})
        if not cards and op['n'] in ABSENT:
            status, why = 'not in Rguroo', 'Rguroo has no route for it (source: %s)' % ABSENT[op['n']]
        elif not cards:
            status, why = 'gap', 'no Rguroo card in the Function Finder'
        elif not routes:
            status, why = ('FF only', 'no catalog route in the card (sourced)') if card_srcs else (
                'gap', 'no catalog route in the card and no source')
        elif unsourced:
            status, why = 'gap', 'no quoted Rguroo source for ' + ', '.join(unsourced)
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
                    'rguroo_help': urls, 'tool_docs_keys': keys,
                    'wanted_keys': [] if k.startswith('Template ') else [x for x in CATALOG[k][1] if x not in docs]}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'rguroo_version_now': manifest.get('current', {}).get(TOOL),
            'ot_panels_no_route': sorted(ot_noroute), 'qb_files_no_route': sorted(qb_noroute),
            'ot_panels_typed_inference': ot_typed_with_menu,
            'functions_not_in_catalog': {k: dict(v.most_common()) for k, v in unknown.items()},
            'about': 'Written by hawkes-tool-rguroo/scripts/build_rguroo_routes.py; do not hand-edit. '
                     'Hand-kept facts go in references/rguroo_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'rguroo_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'rguroo_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    st = collections.Counter(r['status'] for r in rows)
    L = ['# Rguroo routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). walked %d, built, not walked %d, FF only %d, gap %d, not in Rguroo %d. '
         'OT Rguroo panels walked: %d of %d. QB books scanned: %s (%d files with a Rguroo card).' % (
             len(rows), st['walked'], st['built, not walked'], st['FF only'], st['gap'], st['not in Rguroo'],
             sum(1 for e in ot_version if ot_walk.get(e) == 'walked'), len(ot_version), a.qb_books, qb_files), '',
         'Panels and QB files with no catalog route: OT %s; QB %s.' % (
             ', '.join(sorted(ot_noroute)) or 'none', ', '.join(sorted(qb_noroute)) or 'none'), '',
         '## Operations', '', '| Operation | BEG4 ch | Routes | OT (walked) | QB | Status |', '|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built, not walked': 2, 'walked': 3, 'not in Rguroo': 4}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d (%d) | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            ', '.join(r['routes']).replace('|', '/') or '-', len(r['ot_examples']), len(r['ot_walked']),
            len(r['qb_files']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['tool_docs_keys'] and v['kind'] != 'template']
    L += ['', '## Routes with no quoted Rguroo source (%d)' % len(nosrc), '',
          'Helpers are listed too; only non-helper routes make an operation a gap. `wanted` = the tool_docs key '
          'the catalog expects.', '']
    L += ['- %s%s (wanted %s; OT %d, QB %d, FF %d)' % (
        k, ' (helper)' if where[k]['generic'] else '', ', '.join(where[k]['wanted_keys']) or '-',
        len(where[k]['ot']), len(where[k]['qb']), len(where[k]['ff'])) for k in nosrc]
    L += ['', '## Names not in the catalog', '']
    for surf in ('ff', 'ot', 'qb'):
        L.append('- %s: %s' % (surf.upper(), ', '.join('%s (%d)' % kv for kv in unknown[surf].most_common()) or 'none'))
    L += ['', '## Where used', '', '| Route | Kind | OT | QB | FF | Source |', '|---|---|---|---|---|---|']
    for k, v in where.items():
        L.append('| %s | %s | %d | %d | %d | %s |' % (k, v['kind'], len(v['ot']), len(v['qb']), len(v['ff']),
                                                     ', '.join(v['tool_docs_keys']) or ('ours' if v['kind'] == 'template' else '**no**')))
    open(os.path.join(REF, 'RGUROO_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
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
    template_drift.run('rguroo', books)
