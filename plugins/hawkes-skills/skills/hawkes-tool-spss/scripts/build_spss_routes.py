"""Build the SPSS route list and where-used index for the hawkes-tool-spss skill.

Reads (never writes) the three surfaces that teach SPSS:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.sp, SOURCES)
  * OT panels        beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/chNN/*.html (otpan-sp)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the "SPSS &middot;" card)
plus OT _build/tool_docs.py (quoted IBM SPSS Statistics pages and capture records) and tool_manifest.json.

SPSS Statistics is a desktop program driven by menus, so most routes are DIALOGS reached by a menu
path: Analyze > Compare Means and Proportions > One-Sample T Test, Graphs > Bar > Simple, Data > Weight
Cases. Steps write the path as "Analyze › then Compare Means and Proportions › then One-Sample T Test"
(or with ">" / "then" / commas); the builder normalises every form to one chain before matching.
The other kind of route is a FUNCTION typed in Transform > Compute Variable's Numeric Expression
(CDF.NORMAL, IDF.T, PDF.BINOM, SIG.CHISQ, RV.UNIFORM, LNGAMMA ...), read only from code (<kbd>, <code>,
<pre>, mono, the QB aria-hidden twin), and a SYNTAX command typed in a Syntax window (EXAMINE, T-TEST).

Each catalog route names the tool_docs.py keys whose quote supports it. A route is sourced when at
least one of those keys exists.

Writes references/spss_routes.json, spss_where_used.json, SPSS_ROUTES.md. Safe to rerun.
  python build_spss_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, datetime, hashlib, html, importlib.util, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
TOOL, PANEL, QBHEAD, DOCPFX = 'sp', 'otpan-sp', '>SPSS &middot;', 'spss'

# route: (kind, [tool_docs keys], regex on the normalised step text)
DS, CM, NP = 'Descriptive Statistics›', r'Compare Means(?: and Proportions)?›', r'(?:Nonparametric Tests›)?Legacy Dialogs›'
DIALOGS = [
    # Analyze
    ('Analyze > Descriptive Statistics > Frequencies', 'analyze', ['spss_frequencies_mode'], DS + 'Frequencies'),
    ('Analyze > Descriptive Statistics > Descriptives', 'analyze', ['spss_descriptives_sd'], DS + 'Descriptives'),
    ('Analyze > Descriptive Statistics > Explore', 'analyze',
     ['spss_explore_stemleaf', 'spss_stemleaf_nocontrol', 'spss_explore_percentile_rows'], DS + 'Explore'),
    ('Analyze > Descriptive Statistics > Percentiles', 'analyze', ['spss_percentiles'], DS + 'Percentiles'),
    ('Analyze > Descriptive Statistics > Crosstabs', 'analyze', ['spss_crosstabs_statistics'], r'Crosstabs'),
    ('Analyze > Descriptive Statistics > Q-Q Plots', 'analyze', ['spss_qq_plots'], DS + 'Q-Q Plots'),
    ('Analyze > Descriptive Statistics > Population Descriptives', 'analyze', ['spss_population_descriptives'],
     r'Population Descriptives'),
    ('Analyze > Compare Means and Proportions > One-Sample T Test', 'analyze', ['spss_one_sample_t'], r'(?<!Power Analysis›Means›)One-Sample T Test'),
    # OT walk 8.1 T10 (SP-2): SPSS's own sample-size-for-precision procedure (t-based)
    ('Analyze > Power Analysis > Means > One-Sample T Test > Precision', 'analyze', ['spss_power_precision'], r'Power Analysis›Means›One-Sample T Test'),
    # OT walk 8.4 T10 (SP-1): the proportion sample size from Precision with the Wald interval (8.4.5, 8.4.6a)
    ('Analyze > Power Analysis > Proportions > One-Sample Binomial Test > Precision', 'analyze',
     ['spss_power_onesample_binomial', 'spss_power_prop_precision'], r'Power Analysis›Proportions›One-Sample Binomial Test'),
    ('Analyze > Compare Means and Proportions > Independent-Samples T Test', 'analyze', ['spss_independent_samples_t'],
     r'(?<!Summary )Independent-Samples T Test'),
    ('Analyze > Compare Means and Proportions > Summary Independent-Samples T Test', 'analyze',
     ['spss_summary_t_test_ext', 'spss_summary_t_hartley'], r'Summary Independent-Samples T Test'),
    ('Analyze > Compare Means and Proportions > Paired-Samples T Test', 'analyze',
     ['spss_paired_samples_t', 'spss_paired_samples_ci_level', 'spss_t_test_pairs'], r'Paired-Samples T Test'),
    ('Analyze > Compare Means and Proportions > One-Sample Proportions', 'analyze',
     ['spss_one_sample_proportions_ci', 'spss_one_sample_proportions_tests'], r'One-Sample Proportions'),
    ('Analyze > Compare Means and Proportions > Independent-Samples Proportions', 'analyze',
     ['spss_independent_proportions'], r'Independent-Samples Proportions'),
    ('Analyze > Compare Means and Proportions > One-Way ANOVA', 'analyze', ['spss_oneway_anova', 'spss_oneway_matrix_input'],
     r'One-Way ANOVA'),
    ('Analyze > General Linear Model > Univariate', 'analyze', ['spss_glm_univariate'], r'General Linear Model›Univariate'),
    ('Analyze > Regression > Linear', 'analyze', ['spss_linear_regression'], r'Regression›Linear'),
    ('Analyze > Correlate > Bivariate', 'analyze', ['spss_bivariate'], r'Correlate›Bivariate'),
    ('Analyze > Nonparametric Tests > Legacy Dialogs > Chi-square', 'analyze', ['spss_chisquare_legacy'], NP + 'Chi-square'),
    ('Analyze > Nonparametric Tests > Legacy Dialogs > 2 Independent Samples', 'analyze', ['spss_two_independent_np'],
     NP + '2 Independent Samples'),
    ('Analyze > Nonparametric Tests > Legacy Dialogs > K Independent Samples', 'analyze', ['spss_k_independent_np'],
     NP + 'K Independent Samples'),
    ('Analyze > Nonparametric Tests > Legacy Dialogs > 2 Related Samples', 'analyze', ['spss_two_related_np'],
     NP + '2 Related Samples'),
    ('Analyze > Nonparametric Tests > Legacy Dialogs > Runs', 'analyze', ['spss_runs'], NP + 'Runs\\b'),
    ('Analyze > Quality Control > Pareto Charts', 'analyze', ['spss_pareto'], r'Pareto Charts'),
    ('Analyze > Forecasting > Create Traditional Models', 'analyze', ['spss_forecasting_traditional'],
     r'Create Traditional Models'),
    ('Analyze > Forecasting > Sequence Charts', 'analyze', ['spss_sequence_charts'], r'Sequence Charts'),
    # Graphs
    ('Graphs > Chart Builder', 'graph', ['spss_chartbuilder_percent'], r'Chart Builder'),
    ('Graphs > Chart Builder > Boxplot', 'graph', ['spss_boxplot_raw'], r'Chart Builder[^.]{0,120}?Box ?plot|Gallery[^.]{0,60}Box ?plot'),
    ('Graphs > Bar > Simple', 'graph', ['spss_bar_simple'], r'Bar›Simple|Graphs›Bar\s*,\s*(?:keep|choose)\s+Simple'),
    ('Graphs > Bar > Clustered', 'graph', ['spss_bar_clustered'], r'Bar›Clustered|Graphs›Bar\s*,\s*(?:keep|choose)\s+Clustered'),
    ('Graphs > Bar > Stacked', 'graph', ['spss_bar_stacked'], r'Bar›Stacked|Graphs›Bar\s*,\s*(?:keep|choose)\s+Stacked'),
    ('Graphs > Pie', 'graph', ['spss_pie_groups'], r'Graphs›Pie'),
    ('Graphs > Histogram', 'graph', ['spss_histogram'], r'Graphs›Histogram'),
    ('Graphs > Line > Simple', 'graph', ['spss_line_simple'], r'Line›Simple|Graphs›Line\s*,\s*(?:keep|choose)\s+Simple'),
    ('Graphs > Scatter/Dot', 'graph', ['spss_dot_plot'], r'Scatter/Dot'),
    # Transform
    ('Transform > Compute Variable', 'transform', ['spss_compute'], r'Compute Variable'),
    ('Transform > Visual Binning', 'transform', ['spss_visual_binning'], r'Visual Binning'),
    ('Transform > Random Number Generators', 'transform', ['spss_set_seed'], r'Random Number Generators'),
    ('Transform > Create Time Series', 'transform', ['spss_create_time_series'], r'Create Time Series'),
    ('Transform > Create Dummy Variables', 'transform', ['spss_dummy_variables'], r'Create Dummy Variables'),
    # Data
    ('Data > Weight Cases', 'data', ['spss_weight_cases'], r'Weight Cases'),
    ('Data > Select Cases > Random sample', 'data', ['spss_select_random'], r'Random sample(?: of cases)?'),
    ('Data > Select Cases', 'data', ['spss_select_cases'], r'Select Cases(?![^.]{0,40}Random sample)'),
    ('Data > Sort Cases', 'data', ['spss_sort_cases'], r'Sort Cases'),
    ('Data > Split File', 'data', ['spss_split_file'], r'Split File'),
    ('Data > Aggregate', 'data', ['spss_aggregate'], r'Data›Aggregate'),
    ('Data > Define Date and Time', 'data', ['spss_define_dates'], r'Define Date(?:s| and Time)'),
    # File, Edit, output
    ('File > New > Data', 'file', [], r'New›Data\b'),
    ('File > New > Syntax', 'file', [], r'New›Syntax'),
    ('Edit > Paste with Variable Names', 'file', [], r'Paste with Variable Names'),
    ('Pivot table > Cell Format decimals', 'output', ['spss_cell_properties', 'spss_format_value'],
     r'Cell (?:Format|Properties)'),
    ('Extensions > Extension Hub', 'file', ['spss_extension_hub_search'], r'Extension Hub'),
]
DISTS = []  # SPSS has no calculator dialog: distributions are typed functions (FUNC_KEYS)
# Compute Variable functions: name or family prefix -> tool_docs keys
FUNC_KEYS = {
    'CDF.': ['spss_cdf_functions', 'spss_cdf_normal'], 'IDF.': ['spss_idf_functions', 'spss_idf_normal', 'spss_idf_t', 'spss_idf_f'],
    'SIG.': ['spss_sig_functions', 'spss_sig_chisq'], 'PDF.': ['spss_pdf_functions'], 'RV.': ['spss_rv_functions'],
    'SQRT': ['spss_arithmetic_functions'], 'EXP': ['spss_arithmetic_functions'], 'LNGAMMA': ['spss_arithmetic_functions'],
    'RND': ['spss_arithmetic_functions'], 'TRUNC': ['spss_trunc', 'spss_arithmetic_functions'],
    'ABS': ['spss_arithmetic_functions'], 'LN': ['spss_arithmetic_functions'], 'MOD': ['spss_arithmetic_functions'],
    'MEAN': ['spss_statistical_functions'], 'SD': ['spss_statistical_functions'], 'SUM': ['spss_statistical_functions'],
    'MIN': ['spss_statistical_functions'], 'MAX': ['spss_statistical_functions'], 'LAG': ['spss_lag'],
}
# Syntax commands typed in a Syntax window
SYNTAX_KEYS = {'EXAMINE': ['spss_stemleaf_nocontrol'], 'T-TEST': ['spss_t_test_pairs'],
               'INPUT PROGRAM': ['spss_sig_chisq'], 'LOOP': ['spss_sig_chisq'], 'SELECT IF': ['spss_sig_chisq'],
               'DESCRIPTIVES': ['spss_sig_chisq'], 'COMPUTE': ['spss_compute'], 'DATA LIST': ['spss_syntax_data_list'],
               'MATRIX DATA': ['spss_oneway_matrix_input'], 'ONEWAY': ['spss_oneway_matrix_input']}
SYNTAX_RX = re.compile(r'(?<![\w.-])(' + '|'.join(re.escape(k) for k in sorted(SYNTAX_KEYS, key=len, reverse=True)) + r')\b')
CATALOG = {r: (k, keys) for r, k, keys, _ in DIALOGS}
TYPED = {}
GENERIC = {'Transform > Compute Variable', 'File > New > Data', 'File > New > Syntax', 'Edit > Paste with Variable Names',
           'Data > Weight Cases', 'Pivot table > Cell Format decimals', 'Function: SQRT', 'Function: RND', 'Function: ABS',
           'Function: TRUNC', 'Syntax: COMPUTE', 'Extensions > Extension Hub'}
TYPED_INFERENCE = set()
ABSENT = {}
VARIABLES = {'P', 'p', 'n', 'x', 'k', 'r', 'N', 'X', 'Y', 'y', 'a', 'b', 's', 'd', 'df', 'z', 't', 'F'}


def func_keys(name):
    if name in FUNC_KEYS:
        return FUNC_KEYS[name]
    pre = name.split('.')[0] + '.' if '.' in name else None
    return FUNC_KEYS.get(pre)


def _register(route, kind, keys):
    if route not in CATALOG:
        CATALOG[route] = (kind, keys)


CODE_RX = re.compile(r'<(kbd|code|pre)\b[^>]*>(.*?)</\1>', re.S | re.I)
MONO_RX = re.compile(r'<span class="mono">(.*?)</span>', re.S)
TWIN_RX = re.compile(r'<span aria-hidden="true">(.*?)</span>', re.S)
FN_RX = re.compile(r'(?<![\w.])([A-Za-z][\w.]*)\s*\(')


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
    t = re.sub(r'\s+', ' ', html.unescape(t)).replace('…', '').replace('...', ' ')
    t = re.sub(r'\s*(?:›|\u203a|—>|–>|->)\s*(?:then\s+)?', '›', t)
    t = re.sub(r'\s+>\s+(?:then\s+)?(?=[A-Z0-9(])', '›', t)
    t = re.sub(r'\b(Analyze|Graphs|Transform|Data|File|Edit|Regression|Correlate|Statistics|Proportions|Dialogs|Tests|Bar|Line|New|Forecasting|Control|Model)'
               r'\s*,?\s+then\s+(?=[A-Z0-9])', r'\1›', t)
    t = re.sub(r'\s*-\s*›', '›', t)   # old www2 cards: "Descriptive Statistics - ›then Explore"
    t = re.sub(r'›\s+', '›', t)
    return t


def routes_in(s, unknown=None, twins=False):
    out = set()
    text = plain(s)
    for route, _, _, rx in DIALOGS:
        if re.search(rx, text):
            out.add(route)
    code = code_of(s, twins)
    for name in FN_RX.findall(code):
        up = name.upper()
        keys = func_keys(up)
        if keys:
            r = 'Function: ' + up
            _register(r, 'function', keys)
            out.add(r)
        elif name not in VARIABLES and unknown is not None:
            unknown[name] += 1
    for cmd in SYNTAX_RX.findall(code):
        r = 'Syntax: ' + cmd
        _register(r, 'syntax', SYNTAX_KEYS[cmd])
        out.add(r)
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
    sp_steps = STEPS.get(TOOL, {})
    sp_src = {k[3:]: v for k, v in SOURCES.items() if k.startswith(TOOL + '|')}

    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    docs = {k: v for k, v in td.DOCS.items() if k.startswith(DOCPFX)}

    def src_of(r):
        if r.startswith('Template '):
            return [], []
        keys = [k for k in CATALOG[r][1] if k in docs]
        return keys, sorted({docs[k].get('url') or ('record: ' + k) for k in keys})

    used = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set()})
    for card, v in sp_steps.items():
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
        hits = [c for c in sp_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:
            stem = n.split(' ')[0]
            hits = [c for c in sp_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
        return hits

    owned = {c: op['n'] for op in DATA for c in sp_steps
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
        card_srcs = sorted({l.get('u') or l.get('l') for c in cards for l in sp_src.get(c, [])})
        if not cards and op['n'] in ABSENT:
            status, why = 'not in SPSS', 'SPSS has no route for it (source: %s)' % ABSENT[op['n']]
        elif not cards:
            status, why = 'gap', 'no SPSS card in the Function Finder'
        elif not routes:
            status, why = ('FF only', 'no catalog route in the card (sourced)') if card_srcs else (
                'gap', 'no catalog route in the card and no source')
        elif unsourced:
            status, why = 'gap', 'no quoted SPSS source for ' + ', '.join(unsourced)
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
                    'ibm_help': urls, 'tool_docs_keys': keys,
                    'wanted_keys': [] if k.startswith('Template ') else [x for x in CATALOG[k][1] if x not in docs]}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'spss_version_now': manifest.get('current', {}).get(TOOL),
            'ot_panels_no_route': sorted(ot_noroute), 'qb_files_no_route': sorted(qb_noroute),
            'ot_panels_typed_inference': ot_typed_with_menu,
            'functions_not_in_catalog': {k: dict(v.most_common()) for k, v in unknown.items()},
            'about': 'Written by hawkes-tool-spss/scripts/build_spss_routes.py; do not hand-edit. '
                     'Hand-kept facts go in references/spss_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'spss_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'spss_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    st = collections.Counter(r['status'] for r in rows)
    L = ['# SPSS routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). walked %d, built, not walked %d, FF only %d, gap %d, not in SPSS %d. '
         'OT SPSS panels walked: %d of %d. QB books scanned: %s (%d files with a SPSS card).' % (
             len(rows), st['walked'], st['built, not walked'], st['FF only'], st['gap'], st['not in SPSS'],
             sum(1 for e in ot_version if ot_walk.get(e) == 'walked'), len(ot_version), a.qb_books, qb_files), '',
         'Panels and QB files with no catalog route: OT %s; QB %s.' % (
             ', '.join(sorted(ot_noroute)) or 'none', ', '.join(sorted(qb_noroute)) or 'none'), '',
         '## Operations', '', '| Operation | BEG4 ch | Routes | OT (walked) | QB | Status |', '|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built, not walked': 2, 'walked': 3, 'not in SPSS': 4}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d (%d) | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            ', '.join(r['routes']).replace('|', '/') or '-', len(r['ot_examples']), len(r['ot_walked']),
            len(r['qb_files']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['tool_docs_keys'] and v['kind'] != 'template']
    L += ['', '## Routes with no quoted SPSS source (%d)' % len(nosrc), '',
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
    open(os.path.join(REF, 'SPSS_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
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
    template_drift.run('spss', books)
