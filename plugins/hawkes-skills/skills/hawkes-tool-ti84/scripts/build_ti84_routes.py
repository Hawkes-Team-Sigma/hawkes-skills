"""Build the TI-84 route list and where-used index for the hawkes-tool-ti84 skill.

Reads (never writes) the three surfaces that teach the TI-84 Plus CE:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.ti, SOURCES)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the "TI-84 Plus &middot;" card)
  * Book screens     OT _build/ti_chNN_examples*.csv: the key sequences the SmartView driver presses
                     for the TI screens on the GT example pages (hawkes-tech-capture-ti)
plus OT _build/tool_docs.py (quoted TI-84 Plus CE Reference Guide pages) and tool_manifest.json.

There is no TI panel in the Other Technologies widget (the TI screens sit on the book pages), so
there is no OT walk state: a route used by a book screen or a QB card is "built".

A route is a calculator command reached from a menu: DISTR 2:normalcdf(, STAT TESTS 4:2-SampTTest,
STAT CALC 1:1-Var Stats, MATH PRB 3:nCr, LIST OPS 1:SortA(, STAT PLOT, CATALOG DiagnosticOn. Steps
name the command as the calculator shows it, so the command name is what is matched (in the plain
text of a step, with the screen-reader twins removed; book screens use the driver's tokens).

Writes references/ti84_routes.json, ti84_where_used.json, TI84_ROUTES.md. Safe to rerun.
  python build_ti84_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, csv, datetime, glob, html, importlib.util, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
TOOL, QBHEAD, DOCPFX = 'ti', '>TI-84 Plus &middot;', 'ti_'

# route: (kind, [tool_docs keys], regex on the normalised step text)
NB = r'(?<![\w-])'
ROUTES = [
    ('DISTR 1:normalpdf(', 'distr', ['ti_ref_normalpdf'], r'normalpdf'),
    ('DISTR 2:normalcdf(', 'distr', ['ti_ref_normalcdf'], r'normalcdf'),
    ('DISTR 3:invNorm(', 'distr', ['ti_ref_inverse_functions'], r'invNorm'),
    ('DISTR 4:invT(', 'distr', ['ti_ref_inverse_functions'], r'invT\b'),
    ('DISTR 5:tpdf(', 'distr', ['ti_ref_tpdf'], r'\btpdf'),
    ('DISTR 6:tcdf(', 'distr', ['ti_ref_tcdf'], r'\btcdf'),
    ('DISTR 7:χ²pdf(', 'distr', ['ti_ref_chi2pdf'], r'χ2 ?pdf'),
    ('DISTR 8:χ²cdf(', 'distr', ['ti_ref_chi2cdf'], r'χ2 ?cdf'),
    ('DISTR 9:Fpdf(', 'distr', ['ti_ref_f_functions'], r'\bFpdf'),
    ('DISTR 0:Fcdf(', 'distr', ['ti_ref_f_functions'], r'\bFcdf'),
    ('DISTR A:binompdf(', 'distr', ['ti_ref_binompdf'], r'binompdf'),
    ('DISTR B:binomcdf(', 'distr', ['ti_ref_binomcdf'], r'binomcdf'),
    ('DISTR C:poissonpdf(', 'distr', ['ti_ref_poissonpdf'], r'poissonpdf'),
    ('DISTR D:poissoncdf(', 'distr', ['ti_ref_poissoncdf'], r'poissoncdf'),
    ('DISTR E:geometpdf(', 'distr', ['ti_ref_geometcdf'], r'geometpdf'),
    ('DISTR F:geometcdf(', 'distr', ['ti_ref_geometcdf'], r'geometcdf'),
    ('DISTR invBinom(', 'distr', ['ti_ref_inverse_functions'], r'invBinom'),
    ('DISTR DRAW 1:ShadeNorm(', 'distr', ['ti_ref_shadenorm'], r'ShadeNorm'),
    ('STAT TESTS 1:Z-Test', 'test', ['ti_ref_z_test'], NB + r'Z-Test'),
    ('STAT TESTS 2:T-Test', 'test', ['ti_ref_t_test'], NB + r'T-Test'),
    ('STAT TESTS 3:2-SampZTest', 'test', ['ti_ref_2samp_z'], r'2-SampZTest'),
    ('STAT TESTS 4:2-SampTTest', 'test', ['ti_ref_2samp_t'], r'2-SampTTest'),
    ('STAT TESTS 5:1-PropZTest', 'test', ['ti_ref_prop_z'], r'1-PropZTest'),
    ('STAT TESTS 6:2-PropZTest', 'test', ['ti_ref_prop_z'], r'2-PropZTest'),
    ('STAT TESTS 7:ZInterval', 'test', ['ti_ref_zinterval'], NB + r'ZInterval'),
    ('STAT TESTS 8:TInterval', 'test', ['ti_ref_tinterval'], NB + r'TInterval'),
    ('STAT TESTS 9:2-SampZInt', 'test', ['ti_ref_2samp_z'], r'2-SampZInt'),
    ('STAT TESTS 0:2-SampTInt', 'test', ['ti_ref_2samp_t'], r'2-SampTInt'),
    ('STAT TESTS A:1-PropZInt', 'test', ['ti_ref_prop_z'], r'1-PropZInt'),
    ('STAT TESTS B:2-PropZInt', 'test', ['ti_ref_prop_z'], r'2-PropZInt'),
    ('STAT TESTS C:χ²-Test', 'test', ['ti_ref_chi2_test'], r'χ2 ?-Test'),
    ('STAT TESTS D:χ²GOF-Test', 'test', ['ti_ref_chi2gof'], r'χ2 ?GOF'),
    ('STAT TESTS E:2-SampFTest', 'test', ['ti_ref_2samp_f'], r'2-SampFTest'),
    ('STAT TESTS F:LinRegTTest', 'test', ['ti_ref_linreg_tests'], r'LinRegTTest'),
    ('STAT TESTS G:LinRegTInt', 'test', ['ti_ref_linreg_tests'], r'LinRegTInt'),
    ('STAT TESTS H:ANOVA(', 'test', ['ti_ref_anova'], r'\bANOVA\('),
    ('STAT CALC 1:1-Var Stats', 'calc', ['ti_ref_1varstats'], r'1-Var ?Stats'),
    ('STAT CALC 2:2-Var Stats', 'calc', ['ti_ref_1varstats'], r'2-Var ?Stats'),
    ('STAT CALC 4:LinReg(ax+b)', 'calc', ['ti_ref_linreg'], r'LinReg ?\(ax\+b\)'),
    ('STAT CALC 8:LinReg(a+bx)', 'calc', ['ti_ref_linreg'], r'LinReg ?\(a\+b[xX]\)'),
    ('MATH PRB 2:nPr', 'prob', ['ti_ref_ncr_npr'], r'(?<![A-Za-z])nPr(?![a-z])'),
    ('MATH PRB 3:nCr', 'prob', ['ti_ref_ncr_npr'], r'(?<![A-Za-z])nCr(?![a-z])'),
    ('MATH PRB 4:!', 'prob', ['ti_ref_factorial'], r'(?:PROB|PRB)\b[^.]{0,30}?(?:[Cc]hoose|4:) ?!|\d!'),
    ('MATH PRB 5:randInt(', 'prob', ['ti_ref_randint'], r'randInt\b(?!NoRep)'),
    ('MATH PRB 8:randIntNoRep(', 'prob', ['ti_ref_randint'], r'randIntNoRep'),
    ('LIST OPS 1:SortA(', 'list', ['ti_ref_sort'], r'SortA'),
    ('LIST OPS 2:SortD(', 'list', ['ti_ref_sort'], r'SortD'),
    ('LIST OPS 3:dim(', 'list', ['ti_ref_dim'], r'\bdim\('),
    ('LIST MATH 5:sum(', 'list', ['ti_ref_sum'], r'\bsum\('),
    ('LIST MATH 3:mean(', 'list', ['ti_ref_list_math'], r'\bmean\('),
    ('LIST MATH 4:median(', 'list', ['ti_ref_list_math'], r'\bmedian\('),
    ('LIST MATH 7:stdDev(', 'list', ['ti_ref_stddev'], r'\bstdDev\('),
    ('STAT PLOT', 'plot', ['ti_ref_plot'], r'STAT PLOT|Plot1'),
    ('ZOOM 9:ZoomStat', 'plot', ['ti_ref_zoomstat'], r'ZoomStat'),
    # pie and side-by-side bar charts: STAT PLOT has no such type, CellSheet Charts does (Hala 2026-12-07)
    ('APPS CellSheet (Charts > Bar, Pie)', 'plot', ['ti_apps_guide_cellsheet_bar', 'ti_apps_guide_cellsheet_pie'], r'Cell?Sheet'),
    ('CATALOG DiagnosticOn', 'mode', ['ti_ref_diagnosticon'], r'DiagnosticOn'),
    # helpers
    ('STAT EDIT 1:Edit (list editor)', 'helper', [], r'STAT\W+(?:select |choose |→ )?(?:1:)?(?:Edit|EDIT)\b|\bedit\b'),
    ('MEMORY 4:ClrAllLists', 'helper', ['ti_ref_clralllists'], r'ClrAllLists'),
    ('STO→', 'helper', ['ti_ref_store'], r'STO→|\bsto\b'),
    ('MATRIX EDIT ([A], [B])', 'helper', ['ti_ref_chi2_test'], r'\[A\]|\bmat[AB]\b'),
    ('VARS Statistics / Y-Vars', 'helper', [], r'VARS\W+(?:select )?(?:5:)?Statistics|Y-Vars'),
]
CATALOG = {r: (k, keys) for r, k, keys, _ in ROUTES}
GENERIC = {r for r, k, _, _ in ROUTES if k == 'helper'}
# Guide rows (Hala 'Yes, all three' 2026-12-07): main_routes = key_routes minus these. A guide row must
# name every main route its cards teach; it need not repeat a setup step or a route the card only
# mentions. A route a row DOES name still needs evidence (gate_ti84_guide.py G2).
# Setup steps, per operation (Percentile and Sorting Data keep sum(, dim(, SortA( as their method).
_RAW_COUNT = 'counts successes or n from raw data for the main command'
SETUP = {
    ('Dot Plot', 'LIST OPS 1:SortA('): 'sorts the values before the dot plot is built',
    ('One-Proportion z-Test', 'LIST MATH 5:sum('): _RAW_COUNT,
    ('One-Proportion z-Test', 'LIST OPS 3:dim('): _RAW_COUNT,
    ('Two-Proportion z-Test', 'LIST MATH 5:sum('): _RAW_COUNT,
    ('Two-Proportion z-Test', 'LIST OPS 3:dim('): _RAW_COUNT,
    ('Chi-Square Test for a Variance / Standard Deviation', 'LIST MATH 7:stdDev('): 'finds s from raw data for the test statistic',
    ('Chi-Square Test for a Variance / Standard Deviation', 'LIST OPS 3:dim('): 'counts n from raw data for the test statistic',
    ('Chi-Square Test for Goodness of Fit', 'LIST MATH 5:sum('): 'adds the observed counts for the expected counts',
    ('Chi-Square Test for Association', 'LIST MATH 5:sum('): 'adds row or column totals',
}
SETUP_ANY = {'ZOOM 9:ZoomStat': 'fits the window to the plot'}
MENTION_ONLY = {
    ('Simple Linear Regression', 'STAT CALC 4:LinReg(ax+b)'): 'the card names it only as "an equivalent alternate"',
}
# Operations TI has no command for, with the tool_docs key whose quote shows it
MENUS = 'ti_ref_stat_menus'
ABSENT = {'Chi-Square Critical Value': 'ti_ref_inverse_functions', 'F Critical Value': 'ti_ref_inverse_functions',
          'Confidence Interval: Standard Deviation': MENUS, 'Confidence Interval: Variance': MENUS,
          'Multiple Regression': MENUS, 'Multiple Regression with Qualitative Variables': MENUS,
          'Regression Prediction Intervals': MENUS, 'ANOVA (Two-Way)': MENUS, "Tukey's HSD": MENUS,
          "Fisher's LSD": MENUS, 'q Critical Value (Tukey)': 'ti_ref_inverse_functions',
          'Kruskal-Wallis Test': MENUS, 'Sign Test': MENUS, 'Wilcoxon Rank-Sum Test': MENUS,
          'Wilcoxon Signed-Rank Test': MENUS, 'Runs Test for Randomness': MENUS,
          # plot types are Scatter, xyLine, Histogram, ModBoxplot, Boxplot and NormProbPlot only
          # Pie Chart and Side-by-Side Bar Chart: CellSheet app (2026-12-07); its Bar chart has no stacked option
          'Stacked Bar Chart': 'ti_apps_guide_cellsheet_bar',
          'Stem-and-Leaf Plot': 'ti_ref_plot', 'Choropleth Map (County)': 'ti_ref_plot', 'Multivariate Graphs': 'ti_ref_plot',
          'Fitted Line Plot with Confidence Interval': 'ti_ref_plot', 'Fitted Line Plot with Prediction Interval': 'ti_ref_plot',
          # LinRegTInt gives the interval for the slope only
          'Confidence Intervals for Slope & y-Intercept': 'ti_ref_linreg_tests'}
# Book-screen driver tokens -> the calculator's own spelling
TOKENS = {'1-VarStats': '1-Var Stats', '2-VarStats': '2-Var Stats', 'Chi2-Test': 'χ2-Test',
          'Chi2GOF-Test': 'χ2GOF-Test', 'LinReg': 'LinReg(ax+b)', 'ANOVA': 'ANOVA(', 'matA': '[A]', 'matB': '[B]',
          'sto': 'STO→', 'edit': 'STAT EDIT', 'PROBmenu': 'PRB'}
CMD_RX = re.compile(r'\b([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)?)\(')
KNOWN_WORDS = {'LinReg', 'cdf', 'pdf', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'Y1', 'P', 'X', 'n', 'x', 'p', 'sqrt', 'Ans', 'E', 'z', 't'}


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def norm(t):
    t = t.replace('\u2011', '-').replace('\u2010', '-').replace('\xa0', ' ')
    t = re.sub(r'(?i)(?<![A-Za-z])chi2', 'χ2', t)
    t = t.replace('χ²', 'χ2').replace('χ ²', 'χ2').replace('χ 2', 'χ2').replace('Chi2', 'χ2')
    return re.sub(r'\s+', ' ', t)


def plain(s):
    s = s.replace('\\"', '"').replace('\\n', ' ')
    s = re.sub(r'<span class="sr-only">.*?</span>', ' ', s, flags=re.S)
    s = re.sub(r'</?(?:mi|mn|mo|mtext|mrow|msup|msub)\b[^>]*>', '', s)   # QB MathML splits names: inv</mi><mtext>Norm(
    s = re.sub(r'<kbd[^>]*>\s*(?:<span aria-hidden="true">)?(.*?)(?:</span>)?\s*</kbd>', r'\1', s, flags=re.S)
    return norm(html.unescape(re.sub(r'<[^>]+>', ' ', s)))


def routes_in_text(text, unknown=None):
    out = {route for route, _, _, rx in ROUTES if re.search(rx, text)}
    if unknown is not None:
        for name in CMD_RX.findall(text):
            if name in KNOWN_WORDS or any(re.search(rx, name + '(') for _, _, _, rx in ROUTES):
                continue
            unknown[name] += 1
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
        if v and '\\text{' in v:
            c = re.sub(r'\\(?:text|minorm|mathrm|operatorname)\{([^{}]*)\}', r'\1', v)   # \minorm{inv}\text{Norm}(
            c = re.sub(r'\\variable\[[^\]]*\]\[[^\]]*\]', 'v', c)
            c = re.sub(r'\\(?:left|right|big|Big)\s*', '', c).replace('\\{', '{').replace('\\}', '}')
            return re.sub(r'\\[A-Za-z]+', ' ', c)
        return v if v is not None and '\\' not in v and len(v) < 40 else m.group(0)
    return re.sub(r'@Expression\[(\d+)\]', sub, s)


def js_obj(t, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t, m.end())[0]


def chapter_of(name):
    m = re.match(r'(?:BEG_4e_|ex_)?(\d+)[._]', name)
    return int(m.group(1)) if m else None


def steps_html(steps):
    return ' '.join(s.get('t', '') if isinstance(s, dict) else str(s) for s in steps)


def book_screens(build, unknown):
    """slug (ex_8_1_6) -> routes, from every ti_chNN_examples*.csv / ti_chNN_charts*.csv the driver ran."""
    used = collections.defaultdict(set)
    for p in sorted(glob.glob(os.path.join(build, 'ti_ch*_examples*.csv')) + glob.glob(os.path.join(build, 'ti_ch*_charts*.csv'))):
        with open(p, encoding='utf-8', newline='') as f:
            for row in csv.DictReader(f):
                cmd = row.get('command') or ''
                if not cmd.strip():
                    continue
                cmd = re.sub(r'\[([^\]*]+)(?:\*\d+)?\]', lambda m: ' %s ' % TOKENS.get(m.group(1), m.group(1)), cmd)
                slug = re.sub(r'_s\d+$|_[a-z]$', '', row.get('slug', ''))
                used[slug] |= routes_in_text(norm(cmd), unknown)
    return used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--qb-books', default='BEG4')
    a = ap.parse_args()
    G = a.github
    FF = os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html')
    BUILD = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build')
    unknown = {'ff': collections.Counter(), 'book': collections.Counter(), 'qb': collections.Counter()}

    t = read(FF)
    DATA, STEPS, SOURCES, BOOK_SEC = js_obj(t, 'DATA'), js_obj(t, 'STEPS'), js_obj(t, 'SOURCES'), js_obj(t, 'BOOK_SEC')
    ti_steps = STEPS.get(TOOL, {})
    ti_src = {k[3:]: v for k, v in SOURCES.items() if k.startswith(TOOL + '|')}

    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    docs = {k: v for k, v in td.DOCS.items() if k.startswith(DOCPFX)}

    def src_of(r):
        keys = [k for k in CATALOG[r][1] if k in docs]
        return keys, sorted({docs[k].get('url') or ('record: ' + k) for k in keys})

    used = collections.defaultdict(lambda: {'book': set(), 'qb': set(), 'ff': set()})
    card_text = {}
    for card, v in ti_steps.items():
        steps = v if isinstance(v, list) else [s for part in v.values() for s in part]
        card_text[card] = plain(steps_html(steps)).strip()
    see_also, see_missing = {}, {}
    for card, txt in card_text.items():
        m = re.fullmatch(r'See ([^.]+)\.(?:\s.*)?', txt)
        if m:
            (see_also if m.group(1).strip() in card_text else see_missing)[card] = m.group(1).strip()
    for card, txt in card_text.items():
        txt = card_text[see_also[card]] if card in see_also else txt
        for r in routes_in_text(txt, unknown['ff']):
            used[r]['ff'].add(card)

    screens = book_screens(BUILD, unknown['book'])
    noroute_book = sorted(s for s, rs in screens.items() if not rs)
    for slug, rs in screens.items():
        for r in rs:
            used[r]['book'].add(slug)

    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))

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
                    rs |= routes_in_text(plain(s[mm.start():j if j > 0 else mm.start() + 6000]), unknown['qb'])
                if not rs:
                    qb_noroute.append(name)
                for r in rs:
                    used[r]['qb'].add(name)

    def cards_for(op):
        n = op['n']
        hits = [c for c in ti_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:
            stem = n.split(' ')[0]
            hits = [c for c in ti_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
        return hits

    def _why_not_main(o, r):
        return SETUP.get((o, r)) or SETUP_ANY.get(r) or MENTION_ONLY.get((o, r))

    owned = {c: op['n'] for op in DATA for c in ti_steps
             if c == op['n'] or c.startswith(op['n'] + ':') or c.startswith(op['n'] + ' ')}
    rows = []
    for op in DATA:
        cards = [c for c in cards_for(op) if owned.get(c, op['n']) == op['n']]
        routes = sorted({k for c in cards for k, v in used.items() if c in v['ff']})
        key_routes = [r for r in routes if r not in GENERIC]
        chs_op = set(op.get('ch') or [])
        book = sorted(e for e in set().union(*[used[r]['book'] for r in key_routes])
                      if chapter_of(e) in chs_op) if key_routes else []
        qb = sorted(q for q in set().union(*[used[r]['qb'] for r in key_routes])
                    if chapter_of(q) in chs_op) if key_routes else []
        unsourced = [r for r in key_routes if not src_of(r)[0]]
        card_srcs = sorted({l.get('u') or l.get('l') for c in cards for l in ti_src.get(c, [])})
        if op['n'] in ABSENT and not [r for r in routes if r not in GENERIC]:
            status, why = 'not in TI-84', 'the TI-84 has no command for it (source: %s)%s' % (
                ABSENT[op['n']], '; the card reads a table' if cards else '')
        elif not cards:
            status, why = 'gap', 'no TI-84 card in the Function Finder'
        elif not routes:
            status, why = ('FF only', 'no command in the card (sourced)') if card_srcs else (
                'gap', 'no command in the card and no source')
        elif unsourced:
            status, why = 'gap', 'no quoted TI source for ' + ', '.join(unsourced)
        elif not key_routes:
            status, why = 'FF only', 'only shared helpers (%s)' % ', '.join(routes)
        elif book or qb:
            status = 'built'
            why = 'book screens %d, QB cards %d' % (len(book), len(qb))
        else:
            status = 'FF only'
            why = 'not yet on a book screen or QB question of its chapter' if chs_op else 'no BEG4 chapter (DIS/DBS only)'
        slug = re.sub(r'[^a-z0-9]+', '-', op['n'].lower()).strip('-')
        rows.append({
            'operation': op['n'], 'topic': op.get('topic'), 'beg4_chapters': op.get('ch', []),
            'other_books': {b: BOOK_SEC.get(b, {}).get(slug) for b in ('DIS4', 'DBS2') if BOOK_SEC.get(b, {}).get(slug)},
            'ff_cards': cards, 'routes': routes, 'key_routes': key_routes,
            'main_routes': [r for r in key_routes if not _why_not_main(op['n'], r)],
            'not_main': {r: _why_not_main(op['n'], r) for r in key_routes if _why_not_main(op['n'], r)},
            'sources': card_srcs,
            'book_screens': book, 'qb_files': qb, 'status': status, 'why': why})

    where = {}
    for k, v in sorted(used.items()):
        keys, urls = src_of(k)
        where[k] = {'kind': CATALOG[k][0], 'generic': k in GENERIC, 'book': sorted(v['book']), 'qb': sorted(v['qb']),
                    'ff': sorted(v['ff']), 'ti_help': urls, 'tool_docs_keys': keys,
                    'wanted_keys': [x for x in CATALOG[k][1] if x not in docs]}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'ti_version_now': manifest.get('current', {}).get(TOOL),
            'book_screens_no_route': noroute_book, 'ff_see_also': see_also, 'ff_see_missing': see_missing, 'qb_files_no_route': sorted(qb_noroute),
            'commands_not_in_catalog': {k: dict(v.most_common()) for k, v in unknown.items()},
            'about': 'Written by hawkes-tool-ti84/scripts/build_ti84_routes.py; do not hand-edit. '
                     'Hand-kept facts go in references/ti84_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'ti84_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'ti84_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    st = collections.Counter(r['status'] for r in rows)
    L = ['# TI-84 routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). built %d, FF only %d, gap %d, not in TI-84 %d. Book screens: %d examples. '
         'QB books scanned: %s (%d files with a TI-84 card). TI-SmartView CE %s.' % (
             len(rows), st['built'], st['FF only'], st['gap'], st['not in TI-84'], len(screens), a.qb_books, qb_files,
             meta['ti_version_now']), '',
         'Book screens and QB files with no catalog route: book %s; QB %s.' % (
             ', '.join(noroute_book) or 'none', ', '.join(sorted(qb_noroute)) or 'none'), '',
         'Finder cards that only point to another card: %s. Pointing to no card: %s.' % (
             ', '.join('%s -> %s' % kv for kv in see_also.items()) or 'none',
             ', '.join('%s -> %s' % kv for kv in see_missing.items()) or 'none'), '',
         '## Operations', '', '| Operation | BEG4 ch | Routes | Book screens | QB | Sources | Status |', '|---|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built': 2, 'not in TI-84': 3}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d | %d | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            ', '.join(r['routes']).replace('|', '/') or '-', len(r['book_screens']), len(r['qb_files']),
            len(r['sources']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['tool_docs_keys']]
    L += ['', '## Routes with no quoted TI source (%d)' % len(nosrc), '',
          'Helpers are listed too; only non-helper routes make an operation a gap.', '']
    L += ['- %s%s (book %d, QB %d, FF %d)' % (k, ' (helper)' if where[k]['generic'] else '', len(where[k]['book']),
                                               len(where[k]['qb']), len(where[k]['ff'])) for k in nosrc]
    L += ['', '## Commands not in the catalog', '']
    for surf in ('ff', 'book', 'qb'):
        L.append('- %s: %s' % (surf.upper(), ', '.join('%s (%d)' % kv for kv in unknown[surf].most_common()) or 'none'))
    L += ['', '## Where used', '', '| Route | Kind | Book | QB | FF | Source |', '|---|---|---|---|---|---|']
    for k, v in where.items():
        L.append('| %s | %s | %d | %d | %d | %s |' % (k, v['kind'], len(v['book']), len(v['qb']), len(v['ff']),
                                                     ', '.join(v['tool_docs_keys']) or '**no**'))
    open(os.path.join(REF, 'TI84_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('operations', len(rows), dict(st), '| routes', len(where), '| no source', nosrc,
          '| QB files', qb_files, '| book screens', len(screens), '| no route: book', len(noroute_book), 'QB', len(qb_noroute))
    print('not in catalog:', {k: dict(v.most_common(20)) for k, v in unknown.items()})


if __name__ == '__main__':
    main()
    import sys
    # the tech-block templates, read against the route list just written (hawkes-qb-method-blocks)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                    'hawkes-qb-method-blocks', 'scripts'))
    import template_drift
    books = sys.argv[sys.argv.index('--qb-books') + 1] if '--qb-books' in sys.argv else 'BEG4'
    template_drift.run('ti84', books)
