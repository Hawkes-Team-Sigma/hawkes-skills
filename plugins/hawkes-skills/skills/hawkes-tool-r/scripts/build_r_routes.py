"""Build the R route list and where-used index for the hawkes-tool-r skill.

Reads (never writes) the three surfaces that teach R:
  * Function Finder  beg-evaluation/stat-tools/BEG_Function_Finder.html  (DATA, STEPS.r, SOURCES)
  * OT panels        beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/chNN/*.html (otpan-r)
  * QB tech blocks   QB-source/<book>/json writer/**/*.json  (the "R &middot;" card)
plus the OT evidence files in Other_Technologies/_build: tool_docs.py (quoted R help pages) and
tool_manifest.json (R version behind each OT panel).

An R route is a function a student types (pnorm, t.test, BSDA::zsum.test). It is found only inside
code (<kbd>, <code>, <pre>, or the visible aria-hidden twin QB uses; spoken twins removed), so prose such as "P(X < 3)" never counts. Each
catalog function names its package and the R help topic that documents it; a route is sourced when a
tool_docs.py entry or an FF "r|" source URL is that help page (stat.ethz.ch R-manual,
search.r-project.org refmans, either host).

Functions in code that are not in the catalog are listed in the report ("Functions not in the
catalog"): add them, with their help topic, so nothing goes uncounted.

Writes:
  references/r_routes.json      one row per FF operation, status walked / built, not walked /
                                FF only / gap / not in R (sourced absence, ABSENT)
  references/r_where_used.json  route -> every OT panel, QB file, FF card
  references/R_ROUTES.md        the same, readable

Safe to rerun. Usage:
  python build_r_routes.py [--github C:/Users/hassaf/GitHub] [--qb-books BEG4]
"""
import argparse, collections, datetime, hashlib, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))

# ---------------------------------------------------------------------------------------------
# Catalog: function -> (package, help topic). The help page is <package>/html/<topic>.html.
# ---------------------------------------------------------------------------------------------
_C = {
    'stats': {
        'Normal': 'dnorm pnorm qnorm', 'TDist': 'dt pt qt', 'Chisquare': 'dchisq pchisq qchisq',
        'Fdist': 'df pf qf', 'Binomial': 'dbinom pbinom qbinom', 'Poisson': 'dpois ppois qpois',
        'Hypergeometric': 'dhyper phyper qhyper', 'Tukey': 'ptukey qtukey',
        't.test': 't.test', 'prop.test': 'prop.test', 'chisq.test': 'chisq.test', 'var.test': 'var.test',
        'binom.test': 'binom.test', 'wilcox.test': 'wilcox.test', 'kruskal.test': 'kruskal.test',
        'shapiro.test': 'shapiro.test', 'cor.test': 'cor.test', 'pairwise.t.test': 'pairwise.t.test',
        'lm': 'lm', 'predict.lm': 'predict', 'confint': 'confint', 'residuals': 'residuals resid', 'sigma': 'sigma', 'fitted.values': 'fitted',
        'coef': 'coef coefficients', 'aov': 'aov', 'summary.aov': 'summary.aov', 'TukeyHSD': 'TukeyHSD',
        'cor': 'cor var', 'sd': 'sd', 'median': 'median', 'weighted.mean': 'weighted.mean',
        'quantile': 'quantile', 'fivenum': 'fivenum', 'IQR': 'IQR', 'ecdf': 'ecdf',
        'HoltWinters': 'HoltWinters', 'filter': 'filter', 'ts': 'ts', 'qqnorm': 'qqnorm qqline',
    },
    'base': {
        'mean': 'mean', 'sum': 'sum', 'length': 'length', 'MathFun': 'sqrt abs', 'Special': 'factorial choose',
        'Round': 'round ceiling floor signif', 'Extremes': 'min max', 'table': 'table',
        'proportions': 'prop.table proportions', 'tapply': 'tapply', 'cumsum': 'cumsum',
        'scale': 'scale', 'subset': 'subset', 'order': 'order', 'sort': 'sort', 'colSums': 'colSums rowSums',
        'outer': 'outer', 'factor': 'factor', 'data.frame': 'data.frame', 'matrix': 'matrix',
        'cbind': 'rbind cbind', 'rep': 'rep', 'seq': 'seq', 'sample': 'sample', 'diff': 'diff', 'cut': 'cut',
        'library': 'library', 'names': 'names', 'colnames': 'colnames rownames', 'paste': 'paste paste0',
        'which.min': 'which.max which.min', 'list': 'list', 'mode': 'mode', 'options': 'options',
        'c': 'c', 'Arithmetic': 'Arithmetic', 'summary': 'summary', 'unique': 'unique', 'rev': 'rev', 'nrow': 'nrow ncol',
        'with': 'with', 'print': 'print', 'exp': 'exp log',
    },
    'graphics': {
        'barplot': 'barplot', 'pie': 'pie', 'hist': 'hist', 'stem': 'stem', 'boxplot': 'boxplot',
        'bxp': 'bxp', 'stripchart': 'stripchart', 'plot.default': 'plot', 'abline': 'abline',
        'lines': 'lines', 'points': 'points', 'legend': 'legend', 'pairs': 'pairs',
        'matplot': 'matplot matlines matpoints', 'mosaicplot': 'mosaicplot', 'text': 'text', 'par': 'par',
        'dotchart': 'dotchart',
    },
    'utils': {'install.packages': 'install.packages', 'read.table': 'read.csv read.table', 'head': 'head'},
    'BSDA': {'zsum.test': 'zsum.test', 'tsum.test': 'tsum.test', 'z.test': 'z.test',
             'nsize': 'nsize'},   # OT walk 8.4 T4 (R-8): 8.1.8, 8.4.5, 8.4.6a
    'mosaic': {'fav_stats': 'favstats'},
    'randtests': {'runs.test': 'runs.test'},   # also in tseries; the FF card names both
    'choroplethr': {'county_choropleth': 'county_choropleth'},
}
CATALOG = {}
for pkg, topics in _C.items():
    for topic, fns in topics.items():
        for f in fns.split():
            CATALOG[f] = (pkg, topic)
