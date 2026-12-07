"""Tech-block template drift, for one tool expert at a time.

The QB tech-block templates (QB-source/tools/tech_block_templates/<name>.html, listed in
tools/tech_block_templates.json and built by tools/make_tech_block_templates.py from a shipped
question, an OT panel or the Function Finder) are the fourth surface every tool expert reads. This
module uses the expert's OWN route recognizer and its route list, so a template is judged by the same
rules as the OT panels, QB cards and Finder cards.

  python template_drift.py <tool>        tool: excel, minitab, r, desmos, rguroo, spss, ti84
                                         (run after that expert's build_<tool>_routes.py; each builder
                                         also calls run() itself at the end)

Checks, per template, for this tool's card:
  A. card      the template has this tool's panel (a block has all nine tools or none)
  B. route     the card names a route the expert knows
  C. finder    the card's routes match the Function Finder card of the template's operation:
               a route the template teaches that the Finder card does not is drift
  D. source    rebuilding the template from its source (the question, OT panel or Finder card named
               in tech_block_templates.json) gives the same card; if not, the source changed after the
               template was made, or the template was fixed without its source (an audited chapter's
               template is locked: rebuild with --unlock)
  R. recipe    the template's recipe (tech_block_templates.json) still rebuilds at all
  E. questions QB questions of the template's section whose card shares a route with the template but
               teaches a route the template and the Finder card do not (advisory)

Writes, in the expert's references/: template_drift.json, TEMPLATE_DRIFT.md, and adds `tpl` (the
templates that use each route) to <tool>_where_used.json so <tool>_impact.py lists them. Never edits a
template. A template fix goes in its source (and its recipe) too, so a rebuild gives the same card.
"""
import collections, contextlib, datetime, importlib.util, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.normpath(os.path.join(HERE, '..', '..'))
QB = r'C:/Users/hassaf/GitHub/QB-source'

# tool: (skill folder, builder file, routes json prefix, panel key, card header, label)
TOOLS = {
    'excel': ('hawkes-tool-excel', 'build_excel_routes.py', 'excel', 'xl', '>Excel &middot;', 'Excel'),
    'minitab': ('hawkes-tool-minitab', 'build_minitab_routes.py', 'minitab', 'mt', '>Minitab &middot;', 'Minitab'),
    'r': ('hawkes-tool-r', 'build_r_routes.py', 'r', 'r', '>R &middot;', 'R'),
    'desmos': ('hawkes-tool-desmos', 'build_desmos_routes.py', 'desmos', 'ds', '>Desmos &middot;', 'Desmos'),
    'rguroo': ('hawkes-tool-rguroo', 'build_rguroo_routes.py', 'rguroo', 'rg', '>Rguroo &middot;', 'Rguroo'),
    'spss': ('hawkes-tool-spss', 'build_spss_routes.py', 'spss', 'sp', '>SPSS &middot;', 'SPSS'),
    'ti84': ('hawkes-tool-ti84', 'build_ti84_routes.py', 'ti84', 'ti', '>TI-84 Plus &middot;', 'TI-84'),
}


