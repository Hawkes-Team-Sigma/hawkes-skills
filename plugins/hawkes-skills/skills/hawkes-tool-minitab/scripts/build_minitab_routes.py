"""Build the Minitab route list and where-used index for the hawkes-tool-minitab skill.

Reads (never writes) the three surfaces that teach Minitab:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.mt, SOURCES)
  * OT panels        beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/chNN/*.html (otpan-mt)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the "Minitab &middot;" card)
plus the OT evidence files in Other_Technologies/_build: tool_docs.py (quoted Minitab Support
sources and capture evidence) and tool_manifest.json (Minitab version behind each OT panel).

A Minitab route is a dialog reached by a menu path (Stat > Basic Statistics > 2-Sample t), a
Calculator function (FACTORIAL), or a macro (TwoZTest.mac). The catalog below lists them with the
Minitab Support page slug that sources each; detection is on the step text with the spoken twins
(sr-only spans) removed.

FF cards with a 'web' and a 'desktop' version: the web steps are the route (Minitab Web App is the
product students use); desktop steps are legacy (old www2 pages) and are listed apart, never used
for the status.

Writes:
  references/minitab_routes.json      one row per FF operation, status walked / built, not walked /
                                      FF only / gap / not in Minitab (sourced absence, ABSENT)
  references/minitab_where_used.json  route -> every OT panel, QB file, FF card
  references/MINITAB_ROUTES.md        the same, readable

Safe to rerun. Usage:
  python build_minitab_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, datetime, hashlib, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))

# ---------------------------------------------------------------------------------------------
# Route catalog: route name -> (menu path elements, Minitab Support slugs that source it).
# The path elements are matched in order with any separator between them (>, ›, comma, "then",
# "and", "choose"). The last element alone is enough when it is distinctive (see LEAF_OK).
# Slugs are substrings of support.minitab.com URLs; a route is sourced when a tool_docs.py entry
# or an FF "mt|" source URL contains one of them, or a tool_docs capture entry names it (CAPTURE).
# ---------------------------------------------------------------------------------------------
CATALOG = {
    # Calc
    'Calc > Calculator': (['Calc', 'Calculator'], ['/calculator/']),
    'Calc > Probability Distributions > Cumulative Distribution Function':
        (['Probability Distributions', 'Cumulative Distribution Function'], ['using-the-cumulative-distribution-function-cdf']),
    'Calc > Probability Distributions > Inverse Cumulative Distribution Function':
        (['Probability Distributions', 'Inverse Cumulative Distribution Function'], ['using-the-inverse-cumulative-distribution-function-icdf']),
    'Calc > Probability Distributions > Probability Density Function':
        (['Probability Distributions', 'Probability Density Function'], ['probability-density-function']),
    'Calc > Probability Distributions > <distribution> (desktop form)':
        (['Probability Distributions', '(?:Normal|Binomial|Poisson|Hypergeometric|Chi-Square|t|F)\\b'],
         ['using-the-cumulative-distribution-function-cdf']),
    # OT walk 5.4 T7 (Hala 'Yes, all as recommended' 2026-12-14): the distribution chosen in the web PDF /
    # CDF dialog, so minitab_impact.py "Hypergeometric" finds the panels, cards and QB files that use it
    # (added in routes_in when a PDF/CDF route and the distribution name are both there).
    'Calc > Probability Distributions > Hypergeometric':
        (['Probability Distributions', 'Hypergeometric'], ['/distributions/hypergeometric-distribution/']),
    'Calc > Random Data': (['Calc', 'Random Data'], ['random-data-and-set-base', 'integer-distribution']),
    'Calc > Standardize': (['Calc', 'Standardize'], ['/standardize/']),
    'Calc > Make Patterned Data > Simple Set of Numbers':
        (['Make Patterned Data', 'Simple Set'], ['create-a-simple-set-of-numbers']),
    'Calc > Make Patterned Data > Arbitrary Set of Numbers':
        (['Make Patterned Data', 'Arbitrary Set'], ['create-an-arbitrary-set-of-numbers']),
    'Calc > Sample From Columns': (['Calc', 'Sample From Columns'], ['sample-data-from-columns']),
    # Data
    'Data > Recode > To Text': (['Recode', 'To Text'], ['recode-to-text-values', 'example-of-recoding-ranges-of-numbers']),
    # Stat > Basic Statistics
    'Stat > Basic Statistics > Display Descriptive Statistics':
        (['Basic Statistics', 'Display Descriptive Statistics'], ['display-descriptive-statistics']),
    'Stat > Basic Statistics > 1-Sample Z': (['Basic Statistics', '1-Sample Z'], ['/1-sample-z/']),
    'Stat > Basic Statistics > 1-Sample t': (['Basic Statistics', '1-Sample t\\b'], ['/1-sample-t/']),
    'Stat > Basic Statistics > 2-Sample t': (['Basic Statistics', '2-Sample t\\b'], ['/2-sample-t/']),
    'Stat > Basic Statistics > Paired t': (['Basic Statistics', 'Paired t\\b'], ['/paired-t/']),
    'Stat > Basic Statistics > 1 Proportion': (['Basic Statistics', '1 Proportion'], ['/1-proportion/']),
    'Stat > Basic Statistics > 2 Proportions': (['Basic Statistics', '2 Proportions'], ['/2-proportions/']),
    'Stat > Basic Statistics > 1 Variance': (['Basic Statistics', '1 Variance'], ['/1-variance/']),
    'Stat > Basic Statistics > 2 Variances': (['Basic Statistics', '2 Variances'], ['/2-variances/']),
    'Stat > Basic Statistics > Correlation': (['Basic Statistics', 'Correlation'], ['/correlation/']),
    'Stat > Basic Statistics > Normality Test': (['Basic Statistics', 'Normality Test'], ['/normality-test/']),
    # Stat > Tables
    'Stat > Tables > Tally Individual Variables': (['Tables', 'Tally Individual Variables'], ['tally-individual-variables']),
    'Stat > Tables > Descriptive Statistics': (['Tables', 'Descriptive Statistics'], ['/tables/how-to/descriptive-statistics/']),
    'Stat > Tables > Chi-Square Goodness-of-Fit Test (One Variable)':
        (['Tables', 'Chi-Square Goodness-of-Fit'], ['chi-square-goodness-of-fit-test']),
    'Stat > Tables > Chi-Square Test for Association':
        (['Tables', 'Chi-Square Test(?: for Association)?'], ['chi-square-test-for-association']),
    # Stat > ANOVA, Regression, Nonparametrics, Time Series, Power, Quality
    'Stat > ANOVA > One-Way': (['ANOVA', 'One-Way'], ['/one-way-anova/']),
    'Stat > ANOVA > General Linear Model': (['ANOVA', 'General Linear Model'], ['general-linear-model']),
    'Stat > ANOVA > Two-Way': (['ANOVA', 'Two-Way'], ['/two-way-anova/']),
    'Stat > Regression > Fitted Line Plot': (['Regression', 'Fitted Line Plot'], ['fitted-line-plot']),
    'Stat > Regression > Fit Regression Model': (['Regression', 'Fit Regression Model'], ['fit-regression-model']),
    'Stat > Regression > Predict': (['Regression', 'Predict\\b'], ['/predict/']),
    'Stat > Nonparametrics > 1-Sample Sign': (['Nonparametrics', '1-Sample Sign'], ['1-sample-sign']),
    'Stat > Nonparametrics > 1-Sample Wilcoxon': (['Nonparametrics', '1-Sample Wilcoxon'], ['1-sample-wilcoxon']),
    'Stat > Nonparametrics > Mann-Whitney': (['Nonparametrics', 'Mann-Whitney'], ['mann-whitney']),
    'Stat > Nonparametrics > Kruskal-Wallis': (['Nonparametrics', 'Kruskal-Wallis'], ['kruskal-wallis']),
    'Stat > Nonparametrics > Runs Test': (['Nonparametrics', 'Runs Test'], ['runs-test']),
    'Stat > Time Series > Single Exp Smoothing': (['Time Series', 'Single Exp'], ['single-exponential-smoothing']),
    'Stat > Time Series > Moving Average': (['Time Series', 'Moving Average'], ['/moving-average/']),
    'Stat > Power and Sample Size > Sample Size for Estimation':
        (['Sample Size', 'Sample Size(?: for Estimation)?'], ['sample-size-for-estimation']),
    'Stat > Quality Tools > Pareto Chart': (['Quality Tools', 'Pareto Chart'], ['pareto-chart']),
    # Graph
    'Graph > Histogram': (['Graph', 'Histogram'], ['/graphs/histogram/', 'graph-framework-and-scale/frequency', 'y-scale-type']),
    'Graph > Boxplot': (['Graph', 'Boxplot'], ['/graphs/boxplot/']),
    'Graph > Bar Chart': (['Graph', 'Bar Chart'], ['/graphs/bar-chart/']),
    'Graph > Pie Chart': (['Graph', 'Pie Chart'], ['/graphs/pie-chart/']),
    'Graph > Stem-and-Leaf': (['Graph', 'Stem-and-Leaf'], ['stem-and-leaf-plot']),
    'Graph > Time Series Plot': (['Graph', 'Time Series Plot'], ['/time-series-plot/']),
    'Graph > Dotplot': (['Graph', 'Dotplot'], ['/graphs/dotplot/']),
    'Graph > Scatterplot': (['Graph', 'Scatterplot'], ['/graphs/scatterplot/']),
    'Graph > Graph Builder': (['Graph', 'Graph Builder'], ['graph-builder']),
    'Graph > Probability Plot': (['Graph', 'Probability Plot'], ['/graphs/probability-plot/']),
    'Graph > Probability Distribution Plot':
        (['Graph', 'Probability Distribution Plot'], ['probability-distribution-plot']),
    # Macros
    'Macro: TwoZTest.mac': (['TwoZTest'], ['educational-macros/twoztest', 'run-script-in-web-app']),
    # Worksheet display: the column-header menu (OT walk 5.1 T2, 2026-12-13). No Minitab help page
    # was found; the evidence is the walk's live capture (tool_docs minitab_format_column, CAPTURE).
    # Mouse only: Shift+F10 on a cell shows Format Column greyed (minitab_quirks.md).
    'Format Column': (['Format Column'], ['#no-help-page']),
}
# Graph Builder sub-graphs (the strip pick) as their own route: Pareto/Bar through Graph Builder
GRAPH_BUILDER_PICKS = ['Bar Chart', 'Pareto Chart', 'Histogram', 'Boxplot', 'Scatterplot', 'Pie Chart',
                       'Individual Value Plot', 'Dotplot']   # OT walk 3.1 T7

# Calculator functions (typed in the Expression box). Name -> Minitab Support slug.
CALC_FUNCS = {'FACTORIAL': 'factorial-function', 'COMBINATIONS': 'combinations-function',
              'PERMUTATIONS': 'permutations-function', 'CEILING': 'ceiling-function', 'CEIL': 'ceiling-function',
              'SQRT': 'square-root', 'SUM': 'sum-function', 'MEAN': 'mean-function', 'STDEV': 'standard-deviation',
              'PERCENTILE': 'percentile', 'ROUND': 'round-function', 'ABSOLUTE': 'absolute-value',
              'COUNT': 'n-missing-n-nonmissing', 'N': 'n-missing-n-nonmissing', 'SSQ': 'sum-of-squares', 'MEDIAN': 'median-function',
              'MAX': 'maximum', 'MIN': 'minimum', 'RANK': 'rank-function'}
# Helper routes many operations share; they never decide an operation's status.
GENERIC = {'Calc > Calculator', 'Calc > Make Patterned Data > Arbitrary Set of Numbers',
           'Calc > Make Patterned Data > Simple Set of Numbers', 'Calc: SQRT', 'Calc: SUM', 'Calc: ROUND',
           'Calc: COUNT', 'Calc: N', 'Calc: ABSOLUTE'}
# OT examples that teach an operation through shared helper routes only (Calculator, SUM, SQRT), so
# no key route can link them: named here so they count for it (OT walk 5.1 T5, 2026-12-13).
OT_LINK = {'Discrete Random Variable': ['5.1.3', '5.1.4']}
# Operations Minitab has no route for, with the tool_docs key that sources the absence. They get
# status 'not in Minitab' (no card is right), never 'gap'.
ABSENT = {'Choropleth Map (County)': 'minitab_graphs_list'}
# tool_docs entries with no URL whose evidence is our own capture driver: route -> key
CAPTURE = {'Format Column': 'minitab_format_column',
           'Calc > Probability Distributions > Cumulative Distribution Function': 'minitab_web_normal_dialog',
           'Calc > Probability Distributions > Inverse Cumulative Distribution Function': 'minitab_web_normal_dialog'}

SEP = r'(?:\s|›|&rsaquo;|>|,|\bthen\b|\band\b|\bchoose\b|\bselect\b|\bclick\b)*'


def _rx(elems):
    return re.compile(r'\b' + SEP.join('(?:%s)' % e for e in elems), re.I)


ROUTE_RX = {k: _rx(v[0]) for k, v in CATALOG.items()}


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def plain(s):
    s = re.sub(r'<span class=\\?"sr-only\\?">.*?</span>', ' ', s)  # skip spoken twins
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s.replace('\\"', '"').replace('\\n', ' '))
    return re.sub(r'\s+', ' ', s)


def routes_in(text):
    out = set()
    for k, rx in ROUTE_RX.items():
        if rx.search(text):
            out.add(k)
    # the web Inverse dialog also matches the Cumulative one; the desktop form matches only when no
    # web dialog name is there
    if 'Calc > Probability Distributions > Inverse Cumulative Distribution Function' in out and not re.search(
            r'(?<!Inverse )Cumulative Distribution Function', text):
        out.discard('Calc > Probability Distributions > Cumulative Distribution Function')
    if out & {'Calc > Probability Distributions > Cumulative Distribution Function',
              'Calc > Probability Distributions > Inverse Cumulative Distribution Function',
              'Calc > Probability Distributions > Probability Density Function'}:
        out.discard('Calc > Probability Distributions > <distribution> (desktop form)')
    if out & {'Calc > Probability Distributions > Cumulative Distribution Function',
              'Calc > Probability Distributions > Probability Density Function'} and re.search(r'\bHypergeometric\b', text):
        out.add('Calc > Probability Distributions > Hypergeometric')   # OT walk 5.4 T7
    if 'Graph > Graph Builder' in out:
        for g in GRAPH_BUILDER_PICKS:
            if re.search(r'Graph Builder.{0,80}?\b' + re.escape(g), text):
                out.add('Graph > Graph Builder: ' + g)
    if 'Calc > Calculator' in out or re.search(r'\bExpression\b', text):
        for f in CALC_FUNCS:
            if re.search(r'(?<![A-Za-z])' + f + r'\s*\(', text):
                out.add('Calc: ' + f)
    if re.search(r'\bLet\s+[ck]\d', text, re.I):
        out.add('Command line: Let')
    return out


def with_expressions(s):
    """Put each @Expression[n] of a QB writer file back as its value ('1 Variance', not
    '@Expression[52] Variance'); values that are formulas stay as the placeholder."""
    try:
        ex = {e.get('index'): str(e.get('value', '')) for e in json.loads(s).get('expressions', [])}
    except (ValueError, AttributeError):
        return s

    def sub(m):
        v = ex.get(int(m.group(1)))
        t = re.fullmatch(r'\\text\{([^{}\\]*)\}', v or '')
        if t:  # \text{1-Sample t}
            return t.group(1)
        return v if v is not None and '\\' not in v and len(v) < 40 else m.group(0)
    return re.sub(r'@Expression\[(\d+)\]', sub, s)


def js_obj(t, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t, m.end())[0]


def chapter_of(name):
    """BEG4 chapter of an OT example (11.2.1) or a QB writer file (BEG_4e_8_3_RD1)."""
    m = re.match(r'(?:BEG_4e_)?(\d+)[._]', name)
    return int(m.group(1)) if m else None


def steps_text(steps):
    return ' '.join(plain(s.get('t', '')) if isinstance(s, dict) else plain(str(s)) for s in steps)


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
    mt_steps = STEPS.get('mt', {})
    mt_src = {k[3:]: v for k, v in SOURCES.items() if k.startswith('mt|')}

    # ---------- quoted sources in OT tool_docs.py ----------
    import importlib.util
    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td_mod)
    docs = {k: v for k, v in td_mod.DOCS.items() if k.startswith('minitab_')}
    ff_urls = {l['u'] for links in mt_src.values() for l in links if l.get('u')}

    def src_of(route):
        """(tool_docs keys, URLs) that source a route."""
        if route.startswith('Calc: '):
            slugs = [CALC_FUNCS.get(route[6:], '#none')]
        elif route.startswith('Graph > Graph Builder: '):
            slugs = CATALOG['Graph > Graph Builder'][1]
        elif route == 'Command line: Let':
            slugs = ['/let/', 'session-commands']
        else:
            slugs = CATALOG[route][1]
        keys = sorted(k for k, v in docs.items() if v.get('url') and any(s in v['url'] for s in slugs))
        if route in CAPTURE and CAPTURE[route] in docs:
            keys.append(CAPTURE[route])
        urls = sorted({docs[k]['url'] for k in keys if docs[k].get('url')} |
                      {u for u in ff_urls if any(s in u for s in slugs)})
        return keys, urls

    # ---------- where used ----------
    used = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set(), 'ff_desktop': set()})
    for card, v in mt_steps.items():
        if isinstance(v, dict):
            web = v.get('web') or []
            desk = v.get('desktop') or []
        else:
            web, desk = v, []
        for r in routes_in(steps_text(web)):
            used[r]['ff'].add(card)
        for r in routes_in(steps_text(desk)):
            used[r]['ff_desktop'].add(card)

    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))
    ot_version = {}
    walks_p = os.path.join(G, 'beg-evaluation', 'tools', 'widget_walks.json')
    recorded = {}
    if os.path.exists(walks_p):
        for w in json.load(open(walks_p, encoding='utf-8')).get('walks', []):
            rec = w.get('recorded') or {}
            for f, h in (rec.get('hashes') or {}).items():
                if 'Other_Technologies' in f and (f not in recorded or rec.get('at', '') >= recorded[f][2]):
                    recorded[f] = (w.get('id'), h, rec.get('at', ''))
    ot_walk = {}
    ot_noroute = []
    for d, _, fs in os.walk(OT):
        if any(seg.startswith('_') for seg in os.path.relpath(d, OT).split(os.sep)):
            continue  # _build and _superseded_* copies
        for f in fs:
            if not (f.startswith('Example_') and f.endswith('.html')):
                continue
            s = read(os.path.join(d, f))
            i = s.find('id="otpan-mt"')
            if i < 0:
                continue
            j = s.find('id="otpan-', i + 10)
            txt = plain(s[i:j if j > 0 else len(s)])
            m = re.match(r'Example_([0-9][0-9A-Za-z.]*?)_other', f)
            ex = m.group(1) if m else f[8:-5]
            ot_version[ex] = manifest['panels'].get(ex + '|mt', {}).get('tool_version', 'not in manifest')
            rel = os.path.relpath(os.path.join(d, f), os.path.join(G, 'beg-evaluation')).replace(os.sep, '/')
            if rel in recorded:
                cur = hashlib.sha256(open(os.path.join(d, f), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
                ot_walk[ex] = 'walked' if cur == recorded[rel][1] else 'changed since walk'
            else:
                ot_walk[ex] = 'not walked'
            rs = routes_in(txt)
            if not rs:
                ot_noroute.append(ex)
            for r in rs:
                used[r]['ot'].add(ex)

    qb_files = 0
    qb_noroute = []
    for book in a.qb_books.split(','):
        root = os.path.join(G, 'QB-source', book.strip(), 'json writer')
        for d, _, fs in os.walk(root):
            for f in fs:
                if not f.endswith('.json') or 'superseded' in f or any(
                        seg.startswith('_') for seg in os.path.relpath(d, root).split(os.sep)):
                    continue
                s = read(os.path.join(d, f))
                if '>Minitab &middot;' not in s:
                    continue
                s = with_expressions(s)
                cards = [m.start() for m in re.finditer(r'>Minitab &middot;', s)]
                if not cards:
                    continue
                qb_files += 1
                name = os.path.splitext(f)[0]
                rs = set()
                for i in cards:
                    j = s.find('</ol>', i)
                    rs |= routes_in(plain(s[i:j if j > 0 else i + 6000]))
                if not rs:
                    qb_noroute.append(name)
                for r in rs:
                    used[r]['qb'].add(name)

    # ---------- route rows, one per FF operation ----------
    def cards_for(op):
        n = op['n']
        hits = [c for c in mt_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:
            stem = n.split(' ')[0]
            hits = [c for c in mt_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
            hits = [c for c in hits if c.lower().startswith(n.split(' ')[0].lower())] if len(n.split()) > 1 else hits
        return hits

    # a card named for one operation never counts for another (Confidence Interval: Proportion is
    # not part of Confidence Interval for Slope)
    owned = {c: op['n'] for op in DATA for c in mt_steps
             if c == op['n'] or c.startswith(op['n'] + ':') or c.startswith(op['n'] + ' ')}
    rows = []
    for op in DATA:
        cards = [c for c in cards_for(op) if owned.get(c, op['n']) == op['n']]
        routes = sorted({k for c in cards for k, v in used.items() if c in v['ff']})
        desktop = sorted({k for c in cards for k, v in used.items() if c in v['ff_desktop']})
        key_routes = [r for r in routes if r not in GENERIC]
        chs_op = set(op.get('ch') or [])
        ot = sorted(e for e in set().union(*[used[r]['ot'] for r in key_routes])
                    if chapter_of(e) in chs_op) if key_routes else []
        qb = sorted(q for q in set().union(*[used[r]['qb'] for r in key_routes])
                    if chapter_of(q) in chs_op) if key_routes else []
        ot = sorted(set(ot) | {e for e in OT_LINK.get(op['n'], []) if e in ot_walk})
        unsourced = [r for r in routes if not src_of(r)[0] and not src_of(r)[1]]
        card_srcs = sorted({l.get('u') or l.get('l') for c in cards for l in mt_src.get(c, [])} |
                           {l.get('u') or l.get('l') for l in mt_src.get(op['n'], [])})
        if not cards and op['n'] in ABSENT:
            status, why = 'not in Minitab', 'Minitab has no route for it (source: %s)' % ABSENT[op['n']]
        elif not cards:
            status, why = 'gap', 'no Minitab card in the Function Finder'
        elif not routes and card_srcs:
            status, why = 'FF only', 'no Minitab dialog matched; the card gives another route (sourced)'
        elif unsourced or not routes:
            status = 'gap'
            why = 'no Minitab source for ' + (', '.join(sorted(unsourced)) if unsourced else 'the route (no dialog matched)')
        elif not key_routes and not ot:
            status = 'FF only'
            why = 'only shared helper routes (%s); OT/QB use not matched' % ', '.join(routes)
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
            why = ('not yet in an OT panel or QB question of its chapter' if chs_op
                   else 'no BEG4 chapter (DIS/DBS only)')
        slug = re.sub(r'[^a-z0-9]+', '-', op['n'].lower()).strip('-')
        rows.append({
            'operation': op['n'], 'topic': op.get('topic'), 'beg4_chapters': op.get('ch', []),
            'other_books': {b: BOOK_SEC.get(b, {}).get(slug) for b in ('DIS4', 'DBS2') if BOOK_SEC.get(b, {}).get(slug)},
            'ff_cards': cards, 'routes': routes, 'desktop_routes': desktop,
            'key_routes': key_routes, 'sources': card_srcs, 'ot_examples': ot, 'qb_files': qb,
            'ot_versions': sorted({ot_version.get(e, '?') for e in ot}),
            'ot_walked': [e for e in ot if ot_walk.get(e) == 'walked'],
            'ot_not_walked': [e for e in ot if ot_walk.get(e) != 'walked'],
            'status': status, 'why': why})

    where = {}
    for k, v in sorted(used.items()):
        keys, urls = src_of(k)
        where[k] = {'ot': sorted(v['ot']), 'qb': sorted(v['qb']), 'ff': sorted(v['ff']),
                    'ff_desktop': sorted(v['ff_desktop']),
                    'ot_walk': {e: ot_walk.get(e, 'not walked') for e in sorted(v['ot'])},
                    'minitab_support': urls, 'tool_docs_keys': keys}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'minitab_version_now': manifest.get('current', {}).get('mt'),
            'ot_panels_no_route': sorted(ot_noroute), 'qb_files_no_route': sorted(qb_noroute),
            'about': 'Written by hawkes-tool-minitab/scripts/build_minitab_routes.py; do not hand-edit. '
                     'Hand-kept facts (quirks, decisions) go in references/minitab_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'minitab_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'minitab_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    st = collections.Counter(r['status'] for r in rows)
    L = ['# Minitab routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). walked %d, built, not walked %d, FF only %d, gap %d, not in Minitab %d. OT Minitab panels walked: %d of %d. QB books scanned: %s (%d files with a Minitab card). Minitab now: %s.' % (
             len(rows), st['walked'], st['built, not walked'], st['FF only'], st['gap'], st['not in Minitab'],
             sum(1 for e in ot_version if ot_walk.get(e) == 'walked'), len(ot_version),
             a.qb_books, qb_files, meta['minitab_version_now']), '',
         'Panels and QB files where no route was recognised (check the catalog): OT %s; QB %s.' % (
             ', '.join(sorted(ot_noroute)) or 'none', ', '.join(sorted(qb_noroute)) or 'none'), '',
         '## Operations', '', '| Operation | BEG4 ch | Routes | OT (walked) | QB | Status |', '|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built, not walked': 2, 'walked': 3, 'not in Minitab': 4}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d (%d) | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            '; '.join(r['routes']) or '-', len(r['ot_examples']), len(r['ot_walked']),
            len(r['qb_files']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['minitab_support'] and not v['tool_docs_keys']]
    L += ['', '## Routes with no Minitab source (%d)' % len(nosrc), '']
    L += ['- %s (OT %d, QB %d, FF %d)' % (k, len(where[k]['ot']), len(where[k]['qb']), len(where[k]['ff'])) for k in nosrc]
    dk = where.get('Calc > Probability Distributions > <distribution> (desktop form)')
    if dk:
        L += ['', '## Web steps that use the desktop menu form', '',
              'Minitab Web App has Calc > Probability Distributions > Cumulative Distribution Function / '
              'Inverse Cumulative Distribution Function / Probability Density Function (capture evidence '
              '`minitab_web_normal_dialog`); "Calc > Probability Distributions > Normal (t, Binomial ...)" '
              'is the desktop menu. Check these against the web app before the next walk of their chapter:', '',
              '- FF web cards: %s' % (', '.join(dk['ff']) or 'none'),
              '- OT panels: %s' % (', '.join(dk['ot']) or 'none'),
              '- QB files: %s' % (', '.join(dk['qb']) or 'none')]
    L += ['', '## Where used', '', '| Route | OT | QB | FF (web) | FF desktop | Source |', '|---|---|---|---|---|---|']
    for k, v in where.items():
        L.append('| %s | %d | %d | %d | %d | %s |' % (k, len(v['ot']), len(v['qb']), len(v['ff']), len(v['ff_desktop']),
                                                    'yes' if v['minitab_support'] or v['tool_docs_keys'] else '**no**'))
    open(os.path.join(REF, 'MINITAB_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('operations', len(rows), dict(st), '| routes', len(where), '| no source', len(nosrc),
          '| QB files', qb_files, '| OT panels', len(ot_version), '| no route: OT', len(ot_noroute), 'QB', len(qb_noroute))


if __name__ == '__main__':
    main()
    import sys
    # the tech-block templates, read against the route list just written (hawkes-qb-method-blocks)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                    'hawkes-qb-method-blocks', 'scripts'))
    import template_drift
    books = sys.argv[sys.argv.index('--qb-books') + 1] if '--qb-books' in sys.argv else 'BEG4'
    template_drift.run('minitab', books)