# Language and data-entry helpers: they never decide an operation's status.
GENERIC = {'Arithmetic', 'c', 'sqrt', 'abs', 'sum', 'length', 'rep', 'seq', 'factor', 'data.frame', 'matrix', 'rbind',
           'cbind', 'names', 'rownames', 'colnames', 'round', 'ceiling', 'floor', 'signif', 'sort', 'order',
           'list', 'options', 'library', 'install.packages', 'min', 'max', 'paste', 'paste0', 'summary',
           'print', 'with', 'head', 'unique', 'rev', 'nrow', 'ncol', 'exp', 'log', 'par', 'text', 'read.csv',
           'read.table'}
# Operations R has no route for, with the tool_docs key that sources the absence.
ABSENT = {}

CODE_RX = re.compile(r'<(kbd|code|pre)\b[^>]*>(.*?)</\1>', re.S | re.I)
TWIN_RX = re.compile(r'<span aria-hidden="true">(.*?)</span>', re.S)
FN_RX = re.compile(r'(?<![\w.$])((?:[A-Za-z][\w.]*::)?[A-Za-z][\w.]*)\s*\(')


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def strip_twins(s):
    s = s.replace('\\"', '"').replace('\\n', ' ')
    return re.sub(r'<span class="sr-only">.*?</span>', ' ', s, flags=re.S)


def code_of(s, twins=False):
    """The code a student types: inside kbd / code / pre, spoken twins removed."""
    s = strip_twins(s)
    out = []
    for m in CODE_RX.finditer(s):
        out.append(html.unescape(re.sub(r'<[^>]+>', '', m.group(2))))
    # OT walk 5.1 T3 (2026-12-13): OT panels also write commands in <span class="mono">.
    for m in re.finditer(r'<span class="mono">(.*?)</span>', s, flags=re.S):
        out.append(html.unescape(re.sub(r'<[^>]+>', '', m.group(1))))
    # QB tech blocks write code as the visible twin: <span aria-hidden="true">pnorm(...)</span>
    for m in (TWIN_RX.finditer(s) if twins else ()):
        out.append(html.unescape(re.sub(r'<[^>]+>', '', m.group(1))))
    return ' ; '.join(out)   # a separator, so "Enter" then "(" in the next span is no call


def routes_in(s, unknown=None, twins=False):
    out = set()
    code = code_of(s, twins)
    if re.search(r'\d\s*[-+*/^]\s*[\d(]', code):
        out.add('Arithmetic')   # typed arithmetic, such as 45/82 (base Arithmetic)
    for name in FN_RX.findall(code):
        base = name.split('::')[-1]
        if base in CATALOG:
            out.add(base)
        elif unknown is not None:
            unknown[name] += 1
    return out