def load_builder(tool):
    folder, fname = TOOLS[tool][:2]
    p = os.path.join(SKILLS, folder, 'scripts', fname)
    spec = importlib.util.spec_from_file_location('b_' + tool, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SLOT_RX = re.compile(r'<span style="background:#fff3bf[^"]*">\[Expression Builder: (.*?)\]</span>', re.S)


def unslot(s):
    """A template writes typed code as a yellow Expression Builder slot; a built QB card has it in a code
    span. Give the slot's text to the recognizer as code, so a template reads the way its QB copy does."""
    s = SLOT_RX.sub(lambda m: '<code>%s</code>' % m.group(1), s)
    # the QB form of a spoken twin carries an inline style: read it as the plain sr-only span the builders know
    s = re.sub(r'<span class="sr-only" style="[^"]*">', '<span class="sr-only">', s)
    # a placeholder such as ‹sample mean (the boundary)› is a number in the QB copy, never a call to mean(
    return re.sub(r'‹[^›]*›', '1', s)


def recognizer(tool, b):
    """Card HTML -> set of routes, exactly as the builder reads a QB card."""
    f0 = _recognizer(tool, b)
    return lambda s: f0(unslot(s))


def _recognizer(tool, b):
    if tool == 'excel':
        def f(s):
            used = collections.defaultdict(lambda: {'qb': set()})
            b.add_routes(used, b.plain(s), 'qb', 'x')
            return set(used)
    elif tool == 'minitab':
        def f(s):
            return set(b.routes_in(b.plain(s)))
    elif tool == 'ti84':
        def f(s):
            return set(b.routes_in_text(b.plain(s)))
    else:
        def f(s):
            return set(b.routes_in(s, None, twins=True))
    return f


# a panel's classes come in either order: "qbx-pan-X qbx-p-X-<key>" or "qbx-p-X-<key> qbx-pan-X"
PANEL_RX = r'<div class="(?:(?:qbx-)?pan-\w+ (?:qbx-)?p-\w+-%(k)s|(?:qbx-)?p-\w+-%(k)s (?:qbx-)?pan-\w+)"'
NEXT_RX = re.compile(r'<div class="(?:(?:qbx-)?pan-\w+ |(?:qbx-)?p-\w+-\w+ (?:qbx-)?pan-)')


def panels_in(block, key):
    """Each panel of this tool (class qbx-p-<code>-<key>), up to the next panel. Cards are found by panel,
    never by header text: template headers read "TI-84 Plus" or "TI-84 Plus &middot; ..."."""
    out = []
    for m in re.finditer(PANEL_RX % {'k': re.escape(key)}, block):
        j = NEXT_RX.search(block, m.end())
        seg = block[m.start():j.start() if j else len(block)]
        k = seg.rfind('</ol>')
        out.append(seg[:k + 5] if k > 0 else seg)   # steps only: a note after the list names what a tool lacks
    return out


def cards_in(block, head, key=None):
    """This tool's cards: by panel when the block has panels, else header up to the end of its step list."""
    if key:
        ps = panels_in(block, key)
        if ps:
            return ps
    out = []
    for m in re.finditer(re.escape(head), block):
        j = block.find('</ol>', m.start())
        out.append(block[m.start():j if j > 0 else m.start() + 6000])
    return out


def has_panel(block, code, key):
    return re.search(r'qbx-p-%s-%s\b' % (re.escape(code), re.escape(key)), block) is not None


def norm_card(s):
    """Whitespace and the trailing &nbsp; the sources now put at the end of a spoken twin (a spacing
    change, read the same) are not drift; wording is."""
    s = re.sub(r'(?:&nbsp;| )</span>', '</span>', s.replace('\r\n', '\n'))
    return re.sub(r'\s+', ' ', s).strip()


def rebuild(tp):
    """The template as make_tech_block_templates.py would build it now, or (None, error)."""
    tools_dir = os.path.join(QB, 'tools')
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import make_tech_block_templates as mk
            if tp.get('kind') == 'ot':
                import tb_ot
                return tb_ot.build(tp), None
            if tp.get('kind') == 'ff':
                import tb_ot
                return tb_ot.build_ff(tp), None
            return mk.convert(tp), None
    except SystemExit as e:
        return None, str(e)
    except Exception as e:  # a source that no longer parses is itself a finding
        return None, '%s: %s' % (type(e).__name__, e)


_REBUILT = {}


def run(tool, qb_books='BEG4'):
    folder, _, pre, key, head, label = TOOLS[tool]
    ref = os.path.join(SKILLS, folder, 'references')
    b = load_builder(tool)
    rec = recognizer(tool, b)
    generic = set(getattr(b, 'GENERIC', set()))
    routes = json.load(open(os.path.join(ref, pre + '_routes.json'), encoding='utf-8'))
    wp = os.path.join(ref, pre + '_where_used.json')
    where = json.load(open(wp, encoding='utf-8'))
    ops = {o['operation']: o for o in routes['operations']}
    absent = {o['operation'] for o in routes['operations'] if o['status'].startswith('not in')}
    conf = json.load(open(os.path.join(QB, 'tools', 'tech_block_templates.json'), encoding='utf-8'))

    # QB cards by section, for check E
    qb_cards = collections.defaultdict(dict)
    for book in qb_books.split(','):
        root = os.path.join(QB, book.strip(), 'json writer')
        for d, _, fs in os.walk(root):
            if any(seg.startswith('_') for seg in os.path.relpath(d, root).split(os.sep)):
                continue
            for f in fs:
                if not f.endswith('.json') or 'superseded' in f:
                    continue
                s = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
                if head not in s and ('-%s\\"' % key) not in s and ('-%s"' % key) not in s:
                    continue
                if hasattr(b, 'with_expressions'):
                    s = b.with_expressions(s)
                m = re.match(r'BEG_4e_(\d+_\d+)_', f)
                if m:
                    rs = set().union(*[rec(c) for c in cards_in(s, head, key)])
                    qb_cards[m.group(1).replace('_', '.')][os.path.splitext(f)[0]] = rs

    # routes any template of a section teaches (a question may paste two blocks: critical value + interval)
    sec_routes = collections.defaultdict(set)
    for tp in conf:
        p = os.path.join(QB, 'tools', 'tech_block_templates', tp['name'] + '.html')
        if os.path.exists(p):
            blk = open(p, encoding='utf-8').read()
            sec = '.'.join(tp['name'].split('_')[0].split('.')[:2])
            for c in cards_in(blk, head, key):
                sec_routes[sec] |= rec(c)
    finds, rows, tpl_of = [], [], collections.defaultdict(set)
    for tp in conf:
        name, code = tp['name'], tp['code']
        p = os.path.join(QB, 'tools', 'tech_block_templates', name + '.html')
        if not os.path.exists(p):
            finds.append(('A', name, 'listed in tech_block_templates.json but no file'))
            continue
        block = open(p, encoding='utf-8').read()
        sec = '.'.join(name.split('_')[0].split('.')[:2])
        try:
            chap = int(sec.split('.')[0])
        except ValueError:
            chap = None
        src = tp.get('op') or tp.get('ot') or tp.get('question') or '?'
        row = {'template': name, 'kind': tp.get('kind', 'question'), 'source': src, 'card': False,
               'routes': [], 'operations': [], 'findings': []}
        rows.append(row)

        def flag(check, text):
            finds.append((check, name, text))
            row['findings'].append(check + ': ' + text)

        cards = cards_in(block, head, key)
        if not cards:
            flag('A', 'no %s card (a block has all nine tools or none)' % label)
            continue
        row['card'] = True
        rs = set().union(*[rec(c) for c in cards]) if cards else set()
        row['routes'] = sorted(rs)
        for r in rs:
            tpl_of[r].add(name)
        key_rs = {r for r in rs if r not in generic and not r.startswith('Template ')}

        # the template's operation
        if tp.get('kind') == 'ff' and tp.get('op') in ops:
            mine = [tp['op']]
        else:
            cand = [(len(key_rs & set(o['key_routes'])), n) for n, o in ops.items()
                    if chap in (o['beg4_chapters'] or []) and key_rs & set(o['key_routes'])]
            top = max((c for c, _ in cand), default=0)
            mine = [n for c, n in cand if c == top and top]
        row['operations'] = mine
        ff_rs = set().union(*[set(ops[n]['key_routes']) for n in mine]) if mine else set()

        if not rs:
            txt = re.sub(r'<[^>]+>', ' ', ' '.join(cards)).lower()
            by_hand = re.search(r'\btable\b|home screen|on paper|by hand', txt)
            if not (set(mine) & absent) and not by_hand:
                flag('B', 'no %s route recognised in the card' % label)
            elif by_hand:
                row['by_hand'] = True   # a table read or a typed formula: no command to check
        elif tp.get('kind') == 'ff' and mine:
            # built from a Finder card: it must teach that card's routes and no others. Other templates are
            # matched to an operation by shared routes only (a shared menu is enough), so they are held to
            # the rule below: every route they teach is on some Finder card.
            base = lambda r: r.split('::')[-1]   # R: z.test after library(BSDA) is BSDA::z.test
            extra = sorted(r for r in key_rs - ff_rs if base(r) not in {base(x) for x in ff_rs})
            if extra:
                flag('C', 'teaches %s; the Finder card (%s) teaches %s' % (
                    ', '.join(extra), '; '.join(mine), ', '.join(sorted(ff_rs)) or 'nothing recognised'))
        else:
            ffb = {k.split('::')[-1] for k, v in where['routes'].items() if v.get('ff')}
            nowhere = sorted(r for r in key_rs if not where['routes'].get(r, {}).get('ff') and r.split('::')[-1] not in ffb)
            if nowhere:
                flag('C', 'teaches %s, which no Finder card teaches' % ', '.join(nowhere))

        if name not in _REBUILT:
            _REBUILT[name] = rebuild(tp)
        new, err = _REBUILT[name]
        if err:
            flag('R', 'its recipe no longer rebuilds from the source (%s): %s' % (src, err[:160]))
        elif new is not None:
            now = [norm_card(c) for c in cards]
            then = [norm_card(c) for c in cards_in(new, head, key)]
            if now != then:
                lock = name.split('.')[0] in {'5', '7', '8', '9'}
                flag('D', 'differs from a rebuild from its source (%s)%s' % (
                    src, '; chapter locked (audited): review, then rebuild with --unlock' if lock else
                    '; run make_tech_block_templates.py --only %s' % name))

        if rs and mine:
            ok = rs | ff_rs | generic | sec_routes.get(sec, set())
            for q, qrs in sorted(qb_cards.get(sec, {}).items()):
                if qrs & key_rs and (qrs - ok - generic):
                    flag('E', '%s shares %s but also teaches %s (advisory)' % (
                        q, ', '.join(sorted(qrs & key_rs)), ', '.join(sorted(qrs - ok - generic))))

    for r, v in where['routes'].items():
        v['tpl'] = sorted(tpl_of.get(r, []))
    json.dump(where, open(wp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    cnt = collections.Counter(c for c, _, _ in finds)
    meta = {'built': datetime.date.today().isoformat(), 'tool': label, 'templates': len(conf),
            'with_card': sum(1 for r in rows if r['card']), 'findings': dict(cnt),
            'about': 'Written by hawkes-qb-method-blocks/scripts/template_drift.py; do not hand-edit.'}
    json.dump({'meta': meta, 'templates': rows}, open(os.path.join(ref, 'template_drift.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    names = {'A': 'Templates without a %s card' % label, 'B': 'Cards with no route recognised',
             'C': 'Template routes the Finder card does not teach',
             'D': 'Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand)',
             'R': 'Templates whose recipe no longer rebuilds (the whole template, every tool)',
             'E': 'QB questions that differ from the template (advisory)'}
    L = ['# %s tech-block template drift (%s)' % (label, meta['built']), '',
         '%d templates in tech_block_templates.json; %d have a %s card. Findings: %s.' % (
             len(conf), meta['with_card'], label, ', '.join('%s %d' % kv for kv in sorted(cnt.items())) or 'none'), '',
         'A template fix goes in its source too (question, OT panel or Finder card, and the recipe in '
         'tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. '
         'Drift goes to Hala as a fix list first; nothing here edits a template.', '']
    for c in 'ABCDRE':
        items = [(n, t) for cc, n, t in finds if cc == c]
        L += ['## %s. %s (%d)' % (c, names[c], len(items)), '']
        L += ['- %s: %s' % it for it in items] or ['- none']
        L.append('')
    open(os.path.join(ref, 'TEMPLATE_DRIFT.md'), 'w', encoding='utf-8').write('\n'.join(L))
    print('templates: %d, %s card %d, drift %s' % (len(conf), label, meta['with_card'], dict(cnt)))
    return finds


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    run(sys.argv[1] if len(sys.argv) > 1 else 'ti84', *(sys.argv[2:3]))