def route_label(f):
    pkg, topic = CATALOG[f]
    return f if pkg in ('base', 'stats', 'graphics', 'utils') else '%s::%s' % (pkg, f)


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
            # an R call kept as LaTeX: \text{p}\text{norm}\left(\variable[V][C], ...\right)
            c = re.sub(r'\\text\{([^{}]*)\}', r'\1', v)
            c = re.sub(r'\\variable\[[^\]]*\]\[[^\]]*\]', 'v', c)
            c = re.sub(r'\\(?:left|right|big|Big)\s*', '', c).replace('\\{', '{').replace('\\}', '}')
            c = re.sub(r'\\[A-Za-z]+', ' ', c)
            return '<code>%s</code>' % html.escape(c)
        return v if v is not None and '\\' not in v and len(v) < 40 else m.group(0)
    return re.sub(r'@Expression\[(\d+)\]', sub, s)


def header_functions(s):
    """The function a QB card's header names ("R &middot; pnorm"), written without parentheses."""
    out = set()
    for m in re.finditer(r'>R &middot;(.*?)</div>', s, re.S):
        for w in re.findall(r'[A-Za-z][\w.]*(?:::[\w.]+)?', html.unescape(re.sub(r'<[^>]+>', ' ', strip_twins(m.group(1))))):
            if w.split('::')[-1] in CATALOG:
                out.add(w.split('::')[-1])
    return out


def js_obj(t, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t, m.end())[0]


def chapter_of(name):
    m = re.match(r'(?:BEG_4e_)?(\d+)[._]', name)
    return int(m.group(1)) if m else None


def steps_html(steps):
    return ' '.join(s.get('t', '') if isinstance(s, dict) else str(s) for s in steps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--qb-books', default='BEG4', help='comma list of QB-source book folders')
    a = ap.parse_args()
    G = a.github
    FF = os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html')
    OT = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies')
    BUILD = os.path.join(OT, '_build')
    unknown = {'ff': collections.Counter(), 'ot': collections.Counter(), 'qb': collections.Counter()}

    t = read(FF)
    DATA, STEPS, SOURCES = js_obj(t, 'DATA'), js_obj(t, 'STEPS'), js_obj(t, 'SOURCES')
    BOOK_SEC = js_obj(t, 'BOOK_SEC')
    r_steps = STEPS.get('r', {})
    r_src = {k[2:]: v for k, v in SOURCES.items() if k.startswith('r|')}

    import importlib.util
    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td_mod)
    docs = {k: v for k, v in td_mod.DOCS.items() if k.startswith('r_')}
    ff_urls = {l['u'] for links in r_src.values() for l in links if l.get('u')}

    def src_of(f):
        pkg, topic = CATALOG[f]
        page = ('/%s/html/%s.html' % (pkg, topic)).lower()
        keys = sorted(k for k, v in docs.items() if v.get('url') and v['url'].lower().endswith(page))
        urls = sorted({docs[k]['url'] for k in keys} | {u for u in ff_urls if u.lower().endswith(page)})
        return keys, urls

    used = collections.defaultdict(lambda: {'ot': set(), 'qb': set(), 'ff': set()})
    for card, v in r_steps.items():
        steps = v if isinstance(v, list) else [s for part in v.values() for s in part]
        for f in routes_in(steps_html(steps), unknown['ff']):
            used[f]['ff'].add(card)

    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))
    walks_p = os.path.join(G, 'beg-evaluation', 'tools', 'widget_walks.json')
    recorded = {}
    if os.path.exists(walks_p):
        for w in json.load(open(walks_p, encoding='utf-8')).get('walks', []):
            rec = w.get('recorded') or {}
            for f, h in (rec.get('hashes') or {}).items():
                if 'Other_Technologies' in f and (f not in recorded or rec.get('at', '') >= recorded[f][2]):
                    recorded[f] = (w.get('id'), h, rec.get('at', ''))
    ot_version, ot_walk, ot_noroute = {}, {}, []
    for d, _, fs in os.walk(OT):
        if any(seg.startswith('_') for seg in os.path.relpath(d, OT).split(os.sep)):
            continue
        for f in fs:
            if not (f.startswith('Example_') and f.endswith('.html')):
                continue
            s = read(os.path.join(d, f))
            i = s.find('id="otpan-r"')
            if i < 0:
                continue
            j = s.find('id="otpan-', i + 10)
            m = re.match(r'Example_([0-9][0-9A-Za-z.]*?)_other', f)
            ex = m.group(1) if m else f[8:-5]
            ot_version[ex] = manifest['panels'].get(ex + '|r', {}).get('tool_version', 'not in manifest')
            rel = os.path.relpath(os.path.join(d, f), os.path.join(G, 'beg-evaluation')).replace(os.sep, '/')
            if rel in recorded:
                cur = hashlib.sha256(open(os.path.join(d, f), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
                ot_walk[ex] = 'walked' if cur == recorded[rel][1] else 'changed since walk'
            else:
                ot_walk[ex] = 'not walked'
            rs = routes_in(s[i:j if j > 0 else len(s)], unknown['ot'])
            if not rs:
                ot_noroute.append(ex)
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
                if '>R &middot;' not in s:
                    continue
                s = with_expressions(s)
                qb_files += 1
                name = os.path.splitext(f)[0]
                rs = header_functions(s)
                for mm in re.finditer(r'>R &middot;', s):
                    j = s.find('</ol>', mm.start())
                    rs |= routes_in(s[mm.start():j if j > 0 else mm.start() + 6000], unknown['qb'], twins=True)
                if not rs:
                    qb_noroute.append(name)
                for r in rs:
                    used[r]['qb'].add(name)

    def cards_for(op):
        n = op['n']
        hits = [c for c in r_steps if c == n or c.startswith(n + ':') or c.startswith(n + ' ')]
        if not hits:  # 'Binomial Distribution' -> 'Binomial Probability  P(X = x)' (as the Minitab builder)
            stem = n.split(' ')[0]
            hits = [c for c in r_steps if c.split(' ')[0] == stem and c.split(':')[0].strip() != stem]
        return hits

    owned = {c: op['n'] for op in DATA for c in r_steps
             if c == op['n'] or c.startswith(op['n'] + ':') or c.startswith(op['n'] + ' ')}
    rows = []
    for op in DATA:
        cards = [c for c in cards_for(op) if owned.get(c, op['n']) == op['n']]
        routes = sorted({k for c in cards for k, v in used.items() if c in v['ff']})
        key_routes = [r for r in routes if r not in GENERIC]
        chs_op = set(op.get('ch') or [])
        ot = sorted(e for e in set().union(*[used[r]['ot'] for r in key_routes])
                    if chapter_of(e) in chs_op) if key_routes else []
        qb = sorted(q for q in set().union(*[used[r]['qb'] for r in key_routes])
                    if chapter_of(q) in chs_op) if key_routes else []
        unsourced = [r for r in key_routes if not any(src_of(r))]
        card_srcs = sorted({l.get('u') or l.get('l') for c in cards for l in r_src.get(c, [])} |
                           {l.get('u') or l.get('l') for l in r_src.get(op['n'], [])})
        if not cards and op['n'] in ABSENT:
            status, why = 'not in R', 'R has no route for it (source: %s)' % ABSENT[op['n']]
        elif not cards:
            status, why = 'gap', 'no R card in the Function Finder'
        elif not routes:
            status, why = ('FF only', 'no catalog function in the card\'s code (sourced)') if card_srcs else (
                'gap', 'no catalog function in the card\'s code and no source')
        elif unsourced:
            status, why = 'gap', 'no R help page quoted for ' + ', '.join(route_label(r) for r in unsourced)
        elif not key_routes:
            status, why = 'FF only', 'only shared helpers (%s)' % ', '.join(routes)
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
            'ff_cards': cards, 'routes': [route_label(r) for r in routes],
            'key_routes': [route_label(r) for r in key_routes], 'sources': card_srcs,
            'ot_examples': ot, 'qb_files': qb, 'ot_versions': sorted({ot_version.get(e, '?') for e in ot}),
            'ot_walked': [e for e in ot if ot_walk.get(e) == 'walked'],
            'ot_not_walked': [e for e in ot if ot_walk.get(e) != 'walked'],
            'status': status, 'why': why})

    where = {}
    for k, v in sorted(used.items()):
        keys, urls = src_of(k)
        pkg, topic = CATALOG[k]
        where[route_label(k)] = {'package': pkg, 'help_topic': topic, 'generic': k in GENERIC,
                                 'ot': sorted(v['ot']), 'qb': sorted(v['qb']), 'ff': sorted(v['ff']),
                                 'ot_walk': {e: ot_walk.get(e, 'not walked') for e in sorted(v['ot'])},
                                 'r_help': urls, 'tool_docs_keys': keys}

    os.makedirs(REF, exist_ok=True)
    meta = {'built': datetime.date.today().isoformat(), 'qb_books': a.qb_books,
            'r_version_now': manifest.get('current', {}).get('r'),
            'ot_panels_no_route': sorted(ot_noroute), 'qb_files_no_route': sorted(qb_noroute),
            'functions_not_in_catalog': {k: dict(v.most_common()) for k, v in unknown.items()},
            'about': 'Written by hawkes-tool-r/scripts/build_r_routes.py; do not hand-edit. '
                     'Hand-kept facts go in references/r_quirks.md.'}
    json.dump({'meta': meta, 'operations': rows}, open(os.path.join(REF, 'r_routes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'meta': meta, 'routes': where}, open(os.path.join(REF, 'r_where_used.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    st = collections.Counter(r['status'] for r in rows)
    L = ['# R routes (built %s)' % meta['built'], '',
         'Operations: %d (Function Finder). walked %d, built, not walked %d, FF only %d, gap %d, not in R %d. '
         'OT R panels walked: %d of %d. QB books scanned: %s (%d files with an R card). R now: %s.' % (
             len(rows), st['walked'], st['built, not walked'], st['FF only'], st['gap'], st['not in R'],
             sum(1 for e in ot_version if ot_walk.get(e) == 'walked'), len(ot_version),
             a.qb_books, qb_files, meta['r_version_now']), '',
         'Panels and QB files with no catalog function in their code: OT %s; QB %s.' % (
             ', '.join(sorted(ot_noroute)) or 'none', ', '.join(sorted(qb_noroute)) or 'none'), '',
         '## Operations', '', '| Operation | BEG4 ch | Functions | OT (walked) | QB | Status |', '|---|---|---|---|---|---|']
    order = {'gap': 0, 'FF only': 1, 'built, not walked': 2, 'walked': 3, 'not in R': 4}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['beg4_chapters'] or [99], r['operation'])):
        L.append('| %s | %s | %s | %d (%d) | %d | %s%s |' % (
            r['operation'].replace('|', '/'), ','.join(map(str, r['beg4_chapters'])) or '-',
            ', '.join(r['routes']) or '-', len(r['ot_examples']), len(r['ot_walked']),
            len(r['qb_files']), r['status'], (': ' + r['why']) if r['why'] else ''))
    nosrc = [k for k, v in where.items() if not v['r_help'] and not v['tool_docs_keys']]
    L += ['', '## Functions with no quoted R help page (%d)' % len(nosrc), '',
          'Helpers (generic) are listed too; only non-helper functions make an operation a gap.', '']
    L += ['- %s%s (%s help topic %s; OT %d, QB %d, FF %d)' % (
        k, ' (helper)' if where[k]['generic'] else '', where[k]['package'], where[k]['help_topic'],
        len(where[k]['ot']), len(where[k]['qb']), len(where[k]['ff'])) for k in nosrc]
    L += ['', '## Functions not in the catalog', '',
          'Names typed in code that the catalog does not know (user variables such as `x(` are rare; most '
          'are real functions to add):', '']
    for surf in ('ff', 'ot', 'qb'):
        L.append('- %s: %s' % (surf.upper(), ', '.join('%s (%d)' % kv for kv in unknown[surf].most_common()) or 'none'))
    L += ['', '## Where used', '', '| Function | Help page | OT | QB | FF | Source |', '|---|---|---|---|---|---|']
    for k, v in where.items():
        L.append('| %s | %s/%s | %d | %d | %d | %s |' % (k, v['package'], v['help_topic'], len(v['ot']), len(v['qb']),
                                                     len(v['ff']), 'yes' if v['r_help'] or v['tool_docs_keys'] else '**no**'))
    open(os.path.join(REF, 'R_ROUTES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('operations', len(rows), dict(st), '| functions', len(where), '| no source', len(nosrc),
          '| QB files', qb_files, '| OT panels', len(ot_version), '| no route: OT', len(ot_noroute), 'QB', len(qb_noroute))
    print('not in catalog:', {k: dict(v.most_common(15)) for k, v in unknown.items()})


if __name__ == '__main__':
    main()
    import sys
    # the tech-block templates, read against the route list just written (hawkes-qb-method-blocks)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                    'hawkes-qb-method-blocks', 'scripts'))
    import template_drift
    books = sys.argv[sys.argv.index('--qb-books') + 1] if '--qb-books' in sys.argv else 'BEG4'
    template_drift.run('r', books)
